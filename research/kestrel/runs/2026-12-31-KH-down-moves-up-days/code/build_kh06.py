# Educational only — not financial advice
"""Educational only — not financial advice

KH-06 data builder (PREREG.md sections 2-6 and 9 "Builder"): big DOWN moves, 09:50 and 10:30 decision times.

Research only.  Reads public 1-minute bar packs (GitHub Release assets: "2-year history bars" bars2y-YYYY-MM to
2026-10-05, "Live session bars" bars-YYYY-MM from 2026-10-06) and writes ONLY to the scratch directory --out.
No orders, no config.  The only Alpaca use is the GET-only news pull of ../2026-12-28-KH-midsession-news/code/
build_news.py (run separately, outside 09:25-16:05 ET).  This file prints COUNTS only, never an outcome statistic.

REUSE (ENG1-A, no new simulator family): imported unchanged
  build_kh05.py (B5): cat_raw (the catalogue rebuild with the decision window as a parameter), add_half_spread,
                      add_costs_trades12 (the windowed trade form; used for the 10:31 entry), add_survival
  build_kh04.py (B4): reduce_arrays (daily bar, 09:30-09:49 facts, 09:51 entry / exits, 09:51-11:28 windows),
                      session_table, load_world, daily_features, build_universe (E(s) = E950 with the nine 09:50
                      facts, beta), add_outcomes, add_costs_trades (the 09:51 trade form), rank_desc, pct_rank,
                      write_split, load_classes
  build_kh03.py (K3): asset listing, download, footer check, grid loader, LR8 helpers
New here: the 10:29 facts, the side-aware facts S12, the sector-fund legs, the anchored down / up lists, the
decision-time SPY states, the holdout-only catalyst table.

Stages (re-runnable / resume-safe)
  list      release assets -> <out>/meta/assets.json
  reduce    per pack session 2025-03-03..2026-12-23: download, footer check BEFORE reading, write
              <out>/daily/<day>.parquet, catraw/, win/, spy/   KH-04's reduce (B4.reduce_arrays)
              <out>/r06/<day>.parquet     the 09:49 VWAP leg, the 10:29 facts, 10:31 entry / exits, anchored moves
              <out>/w1030/win12/<day>.npz O/H/L of minutes 10:31..12:04 (cells after entry + 89 minutes blanked)
              <out>/meta/<day>.json
            and DELETE the raw pack.
  assemble  sessions.csv, daytype_holdout.csv, universe06, dnlist950/1030, uplist950/1030 (full + _dev + _holdout),
            json count files.
  catalyst  catalyst06_holdout.parquet (F1-F3, earnings marks; HOLDOUT name-sessions only).

Engine label of the trade-form columns: "KH-04 bar-return event study with costs" (not the MCF backtest engine,
not Live trades).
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
RUNS = os.path.join(ROOT, "research", "kestrel", "runs")
sys.path.insert(0, os.path.join(RUNS, "2026-12-30-KH-afternoon-movers", "code"))
import build_kh05 as B5  # noqa: E402

B4 = B5.B4
K3 = B4.K3
log = B4.log
NMIN = B4.NMIN
M950, M1030 = 20, 60                          # minutes count from 09:30; stamps are bar STARTS
M_END, M_CAP = 360, B4.M_CAP90                # last decision point 15:30; windows capped at the 15:54 bar
ENTRY2_WIN, ENTRY2_5_WIN = (61, 65), (65, 69) # 10:31 entry: first bar starting 10:31..10:35 (spare: 10:35..10:39)
W2_0, W2_1 = 61, 154                          # minutes kept in w1030/win12/<day>.npz
LOCK = ("2024-11-01", "2025-02-28")           # the locked block: never read
BASE9 = B4.BASE9
S12 = ("gap_s", "mo_s", "rs_spy", "rs_sec", "sec_mv", "tide", "pd_ret", "pd_drop", "ru5", "vw_s", "lo_d")  # + ssr_f
S12_TV = ("mo_s", "rs_spy", "rs_sec", "sec_mv", "tide", "vw_s", "lo_d")       # facts that change between 09:49 and 10:29
T3 = ("rng_1030", "rng_40", "rvol_1030")
X1030 = ("mv950_s", "orl_s")
SECTOR_MAP = os.path.join(ROOT, "research", "bdi", "upshort_1222r2", "sector_map.csv")
PEER_MAP = os.path.join(ROOT, "research", "movehunt_1209", "sector-index", "peermap.csv")
EARN_CAL = os.path.join(ROOT, "research", "earnings_cal_1222", "earnings_calendar.csv")
EARN_FROM = "2026-05-13"
NEWS_LIVE_FROM = "2026-10-19"                 # first session whose whole look-back window was ingested live
EXPOST_THR, S950_THR, S1030_THR, BR_THR = 0.0030, 0.0010, 0.0015, 0.55

# columns of r06/<day>.parquet by the last bar they may use (the seam check compares exactly these)
R06_PRE950 = ["tpv20"]
R06_PRE1030 = ["n60", "has_late5_60", "hi60", "lo60", "hi40", "lo40", "vol60", "tpv60", "c1029", "m_c1029"]
E2_COLS = ["m_e", "p_e", "lo_pre_e", "px60", "mx60", "px90", "mx90", "pxcl", "mxcl", "m_e_5", "p_e_5", "lo_pre_e_5",
           "px90_5", "mx90_5", "pxcl_5", "mxcl_5"]


def assert_unlocked(dates) -> None:
    """Nothing dated inside the locked block (or before 2025-03-01 for bar data) may be loaded."""
    d = pd.Series(list(dates)).astype(str).str[:10]
    assert not ((d >= LOCK[0]) & (d <= LOCK[1])).any(), "a row dated inside the locked block 2024-11-01..2025-02-28"


# ----------------------------------------------------------------------------------------------------------
# reduce
# ----------------------------------------------------------------------------------------------------------
def reduce06(syms: np.ndarray, arr: dict) -> pd.DataFrame:
    """Everything KH-06 needs from one session's dense minute grid beyond KH-04's reduce."""
    O, H, L, C, V = (arr[k] for k in ("open", "high", "low", "close", "volume"))
    pres = ~np.isnan(C)
    n = len(syms)
    rows = np.arange(n)
    last = K3.last_index(pres)
    d = {"symbol": syms}
    with np.errstate(all="ignore"):
        tp = (H + L + C) / 3.0 * V                                            # mcf.features.vwap: typical price
        # ---- known at 09:50:00 (bars starting 09:30..09:49) ----
        d["tpv20"] = np.nansum(tp[:, :M950], axis=1)
        # ---- known at 10:30:00 (bars starting 09:30..10:29) ----
        d["n60"] = pres[:, :M1030].sum(axis=1)
        d["has_late5_60"] = pres[:, M1030 - 5:M1030].any(axis=1)
        d["hi60"], d["lo60"] = B5._hl(pres, H, L, 0, M1030 - 1)
        d["hi40"], d["lo40"] = B5._hl(pres, H, L, M950, M1030 - 1)
        d["vol60"] = np.nansum(V[:, :M1030], axis=1)
        d["tpv60"] = np.nansum(tp[:, :M1030], axis=1)
    li = last[:, M1030 - 1]
    d["c1029"] = np.where(li >= 0, C[rows, np.maximum(li, 0)], np.nan)        # close of the last bar starting <= 10:29
    d["m_c1029"] = li
    # ---- 10:31 entry and exits: B4.reduce_arrays' block with the windows moved (prefix b_) ----
    cols = np.arange(NMIN)[None, :]
    for sfx, (a, b) in (("", ENTRY2_WIN), ("_5", ENTRY2_5_WIN)):
        m_e = B4.first_in(pres, a, b)
        d[f"b_m_e{sfx}"] = m_e
        d[f"b_p_e{sfx}"] = np.where(m_e >= 0, O[rows, np.maximum(m_e, 0)], np.nan)
        pre = pres & (cols < m_e[:, None])
        d[f"b_lo_pre_e{sfx}"] = np.where(pre.any(axis=1), np.min(np.where(pre, L, np.inf), axis=1), np.nan)
        for h in ((60, 90) if sfx == "" else (90,)):
            px, mx = B4.exit_at(C, last, rows, m_e, m_e + h - 1)
            d[f"b_px{h}{sfx}"], d[f"b_mx{h}{sfx}"] = px, mx
        px, mx = B4.exit_at(C, last, rows, m_e, np.full(n, M_CAP))
        d[f"b_pxcl{sfx}"], d[f"b_mxcl{sfx}"] = px, mx
    # ---- labels (every label price except the decision reference is from bars starting >= the anchor) ----
    d.update(B5.cat_raw(arr, M950, M_END, M_CAP, False, "a950_"))             # 09:50..15:30, price (= ATR) units
    d.update(B5.cat_raw(arr, M950, M_END, M_CAP, True, "a950p_"))             # same, fraction of the decision price
    d.update(B5.cat_raw(arr, M1030, M_END, M_CAP, False, "a1030_"))           # 10:30..15:30
    with np.errstate(all="ignore"):
        lo_all = np.where(pres, L, np.inf)
        d["m_daylow"] = np.where(pres.any(axis=1), lo_all.argmin(axis=1), -1)  # whole-day low (DAYDN, description)
    return pd.DataFrame(d)


def win1030(syms: np.ndarray, arr: dict, daily: pd.DataFrame, r06: pd.DataFrame) -> dict:
    """O/H/L of minutes 10:31..12:04 for names with 09:50 coverage and a 10:31 entry; cells later than the name's
    entry + 89 minutes are blanked, so B5.add_costs_trades12 (which scans to the end of its window) stops at the
    registered 90-minute exit."""
    m_e = r06.b_m_e.to_numpy()
    cov = (daily.n20.to_numpy() >= 15) & daily.has_late5.to_numpy() & (m_e >= 0)
    cols = np.arange(W2_0, W2_1 + 1)[None, :]
    late = cols > (m_e[cov] + 89)[:, None]
    w = {"syms": syms[cov].astype("U")}
    for k in ("open", "high", "low"):
        a = arr[k][cov, W2_0:W2_1 + 1].copy()
        a[late] = np.nan
        w[k[0].upper()] = a
    return w


def reduce_session(day: dt.date, out: str, assets: dict, force: bool = False) -> None:
    meta_path = os.path.join(out, "meta", f"{day}.json")
    if os.path.exists(meta_path) and not force:
        return
    assert B4.FIRST_DAY <= day <= B4.LAST_DAY and day >= B4.FOOTER_MIN, f"{day} out of the allowed window"
    assert_unlocked([str(day)])
    t0 = time.time()
    tier, tag = K3.tier_tag(day)
    assert not tag.startswith("bars2y-2024")
    for sub in ("daily", "catraw", "win", "spy", "r06", "raw", os.path.join("w1030", "win12")):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    p1m = K3.download(assets, day, os.path.join(out, "raw", f"1min-{day}.parquet"))
    syms, arr, stats = K3.load_minute_grid(p1m, day)     # footer check (min ts on the session date) before reading
    os.remove(p1m)
    daily, cat, win, spy = B4.reduce_arrays(syms, arr)
    r06 = reduce06(syms, arr)
    w2 = win1030(syms, arr, daily, r06)
    daily.to_parquet(os.path.join(out, "daily", f"{day}.parquet"), index=False)
    cat.to_parquet(os.path.join(out, "catraw", f"{day}.parquet"), index=False)
    r06.to_parquet(os.path.join(out, "r06", f"{day}.parquet"), index=False)
    np.savez_compressed(os.path.join(out, "win", f"{day}.npz"), **win)
    np.savez_compressed(os.path.join(out, "w1030", "win12", f"{day}.npz"), **w2)
    np.savez_compressed(os.path.join(out, "spy", f"{day}.npz"), **spy)
    pres = ~np.isnan(arr["close"])
    spy_bars = int(daily.n_bars[daily.symbol == "SPY"].sum())
    n_late = int(pres[:, 330:].any(axis=1).sum())
    meta = {"session": str(day), "tier": tier, "release_tag": tag, "full": bool(spy_bars >= 385 and n_late >= 2000),
            "spy_bars": spy_bars, "n_symbols": int(len(syms)), "n_late330": n_late, "n_win": int(len(win["syms"])),
            "n_win1030": int(len(w2["syms"])), **stats}
    json.dump(meta, open(meta_path + ".tmp", "w"))
    os.replace(meta_path + ".tmp", meta_path)
    log(f"reduce {day} {tier} full={meta['full']} syms={len(syms)} win={meta['n_win']} {time.time() - t0:.1f}s")


# ----------------------------------------------------------------------------------------------------------
# assemble
# ----------------------------------------------------------------------------------------------------------
def load_r06(out: str, good: list[str]) -> dict:
    return {s: pd.read_parquet(os.path.join(out, "r06", f"{s}.parquet")) for s in good}


def load_sector_map() -> pd.DataFrame:
    """research/bdi/upshort_1222r2/sector_map.csv: fitted on 2023-10-02..2024-09-30 (before every scored session
    and before the locked block).  `sector` = one of 17 funds or 'unmapped'; names not in the file are unmapped."""
    m = pd.read_csv(SECTOR_MAP, usecols=["symbol", "sector"]).drop_duplicates("symbol")
    m["symbol"] = m.symbol.astype(str)
    return m


def sector_funds() -> list[str]:
    return sorted(set(load_sector_map().sector) - {"unmapped"})


def prior_extras(d: pd.DataFrame) -> pd.DataFrame:
    """From B4.daily_features' frame (one row per pack symbol-session, sorted by symbol, gidx), the symbol's own
    PRIOR daily rows only: prior session's volume, the mean volume of the (up to) 20 rows before that one
    (>= 15 needed), the close 5 rows before the prior close."""
    g = d.groupby("symbol", sort=False)
    v20 = g["volume"].rolling(20, min_periods=15).mean().reset_index(level=0, drop=True)
    x = pd.DataFrame({"session": d.session, "symbol": d.symbol})
    x["vol_prev"] = g["volume"].shift()
    x["volm20_prev"] = v20.groupby(d.symbol, sort=False).shift(2)
    x["close_prev6"] = g["close"].shift(6)
    return x


def vol60_norm(R: dict, good: list[str]) -> pd.DataFrame:
    """Mean of the 09:30..10:29 volume over the symbol's prior 20 daily rows on good sessions (a row without bars
    counts as 0 volume; 20 needed) - B5.noon_norms' rule for the 12:00 volume norm."""
    d = pd.concat([R[s][["symbol", "vol60"]].assign(session=s, gidx=i) for i, s in enumerate(good)],
                  ignore_index=True)
    d = d.sort_values(["symbol", "gidx"]).reset_index(drop=True)
    g = d.groupby("symbol", sort=False)
    d["_a"] = g["vol60"].rolling(20, min_periods=20).mean().reset_index(level=0, drop=True)
    d["norm_vol60"] = d.groupby("symbol", sort=False)["_a"].shift()
    return d[["session", "symbol", "norm_vol60"]]


