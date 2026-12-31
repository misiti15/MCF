# Educational only — not financial advice
"""Educational only — not financial advice

KH-05 data builder (PREREG.md sections 2-6 and 9 "Builder"): afternoon movers from the 12:00 state.

Research only.  Reads public 1-minute bar packs (GitHub Release assets: "2-year history bars" bars2y-YYYY-MM to
2026-10-05, "Live session bars" bars-YYYY-MM from 2026-10-06) and writes ONLY to the scratch directory --out.
No orders, no Alpaca request, no config.  This file prints COUNTS only, never an outcome statistic.

REUSE (ENG1-A, no new simulator family): everything that KH-04 already built is IMPORTED from
../../2026-12-30-KH-repeat-movers/code/build_kh04.py (B4) and, through it, build_kh03.py (K3): pack listing /
download / footer check / grid loader, the 09:50 reduce, session table, daily features, beta, the KH-04 universe
E(s) with its nine 09:50 facts, forward outcomes (B4.add_outcomes, unchanged code), LR8 cost helpers.  New here:
the catalogue rebuild with the decision window and the cap as PARAMETERS (cat_raw, a parameterised copy of
B4.catalogue_raw), the 12:00 facts, and the trade form with a 12:01 entry and a CLOSE exit (a copy of
B4.add_costs_trades with the window moved).

Stages (re-runnable / resume-safe)
  list      release assets -> <out>/meta/assets.json
  reduce    per pack session 2025-03-03..2026-12-23: download the pack, footer check BEFORE reading, write
              <out>/daily/<day>.parquet   KH-04's reduce (daily bar, 09:30-09:49 facts) - B4.reduce_arrays
              <out>/catraw/<day>.parquet  KH-04's 09:50-anchored best moves             - B4.reduce_arrays
              <out>/spy/<day>.npz         SPY's dense 390-minute O/C
              <out>/noon/<day>.parquet    the 12:00 facts, 12:01 / 12:05 entries and exits, AFT / AM / whole-day moves
              <out>/meta/<day>.json       session facts
            and DELETE the raw pack.
  win       second pass over the packs: O/H/L of minutes 12:01..15:54 for the eligible names only
            (<out>/win12/<day>.npz); needed by the trade form (the stop depends on atr14, known only at assemble).
  assemble  sessions.csv, universe12, aftlist, amlist, daylist; each as a full file + *_dev + *_holdout.

Engine label of the trade-form columns: "KH-04 bar-return event study with costs", 12:01 entry (not the MCF
backtest engine, not Live trades).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
K4DIR = os.path.join(ROOT, "research", "kestrel", "runs", "2026-12-30-KH-repeat-movers")
sys.path.insert(0, os.path.join(K4DIR, "code"))
import build_kh04 as B4  # noqa: E402

K3 = B4.K3
log = B4.log
NMIN = B4.NMIN
M12 = 150                                    # the 12:00 bar (minutes count from 09:30; stamps are bar STARTS)
M_CAP = B4.M_CAP90                           # 384 = the 15:54 bar
ENTRY_WIN = (151, 155)                       # registered entry: first bar starting 12:01..12:05
ENTRY5_WIN = (155, 159)                      # DB10: first bar starting 12:05..12:09
W0, W1 = 151, 384                            # minutes kept in win12/<day>.npz
COVER12_BARS = 120
BASE9 = B4.BASE9
F12 = ("rng_am", "rrng_am", "rng_60", "rng_30", "rvol_am", "rvol_60", "vshare_60", "mv_open", "mv_950", "mv_pc",
       "dist_ext", "vwap_dist")
FOMC = ("2025-05-07", "2025-06-18", "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10", "2026-01-28",
        "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29", "2026-09-16", "2026-10-28", "2026-12-09")
LISTS = (("aft_", M12, 360, M_CAP), ("am_", 20, 120, M12 - 1), ("wd_", 20, 360, M_CAP))
PX_BINS = [0, 10, 20, 50, 100, 250, 1e9]
PX_LABELS = ["$5-10", "$10-20", "$20-50", "$50-100", "$100-250", "$250+"]


# ----------------------------------------------------------------------------------------------------------
# reduce
# ----------------------------------------------------------------------------------------------------------
def cat_raw(arr: dict, m_start: int, m_end: int, cap: int, pct: bool, tag: str) -> dict:
    """B4.catalogue_raw with the decision window and the cap as parameters (research/bdi/moves/moves.py v1 as
    rebuilt in KH-02..KH-04): decision points every 5 minutes m_start..m_end, decision price = close of the last
    bar starting BEFORE the decision minute, extreme = best high / low of bars starting in the next 90 minutes,
    capped at bar `cap`, >= 5 bars in the window.  pct=False: best in PRICE units (= ATR units, ATR is a per-name
    constant); pct=True: best as a fraction of the decision price.
    cat_raw(arr, 20, 330, 384, False, "") is B4.catalogue_raw(arr, 20, False, "") (checked in check_build05)."""
    C, H, L = arr["close"], arr["high"], arr["low"]
    pres = ~np.isnan(C)
    n = C.shape[0]
    rows = np.arange(n)
    last = K3.last_index(pres)
    out = {s: [np.full(n, -np.inf), np.full(n, -1), np.full(n, -1), np.full(n, np.nan), np.full(n, np.nan)]
           for s in ("u", "d")}
    for m0 in range(m_start, m_end + 1, 5):
        li = last[:, m0 - 1]
        c = np.where(li >= 0, C[rows, np.maximum(li, 0)], np.nan)
        k = min(m0 + 89, cap)
        w = pres[:, m0:k + 1]
        ok = (w.sum(axis=1) >= 5) & np.isfinite(c)
        hi = np.where(w, H[:, m0:k + 1], -np.inf)
        lo = np.where(w, L[:, m0:k + 1], np.inf)
        den = c if pct else 1.0
        with np.errstate(invalid="ignore", divide="ignore"):
            cand = (("u", (hi.max(axis=1) - c) / den, m0 + hi.argmax(axis=1), hi.max(axis=1)),
                    ("d", (c - lo.min(axis=1)) / den, m0 + lo.argmin(axis=1), lo.min(axis=1)))
        for s, mv, tx, px in cand:
            b = out[s]
            with np.errstate(invalid="ignore"):
                upd = ok & (mv > b[0])
            b[0][upd], b[1][upd], b[2][upd], b[3][upd], b[4][upd] = mv[upd], m0, tx[upd], px[upd], c[upd]
    d = {}
    for s, b in out.items():
        d[f"{tag}mv_{s}"] = np.where(np.isfinite(b[0]), b[0], np.nan)
        d[f"{tag}mdec_{s}"], d[f"{tag}mext_{s}"] = b[1], b[2]
        d[f"{tag}extpx_{s}"], d[f"{tag}decpx_{s}"] = b[3], b[4]
    return d


# columns of noon/<day>.parquet that use ONLY bars starting <= 11:59 (the seam check compares exactly these)
NOON_PRE = ["n150", "has_late5_12", "hi_am", "lo_am", "vol_am", "tpv_am", "hi60", "lo60", "vol60", "hi30", "lo30",
            "c1159", "m_c1159"] + [f"am_{k}_{s}" for k in ("mv", "mdec", "mext", "extpx", "decpx") for s in "ud"]


def _hl(pres, H, L, a, b):
    w = pres[:, a:b + 1]
    anyb = w.any(axis=1)
    hi = np.where(anyb, np.max(np.where(w, H[:, a:b + 1], -np.inf), axis=1), np.nan)
    lo = np.where(anyb, np.min(np.where(w, L[:, a:b + 1], np.inf), axis=1), np.nan)
    return hi, lo


def reduce_noon(syms: np.ndarray, arr: dict) -> pd.DataFrame:
    """Everything KH-05 needs from one session's dense minute grid beyond KH-04's reduce."""
    O, H, L, C, V = (arr[k] for k in ("open", "high", "low", "close", "volume"))
    pres = ~np.isnan(C)
    n = len(syms)
    rows = np.arange(n)
    last = K3.last_index(pres)
    d = {"symbol": syms}
    # ---- facts known at 12:00:00 (bars that START 09:30..11:59 only) ----
    d["n150"] = pres[:, :M12].sum(axis=1)
    d["has_late5_12"] = pres[:, M12 - 5:M12].any(axis=1)
    d["hi_am"], d["lo_am"] = _hl(pres, H, L, 0, M12 - 1)
    d["hi60"], d["lo60"] = _hl(pres, H, L, 90, M12 - 1)
    d["hi30"], d["lo30"] = _hl(pres, H, L, 120, M12 - 1)
    with np.errstate(all="ignore"):
        d["vol_am"] = np.nansum(V[:, :M12], axis=1)
        d["vol60"] = np.nansum(V[:, 90:M12], axis=1)
        d["tpv_am"] = np.nansum(((H + L + C) / 3.0 * V)[:, :M12], axis=1)     # mcf.features.vwap: typical price
    li = last[:, M12 - 1]
    d["c1159"] = np.where(li >= 0, C[rows, np.maximum(li, 0)], np.nan)        # close of the last bar starting <= 11:59
    d["m_c1159"] = li
    d.update(cat_raw(arr, 20, 120, M12 - 1, False, "am_"))                    # morning list: known at 12:00
    # ---- entries and exits (at or after 12:01) : B4.reduce_arrays' block with the windows moved ----
    cols = np.arange(NMIN)[None, :]
    for sfx, (a, b) in (("", ENTRY_WIN), ("_5", ENTRY5_WIN)):
        m_e = B4.first_in(pres, a, b)
        d[f"m_e{sfx}"] = m_e
        d[f"p_e{sfx}"] = np.where(m_e >= 0, O[rows, np.maximum(m_e, 0)], np.nan)
        pre = pres & (cols < m_e[:, None])
        d[f"lo_pre_e{sfx}"] = np.where(pre.any(axis=1), np.min(np.where(pre, L, np.inf), axis=1), np.nan)
        hs = (60, 90) if sfx == "" else (90,)
        for h in hs:
            px, mx = B4.exit_at(C, last, rows, m_e, m_e + h - 1)
            d[f"px{h}{sfx}"], d[f"mx{h}{sfx}"] = px, mx
        px, mx = B4.exit_at(C, last, rows, m_e, np.full(n, M_CAP))
        d[f"pxcl{sfx}"], d[f"mxcl{sfx}"] = px, mx
    # ---- labels: bars starting >= 12:00, the decision reference is the last close before the decision minute ----
    d.update(cat_raw(arr, M12, 360, M_CAP, False, "aft_"))                    # AFT, price (= ATR) units
    d.update(cat_raw(arr, M12, 360, M_CAP, True, "aftp_"))                    # AFT, fraction of the decision price
    d.update(cat_raw(arr, 20, 360, M_CAP, False, "wd_"))                      # whole day 09:50..15:30
    lc = last[:, M_CAP]
    okn = (lc >= M12) & np.isfinite(d["c1159"])
    d["c_net"] = np.where(okn, C[rows, np.maximum(lc, 0)], np.nan)            # last close at or before 15:54
    d["m_net"] = np.where(okn, lc, -1)
    return pd.DataFrame(d)


def reduce_session(day: dt.date, out: str, assets: dict, force: bool = False) -> None:
    meta_path = os.path.join(out, "meta", f"{day}.json")
    if os.path.exists(meta_path) and not force:
        return
    assert B4.FIRST_DAY <= day <= B4.LAST_DAY and day >= B4.FOOTER_MIN, f"{day} out of the allowed window"
    t0 = time.time()
    tier, tag = K3.tier_tag(day)
    for sub in ("daily", "catraw", "spy", "noon", "raw"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    p1m = K3.download(assets, day, os.path.join(out, "raw", f"1min-{day}.parquet"))
    syms, arr, stats = K3.load_minute_grid(p1m, day)     # footer check (min ts on the session date) before reading
    os.remove(p1m)
    daily, cat, _, spy = B4.reduce_arrays(syms, arr)
    noon = reduce_noon(syms, arr)
    daily.to_parquet(os.path.join(out, "daily", f"{day}.parquet"), index=False)
    cat.to_parquet(os.path.join(out, "catraw", f"{day}.parquet"), index=False)
    noon.to_parquet(os.path.join(out, "noon", f"{day}.parquet"), index=False)
    np.savez_compressed(os.path.join(out, "spy", f"{day}.npz"), **spy)
    pres = ~np.isnan(arr["close"])
    spy_bars = int(daily.n_bars[daily.symbol == "SPY"].sum())
    n_late = int(pres[:, 330:].any(axis=1).sum())
    meta = {"session": str(day), "tier": tier, "release_tag": tag, "full": bool(spy_bars >= 385 and n_late >= 2000),
            "spy_bars": spy_bars, "n_symbols": int(len(syms)), "n_late330": n_late,
            "n_cover12": int(((noon.n150 >= COVER12_BARS) & noon.has_late5_12).sum()), **stats}
    json.dump(meta, open(meta_path + ".tmp", "w"))
    os.replace(meta_path + ".tmp", meta_path)
    log(f"reduce {day} {tier} full={meta['full']} syms={len(syms)} cover12={meta['n_cover12']} {time.time() - t0:.1f}s")


def win_session(day: dt.date, out: str, assets: dict, names: np.ndarray, force: bool = False) -> None:
    path = os.path.join(out, "win12", f"{day}.npz")
    if os.path.exists(path) and not force:
        return
    os.makedirs(os.path.join(out, "win12"), exist_ok=True)
    os.makedirs(os.path.join(out, "raw"), exist_ok=True)
    p1m = K3.download(assets, day, os.path.join(out, "raw", f"1min-{day}.parquet"))
    syms, arr, _ = K3.load_minute_grid(p1m, day)
    os.remove(p1m)
    keep = np.isin(syms, names)
    tmp = path + f".{os.getpid()}.tmp.npz"
    np.savez_compressed(tmp, syms=syms[keep].astype("U"), **{k[0].upper(): arr[k][keep, W0:W1 + 1]
                                                             for k in ("open", "high", "low")})
    os.replace(tmp, path)
    log(f"win {day}: {int(keep.sum())} names")


# ----------------------------------------------------------------------------------------------------------
# assemble
# ----------------------------------------------------------------------------------------------------------
def load_noon(out: str, good: list[str]) -> dict:
    return {s: pd.read_parquet(os.path.join(out, "noon", f"{s}.parquet")) for s in good}


def noon_norms(N: dict, good: list[str]) -> pd.DataFrame:
    """The name's own clock-time norms known BEFORE the session's open: mean over the symbol's prior 20 daily rows
    on good sessions of the 09:30..11:59 range (price units; rows without a morning bar are skipped, >= 15 needed),
    of the 09:30..11:59 volume and of the 11:00..11:59 volume (a row without bars counts as 0 volume, 20 needed)."""
    d = pd.concat([N[s][["symbol", "hi_am", "lo_am", "vol_am", "vol60"]].assign(session=s, gidx=i)
                   for i, s in enumerate(good)], ignore_index=True)
    d = d.sort_values(["symbol", "gidx"]).reset_index(drop=True)
    d["_rng"] = d.hi_am - d.lo_am
    g = d.groupby("symbol", sort=False)
    roll = lambda col, mp: g[col].rolling(20, min_periods=mp).mean().reset_index(level=0, drop=True)  # noqa: E731
    d["_a"], d["_b"], d["_c"] = roll("_rng", 15), roll("vol_am", 20), roll("vol60", 20)
    g = d.groupby("symbol", sort=False)
    d["norm_rng_am"], d["norm_vol_am"], d["norm_vol60"] = g["_a"].shift(), g["_b"].shift(), g["_c"].shift()
    return d[["session", "symbol", "norm_rng_am", "norm_vol_am", "norm_vol60"]]


K4_DROP_PREFIX = ("elig_", "mem_", "mem95_", "memfull_", "side_", "mv_up_", "mv_dn_", "rank_up_", "rank_dn_",
                  "bside_")
K4_DROP = ["CNT5", "REP5", "CNT5_95", "REP5_95", "CNT5_full", "REP5_full", "lag_last", "last_side", "both_day",
           "last_rank", "last_move_atr", "pattern", "flip", "H_n", "H_k", "H", "H_pr", "side_sign",
           "rr5_q5", "or20_q5", "ssr_today", "ssr", "tr", "brk", "brk_hold", "m_first", "m_last",
           # KH-04's 09:51 / 09:55 entries and exits (replaced by the 12:01 / 12:05 ones of noon/)
           "m_e", "p_e", "lo_pre_e", "px60", "mx60", "px90", "mx90", "pxcl", "mxcl", "m_e_5", "p_e_5",
           "lo_pre_e_5", "px90_5", "mx90_5", "pxcl_5", "mxcl_5",
           # KH-04 list variants not used here
           "y95", "y95_up", "y95_dn", "yfull", "yfull_up", "yfull_dn", "y_pct", "y_pct_up", "y_pct_dn",
           "rank95_u", "rank95_d", "frank_u", "frank_d", "prank_u", "prank_d"]


def build_universe12(W: dict, N: dict, st: pd.DataFrame, classes: pd.DataFrame | None = None):
    """One row per E12(s) name-session for every good session from warm-up 2 on.  Returns (u, counts, u4_rep) where
    u4_rep = KH-04's REP5 rows (split, adv20) - only used for the dollar-volume thirds of the half-spread table."""
    good = st[st.good].session.tolist()
    u4, counts = B4.build_universe(W, st, classes)             # KH-04's E(s): floors, break hold, 09:50 coverage
    counts["kh04_rows_by_split"] = {k: int(v) for k, v in u4.split.value_counts().items()}
    u4_rep = u4.loc[u4.REP5, ["split", "adv20"]].copy()
    drop = [c for c in u4.columns if c.startswith(K4_DROP_PREFIX) and c[-1].isdigit()] + \
           [c for c in K4_DROP if c in u4.columns] + \
           [c for c in u4.columns if c.startswith(("pmv_", "pmdec", "pmext", "pextpx", "pdecpx", "fmv_", "fmdec",
                                                   "fmext", "fextpx", "fdecpx"))]
    u = u4.drop(columns=sorted(set(drop)))
    # KH-04's 09:50-anchored list (top 25 per side among E(s), decision points 09:50..15:00): an OUTCOME, kept for DA6
    u = u.rename(columns={"y": "k4_y", "y_up": "k4_up", "y_dn": "k4_dn", "rank_u": "k4_rank_u", "rank_d": "k4_rank_d",
                          "mv_u": "k4_mv_u", "mv_d": "k4_mv_d", "mv_u_atr": "k4_mv_u_atr", "mv_d_atr": "k4_mv_d_atr",
                          "mv_u_pct": "k4_mv_u_pct", "mv_d_pct": "k4_mv_d_pct", "mdec_u": "k4_mdec_u",
                          "mdec_d": "k4_mdec_d", "mext_u": "k4_mext_u", "mext_d": "k4_mext_d",
                          "decpx_u": "k4_decpx_u", "decpx_d": "k4_decpx_d", "extpx_u": "k4_extpx_u",
                          "extpx_d": "k4_extpx_d", "n_E": "n_E_kh04", "n_E95": "n_E95_kh04",
                          **{k: f"today_{k}" for k in ("open", "high", "low", "close", "volume", "dv", "n_bars")}})
    u = u.drop(columns=[c for c in u.columns if c.endswith("_pr") or c.endswith("_miss")] + ["atr_t3"])
    nn = pd.concat([N[s].assign(session=s) for s in good[20:]], ignore_index=True)
    u = u.merge(nn, on=["session", "symbol"], how="left", validate="one_to_one")
    u = u.merge(noon_norms(N, good), on=["session", "symbol"], how="left", validate="one_to_one")
    cover12 = (u.n150 >= COVER12_BARS) & u.has_late5_12.fillna(False).astype(bool)
    counts["kh04_eligible_rows"] = int(len(u))
    counts["lost_to_1200_coverage"] = int((~cover12).sum())
    counts["lost_to_1200_coverage_by_split"] = {k: int(v) for k, v in u.split[~cover12].value_counts().items()}
    counts["lost_fewer_than_120_bars"] = int((u.n150 < COVER12_BARS).sum())
    counts["lost_no_bar_1155_1159_only"] = int(((u.n150 >= COVER12_BARS) & ~u.has_late5_12.fillna(False).astype(bool)).sum())
    u = u[cover12].sort_values(["gidx", "symbol"]).reset_index(drop=True)
    u["fomc"] = u.session.isin(FOMC)
    u["lev"] = u.lev_inv if "lev_inv" in u.columns else False
    # ---- F12 raw (c = the 11:59 close) ----
    c, atr = u.c1159, u.atr14
    rng = u.hi_am - u.lo_am
    with np.errstate(all="ignore"):
        u["rng_am"] = rng / atr
        u["rrng_am"] = np.where(u.norm_rng_am > 0, rng / u.norm_rng_am, np.nan)
        u["rng_60"] = (u.hi60 - u.lo60) / atr
        u["rng_30"] = (u.hi30 - u.lo30) / atr
        u["rvol_am"] = np.where(u.norm_vol_am > 0, u.vol_am / u.norm_vol_am, np.nan)
        u["rvol_60"] = np.where(u.norm_vol60 > 0, u.vol60 / u.norm_vol60, np.nan)
        u["vshare_60"] = np.where(u.vol_am > 0, u.vol60 / u.vol_am, np.nan)
        u["vwap_am"] = np.where(u.vol_am > 0, u.tpv_am / u.vol_am, np.nan)
    u["mv_open_signed"] = (c - u.o930) / atr
    u["mv_950_signed"] = (c - u.c950) / atr
    u["mv_pc_signed"] = (c - u.prev_close) / atr
    u["vwap_dist_signed"] = (c - u.vwap_am) / atr
    for f in ("mv_open", "mv_950", "mv_pc", "vwap_dist"):
        u[f] = u[f"{f}_signed"].abs()
    u["dist_ext"] = np.minimum(u.hi_am - c, c - u.lo_am) / atr
    u["side12"] = np.sign(u.mv_950_signed).fillna(0).astype(int)              # sign(c - last close before 09:50)
    with np.errstate(all="ignore"):
        u["ssr_am"] = u.ssr_prev.fillna(False).astype(bool) | (u.lo_am <= 0.90 * u.prev_close)   # known at 12:00
        lo = u.lo_pre_e.fillna(u.lo_am)
        u["ssr12"] = u.ssr_prev.fillna(False).astype(bool) | (lo <= 0.90 * u.prev_close)         # incl. the 12:00 bar
    # ---- per-session percentile ranks among E12(s) ----
    gs = u.groupby("gidx", sort=False)
    for f in BASE9 + F12:
        u[f"{f}_pr"] = gs[f].transform(B4.pct_rank)
        u[f"{f}_miss"] = u[f].isna()
    u["rng_am_q5"] = np.minimum((u.rng_am_pr * 5).astype(int), 4)
    u["atr_t3"] = np.minimum((u.atr_pct_pr * 3).astype(int), 2)
    u["n_E12"] = gs.symbol.transform("size")
    u["n_E12_95"] = gs.elig95.transform("sum")
    # ---- lists among E12(s) ----
    for tag, *_ in LISTS:
        for s in "ud":
            u[f"{tag}mv_{s}_atr"] = u[f"{tag}mv_{s}"] / u.atr14
            u[f"{tag}mv_{s}_pct"] = u[f"{tag}mv_{s}"] / u[f"{tag}decpx_{s}"]    # the ATR-best move expressed in %
    u["net_atr"] = (u.c_net - u.c1159) / u.atr14
    u["_net_dn"] = -u.net_atr
    sym = u.symbol.to_numpy().astype(str)
    allok = np.ones(len(u), bool)
    e95 = u.elig95.to_numpy()
    for col, src, ok in (("aft_rank_{s}", "aft_mv_{s}_atr", allok), ("aft_prank_{s}", "aftp_mv_{s}", allok),
                         ("aft_rank95_{s}", "aft_mv_{s}_atr", e95), ("am_rank_{s}", "am_mv_{s}_atr", allok),
                         ("wd_rank_{s}", "wd_mv_{s}_atr", allok), ("net_rank_{s}", None, allok)):
        for s in "ud":
            r = np.zeros(len(u), int)
            v = u[src.format(s=s) if src else ("net_atr" if s == "u" else "_net_dn")].to_numpy(float)
            for _, ix in gs.indices.items():
                r[ix] = B4.rank_desc(v[ix], sym[ix], ok[ix])
            u[col.format(s=s)] = r
    u = u.drop(columns="_net_dn")
    top = lambda cn: (u[cn] >= 1) & (u[cn] <= 25)  # noqa: E731
    u["am_up"], u["am_dn"] = top("am_rank_u"), top("am_rank_d")
    u["am_y"] = u.am_up | u.am_dn
    with np.errstate(invalid="ignore"):
        u["am_side"] = np.where(u.am_up & u.am_dn, np.where(u.am_mv_u_atr >= u.am_mv_d_atr, 1, -1),
                                np.where(u.am_up, 1, np.where(u.am_dn, -1, 0)))
    u["y_up"], u["y_dn"] = top("aft_rank_u"), top("aft_rank_d")
    u["y"] = u.y_up | u.y_dn
    u["y_pct_up"], u["y_pct_dn"] = top("aft_prank_u"), top("aft_prank_d")
    u["y_pct"] = u.y_pct_up | u.y_pct_dn
    u["y95_up"], u["y95_dn"] = top("aft_rank95_u"), top("aft_rank95_d")
    u["y95"] = u.y95_up | u.y95_dn
    u["y_net_up"], u["y_net_dn"] = top("net_rank_u"), top("net_rank_d")
    u["y_net"] = u.y_net_up | u.y_net_dn
    u["wd_up"], u["wd_dn"] = top("wd_rank_u"), top("wd_rank_d")
    u["wd_y"] = u.wd_up | u.wd_dn
    u["carried"] = u.y & u.am_y
    u["fresh"] = u.y & ~u.am_y
    return u, counts, u4_rep


