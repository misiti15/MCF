"""WB-U-1217 copy of wb_top25_1216 evalx.py (only change: bars_for also reads WBT/m1x). Copy builder + scorer: raw hits -> (gates) -> first-hit/refire chain -> exits -> 1-minute walk -> costs -> testing
book (cap 100, <= 3 lots/symbol, stop-cost filter 0.15, shorts ETB >= 90%, price >= $5) -> stats. Parent and copy go
through the identical pipeline. Educational only - not financial advice."""
from __future__ import annotations
import glob, os, json, math, os, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import wbcore as W
from walk import walk
B = W.B
SP = W.SP
LIVE_FIRST = W.LIVE_FIRST
ETB = pd.read_parquet(W.ROOT / "research/ultimate_1119/top10/etb_rate.parquet").rate
M1NEW = SP / "m1new"
INV = {x["setup"]: x for x in W.inventory()}
NEWCUT = "9999-12-31"  # one cache (SP/m1: 2024-09-30..2026-12-16, locked block absent) serves every session
# testing-account book as live now (ARENA-1201 U2, from session 2026-12-02): 100 lots per setup, <= 3 per symbol,
# stop-cost filter 0.15R, per-setup daily latch at -2R realized
RULES = dict(cap=100, latch=-2.0, cf=0.15, symcap=3)