def fund_legs(d: pd.DataFrame, R: dict, good: list[str]) -> pd.DataFrame:
    """Per session and fund (the 17 sector funds + SPY): prior close, the 09:49 and 10:29 closes, log returns from
    the prior close.  A leg is missing when the fund has no prior close, no bar in the window, or a price break
    (|ln(open / prior close)| >= ln 1.5: a split-basis jump) on that session."""
    funds = sector_funds() + ["SPY"]
    f = d.loc[d.symbol.isin(funds), ["session", "gidx", "symbol", "prev_close", "o930", "m_o930", "hi20", "c950",
                                     "close", "brk"]].copy()
    c2 = pd.concat([R[s].loc[R[s].symbol.isin(funds), ["symbol", "c1029"]].assign(session=s) for s in good],
                   ignore_index=True)
    f = f.merge(c2, on=["session", "symbol"], how="left")
    ok = ~f.brk.astype(bool) & (f.prev_close > 0)
    with np.errstate(all="ignore"):
        f["ret950"] = np.where(ok, np.log(f.c950 / f.prev_close), np.nan)
        f["ret1030"] = np.where(ok, np.log(f.c1029 / f.prev_close), np.nan)
    return f


def spy_states(fl: pd.DataFrame, good: list[str]) -> pd.DataFrame:
    """Decision-time SPY states (PREREG section 3) and, kept apart, the EX-POST day type (known only at 16:00)."""
    s = fl[fl.symbol == "SPY"].set_index("session").reindex(good)
    assert s.c950.notna().all() and s.c1029.notna().all() and (s.m_o930 == 0).all(), "SPY bars missing"
    x = pd.DataFrame({"session": good})
    x["spy_ret_950"] = (s.c950 / s.o930 - 1).to_numpy()            # 09:30 open -> 09:49 close
    x["spy_ret_1030"] = (s.c1029 / s.o930 - 1).to_numpy()          # 09:30 open -> 10:29 close
    lab = lambda r, t: np.where(r > t, "up", np.where(r < -t, "down", "flat"))  # noqa: E731
    x["S950"] = lab(x.spy_ret_950, S950_THR)
    x["S1030"] = lab(x.spy_ret_1030, S1030_THR)
    x["ORH1030"] = (s.c1029 > s.hi20).to_numpy()                   # 10:29 close above the 09:30-09:49 high
    x["_expost_ret"] = (s.close / s.c950 - 1).to_numpy()           # last close before 09:50 -> last close: EX-POST
    x["_expost_type"] = lab(x._expost_ret, EXPOST_THR)
    return x