def feature_cols(u: pd.DataFrame) -> list[str]:
    """Columns known at 12:00:00 ET of the row's session (the seam / look-ahead check compares exactly these)."""
    f = ["session", "gidx", "symbol", "split", "dev_part", "tier", "shock", "fomc", "elig95", "prev_is_lag1",
         "n_daily", "prev_close", "prev_gidx", "span20", "hist_gap", "atr14", "adv20", "tr_prev", "tr5_prev",
         "dv_prev", "vol20_mean20", "low_prev", "close_prev2", "beta", "beta_n", "one_r",
         "n20", "has_late5", "m_o930", "o930", "hi20", "lo20", "vol20", "c950", "gap_signed", "fo20_signed",
         "n150", "has_late5_12", "hi_am", "lo_am", "vol_am", "tpv_am", "vwap_am", "hi60", "lo60", "vol60", "hi30",
         "lo30", "c1159", "m_c1159", "norm_rng_am", "norm_vol_am", "norm_vol60",
         "mv_open_signed", "mv_950_signed", "mv_pc_signed", "vwap_dist_signed", "side12", "ssr_prev", "ssr_am",
         "rng_am_q5", "atr_t3", "n_E12", "n_E12_95", "n_E_kh04", "n_E95_kh04",
         "am_rank_u", "am_rank_d", "am_up", "am_dn", "am_y", "am_side"]
    f += [f"am_{k}_{s}" for k in ("mv", "mdec", "mext", "extpx", "decpx") for s in "ud"]
    f += [f"am_mv_{s}_{x}" for s in "ud" for x in ("atr", "pct")]
    for x in BASE9 + F12:
        f += [x, f"{x}_pr", f"{x}_miss"]
    f += ["etb", "kind", "class_known", "lev_inv", "lev"]
    assert all(c in u.columns for c in f), [c for c in f if c not in u.columns]
    return f