def load_hits(dirs=("raw",)):
    fs = [p for d in dirs for p in sorted(glob.glob(str(SP / d / "raw_*.parquet")))]
    h = pd.concat([pd.read_parquet(p) for p in fs], ignore_index=True)
    h["setup"] = h["setup"].astype(str)
    B.no_locked(h["date"].unique())
    # 1216: drop raw hits on symbol-days whose frame close and 1-minute cache disagree (split / re-adjustment after
    # the history2y frames were built; adjcheck.py) - parent and copy alike
    ab = SP / "adj_bad.parquet"
    if ab.exists():
        bad = pd.read_parquet(ab)
        k = pd.MultiIndex.from_frame(bad[["symbol", "date"]].astype(str))
        h = h[~pd.MultiIndex.from_arrays([h.symbol.astype(str), h.date.astype(str)]).isin(k)]
    return h.sort_values(["setup", "symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)


OPS = {"<=": np.less_equal, "<": np.less, ">=": np.greater_equal, ">": np.greater, "==": np.equal, "!=": np.not_equal}


def gate_mask(h, gates):
    m = np.ones(len(h), bool)
    for g in gates or []:
        f, op, v = g
        if f == "dow":
            d = pd.to_datetime(h["date"]).dt.dayofweek.to_numpy()
            m &= ~np.isin(d, v) if op == "not_in" else np.isin(d, v)
            continue
        if f == "spy_since950":
            a = h["spy_fo"].to_numpy(float) - h["date"].map(SPY950).to_numpy(float)
        elif f == "qqq_since950":
            a = h["qqq_fo"].to_numpy(float) - h["date"].map(QQQ950).to_numpy(float)
        else:
            a = h[f].to_numpy(float)
        with np.errstate(invalid="ignore"):
            m &= OPS[op](a, v)
    return m


SPY950, QQQ950 = {}, {}


def set_ctx950():
    fs = sorted(glob.glob(str(B.DATA / "context" / "month=*.parquet"))) + sorted(glob.glob(str(SP / "ctx_new_month=*.parquet")))
    c = pd.concat([pd.read_parquet(p) for p in fs], ignore_index=True)
    c["date"] = c["date"].astype(str)
    x = c[c.tod == 950].groupby("date")[["spy_fo", "qqq_fo"]].first()
    SPY950.update(x.spy_fo.to_dict()); QQQ950.update(x.qqq_fo.to_dict())


def build(h, spec):
    """h: raw hits of the parent. spec: dict(parent, gates, window, refire, cooldown, geom_up, geom_dn, trail, tstop,
    tstop_r, spy_exit, first_n). Returns the trades (entries + exit params) before the book."""
    st = INV[spec["parent"]]
    x = h[h.setup == spec["parent"]]
    if spec.get("min_adv"):
        x = x[x.adv20.fillna(0) >= spec["min_adv"]]
    if spec.get("gates"):
        x = x[gate_mask(x, spec["gates"])]
    w = spec.get("window")
    if w:
        x = x[(x.tod >= w[0]) & (x.tod <= w[1])]
    x = x.reset_index(drop=True)
    refire = spec.get("refire", st["refire"]); cd = spec.get("cooldown", st["cooldown"])
    idx = B.chain(x.symbol.to_numpy().astype(str), x.date.to_numpy().astype(str), x.tod.to_numpy(), refire, cd)
    t = x.iloc[idx].reset_index(drop=True).copy()
    s = t.side.to_numpy(); e = t.entry.to_numpy()
    if st["struct"]:
        stop = t.stop.to_numpy(); R = np.abs(e - stop)
        tgt = t.tgt.to_numpy()
        if "geom_dn" in spec:
            stop = e - s * spec["geom_dn"] * R
        if "geom_up" in spec:
            tgt = e + s * spec["geom_up"] * R if spec["geom_up"] == spec["geom_up"] else np.full(len(t), np.nan)
    else:
        up, dn = B.GEOMS[spec.get("geom", st["geom"])]
        R1 = spec.get("r_frac", 0.25) * t.atr_d.to_numpy()
        stop = e - s * dn * R1; tgt = e + s * up * R1
    if "stop_scale" in spec:
        stop = e - s * spec["stop_scale"] * np.abs(e - stop)
    if "tgt_scale" in spec:
        tgt = e + s * spec["tgt_scale"] * np.abs(tgt - e)
    t["stop"] = stop; t["tgt"] = tgt
    t["risk"] = np.abs(t.entry - t.stop)
    tr = spec.get("trail", (1.0, 1.0) if spec.get("geom", st["geom"]) == "holdtr" else None)
    t["trail_trig"] = tr[0] if tr else np.nan; t["trail_dist"] = tr[1] if tr else np.nan
    t["tstop"] = spec.get("tstop", st["tstop"]) or np.nan
    t["tstop_r"] = spec.get("tstop_r", st["tstop_r"])
    t["spy_exit"] = spec.get("spy_exit", st["spy_exit"]) or np.nan
    t = t[(t.risk > 0) & np.isfinite(t.risk)]
    return t


import pyarrow.dataset as pads


def bars_for(sym, dmin, dmax):
    """1-minute bars of sym for sessions dmin..dmax (str); cache_hist before NEWCUT (locked block filtered), WBT/m1new after."""
    parts = []
    if dmin < NEWCUT and (B.CACHE / f"{sym}.parquet").exists():
        lo = pd.Timestamp(dmin, tz=B.TZ); hi = min(pd.Timestamp(dmax, tz=B.TZ) + pd.Timedelta(days=1), pd.Timestamp(NEWCUT, tz=B.TZ))
        fld = pads.field("__index_level_0__")
        L0, L1 = pd.Timestamp(B.LOCK[0], tz=B.TZ), pd.Timestamp("2025-03-01", tz=B.TZ)
        b = pads.dataset(str(B.CACHE / f"{sym}.parquet"), format="parquet").to_table(
            filter=(fld >= lo) & (fld < hi) & ((fld < L0) | (fld >= L1))).to_pandas()
        if "__index_level_0__" in b.columns:
            b = b.set_index("__index_level_0__")
        b.index = pd.DatetimeIndex(b.index).tz_convert(B.TZ)
        parts.append(b[["open", "high", "low", "close"]].astype(float))
    if dmax >= NEWCUT and (M1NEW / f"{sym}.parquet").exists():
        b = pd.read_parquet(M1NEW / f"{sym}.parquet"); b.index = pd.DatetimeIndex(b.index).tz_convert(B.TZ)
        parts.append(b[b.index >= pd.Timestamp(NEWCUT, tz=B.TZ)][["open", "high", "low", "close"]].astype(float))
    # WB-U-1217: + this round's extra 1-minute days (SP/m1x: 2-year symbol-days the superset modules need that the
    # 1216 cache lacks; same GET-only fetch_new.py, same format). Union, de-duplicated.
    if (SP / "m1x" / f"{sym}.parquet").exists():
        b = pd.read_parquet(SP / "m1x" / f"{sym}.parquet"); b.index = pd.DatetimeIndex(b.index).tz_convert(B.TZ)
        L0, L1 = pd.Timestamp(B.LOCK[0], tz=B.TZ), pd.Timestamp("2025-03-01", tz=B.TZ)
        lo = pd.Timestamp(dmin, tz=B.TZ); hi = pd.Timestamp(dmax, tz=B.TZ) + pd.Timedelta(days=1)
        b = b[(b.index >= lo) & (b.index < hi) & ((b.index < L0) | (b.index >= L1))]
        parts.append(b[["open", "high", "low", "close"]].astype(float))
    if not parts:
        return None
    b = pd.concat(parts).sort_index()
    b = b[~b.index.duplicated()]
    B.no_locked(np.unique(b.index.date.astype(str)))
    return b


SPYMAP = {}


def spymap():
    if not SPYMAP:
        b = bars_for("SPY", "2024-10-01", "2026-12-31")
        m = b.index.hour * 60 + b.index.minute
        SPYMAP.update(dict(zip(zip(b.index.date.astype(str), m), b["close"].to_numpy(float))))
    return SPYMAP


def _wjob(args):
    sym, T = args
    b = bars_for(sym, T.date.min(), T.date.max())
    if b is None:
        return T.index.to_numpy(), np.full(len(T), np.nan), np.full(len(T), -1), np.full(len(T), -1)
    sp = spymap() if T.spy_exit.notna().any() else None
    px, kd, xt = walk(T, b, sp)
    return T.index.to_numpy(), px, kd, xt


WCOLS = ["date", "tod", "side", "entry", "stop", "tgt", "trail_trig", "trail_dist", "tstop", "tstop_r", "spy_exit"]


def walk_all(T, workers=None):
    """T: concatenated trades of many variants (unique index). Adds px, kind, xt. Only the walk columns go to workers."""
    workers = workers or int(os.environ.get("WB_WORKERS", "2"))
    T = T.copy()
    T["px"] = np.nan; T["kind"] = -1; T["xt"] = -1
    jobs = [(s, g[WCOLS]) for s, g in T.groupby("symbol")]
    jobs.sort(key=lambda j: -len(j[1]))
    with Pool(workers) as p:
        for ix, px, kd, xt in p.imap_unordered(_wjob, jobs):
            T.loc[ix, "px"] = px; T.loc[ix, "kind"] = kd; T.loc[ix, "xt"] = xt
    return T


def scored(T):
    """costs + testing book per variant (column 'var')."""
    out = []
    for v, g in T.groupby("var", sort=False):
        a = B.add_r(g)
        a = B.book(a, RULES, ETB)
        out.append(a)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def stats(t):
    if t is None or not len(t):
        return dict(n=0, avg=None, wo=None, worst=None, total=0.0, win=None, days=0)
    day = t.groupby("date").r.sum(); best = day.idxmax()
    rest = t[t.date != best]
    return dict(n=int(len(t)), days=int(day.size), avg=round(float(t.r.mean()), 4), total=round(float(t.r.sum()), 2),
                wo=round(float(rest.r.mean()), 4) if len(rest) else None, worst=round(float(day.min()), 2),
                win=round(float((t.r > 0).mean()), 3), best_share=round(float(day.max() / t.r.sum()), 2) if t.r.sum() > 0 else None)


def verdict(p, c, min_n=10):
    if not c["n"]:
        return "FAIL (no trades)"
    if c["n"] < min_n:
        return f"FAIL (only {c['n']} trades: no evidence)"
    a, b = p["avg"], c["avg"]
    meets = b >= a - 0.01 or (a > 0 and b >= 0.95 * a)
    wo_ok = p["wo"] is None or c["wo"] is None or c["wo"] >= p["wo"] - max(0.02, 0.10 * abs(p["wo"]))
    w_ok = c["worst"] >= p["worst"] - max(0.02, 0.10 * abs(p["worst"]))
    return "PASS" if (meets and wo_ok and w_ok) else "FAIL" + ("" if meets else " avgR") + ("" if wo_ok else " w/o-best") + ("" if w_ok else " worst-day")