def build_universe06(W: dict, R: dict, st: pd.DataFrame, classes: pd.DataFrame | None = None):
    """One row per E950(s) name-session for every good session from warm-up 2 on.
    Returns (u, counts, u4_rep, fl) ; fl = the fund legs (sessions x 18 funds)."""
    good = st[st.good].session.tolist()
    u4, counts = B4.build_universe(W, st, classes)             # KH-04's E(s) = E950: floors, break hold, coverage
    counts["kh04_rows_by_split"] = {k: int(v) for k, v in u4.split.value_counts().items()}
    u4_rep = u4.loc[u4.REP5, ["split", "adv20"]].copy()
    keep_k4 = {"m_e", "p_e", "lo_pre_e", "px60", "mx60", "px90", "mx90", "pxcl", "mxcl", "m_e_5", "p_e_5",
               "lo_pre_e_5", "px90_5", "mx90_5", "pxcl_5", "mxcl_5", "ssr", "ssr_today", "or20_q5"}
    drop = [c for c in u4.columns if c.startswith(B5.K4_DROP_PREFIX) and c[-1].isdigit()] + \
           [c for c in B5.K4_DROP if c in u4.columns and c not in keep_k4] + \
           [c for c in u4.columns if c.startswith(("pmv_", "pmdec", "pmext", "pextpx", "pdecpx", "fmv_", "fmdec",
                                                   "fmext", "fextpx", "fdecpx"))] + \
           ["y", "y_up", "y_dn", "rank_u", "rank_d", "mv_u", "mv_d", "mv_u_atr", "mv_d_atr", "mv_u_pct", "mv_d_pct",
            "mdec_u", "mdec_d", "mext_u", "mext_d", "decpx_u", "decpx_d", "extpx_u", "extpx_d", "n_E95"]
    u = u4.drop(columns=sorted(set(drop)))
    u = u.rename(columns={"ssr": "ssr950", "ssr_today": "ssr_today950", "n_E": "n_E950",
                          **{k: f"today_{k}" for k in ("open", "high", "low", "close", "volume", "dv", "n_bars")}})
    # ---- this session's 10:29 facts, 10:31 entry, anchored moves; prior-row extras; sector legs ----
    rr = pd.concat([R[s].assign(session=s) for s in good[20:]], ignore_index=True)
    u = u.merge(rr, on=["session", "symbol"], how="left", validate="one_to_one")
    d = B4.daily_features(W, good)
    u = u.merge(prior_extras(d), on=["session", "symbol"], how="left", validate="one_to_one")
    u = u.merge(vol60_norm(R, good), on=["session", "symbol"], how="left", validate="one_to_one")
    sm = load_sector_map()
    u = u.merge(sm, on="symbol", how="left")
    u["sector"] = u.sector.fillna("unmapped")
    u["sec_mapped"] = u.sector != "unmapped"
    fl = fund_legs(d, R, good)
    sec = fl[fl.symbol != "SPY"].rename(columns={"symbol": "sector", "ret950": "sec_ret", "ret1030": "sec_ret_1030"})
    u = u.merge(sec[["session", "sector", "sec_ret", "sec_ret_1030"]], on=["session", "sector"], how="left")
    spy = fl[fl.symbol == "SPY"].rename(columns={"ret950": "spy_ret", "ret1030": "spy_ret_1030"})
    u = u.merge(spy[["session", "spy_ret", "spy_ret_1030"]], on="session", how="left")
    u = u.sort_values(["gidx", "symbol"]).reset_index(drop=True)
    u["common"] = (u.kind == "STOCK") if "kind" in u.columns else False
    # ---- S12 at 09:50 (c = the 09:49 close) and at 10:30 (c = the 10:29 close) ----
    pc, atr, beta = u.prev_close, u.atr14, u.beta
    ssr_prev = u.ssr_prev.fillna(False).astype(bool)
    with np.errstate(all="ignore"):
        u["gap_s"] = u.gap_signed
        u["pd_ret"] = (pc - u.close_prev2) / atr
        u["pd_vr"] = np.where(u.volm20_prev > 0, u.vol_prev / u.volm20_prev, np.nan)
        u["pd_drop"] = np.minimum(u.pd_ret, 0.0) * u.pd_vr
        u["ru5"] = (pc - u.close_prev6) / atr
        for sfx, c, sret, fret, tpv, vol, lo in (("", u.c950, u.spy_ret, u.sec_ret, u.tpv20, u.vol20, u.lo20),
                                                 ("_1030", u.c1029, u.spy_ret_1030, u.sec_ret_1030, u.tpv60,
                                                  u.vol60, u.lo60)):
            ret = np.log(c / pc)
            u[f"ret_pc{sfx}"] = ret
            u[f"mo_s{sfx}"] = (c - u.o930) / atr
            u[f"rs_spy{sfx}"] = (ret - beta * sret) * pc / atr
            u[f"rs_sec{sfx}"] = (ret - fret) * pc / atr
            u[f"sec_mv{sfx}"] = (fret - sret) * 100.0
            u[f"tide{sfx}"] = beta * sret * pc / atr
            u[f"vwap{sfx}"] = np.where(vol > 0, tpv / vol, np.nan)
            u[f"vw_s{sfx}"] = (c - u[f"vwap{sfx}"]) / atr
            u[f"lo_d{sfx}"] = (c - lo) / atr
            u[f"ssr_f{sfx}"] = ssr_prev | (lo <= 0.90 * pc).fillna(False)
        # ---- T3 and the two extra signed facts of the 10:30 leg ----
        u["rng_1030"] = (u.hi60 - u.lo60) / atr
        u["rng_40"] = (u.hi40 - u.lo40) / atr
        u["rvol_1030"] = np.where(u.norm_vol60 > 0, u.vol60 / u.norm_vol60, np.nan)
        u["mv950_s"] = (u.c1029 - u.c950) / atr
        u["orl_s"] = (u.c1029 - u.lo20) / atr
        # entry-time restriction flag of the 10:31 leg (uses the 10:30 bar: NOT a 10:30 feature)
        u["ssr1030"] = ssr_prev | (u.b_lo_pre_e <= 0.90 * pc).fillna(False)
    u["in_e1030"] = ((u.n60 >= 45) & u.has_late5_60.fillna(False).astype(bool)).to_numpy()
    counts["e950_rows"] = int(len(u))
    counts["lost_to_1030_coverage"] = int((~u.in_e1030).sum())
    counts["lost_to_1030_coverage_by_split"] = {k: int(v) for k, v in u.split[~u.in_e1030].value_counts().items()}
    counts["lost_fewer_than_45_bars"] = int((u.n60 < 45).sum())
    # ---- binary anatomy facts F4-F15 at both anchors (False where the input is missing) ----
    for sfx, a in (("", "950"), ("_1030", "1030")):
        with np.errstate(all="ignore"):
            u[f"F4_{a}"] = (u.gap_s <= -1.0).fillna(False)
            u[f"F5_{a}"] = (u.gap_s >= 1.0).fillna(False)
            u[f"F6_{a}"] = ((u.pd_ret <= -1.0) & (u.pd_vr >= 1.5)).fillna(False)
            u[f"F7_{a}"] = (u.ru5 >= 3.0).fillna(False)
            u[f"F8_{a}"] = ((u[f"sec_ret{sfx}"] < 0) & (u[f"spy_ret{sfx}"] > 0)).fillna(False)
            u[f"F9_{a}"] = (u[f"rs_sec{sfx}"] <= -0.5).fillna(False)
            u[f"F10_{a}"] = (u[f"vw_s{sfx}"] < 0).fillna(False)
            u[f"F11_{a}"] = ((u.lo_d <= 0.10) if a == "950" else (u.c1029 < u.lo20)).fillna(False)
            u[f"F12_{a}"] = ~u.common
            u[f"F13_{a}"] = u.lev_inv.astype(bool)
            u[f"F14_{a}"] = u[f"ssr_f{sfx}"].astype(bool)
            u[f"F15_{a}"] = ~u.etb.astype(bool)
    # ---- per-session percentile ranks: among E950 (<f>_pr) and among E1030 (<f>_pr1030) ----
    gs = u.groupby("gidx", sort=False)
    for f in S12:
        u[f"{f}_pr"] = gs[f].transform(B4.pct_rank)
        u[f"{f}_miss"] = u[f].isna()
    e2 = u.in_e1030.to_numpy()
    g2 = u[e2].groupby("gidx", sort=False)
    src1030 = {f: f for f in BASE9 + T3 + X1030 + tuple(x for x in S12 if x not in S12_TV)}
    src1030.update({f: f"{f}_1030" for f in S12_TV})
    for f, src in src1030.items():
        u[f"{f}_pr1030"] = g2[src].transform(B4.pct_rank).reindex(u.index)
        u[f"{f}_miss1030"] = u[src].isna() & e2
    u["ladv_t3"] = np.minimum((u.ladv_pr * 3).astype(int), 2)
    for b, f, k in (("or20_q5_1030", "or20", 5), ("atr_t3_1030", "atr_pct", 3), ("ladv_t3_1030", "ladv", 3)):
        u[b] = np.where(e2, np.minimum((u[f"{f}_pr1030"].fillna(0) * k).astype(int), k - 1), -1)
    u["n_E1030"] = u.groupby("gidx", sort=False).in_e1030.transform("sum")
    counts["feature_missing_cells"] = {f: int(u[f"{f}_miss"].sum()) for f in BASE9 + S12}
    counts["feature_missing_cells_1030"] = {f: int(u[f"{f}_miss1030"].sum()) for f in src1030}
    add_labels(u)
    return u, counts, u4_rep, fl