def add_survival(u: pd.DataFrame, W: dict, good: list[str]) -> None:
    """DA17 (descriptive, uses LATER packs: never a feature): is the symbol in any of the last 20 good packs?"""
    late = set().union(*[set(W["daily"][s].symbol) for s in good[-20:]])
    u["in_last20_packs"] = u.symbol.isin(late)


def add_half_spread(u: pd.DataFrame, u4_rep: pd.DataFrame) -> None:
    """Midday half-spread (bp) of the row's price bucket x dollar-volume third, from KH-04's 11:21 quote sample
    (skeptic_costs/04_half_spread_table_{dev,holdout}.csv, column hs_x; cells with n < 15 -> the bucket's n-weighted
    mean, as the skeptic did).  Thirds = the KH-04 skeptic's cuts (adv20 terciles of KH-04's REP5 rows of the same
    block).  A cost INPUT, not an outcome; empty outside DEV / HOLDOUT."""
    u["px_bucket"] = pd.cut(u.prev_close, PX_BINS, labels=PX_LABELS).astype(str)
    u["adv_t"] = -1
    u["hs_x_bp"] = np.nan
    for blk in ("dev", "holdout"):
        tab = pd.read_csv(os.path.join(K4DIR, "skeptic_costs", f"04_half_spread_table_{blk}.csv"), comment="#")
        cuts = u4_rep[u4_rep.split == blk].adv20.quantile([1 / 3, 2 / 3]).to_numpy()
        m = (u.split == blk).to_numpy()
        adv_t = np.digitize(u.adv20.to_numpy()[m], cuts)
        bm = tab.groupby("px_bucket").apply(lambda g: float((g.hs_x * g.n).sum() / g.n.sum()), include_groups=False)
        cell = {(r.px_bucket, int(r.adv_t)): (r.hs_x if r.n >= 15 else bm[r.px_bucket]) for r in tab.itertuples()}
        pb = u.px_bucket.to_numpy()[m]
        u.loc[m, "adv_t"] = adv_t
        u.loc[m, "hs_x_bp"] = [cell.get((b, int(t)), bm.get(b, np.nan)) for b, t in zip(pb, adv_t)]


