# Educational only — not financial advice
"""Educational only — not financial advice

KH-08 "move-rich days" dataset builder (PREREG.md sections 2-5, 10.1).  Research only.

Reads public 1-minute bar packs (GitHub Release assets: "2-year history bars" bars2y-YYYY-MM to 2026-10-05,
"Live session bars" bars-YYYY-MM from 2026-10-06) and writes to the scratch directory --out, and (stage `table`)
the small session-level files under build/.  No orders, no Alpaca request, no config, no Live journal.
NOTHING here relates a feature to a target.  HOLDOUT target values are never printed.

Stages (re-runnable / resume-safe)
  list      release assets -> <out>/meta/assets.json
  reduce    PASS 1, per pack session 2025-03-03..2026-12-23 (KH-04 `reduce_arrays`, unchanged):
              <out>/daily/<day>.parquet   every pack symbol: daily bar + the 09:30-09:49 facts
              <out>/catraw/<day>.parquet  every pack symbol: best 90-minute move per side from 09:50
              <out>/spy/<day>.npz         SPY dense 390-minute O/C
              <out>/idx/<day>.npz         SPY / QQQ / VIXY dense 390-minute O/H/L/C/V (for the leak skeptic)
              <out>/meta/<day>.json       session facts;   the raw pack is DELETED
  universe  KH-04 `build_universe` (unchanged) -> <out>/universe.parquet (one row per eligible name-session),
            <out>/index_daily.parquet (SPY / QQQ / VIXY pre-open facts), <out>/sessions.csv
  resid     PASS 2, per good session from gidx 20: download the pack again, and for the eligible COMMON stocks
            compute the SPY-removed best 90-minute move on 1-minute closes (T2) -> <out>/resid/<day>.parquet
  table     thresholds from DEV-fit only -> build/thresholds.json; session table -> build/sessions.csv
            (HOLDOUT target / lag columns blank) + build/holdout_targets.csv (those columns, HOLDOUT rows only)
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
RUN = os.path.abspath(os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research", "kestrel", "runs", "2026-12-28-KH-crypto-equity-lead", "code"))
sys.path.insert(0, os.path.join(ROOT, "research", "kestrel", "runs", "2026-12-30-KH-repeat-movers", "code"))
import build_kh03 as K3  # noqa: E402
import build_kh04 as K4  # noqa: E402  (sets K3.LAST_DAY = 2026-12-23: later packs are never opened)

LOCK = ("2024-11-01", "2025-02-28")          # never read: every loader asserts dates >= 2025-03-01
NMIN, M_CAP90 = 390, 384
IDX = ("SPY", "QQQ", "VIXY")
HALF_DAYS = ("2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27")
FOMC = {"2024-09-18", "2025-03-19", "2025-05-07", "2025-06-18", "2025-07-30", "2025-09-17", "2025-10-29",
        "2025-12-10", "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29", "2026-09-16",
        "2026-10-28"}                        # copied from research/regime_switch/base.py:15 (asserted equal below)
TARGETS = ("T1", "T2", "T3", "T4")
log = K3.log


def fomc_from_repo() -> set:
    import re
    src = open(os.path.join(ROOT, "research", "regime_switch", "base.py")).read()
    blk = src[src.index("FOMC = {"):]
    blk = blk[:blk.index("}")]
    return set(re.findall(r"\d{4}-\d{2}-\d{2}", blk))


# ----------------------------------------------------------------------------------------------------------
# PASS 1
# ----------------------------------------------------------------------------------------------------------
def reduce_session(day: dt.date, out: str, assets: dict, force: bool = False) -> None:
    meta_path = os.path.join(out, "meta", f"{day}.json")
    if os.path.exists(meta_path) and not force:
        return
    assert K4.FIRST_DAY <= day <= K4.LAST_DAY and str(day) > LOCK[1], f"{day} out of the allowed window"
    t0 = time.time()
    tier, tag = K3.tier_tag(day)
    for sub in ("daily", "catraw", "spy", "idx", "raw"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    p1m = K3.download(assets, day, os.path.join(out, "raw", f"1min-{day}.parquet"))
    syms, arr, stats = K3.load_minute_grid(p1m, day)     # footer check (dates on the session day) before reading
    os.remove(p1m)
    daily, cat, _win, spy = K4.reduce_arrays(syms, arr)
    daily.to_parquet(os.path.join(out, "daily", f"{day}.parquet"), index=False)
    cat.to_parquet(os.path.join(out, "catraw", f"{day}.parquet"), index=False)
    np.savez_compressed(os.path.join(out, "spy", f"{day}.npz"), **spy)
    ix = {}
    for s in IDX:
        j = np.flatnonzero(syms == s)
        for k in ("open", "high", "low", "close", "volume"):
            ix[f"{s}_{k}"] = arr[k][j[0]].copy() if len(j) else np.full(NMIN, np.nan)
    np.savez_compressed(os.path.join(out, "idx", f"{day}.npz"), **ix)
    pres = ~np.isnan(arr["close"])
    spy_bars = int(daily.n_bars[daily.symbol == "SPY"].sum())
    n_late = int(pres[:, 330:].any(axis=1).sum())
    meta = {"session": str(day), "tier": tier, "release_tag": tag, "full": bool(spy_bars >= 385 and n_late >= 2000),
            "spy_bars": spy_bars, "n_symbols": int(len(syms)), "n_late330": n_late,
            "idx_bars": {s: int(daily.n_bars[daily.symbol == s].sum()) for s in IDX}, **stats}
    json.dump(meta, open(meta_path + ".tmp", "w"))
    os.replace(meta_path + ".tmp", meta_path)
    log(f"reduce {day} {tier} full={meta['full']} syms={len(syms)} {time.time() - t0:.1f}s")


# ----------------------------------------------------------------------------------------------------------
# universe
# ----------------------------------------------------------------------------------------------------------
UCOLS = ["session", "gidx", "symbol", "split", "dev_part", "tier", "shock", "hist_gap", "prev_is_lag1",
         "prev_close", "atr14", "adv20", "vol20_mean20", "n20", "beta", "beta_n", "o930", "hi20", "lo20", "c950", "vol20",
         "gap_signed", "or20", "rvol20", "fo20_signed", "one_r", "n_E", "p_e", "m_e",
         "mv_u_atr", "mv_d_atr", "pmv_u", "pmv_d", "mdec_u", "mdec_d", "mext_u", "mext_d",
         "decpx_u", "decpx_d", "extpx_u", "extpx_d", "fmv_u_atr", "fmv_d_atr", "frank_u", "frank_d",
         "rank_u", "rank_d", "kind", "class_known", "lev_inv", "etb"]


def stage_universe(out: str) -> None:
    assets = K3.list_assets(out)
    st = K4.session_table(out, assets)
    assert st.session.min() > LOCK[1]
    assert pd.to_datetime(st.footer_min_utc).min() >= pd.Timestamp("2025-03-01", tz="UTC")
    st.to_csv(os.path.join(out, "sessions.csv"), index=False)
    good = st[st.good].session.tolist()
    W = K4.load_world(out, good)
    u, counts = K4.build_universe(W, st, K4.load_classes())
    # LR8 round trip per share at the first bar open 09:51..09:55 (KH-04 cost_lr8_R); no entry bar -> the
    # 09:49 close (flagged).  A label on bars, never a trade result.
    px = np.where(np.isfinite(u.p_e.to_numpy(float)), u.p_e.to_numpy(float), u.c950.to_numpy(float))
    cost = np.full(len(u), np.nan)
    for s, ix in u.groupby("session", sort=False).indices.items():
        base, mkt = K3.lr8_parts(px[ix], dt.date.fromisoformat(s))
        cost[ix] = base + mkt
    keep = u[UCOLS].copy()
    keep["cost_px"] = px
    keep["cost_px_is_c950"] = ~np.isfinite(u.p_e.to_numpy(float))
    keep["cost_lr8_R"] = cost / u.one_r.to_numpy(float)
    keep.to_parquet(os.path.join(out, "universe.parquet"), index=False)
    # index names: everything known BEFORE the open from prior GOOD sessions + today's 09:30-09:49 facts
    d = K4.daily_features(W, good)
    x = d[d.symbol.isin(IDX)][["session", "gidx", "symbol", "n_daily", "prev_close", "prev_gidx", "atr14", "tr_prev",
                               "tr5_prev", "close_prev2", "n20", "has_late5", "o930", "hi20", "lo20", "c950",
                               "n_bars"]]
    x.to_parquet(os.path.join(out, "index_daily.parquet"), index=False)
    # true prior close for sessions that follow a half-day (the half-day is not a good session, so the KH-04
    # prev_close of such a session is 2 sessions old): close of the half-day pack, per symbol
    rows = []
    days = [str(x) for x in K3.pack_days(assets)]
    for hd in HALF_DAYS:
        if hd in days and days.index(hd) + 1 < len(days):
            p = pd.read_parquet(os.path.join(out, "daily", f"{hd}.parquet"), columns=["symbol", "close", "m_last"])
            rows.append(p.assign(half_day=hd, session=days[days.index(hd) + 1]))
    pd.concat(rows, ignore_index=True).to_parquet(os.path.join(out, "halfday_close.parquet"), index=False)
    counts = {k: v for k, v in counts.items() if k != "break_list"}
    counts.update(universe_rows=int(len(keep)), cost_px_is_c950=int(keep.cost_px_is_c950.sum()),
                  cost_nan=int(keep.cost_lr8_R.isna().sum()))
    json.dump(counts, open(os.path.join(out, "universe_counts.json"), "w"), indent=1)
    log(f"universe: rows {len(keep)} sessions {keep.session.nunique()} " + json.dumps(counts))


# ----------------------------------------------------------------------------------------------------------
# PASS 2: SPY-removed best 90-minute move on 1-minute closes (T2)
# ----------------------------------------------------------------------------------------------------------
def resid_moves(C: np.ndarray, spyC: np.ndarray, beta: np.ndarray, atr: np.ndarray, m_start: int = 20) -> dict:
    """For each row (name) and decision minute m0 = m_start, m_start+5, .., 330 (09:50 .. 15:00):
         P_t   = the name's last 1-minute close before minute m0 (the 09:49 close for m0 = 20)
         SPY_t = SPY's last 1-minute close before minute m0
         window = the name's own bars starting m0 .. min(m0 + 89, 384) (the 15:54 bar); >= 5 bars needed
         adj(t, s) = (ln(P_s / P_t) - beta * ln(SPY_s / SPY_t)) * P_t / ATR14,   SPY_s = SPY's last close <= s
       up = max over s, down = -min over s; best decision point per name and side.
       raw_* = the same on closes with beta = 0 (close-based, not the high / low move of T1)."""
    pres = ~np.isnan(C)
    n = C.shape[0]
    rows = np.arange(n)
    last = K3.last_index(pres)
    sl = K3.last_index(~np.isnan(spyC)[None, :])[0]
    spy_ff = np.where(sl >= 0, spyC[np.maximum(sl, 0)], np.nan)
    best = {k: np.full(n, -np.inf) for k in ("au", "ad", "ru", "rd")}
    arg = {k: np.full(n, -1) for k in ("au", "ad")}
    ext = {k: np.full(n, -1) for k in ("au", "ad")}
    for m0 in range(m_start, 331, 5):
        li = last[:, m0 - 1]
        c = np.where(li >= 0, C[rows, np.maximum(li, 0)], np.nan)
        st = spy_ff[m0 - 1]
        k = min(m0 + 89, M_CAP90)
        w = pres[:, m0:k + 1]
        ok = (w.sum(axis=1) >= 5) & np.isfinite(c) & np.isfinite(st)
        with np.errstate(all="ignore"):
            lr = np.log(C[:, m0:k + 1] / c[:, None])
            ls = np.log(spy_ff[m0:k + 1] / st)[None, :]
            raw = lr * (c / atr)[:, None]
            adj = (lr - beta[:, None] * ls) * (c / atr)[:, None]
        w = w & np.isfinite(adj)
        for key, M, sgn in (("au", adj, 1.0), ("ad", adj, -1.0), ("ru", raw, 1.0), ("rd", raw, -1.0)):
            v = np.where(w, sgn * M, -np.inf)
            mx = v.max(axis=1)
            with np.errstate(invalid="ignore"):
                upd = ok & (mx > best[key])
            best[key][upd] = mx[upd]
            if key in arg:
                arg[key][upd] = m0
                ext[key][upd] = (m0 + v.argmax(axis=1))[upd]
    fin = lambda a: np.where(np.isfinite(a), a, np.nan)  # noqa: E731
    return {"adj_u": fin(best["au"]), "adj_d": fin(best["ad"]), "rawc_u": fin(best["ru"]), "rawc_d": fin(best["rd"]),
            "adj_mdec_u": arg["au"], "adj_mdec_d": arg["ad"], "adj_mext_u": ext["au"], "adj_mext_d": ext["ad"]}


def resid_session(day: str, out: str, assets: dict, uni: pd.DataFrame, force: bool = False) -> None:
    dest = os.path.join(out, "resid", f"{day}.parquet")
    if os.path.exists(dest) and not force:
        return
    assert day > LOCK[1]
    t0 = time.time()
    d = dt.date.fromisoformat(day)
    os.makedirs(os.path.join(out, "resid"), exist_ok=True)
    p1m = K3.download(assets, d, os.path.join(out, "raw", f"1min-{day}.parquet"))
    syms, arr, _ = K3.load_minute_grid(p1m, d)
    os.remove(p1m)
    pos = pd.Series(np.arange(len(syms)), index=syms).reindex(uni.symbol.to_numpy())
    assert pos.notna().all(), f"{day}: universe symbol missing from the pack"
    C = arr["close"][pos.to_numpy().astype(int)]
    spyC = arr["close"][int(np.flatnonzero(syms == "SPY")[0])]
    z = np.load(os.path.join(out, "spy", f"{day}.npz"))
    assert np.array_equal(np.nan_to_num(z["C"], nan=-1), np.nan_to_num(spyC, nan=-1)), "SPY grid differs from pass 1"
    r = resid_moves(C, spyC, uni.beta.to_numpy(float), uni.atr14.to_numpy(float))
    pd.DataFrame({"session": day, "symbol": uni.symbol.to_numpy(), **r}).to_parquet(dest + ".tmp", index=False)
    os.replace(dest + ".tmp", dest)
    log(f"resid {day} names={len(uni)} {time.time() - t0:.1f}s")


def stage_resid(out: str, shard: str, force: bool) -> None:
    assets = K3.list_assets(out)
    u = pd.read_parquet(os.path.join(out, "universe.parquet"),
                        columns=["session", "symbol", "beta", "atr14", "kind", "class_known", "lev_inv"])
    u = u[common_mask(u)]
    days = sorted(u.session.unique())
    i, n = map(int, shard.split("/"))
    days = [d for k, d in enumerate(days) if k % n == i]
    log(f"resid: {len(days)} sessions (shard {shard})")
    g = dict(tuple(u.groupby("session", sort=False)))
    for d in days:
        resid_session(d, out, assets, g[d].reset_index(drop=True), force)
    log("resid: shard finished")


def common_mask(u: pd.DataFrame) -> np.ndarray:
    """PREREG T2 population: classified, kind = common stock (STOCK in classes.csv), not leveraged / inverse."""
    return (u.class_known.to_numpy(bool) & (u.kind.to_numpy() == "STOCK") & ~u.lev_inv.to_numpy(bool))


# ----------------------------------------------------------------------------------------------------------
# table
# ----------------------------------------------------------------------------------------------------------
def median50_threshold(v: np.ndarray, sess: np.ndarray, fit: list[str], target: int = 50) -> dict:
    """The value X on a 0.01 grid at which the MEDIAN DEV-fit session holds the number of names with v >= X
    closest to `target`; tie -> the higher X.  Uses DEV-fit sessions only."""
    per = [np.sort(v[(sess == s) & np.isfinite(v)]) for s in fit]
    grid = np.round(np.arange(0.01, 40.0001, 0.01), 2)
    med = np.array([np.median([len(a) - np.searchsorted(a, x - 1e-12, side="left") for a in per]) for x in grid])
    gap = np.abs(med - target)
    j = int(np.flatnonzero(gap == gap.min()).max())
    return {"X": float(grid[j]), "median_fit_count_at_X": float(med[j]), "n_fit_sessions": len(fit),
            "median_fit_count_at_X_minus_0.01": float(med[j - 1]), "median_fit_count_at_X_plus_0.01": float(med[j + 1])}


def lag_feats(y: pd.Series) -> pd.DataFrame:
    """Persistence facts from PRIOR good sessions only (row i uses rows < i of the good-session table)."""
    v = y.to_numpy(float)
    n = len(v)
    o = {k: np.full(n, np.nan) for k in ("l1", "m5", "m20", "med60")}
    for i in range(n):
        h = v[:i]
        h = h[np.isfinite(h)]            # sessions before the first count (warm-up 1) carry no count
        if not len(h):
            continue
        o["l1"][i] = h[-1]
        o["m5"][i] = h[-5:].mean()
        o["m20"][i] = h[-20:].mean() if len(h) >= 5 else o["m5"][i]
        o["med60"][i] = np.median(h[-60:]) if len(h) >= 20 else np.median(h)
    return pd.DataFrame(o, index=y.index)


def calendar(sessions: list[str], pack_days: list[str]) -> pd.DataFrame:
    """Calendar flags.  Trading days = the pack days (half-days and short packs included) to 2026-12-23."""
    pdx = pd.to_datetime(pack_days)
    nxt = dict(zip(pack_days, list(pack_days[1:]) + [None]))
    prv = dict(zip(pack_days, [None] + list(pack_days[:-1])))
    rows = []
    for s in sessions:
        t = pd.Timestamp(s)
        wd = t.weekday()
        p, q = prv[s], nxt[s]
        bus_gap = int(np.busday_count(p, s)) if p else 1          # weekdays from the previous trading day
        qs = pd.Timestamp(year=t.year, month=3 * ((t.month - 1) // 3) + 1, day=1)
        wk = (t - qs).days // 7 + 1
        rows.append({"session": s,
                     "dow_tue": int(wd == 1), "dow_wed": int(wd == 2), "dow_thu": int(wd == 3), "dow_fri": int(wd == 4),
                     "month_end": int(q is not None and q[:7] != s[:7]),
                     "month_first": int(p is None or p[:7] != s[:7]),
                     "opex_fri": int(wd == 4 and 15 <= t.day <= 21),
                     "first_fri": int(wd == 4 and t.day <= 7),
                     "fomc": int(s in FOMC),
                     "after_gap_day": int(bus_gap > 1 or (p in HALF_DAYS)),
                     "earn_season": int(3 <= wk <= 6),
                     "week_of_quarter": int(wk)})
    assert len(pdx) == len(set(pack_days))
    return pd.DataFrame(rows)


def stage_table(out: str) -> None:
    assert FOMC == fomc_from_repo(), "FOMC list differs from research/regime_switch/base.py"
    assets = K3.list_assets(out)
    pack_days = [str(x) for x in K3.pack_days(assets)]
    st = pd.read_csv(os.path.join(out, "sessions.csv"), keep_default_na=False)
    st["good"] = st.good.astype(str) == "True"
    u = pd.read_parquet(os.path.join(out, "universe.parquet"))
    assert u.session.min() > LOCK[1]
    com = common_mask(u)
    u["common"] = com
    r = pd.concat([pd.read_parquet(os.path.join(out, "resid", f"{s}.parquet"))
                   for s in sorted(u.session[com].unique())], ignore_index=True)
    u = u.merge(r, on=["session", "symbol"], how="left")
    assert u.adj_mdec_u[u.common].notna().all()
    ses = u.session.to_numpy()
    good = st[st.good].session.tolist()
    fit = [s for s in good if "2025-04-07" <= s <= "2025-08-29"]
    assert len(fit) == 100, len(fit)

    # ---- per-name move sizes (a name counts once: the larger side) ----
    with np.errstate(all="ignore"):
        u["m1"] = np.fmax(u.mv_u_atr, u.mv_d_atr)                       # T1: high / low move, ATR14 units
        u["m2"] = np.where(u.common, np.fmax(u.adj_u, u.adj_d), np.nan)  # T2: SPY-removed, 1-minute closes
        u["m3"] = np.fmax(u.pmv_u, u.pmv_d) * 100.0                      # T3: % of the decision price
        u["m4"] = u.m1 / 0.25 - u.cost_lr8_R                             # T4: R after the LR8 round trip
    hg = u.hist_gap.to_numpy(bool)
    or_c = np.where(u.common, u.or20, np.nan)
    thr = {"rule": "X on a 0.01 grid where the median DEV-fit session (100 sessions, 2025-04-07..2025-08-29) holds "
                   "the count closest to 50; tie -> higher X",
           "X1": median50_threshold(u.m1.to_numpy(float), ses, fit),
           "X2": median50_threshold(u.m2.to_numpy(float), ses, fit),
           "X3_pct": median50_threshold(u.m3.to_numpy(float), ses, fit),
           "T4": {"rule": "max(mv_u_atr, mv_d_atr) / 0.25 - cost_lr8_R >= 2 (no fitting)", "R": 2.0},
           "X_or": median50_threshold(u.or20.to_numpy(float), ses, fit),
           "X_or_common": median50_threshold(or_c, ses, fit)}
    X1, X2, X3 = thr["X1"]["X"], thr["X2"]["X"], thr["X3_pct"]["X"]
    Xor, Xorc = thr["X_or"]["X"], thr["X_or_common"]["X"]
    os.makedirs(os.path.join(RUN, "build"), exist_ok=True)
    json.dump(thr, open(os.path.join(RUN, "build", "thresholds.json"), "w"), indent=1)

    # true prior close after a half-day (gap facts only)
    hc = pd.read_parquet(os.path.join(out, "halfday_close.parquet")).rename(columns={"close": "hd_close"})
    u = u.merge(hc[["session", "symbol", "hd_close"]], on=["session", "symbol"], how="left")
    pc_true = np.where(np.isfinite(u.hd_close), u.hd_close, u.prev_close)
    u["gap_pct"] = (u.o930 / pc_true - 1.0) * 100.0

    def b(x):
        return x.astype(float)

    with np.errstate(all="ignore"):
        u["_t1"], u["_t2"] = b(u.m1 >= X1), b(u.m2 >= X2)
        u["_t3"], u["_t4"] = b(u.m3 >= X3), b(u.m4 >= 2.0)
        u["_up"], u["_dn"] = b(u.mv_u_atr >= X1), b(u.mv_d_atr >= X1)
        u["_t1x15"], u["_t1x2"] = b(u.m1 >= 1.5 * X1), b(u.m1 >= 2.0 * X1)
        u["_t1nohg"] = b((u.m1 >= X1) & ~hg)
        u["_t2up"], u["_t2dn"] = b(u.common & (u.adj_u >= X2)), b(u.common & (u.adj_d >= X2))
        u["_a20"], u["_a20c"] = b(u.or20 >= Xor), b(u.common & (u.or20 >= Xorc))
        u["_rv2"] = np.where(np.isfinite(u.rvol20), b(u.rvol20 >= 2), np.nan)
        u["_g3"] = b(u.gap_pct.abs() >= 3.0)
        u["_brup"] = b(u.c950 > u.o930)
        u["_com"], u["_hg"], u["_unk"], u["_lev"] = b(u.common), b(u.hist_gap), b(~u.class_known), b(u.lev_inv)
        u["_m1nan"], u["_m2nan"] = b(u.m1.isna()), b(u.common & u.m2.isna())
        u["_m4nan"] = b(u.m4.isna())
    uc = u[u.common]
    g, gc = u.groupby("session", sort=True), uc.groupby("session", sort=True)

    def nth(col, k=25):
        return g[col].apply(lambda v: np.sort(v.dropna().to_numpy())[-k] if v.notna().sum() >= k else np.nan)

    T = pd.DataFrame({
        "n_elig": g.size(), "n_elig_common": g["_com"].sum(), "n_hist_gap": g["_hg"].sum(),
        "n_unclassified": g["_unk"].sum(), "n_lev_inv": g["_lev"].sum(),
        "n_m1_missing": g["_m1nan"].sum(), "n_m2_missing": g["_m2nan"].sum(), "n_cost_missing": g["_m4nan"].sum(),
        # ---- targets (OUTCOMES: bars at / after the 09:50 decision) ----
        "N1": g["_t1"].sum(), "N2": g["_t2"].sum(), "N3": g["_t3"].sum(), "N4": g["_t4"].sum(),
        # ---- description only (OUTCOMES) ----
        "N1_up": g["_up"].sum(), "N1_dn": g["_dn"].sum(), "N2_up": g["_t2up"].sum(), "N2_dn": g["_t2dn"].sum(),
        "N1_x15": g["_t1x15"].sum(), "N1_x2": g["_t1x2"].sum(), "N1_nohistgap": g["_t1nohg"].sum(),
        "mv25_up_atr": nth("mv_u_atr"), "mv25_dn_atr": nth("mv_d_atr"),
        # ---- A activity (bars starting 09:30..09:49) ----
        "a20_n": g["_a20"].sum(), "or20_med": g["or20"].median(), "rvol20_med": g["rvol20"].median(),
        "rvol20_sh2": g["_rv2"].mean(), "fo20_sd": g["fo20_signed"].std(ddof=1),
        "a20c_n": gc["_a20c"].sum(), "or20_med_c": gc["or20"].median(), "rvol20_med_c": gc["rvol20"].median(),
        "rvol20_sh2_c": gc["_rv2"].mean(), "fo20_sd_c": gc["fo20_signed"].std(ddof=1),
        # ---- G gaps (first bar open 09:30..09:49 vs the prior close) ----
        "gap_n3_n": g["_g3"].sum(), "gap_sd": g["gap_pct"].std(ddof=1),
        # ---- B breadth ----
        "br950_share": g["_brup"].mean(),
    })
    T = T.reset_index()
    for c in ("n_elig", "n_elig_common", "n_hist_gap", "n_unclassified", "n_lev_inv", "n_m1_missing", "n_m2_missing",
              "n_cost_missing", "N1", "N2", "N3", "N4", "N1_up", "N1_dn", "N2_up", "N2_dn", "N1_x15", "N1_x2",
              "N1_nohistgap", "a20_n", "a20c_n", "gap_n3_n"):
        T[c] = T[c].round().astype(int)
    for k, den in (("1", "n_elig"), ("2", "n_elig_common"), ("3", "n_elig"), ("4", "n_elig")):
        T[f"y{k}"] = np.log1p(T[f"N{k}"])
        T[f"share{k}"] = T[f"N{k}"] / T[den]
    T["a20"], T["a20_c"] = np.log1p(T.a20_n), np.log1p(T.a20c_n)
    T["gap_n3"] = np.log1p(T.gap_n3_n)
    T["br_oneside"] = (T.br950_share - 0.5).abs()
    T["ln_nelig"], T["ln_nelig_c"] = np.log(T.n_elig), np.log(T.n_elig_common)

    # ---- I index facts ----
    x = pd.read_parquet(os.path.join(out, "index_daily.parquet"))
    hci = hc[hc.symbol.isin(IDX)].set_index(["session", "symbol"]).hd_close
    x = x.join(hci, on=["session", "symbol"])
    pct = np.where(np.isfinite(x.hd_close), x.hd_close, x.prev_close)
    ok20 = (x.n20 >= 15) & x.has_late5
    with np.errstate(all="ignore"):
        x["absgap"] = (x.o930 / pct - 1).abs() * 100
        x["ret20"] = np.where(ok20, (x.c950 / x.o930 - 1) * 100, np.nan)
        x["or20"] = np.where(ok20, (x.hi20 - x.lo20) / x.atr14, np.nan)
        x["atr_pct"] = x.atr14 / x.prev_close * 100
        x["trp"] = x.tr_prev / x.prev_close * 100
        x["tr5"] = x.tr5_prev / x.prev_close * 100
        x["retp"] = (x.prev_close / x.close_prev2 - 1) * 100
    P = {s: x[x.symbol == s].set_index("session") for s in IDX}
    I = pd.DataFrame({
        "spy_absgap": P["SPY"].absgap, "spy_ret20_signed": P["SPY"].ret20, "spy_absret20": P["SPY"].ret20.abs(),
        "spy_or20": P["SPY"].or20, "spy_atr_pct": P["SPY"].atr_pct, "spy_tr_prev": P["SPY"].trp,
        "spy_tr5": P["SPY"].tr5, "spy_ret_prev": P["SPY"].retp,
        "qqq_or20": P["QQQ"].or20, "qqq_absret20": P["QQQ"].ret20.abs(),
        "vixy_absgap": P["VIXY"].absgap, "vixy_absret20": P["VIXY"].ret20.abs(),
        "vixy_n20": P["VIXY"].n20}).reindex(good).reset_index().rename(columns={"index": "session"})

    # ---- assemble: one row per GOOD session ----
    S = st[st.good][["session", "block", "dev_part", "tier", "gidx", "n_symbols"]].copy()
    S["split"] = np.where(S.block == "dev", "DEV", np.where(S.block == "purge", "PURGE",
                          np.where(S.block == "holdout", "HOLDOUT", "WARMUP")))
    S["block8"] = np.where(S.block == "dev", "DEV-" + S.dev_part.replace({"inner_purge": "innerpurge"}),
                           S.split)
    S["shock"] = ((S.session >= K4.SHOCK[0]) & (S.session <= K4.SHOCK[1])).astype(int)
    S["scored"] = (S.block8.isin(["DEV-score", "HOLDOUT"])).astype(int)
    S = S.merge(T, on="session", how="left").merge(I, on="session", how="left")
    S = S.merge(calendar(good, pack_days), on="session", how="left")
    days = pack_days
    S["after_excluded"] = [int(days.index(s) > 0 and days[days.index(s) - 1] not in good) for s in S.session]
    S["gap_2sess"] = [int(days.index(s) > 0 and days[days.index(s) - 1] in ("2026-12-02", "2026-12-15"))
                      for s in S.session]
    S["share1_pct_names_with_move"] = S.N1 / (S.n_elig - S.n_m1_missing)
    # ---- P persistence (prior good sessions; warm-up 1 has no count) ----
    S = S.sort_values("gidx").reset_index(drop=True)
    for k in ("1", "2", "3", "4"):
        lf = lag_feats(S[f"y{k}"])
        for c in lf.columns:
            S[f"y{k}_{c}"] = lf[c]
    S = S[S.split != "WARMUP"].reset_index(drop=True)

    target_cols = (["N1", "N2", "N3", "N4", "y1", "y2", "y3", "y4", "share1", "share2", "share3", "share4",
                    "share1_pct_names_with_move", "N1_up", "N1_dn", "N2_up", "N2_dn", "N1_x15", "N1_x2",
                    "N1_nohistgap", "mv25_up_atr", "mv25_dn_atr", "n_m1_missing", "n_m2_missing"])
    lag_cols = [f"y{k}_{c}" for k in "1234" for c in ("l1", "m5", "m20", "med60")]
    ident = ["session", "split", "block8", "tier", "gidx", "shock", "scored", "after_excluded", "gap_2sess",
             "n_symbols", "n_elig", "n_elig_common", "n_hist_gap", "n_unclassified", "n_lev_inv", "n_cost_missing"]
    feat = (["a20", "or20_med", "rvol20_med", "rvol20_sh2", "fo20_sd",
             "a20_c", "or20_med_c", "rvol20_med_c", "rvol20_sh2_c", "fo20_sd_c",
             "gap_n3", "gap_sd",
             "spy_absgap", "spy_absret20", "spy_or20", "spy_atr_pct", "spy_tr_prev", "spy_tr5", "spy_ret_prev",
             "qqq_or20", "qqq_absret20", "vixy_absgap", "vixy_absret20",
             "br_oneside", "ln_nelig", "ln_nelig_c",
             "dow_tue", "dow_wed", "dow_thu", "dow_fri", "month_end", "month_first", "opex_fri", "first_fri", "fomc",
             "after_gap_day", "earn_season"])
    aux = ["a20_n", "a20c_n", "gap_n3_n", "br950_share", "spy_ret20_signed", "vixy_n20", "week_of_quarter"]
    S = S[ident + target_cols + lag_cols + feat + aux]
    hidden = target_cols + lag_cols
    hold = S.split == "HOLDOUT"
    H = S.loc[hold, ["session"] + hidden].copy()
    V = S.copy()
    V[hidden] = V[hidden].astype(float)
    V.loc[hold, hidden] = np.nan
    V.to_csv(os.path.join(RUN, "build", "sessions.csv"), index=False, float_format="%.6g")
    H.to_csv(os.path.join(RUN, "build", "holdout_targets.csv"), index=False, float_format="%.6g")
    S.to_parquet(os.path.join(out, "day_table_full.parquet"), index=False)
    u.drop(columns=[c for c in u.columns if c.startswith("_")]).to_parquet(os.path.join(out, "universe_kh08.parquet"),
                                                                           index=False)
    json.dump({"ident": ident, "targets_and_description": target_cols, "persistence_lags": lag_cols,
               "features_0950": feat, "aux": aux, "hidden_for_holdout_rows": hidden},
              open(os.path.join(RUN, "build", "columns.json"), "w"), indent=1)
    log("table: rows " + json.dumps(S.block8.value_counts().to_dict()) + f" thresholds X1={X1} X2={X2} X3={X3}% "
        f"X_or={Xor} X_or_common={Xorc}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["list", "reduce", "universe", "resid", "table"])
    ap.add_argument("--out", default=os.path.join(RUN, "scratch"))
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
    elif a.stage == "universe":
        stage_universe(a.out)
    elif a.stage == "resid":
        stage_resid(a.out, a.shard, a.force)
    else:
        stage_table(a.out)


if __name__ == "__main__":
    main()