def add_labels(u: pd.DataFrame) -> None:
    """Targets and descriptive outcome columns (NOT known at the decision)."""
    gs = u.groupby("gidx", sort=False)
    sym = u.symbol.to_numpy().astype(str)
    allok = np.ones(len(u), bool)
    e2 = u.in_e1030.to_numpy()
    atr = u.atr14
    for a in ("950", "1030"):
        for s in "ud":
            u[f"a{a}_mv_{s}_atr"] = u[f"a{a}_mv_{s}"] / atr
            u[f"a{a}_mv_{s}_pct"] = u[f"a{a}_mv_{s}"] / u[f"a{a}_decpx_{s}"]   # the ATR-best move expressed in %
    with np.errstate(all="ignore"):
        fall = u.o930 - u.today_low
        u["daydn_atr"] = fall / atr                                            # DAYDN: 09:30 open -> session low
        u["dd_made950"] = np.where(fall > 0, (u.o930 - u.c950) / fall, np.nan)    # share of that fall at the 09:49 close
        u["dd_made1030"] = np.where(fall > 0, (u.o930 - u.c1029) / fall, np.nan)
        u["dd_made950_lo"] = np.where(fall > 0, (u.o930 - np.minimum(u.lo20, u.o930)) / fall, np.nan)   # by the low so far
        u["dd_made1030_lo"] = np.where(fall > 0, (u.o930 - np.minimum(u.lo60, u.o930)) / fall, np.nan)
    for col, src, ok in (("dn950_rank", "a950_mv_d_atr", allok), ("up950_rank", "a950_mv_u_atr", allok),
                         ("dn950p_rank", "a950p_mv_d", allok), ("up950p_rank", "a950p_mv_u", allok),
                         ("dn1030_rank", "a1030_mv_d_atr", e2), ("up1030_rank", "a1030_mv_u_atr", e2),
                         ("daydn_rank", "daydn_atr", allok)):
        r = np.zeros(len(u), int)
        v = u[src].to_numpy(float)
        for _, ix in gs.indices.items():
            r[ix] = B4.rank_desc(v[ix], sym[ix], ok[ix])
        u[col] = r
    top = lambda cn: (u[cn] >= 1) & (u[cn] <= 25)  # noqa: E731
    u["y_dn950"], u["y_up950"] = top("dn950_rank"), top("up950_rank")
    u["y_dn1030"], u["y_up1030"] = top("dn1030_rank"), top("up1030_rank")
    u["y_dn950_pct"], u["y_up950_pct"] = top("dn950p_rank"), top("up950p_rank")
    u["y_daydn"] = top("daydn_rank")
    # fall left after the next minute's open (BT, K2): entry open - the label's low, when that low is not before
    # the entry bar (else 0: the label's best move was already over); missing without an entry
    for a, pe, me in (("950", "p_e", "m_e"), ("1030", "b_p_e", "b_m_e")):
        with np.errstate(all="ignore"):
            left = np.where(u[f"a{a}_mext_d"] >= u[me], u[pe] - u[f"a{a}_extpx_d"], 0.0)
            u[f"dn{a}_left_atr"] = np.where((u[me] >= 0) & np.isfinite(u[f"a{a}_mv_d"]), left / atr, np.nan)