def add_costs_trades12(u: pd.DataFrame, out: str) -> None:
    """B4.add_costs_trades with the window moved: entry p_e (12:01..12:05), 1R = 0.25 x atr14, 1R stop on 1-minute
    lows / highs from the entry bar (stop first, gap through -> the bar open), no target, time exit at CLOSE
    (pxcl).  tl_* = long, ts_* = short.  Costs: LR8 (mcf.costs formulas via K3.lr8_parts; a stop pays
    max($0.02, 4 bp of the fill) in place of the market-exit slip), LR8-strict (2 x (1c + 1bp) + 1.4 bp, stop cost
    on top), at the quote = LR8 + 2 x hs_x_bp.  Engine label: "KH-04 bar-return event study with costs", 12:01 entry."""
    n = len(u)
    res = {k: np.full(n, np.nan) for k in ("cost_lr8_ps", "cost_lr8_base_ps", "cost_lr8_mkt_ps", "tl_gross_R",
                                           "tl_R_lr8", "tl_R_strict", "ts_gross_R", "ts_R_lr8", "ts_R_strict",
                                           "tl_stop_min", "ts_stop_min", "tl_fill", "ts_fill")}
    stp = {"tl_stopped": np.zeros(n, bool), "ts_stopped": np.zeros(n, bool)}
    p_e, m_e = u.p_e.to_numpy(float), u.m_e.to_numpy()
    one_r, pxcl = u.one_r.to_numpy(float), u.pxcl.to_numpy(float)
    miss = 0
    for s, ix in u.groupby("session", sort=False).indices.items():
        base, mkt = K3.lr8_parts(p_e[ix], dt.date.fromisoformat(s))
        res["cost_lr8_base_ps"][ix], res["cost_lr8_mkt_ps"][ix], res["cost_lr8_ps"][ix] = base, mkt, base + mkt
        z = np.load(os.path.join(out, "win12", f"{s}.npz"))
        pos = pd.Series(np.arange(len(z["syms"])), index=z["syms"].astype(str)).reindex(u.symbol.to_numpy()[ix])
        want = (m_e[ix] >= 0) & np.isfinite(pxcl[ix])
        miss += int((want & pos.isna().to_numpy()).sum())
        have = pos.notna().to_numpy() & want
        j, p = ix[have], pos.to_numpy()[have].astype(int)
        O, H, L = z["O"][p], z["H"][p], z["L"][p]
        cols = np.arange(W0, W1 + 1)[None, :]
        w = (cols >= m_e[j][:, None]) & np.isfinite(L)
        strict = K3.strict_cost_per_share(p_e[j])
        for tag, sd in (("tl", 1.0), ("ts", -1.0)):
            stop_px = p_e[j] - sd * one_r[j]
            hit = w & ((L <= stop_px[:, None]) if sd > 0 else (H >= stop_px[:, None]))
            anyh = hit.any(axis=1)
            jj = hit.argmax(axis=1)
            o_hit = O[np.arange(len(j)), jj]
            fill = np.where(sd > 0, np.minimum(o_hit, stop_px), np.maximum(o_hit, stop_px))
            fill = np.where(anyh, fill, np.nan)
            stop_cost = np.maximum(0.02, 4e-4 * fill)
            gross = np.where(anyh, sd * (fill - p_e[j]), sd * (pxcl[j] - p_e[j]))
            res[f"{tag}_gross_R"][j] = gross / one_r[j]
            res[f"{tag}_R_lr8"][j] = (gross - base[have] - np.where(anyh, stop_cost, mkt[have])) / one_r[j]
            res[f"{tag}_R_strict"][j] = (gross - strict - np.where(anyh, stop_cost, 0.0)) / one_r[j]
            res[f"{tag}_stop_min"][j] = np.where(anyh, W0 + jj, np.nan)
            res[f"{tag}_fill"][j] = fill
            stp[f"{tag}_stopped"][j] = anyh
    assert miss == 0, f"{miss} rows with an entry and a CLOSE exit are missing from win12/ (re-run the win stage)"
    u["cost_lr8_bp"] = res["cost_lr8_ps"] / p_e * 1e4
    u["cost_strict_bp"] = K3.strict_cost_per_share(p_e) / p_e * 1e4
    u["cost_quote_bp"] = u.cost_lr8_bp + 2 * u.hs_x_bp
    u["cost_lr8_R"] = res["cost_lr8_ps"] / one_r
    u["cost_strict_R"] = K3.strict_cost_per_share(p_e) / one_r
    u["cost_quote_R"] = u.cost_quote_bp * p_e / 1e4 / one_r
    cross_R = 2 * u.hs_x_bp.to_numpy(float) * p_e / 1e4 / one_r
    for tag in ("tl", "ts"):
        u[f"{tag}_valid"] = np.isfinite(res[f"{tag}_gross_R"])
        u[f"{tag}_stopped"] = stp[f"{tag}_stopped"]
        for k in ("gross_R", "R_lr8", "R_strict", "stop_min", "fill"):
            u[f"{tag}_{k}"] = res[f"{tag}_{k}"]
        u[f"{tag}_R_quote"] = u[f"{tag}_R_lr8"] - cross_R