def add_outcomes_trades(u: pd.DataFrame, W: dict, out: str, u4_rep: pd.DataFrame) -> pd.DataFrame:
    """Forward moves and the trade form for the 09:51 entry (B4.add_outcomes, B4.add_costs_trades) and the 10:31
    entry (B4.add_outcomes on the 10:31 columns, B5.add_costs_trades12 on windows blanked after entry + 89 min).
    Only the registered 90-minute exit is kept."""
    B5.add_half_spread(u, u4_rep)
    B4.add_outcomes(u, W)
    B4.add_costs_trades(u, out)
    with np.errstate(all="ignore"):
        u["cost_quote_bp"] = u.cost_lr8_bp + 2 * u.hs_x_bp
        u["cost_quote_R"] = u.cost_quote_bp * u.p_e / 1e4 / u.one_r
        cross = 2 * u.hs_x_bp * u.p_e / 1e4 / u.one_r
    for t in ("tl", "ts"):
        u[f"{t}_R_quote"] = u[f"{t}_R_lr8"] - cross
    u = u.drop(columns=["cost_tier"])
    # ---- the 10:31 leg on a view frame carrying KH-04's column names ----
    v = u[["session", "symbol", "beta", "atr14", "one_r", "hs_x_bp"]].copy()
    for c in E2_COLS:
        v[c] = u[f"b_{c}"].to_numpy()
    B4.add_outcomes(v, W)
    v["pxcl_true"] = v.pxcl
    v["pxcl"] = v.px90                                   # the windowed trade form exits at `pxcl`: give it the 90-minute exit
    w0, w1 = B5.W0, B5.W1
    B5.W0, B5.W1 = W2_0, W2_1
    try:
        B5.add_costs_trades12(v, os.path.join(out, "w1030"))
    finally:
        B5.W0, B5.W1 = w0, w1
    keep = ["spy_e", "spy_e_is_open", "valid90", "lr90", "spy_lr90", "raw90", "adj90", "cost_lr8_bp",
            "cost_strict_bp", "cost_quote_bp", "cost_lr8_R", "cost_strict_R", "cost_quote_R"] + \
           [f"{t}_{k}" for t in ("tl", "ts") for k in ("valid", "stopped", "gross_R", "R_lr8", "R_strict", "R_quote",
                                                       "stop_min", "fill")]
    for c in keep:
        u[f"{c}_1030"] = v[c].to_numpy()
    u = u.rename(columns={"b_m_e": "m_e_1030", "b_p_e": "p_e_1030", "b_lo_pre_e": "lo_pre_e_1030",
                          "b_px90": "px90_1030", "b_mx90": "mx90_1030"})
    drop = [c for c in u.columns if c.startswith("b_")] + \
           ["px60", "mx60", "pxcl", "mxcl", "m_e_5", "p_e_5", "lo_pre_e_5", "px90_5", "mx90_5", "pxcl_5", "mxcl_5",
            "spy_e_5", "spy_e_is_open_5"] + \
           [f"{k}{h}" for h in ("60", "cl", "90_5", "cl_5") for k in ("valid", "lr", "spy_lr", "raw", "adj")] + \
           [c for c in u.columns if c.startswith(("a950p_mdec", "a950p_mext", "a950p_extpx", "a950p_decpx"))]
    u = u.drop(columns=[c for c in drop if c in u.columns])
    u["shortable950"] = u.common & u.etb.astype(bool) & ~u.ssr950.astype(bool)
    u["shortable1030"] = u.common & u.etb.astype(bool) & ~u.ssr1030.astype(bool)
    return u


def feature_cols(u: pd.DataFrame) -> dict:
    """Columns known at 09:50:00 (`at950`) and the further columns known at 10:30:00 (`at1030_extra`) of the row's
    session; the seam / look-ahead check compares exactly these.  Ranker input lists as PREREG section 5."""
    f950 = ["session", "gidx", "symbol", "split", "dev_part", "tier", "shock", "elig95", "prev_is_lag1", "n_daily",
            "prev_close", "prev_gidx", "span20", "hist_gap", "atr14", "adv20", "tr_prev", "tr5_prev", "dv_prev",
            "vol20_mean20", "low_prev", "close_prev2", "close_prev6", "vol_prev", "volm20_prev", "beta", "beta_n",
            "one_r", "n20", "has_late5", "m_o930", "o930", "hi20", "lo20", "vol20", "tpv20", "c950", "gap_signed",
            "fo20_signed", "ssr_prev", "sector", "sec_mapped", "sec_ret", "spy_ret", "ret_pc", "vwap", "pd_vr",
            "ssr_f", "or20_q5", "atr_t3", "ladv_t3", "n_E950", "etb", "kind", "class_known", "lev_inv", "common"]
    for x in BASE9 + S12:
        f950 += [x, f"{x}_pr", f"{x}_miss"]
    f950 += [f"F{i}_950" for i in range(4, 16)]
    f1030 = ["in_e1030", "n_E1030", "n60", "has_late5_60", "hi60", "lo60", "hi40", "lo40", "vol60", "tpv60", "c1029",
             "m_c1029", "norm_vol60", "sec_ret_1030", "spy_ret_1030", "ret_pc_1030", "vwap_1030", "ssr_f_1030",
             "or20_q5_1030", "atr_t3_1030", "ladv_t3_1030"]
    f1030 += [f"{x}_1030" for x in S12_TV] + list(T3 + X1030)
    names1030 = BASE9 + T3 + S12 + X1030
    for x in names1030:
        f1030 += [f"{x}_pr1030", f"{x}_miss1030"]
    f1030 += [f"F{i}_1030" for i in range(4, 16)]
    assert all(c in u.columns for c in f950 + f1030), [c for c in f950 + f1030 if c not in u.columns]
    pr = lambda names, sfx: [f"{x}{sfx}" for x in names]  # noqa: E731
    return {"at950": f950, "at1030_extra": f1030,
            "RSF950": pr(BASE9, "_pr"), "RDN950": pr(BASE9 + S12, "_pr") + ["ssr_f"],
            "RSF1030": pr(BASE9 + T3, "_pr1030"),
            "RDN1030": pr(BASE9 + T3 + S12 + X1030, "_pr1030") + ["ssr_f_1030"]}


def list_frame(u: pd.DataFrame, a: str, s: str) -> pd.DataFrame:
    side = {"d": ("dn", "down"), "u": ("up", "up")}[s]
    x = u[u[f"{side[0]}{a}_rank"].between(1, 25)]
    return pd.DataFrame({"split": x.split, "session": x.session, "tier": x.tier, "symbol": x.symbol, "side": side[1],
                         "rank": x[f"{side[0]}{a}_rank"], "move_atr": x[f"a{a}_mv_{s}_atr"],
                         "move_pct": x[f"a{a}_mv_{s}_pct"], "m_dec": x[f"a{a}_mdec_{s}"], "m_ext": x[f"a{a}_mext_{s}"],
                         "dec_px": x[f"a{a}_decpx_{s}"], "ext_px": x[f"a{a}_extpx_{s}"], "atr14": x.atr14,
                         "adv20": x.adv20, "kind": x.kind, "common": x.common, "lev_inv": x.lev_inv,
                         "n_E": x[f"n_E{a}"]}).sort_values(["session", "rank"]).reset_index(drop=True)


def prepare(out: str):
    assets = K3.list_assets(out)
    st = B4.session_table(out, assets)
    assert pd.to_datetime(st.footer_min_utc).min() >= pd.Timestamp("2025-03-01", tz="UTC")
    assert_unlocked(st.session)
    assert not any(t.startswith("bars2y-2024") for t in assets), "a 2024 release tag was listed"
    good = st[st.good].session.tolist()
    W = B4.load_world(out, good)
    R = load_r06(out, good)
    return assets, st, good, W, R


def xtab(a: pd.Series, b: pd.Series) -> dict:
    t = pd.crosstab(a, b)
    return {str(i): {str(c): int(t.loc[i, c]) for c in t.columns} for i in t.index}


def assemble(out: str) -> None:
    assets, st, good, W, R = prepare(out)
    log("sessions: " + json.dumps(st.groupby(["block", "excluded"]).size().rename("n").reset_index()
                                  .to_dict("records")))
    u, counts, u4_rep, fl = build_universe06(W, R, st, B4.load_classes())
    feats = feature_cols(u)
    B5.add_survival(u, W, good)
    u = add_outcomes_trades(u, W, out, u4_rep)
    # ---- sessions.csv: decision-time states for ALL good sessions; the ex-post type for DEV sessions only ----
    ss = spy_states(fl, good)
    br = u.assign(_up=(u.c950 > u.o930)).groupby("session")._up.mean().rename("br950_share")
    ss = ss.merge(br, on="session", how="left")
    ss["BR950"] = np.where(ss.br950_share.notna(), ss.br950_share > BR_THR, None)
    st2 = st.merge(ss, on="session", how="left")
    isdev = (st2.block == "dev") & st2.good
    st2["expost_ret"] = np.where(isdev, st2._expost_ret, np.nan)
    st2["expost_type"] = np.where(isdev, st2._expost_type, "")
    ho = st2.loc[(st2.block == "holdout") & st2.good, ["session", "tier", "_expost_ret", "_expost_type"]].rename(
        columns={"_expost_ret": "expost_ret", "_expost_type": "expost_type"})
    ho.to_csv(os.path.join(out, "daytype_holdout.csv"), index=False)        # opened ONLY by the holdout script
    blk = np.where(st2.block == "dev", "dev_" + st2.dev_part, np.where(st2.block == "holdout",
                                                                         "holdout_" + st2.tier, st2.block))
    sc = st2.scored.to_numpy()
    ds = {"note": "COUNTS of sessions only. Rows = decision-time state (known at 09:50 / 10:30); columns = EX-POST "
                  "day type (SPY last close before 09:50 -> last close, +/-0.30%; known only at 16:00).",
          "blocks": {}}
    for name, m in [(b, sc & (blk == b)) for b in sorted(set(blk[sc]))] + \
                   [("dev_score", sc & (blk == "dev_score")), ("holdout_all", sc & (st2.block == "holdout").to_numpy())]:
        x = st2[m]
        ds["blocks"][name] = {"sessions": int(len(x)), "expost_type": x._expost_type.value_counts().to_dict(),
                              "S950": x.S950.value_counts().to_dict(), "S1030": x.S1030.value_counts().to_dict(),
                              "BR950_true": int((x.BR950 == True).sum()),  # noqa: E712
                              "ORH1030_true": int(x.ORH1030.astype(bool).sum()),
                              "S950_x_expost": xtab(x.S950, x._expost_type),
                              "S1030_x_expost": xtab(x.S1030, x._expost_type),
                              "BR950_x_expost": xtab(x.BR950.astype(str), x._expost_type),
                              "ORH1030_x_expost": xtab(x.ORH1030.astype(str), x._expost_type),
                              "S950_x_S1030": xtab(x.S950, x.S1030)}
    json.dump(ds, open(os.path.join(out, "daystate_counts.json"), "w"), indent=1)
    st2.drop(columns=["_expost_ret", "_expost_type"]).to_csv(os.path.join(out, "sessions.csv"), index=False)
    # ---- sector coverage (counts) ----
    funds = sector_funds()
    gs = [s for s in good[20:]]
    fmiss = {f: int(len(gs) - fl[(fl.symbol == f) & fl.session.isin(gs)].ret950.notna().sum()) for f in funds}
    fmiss2 = {f: int(len(gs) - fl[(fl.symbol == f) & fl.session.isin(gs)].ret1030.notna().sum()) for f in funds}
    scu = u[u.split.isin(["dev", "holdout"])]
    cov = {"funds": funds, "sessions_with_rows": len(gs),
           "fund_sessions_without_a_0949_leg": fmiss, "fund_sessions_without_a_1029_leg": fmiss2,
           "fund_price_break_sessions": fl[fl.brk.astype(bool) & fl.session.isin(gs)][["session", "symbol"]]
           .to_dict("records"),
           "sector_mapped_share_of_E950_rows": {k: round(float(v), 4) for k, v in
                                                scu.groupby("split").sec_mapped.mean().items()},
           "sector_mapped_share_by_tier": {k: round(float(v), 4) for k, v in
                                           scu.groupby("tier").sec_mapped.mean().items()},
           "sector_mapped_share_of_common_rows": {k: round(float(v), 4) for k, v in
                                                  scu[scu.common].groupby("split").sec_mapped.mean().items()},
           "rows_by_sector": {k: int(v) for k, v in scu.sector.value_counts().items()},
           "mapped_rows_with_rs_sec_missing": int((scu.sec_mapped & scu.rs_sec.isna()).sum()),
           "names_in_sector_map": int(len(load_sector_map())), "map_fit_window": "2023-10-02..2024-09-30"}
    json.dump(cov, open(os.path.join(out, "sector_coverage.json"), "w"), indent=1)
    json.dump({"feature_cols": feats, "F9": list(BASE9), "S12": list(S12) + ["ssr_f"], "T3": list(T3),
               "X1030": list(X1030), "counts": counts}, open(os.path.join(out, "build_counts.json"), "w"), indent=1)
    B4.write_split(out, "universe06", u)
    for a in ("950", "1030"):
        B4.write_split(out, f"dnlist{a}", list_frame(u, a, "d"))
        B4.write_split(out, f"uplist{a}", list_frame(u, a, "u"))