def list_frame(u: pd.DataFrame, tag: str, extra: dict) -> pd.DataFrame:
    cat = []
    for s, side in (("u", "up"), ("d", "down")):
        x = u[u[f"{tag}rank_{s}"].between(1, 50)]
        d = {"split": x.split, "session": x.session, "tier": x.tier, "symbol": x.symbol, "side": side,
             "rank": x[f"{tag}rank_{s}"], "top25": x[f"{tag}rank_{s}"] <= 25, "move_atr": x[f"{tag}mv_{s}_atr"],
             "move_pct": x[f"{tag}mv_{s}_pct"], "m_dec": x[f"{tag}mdec_{s}"], "m_ext": x[f"{tag}mext_{s}"],
             "dec_px": x[f"{tag}decpx_{s}"], "ext_px": x[f"{tag}extpx_{s}"], "atr14": x.atr14, "adv20": x.adv20,
             "n_E12": x.n_E12}
        d.update({k: x[v.format(s=s)] for k, v in extra.items()})
        cat.append(pd.DataFrame(d))
    return pd.concat(cat, ignore_index=True).sort_values(["session", "side", "rank"])


def tidy(u: pd.DataFrame) -> pd.DataFrame:
    """Drop the %-label helper columns that would be taken for something else; nothing an analyst needs."""
    drop = [c for c in u.columns if c.startswith(("aftp_mdec", "aftp_mext", "aftp_extpx", "aftp_decpx"))]
    u = u.drop(columns=drop)
    return u.rename(columns={"aftp_mv_u": "aft_pmv_u", "aftp_mv_d": "aft_pmv_d"})