# ----------------------------------------------------------------------------------------------------------
# catalyst facts (HOLDOUT only: the calendar starts 2026-05-13, the news feed 2026-04-29)
# ----------------------------------------------------------------------------------------------------------
def window_sessions(st: pd.DataFrame, hh: int, mm: int):
    """For every pack session s (good or not): the look-back window [prior pack session 16:00 ET, s hh:mm ET)."""
    ses = sorted(st.session.astype(str))
    hi = np.array([np.datetime64(f"{s}T{hh:02d}:{mm:02d}:00") for s in ses])
    lo = np.array([np.datetime64("1970-01-01T00:00:00")] + [np.datetime64(f"{s}T16:00:00") for s in ses[:-1]])
    return ses, lo, hi


def to_session(ts: np.ndarray, ses: list[str], lo: np.ndarray, hi: np.ndarray) -> np.ndarray:
    """The session whose window holds the stamp ('' when the stamp falls between a decision and that day's 16:00,
    or after the last session)."""
    i = np.searchsorted(hi, ts, side="right")                  # first session with hi > ts
    ok = (i < len(hi)) & (i > 0)
    ii = np.minimum(i, len(hi) - 1)
    ok &= ts >= lo[ii]
    return np.where(ok, np.array(ses, dtype=object)[ii], "")


def catalyst(out: str) -> None:
    st = pd.read_csv(os.path.join(out, "sessions.csv"), keep_default_na=False)
    good = st[st.good.astype(str) == "True"].session.tolist()
    cols = ["split", "session", "gidx", "tier", "symbol", "sector", "sec_mapped", "common", "prev_close", "atr14",
            "c950", "c1029", "in_e1030"]
    u = pd.read_parquet(os.path.join(out, "universe06_holdout.parquet"), columns=cols)
    assert (u.split == "holdout").all() and u.session.min() >= "2026-06-01"
    sym = u.symbol.to_numpy().astype(str)
    ses = u.session.to_numpy().astype(str)
    counts: dict = {"rows": int(len(u)), "sessions": int(u.session.nunique())}
    # ---- F1: own earnings ----
    e = pd.read_csv(EARN_CAL, usecols=["symbol", "event_ts_et", "timing"])
    assert_unlocked(e.event_ts_et)
    assert e.event_ts_et.min() >= "2026-04-29"
    ets = pd.to_datetime(e.event_ts_et).to_numpy().astype("datetime64[s]")
    peer = pd.read_csv(PEER_MAP, usecols=["symbol", "peer_etf"]).drop_duplicates("symbol")
    u["peer_grp"] = u.symbol.map(dict(zip(peer.symbol.astype(str), peer.peer_etf.astype(str)))).fillna("")
    covered = ses >= EARN_FROM
    u["earn_cal_covered"] = covered
    gpos = {s: i for i, s in enumerate(good)}
    for a, (hh, mm), c in (("950", (9, 50), u.c950), ("1030", (10, 30), u.c1029)):
        S, lo, hi = window_sessions(st, hh, mm)
        e[f"ses{a}"] = to_session(ets, S, lo, hi)
        ev = e[e[f"ses{a}"] != ""]
        last = ev.groupby(["symbol", f"ses{a}"]).event_ts_et.max()
        keys = set(last.index)
        f1 = np.array([(sym[i], ses[i]) in keys for i in range(len(u))]) & covered
        u[f"F1_{a}"] = f1
        u[f"f1_ts_{a}"] = [last.get((sym[i], ses[i]), "") if f1[i] else "" for i in range(len(u))]
        s5 = [good[gpos[x] - 5] for x in ses]
        u[f"F1_{a}_shift5"] = np.array([(sym[i], s5[i]) in keys for i in range(len(u))]) & (np.array(s5) >= EARN_FROM)
        ine = np.ones(len(u), bool) if a == "950" else u.in_e1030.to_numpy()
        with np.errstate(all="ignore"):
            below = ((u.prev_close - c) / u.atr14).to_numpy(float)
        u[f"earn_bad_{a}"] = f1 & (c < u.prev_close).to_numpy() & ine
        u[f"earn_good_{a}"] = f1 & (c > u.prev_close).to_numpy() & ine
        u[f"earn_bad_{a}_shift5"] = u[f"F1_{a}_shift5"].to_numpy() & (c < u.prev_close).to_numpy() & ine
        u[f"earn_good_{a}_shift5"] = u[f"F1_{a}_shift5"].to_numpy() & (c > u.prev_close).to_numpy() & ine
        # ---- F2: a same-group name reported and trades >= 1 atr14 under its prior close ----
        hurt = f1 & ine & (below >= 1.0)
        u["_hurt"] = hurt
        for tag, grp, okg in ((f"F2_{a}", "sector", u.sec_mapped.to_numpy()),
                              (f"F2pm_{a}", "peer_grp", (u.peer_grp != "").to_numpy())):
            n = u.groupby(["session", grp])._hurt.transform("sum").to_numpy()
            u[tag] = ~f1 & ine & okg & (n >= 1)
            u[f"{tag}_npeers"] = np.where(okg, n, 0)
        u = u.drop(columns="_hurt")
        bad = u[u[f"earn_bad_{a}"]].groupby("session").size().reindex(sorted(set(ses)), fill_value=0)
        counts[a] = {"F1_rows": int(f1.sum()), "F1_sessions_with_any": int(u[f1].session.nunique()),
                     "F1_by_timing": ev.merge(u.loc[f1, ["symbol", "session"]].rename(columns={"session": f"ses{a}"}),
                                              on=["symbol", f"ses{a}"]).timing.value_counts().to_dict(),
                     "earn_bad_rows": int(u[f"earn_bad_{a}"].sum()), "earn_good_rows": int(u[f"earn_good_{a}"].sum()),
                     "sessions_with_ge3_bad_marks": int((bad >= 3).sum()),
                     "bad_rows_in_sessions_with_ge3": int(bad[bad >= 3].sum()),
                     "sessions_with_ge3_bad_marks_by_tier": {t: int((bad.reindex(sorted(set(ses[u.tier.to_numpy() == t])))
                                                                    >= 3).sum()) for t in ("2y", "live")},
                     "earn_bad_shift5_rows": int(u[f"earn_bad_{a}_shift5"].sum()),
                     "F2_rows": int(u[f"F2_{a}"].sum()), "F2pm_rows": int(u[f"F2pm_{a}"].sum()),
                     "F1_latest_stamp_before_decision": bool(all(
                         t[:10] < s or (t[:10] == s and t[11:16] < f"{hh:02d}:{mm:02d}") for t, s in zip(u[f"f1_ts_{a}"], ses) if t))}
    counts["sessions_inside_calendar_range"] = int(pd.Series(ses[covered]).nunique())
    # ---- F3: a company headline stamped in the window (Alpaca news, GET-only pull by build_news.py) ----
    npath = os.path.join(out, "news_all.parquet")
    u["news_live"] = ses >= NEWS_LIVE_FROM
    if os.path.exists(npath):
        nw = pd.read_parquet(npath, columns=["id", "created_at", "symbol"])
        nts = nw.created_at.dt.tz_convert("America/New_York").dt.tz_localize(None)
        assert_unlocked(nts.dt.strftime("%Y-%m-%d"))
        assert nw.created_at.min() >= pd.Timestamp("2026-04-29", tz="UTC")       # the feed starts 2026-04-29 00:00 UTC
        nt = nts.to_numpy().astype("datetime64[s]")
        pulled = set(nw.symbol.astype(str))
        xp = os.path.join(out, "news_raw", "pulled_symbols.json")
        if os.path.exists(xp):
            pulled = set(json.load(open(xp)))
        u["news_pulled"] = np.isin(sym, sorted(pulled))
        for a, (hh, mm) in (("950", (9, 50)), ("1030", (10, 30))):
            S, lo, hi = window_sessions(st, hh, mm)
            nw[f"ses{a}"] = to_session(nt, S, lo, hi)
            g = nw[nw[f"ses{a}"] != ""].assign(_ts=nts.dt.strftime("%Y-%m-%d %H:%M:%S")).groupby(["symbol", f"ses{a}"])
            cnt, last = g.id.nunique(), g._ts.max()
            n = np.array([cnt.get((sym[i], ses[i]), 0) for i in range(len(u))])
            u[f"f3_n_{a}"] = n
            u[f"F3_{a}"] = n > 0
            u[f"f3_ts_{a}"] = [last.get((sym[i], ses[i]), "") for i in range(len(u))]
            counts[a].update({"F3_rows": int((n > 0).sum()),
                              "F3_rows_live_ingested_sessions": int(((n > 0) & u.news_live.to_numpy()).sum()),
                              "F3_latest_stamp_before_decision": bool(all(
                                  t[:10] < s or (t[:10] == s and t[11:16] < f"{hh:02d}:{mm:02d}")
                                  for t, s in zip(u[f"f3_ts_{a}"], ses) if t))})
        counts["news"] = {"items": int(nw.id.nunique()), "item_symbol_rows": int(len(nw)),
                          "first_stamp_et": str(nts.min()), "last_stamp_et": str(nts.max()),
                          "symbols_pulled": len(pulled), "rows_on_pulled_symbols": int(u.news_pulled.sum()),
                          "rows_not_pulled": int((~u.news_pulled).sum()),
                          "live_ingested_sessions": int(u.session[u.news_live].nunique()),
                          "backfilled_sessions": int(u.session[~u.news_live].nunique())}
    else:
        counts["news"] = {"status": "INFRA: news_all.parquet not built, F3 columns are empty"}
        u["news_pulled"] = False
        for a in ("950", "1030"):
            u[f"f3_n_{a}"], u[f"F3_{a}"], u[f"f3_ts_{a}"] = 0, False, ""
    u = u.drop(columns=["prev_close", "atr14", "c950", "c1029", "gidx"])
    u.to_parquet(os.path.join(out, "catalyst06_holdout.parquet"), index=False)
    json.dump(counts, open(os.path.join(out, "catalyst_counts.json"), "w"), indent=1, default=str)
    log("catalyst: " + json.dumps(counts, default=str))


def prune(out: str) -> None:
    """Disk: keep in win/ and w1030/win12/ only the E950 names of each session (all the trade forms need)."""
    el = pd.read_parquet(os.path.join(out, "universe06.parquet"), columns=["session", "symbol"])
    by = {s: set(g.symbol.astype(str)) for s, g in el.groupby("session")}
    for sub in ("win", os.path.join("w1030", "win12")):
        for f in sorted(os.listdir(os.path.join(out, sub))):
            p = os.path.join(out, sub, f)
            s = f[:10]
            if s not in by:
                os.remove(p)
                continue
            z = np.load(p)
            keep = np.isin(z["syms"].astype(str), sorted(by[s]))
            if keep.all():
                continue
            tmp = p + ".tmp.npz"
            np.savez_compressed(tmp, syms=z["syms"][keep], O=z["O"][keep], H=z["H"][keep], L=z["L"][keep])
            os.replace(tmp, p)
    log("prune: done")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["list", "reduce", "assemble", "catalyst", "prune"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "meta"), exist_ok=True)
    if a.stage == "list":
        K3.list_assets(a.out, refresh=True)
    elif a.stage == "reduce":
        assets = K3.list_assets(a.out)
        days = K3.pack_days(assets)
        i, n = map(int, a.shard.split("/"))
        days = [d for k, d in enumerate(days) if k % n == i]
        log(f"reduce: {len(days)} sessions (shard {a.shard})")
        for d in days:
            reduce_session(d, a.out, assets, a.force)
        log("reduce: shard finished")
    elif a.stage == "assemble":
        assemble(a.out)
    elif a.stage == "catalyst":
        catalyst(a.out)
    else:
        prune(a.out)


if __name__ == "__main__":
    main()