def prepare(out: str):
    assets = K3.list_assets(out)
    st = B4.session_table(out, assets)
    assert pd.to_datetime(st.footer_min_utc).min() >= pd.Timestamp("2025-03-01", tz="UTC")
    good = st[st.good].session.tolist()
    W = B4.load_world(out, good)
    N = load_noon(out, good)
    return assets, st, good, W, N


def win_stage(out: str, shard: str, force: bool) -> None:
    path = os.path.join(out, "meta", "elig12.parquet")
    assets = K3.list_assets(out)
    if not os.path.exists(path) or force:
        _, st, good, W, N = prepare(out)
        u, _, _ = build_universe12(W, N, st, B4.load_classes())
        u.loc[(u.m_e >= 0) & np.isfinite(u.pxcl), ["session", "symbol"]].to_parquet(path, index=False)
    el = pd.read_parquet(path)
    days = sorted(el.session.unique())
    i, n = map(int, shard.split("/"))
    days = [d for k, d in enumerate(days) if k % n == i]
    log(f"win: {len(days)} sessions (shard {shard})")
    for d in days:
        win_session(dt.date.fromisoformat(d), out, assets, el.symbol[el.session == d].to_numpy().astype(str), force)
    log("win: shard finished")


def assemble(out: str) -> None:
    assets, st, good, W, N = prepare(out)
    st.to_csv(os.path.join(out, "sessions.csv"), index=False)          # written BEFORE any outcome is computed
    log("sessions: " + json.dumps(st.groupby(["block", "excluded"]).size().rename("n").reset_index()
                                  .to_dict("records")))
    u, counts, u4_rep = build_universe12(W, N, st, B4.load_classes())
    feats = feature_cols(u)
    B4.add_earnings(u, good)
    add_survival(u, W, good)
    B4.add_outcomes(u, W)                                              # KH-04's code, unchanged, on the 12:01 columns
    add_half_spread(u, u4_rep)
    add_costs_trades12(u, out)
    u = tidy(u)
    json.dump({"feature_cols": feats, "F9": list(BASE9), "F12": list(F12), "fomc_sessions": list(FOMC),
               "counts": counts}, open(os.path.join(out, "build_counts.json"), "w"), indent=1)
    B4.write_split(out, "universe12", u)
    B4.write_split(out, "aftlist", list_frame(u, "aft_", {"rank_pct": "aft_prank_{s}", "rank95": "aft_rank95_{s}",
                                                           "on_am_list": "am_y", "wd_rank": "wd_rank_{s}"}))
    B4.write_split(out, "amlist", list_frame(u, "am_", {}))
    B4.write_split(out, "daylist", list_frame(u, "wd_", {"aft_rank": "aft_rank_{s}"}))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["list", "reduce", "win", "assemble"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "meta"), exist_ok=True)
    if a.stage == "list":
        K3.list_assets(a.out, refresh=True)
        return
    if a.stage == "reduce":
        assets = K3.list_assets(a.out)
        days = K3.pack_days(assets)
        i, n = map(int, a.shard.split("/"))
        days = [d for k, d in enumerate(days) if k % n == i]
        log(f"reduce: {len(days)} sessions (shard {a.shard})")
        for d in days:
            reduce_session(d, a.out, assets, a.force)
        log("reduce: shard finished")
    elif a.stage == "win":
        win_stage(a.out, a.shard, a.force)
    else:
        assemble(a.out)


if __name__ == "__main__":
    main()
