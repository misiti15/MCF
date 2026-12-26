"""B14 shared code: events, outcomes, costs, statistics. Definitions = PREREG.md, panel = panel.py. Env B14_DATA.
events(rg) reads only what is known at the decision. attach(ev, rg) adds the outcomes; for CHECK and RECENT it needs opened=True, allowed only after results/frozen.json is pushed. Educational only - not financial advice."""
import os, pickle
from pathlib import Path
import numpy as np, pandas as pd
D = Path(os.environ["B14_DATA"]); HERE = Path(__file__).resolve().parents[1]; RES = HERE / "results"
SLOT = ["10:30", "11:00", "11:30", "12:00", "12:30", "13:00", "13:30", "14:00", "14:30"]; KC = np.array([(int(s[:2]) * 60 + int(s[3:]) - 570) // 5 for s in SLOT]); TAPE = {0: "quiet", 1: "mixed", 2: "loud"}
def period(d):
    d = pd.Series(np.asarray(d, str)); return np.select([d.between("2021-04-01", "2022-12-30"), d.between("2023-01-03", "2024-09-30"), d.between("2025-03-03", "2026-12-23")], ["FIT", "CHECK", "RECENT"], "").astype(str)
def sig(rg): z = np.load(D / f"sig_{rg}.npz", allow_pickle=True); return {k: z[k] for k in z.files} | pickle.load(open(D / f"meta_{rg}.pkl", "rb")) | {"days": z["days"]}
def masks(s):
    """dict event -> (long mask, short mask), arrays [symbol, day, slot]"""
    e = s["elig"]; sh = e & s["etb"][:, None, None]
    with np.errstate(invalid="ignore"):
        a = (s["rng"] >= .5) & (s["rvol"] < 1.5); own = np.abs(s["zP"]) <= .5; c = s["rvol"] >= 2
        return {"A": (e & a & (s["pos"] <= .1), sh & a & (s["pos"] >= .9)), "B": (e & own & (s["peer"] >= 1.5), sh & own & (s["peer"] <= -1.5)), "C": (e & c & (s["zA"] >= 2.5), sh & c & (s["zA"] <= -2.5))}
def events(rg, first=True):
    """one row per event: ev, side (+1 / -1), i (symbol row), t (day row), k (slot), tape. first=True = first slot per stock, event, side and day over all slots; the tape label is that slot's"""
    s = sig(rg); P = period(s["days"]); out = []
    for ev, ms in masks(s).items():
        for sd, m in zip((1, -1), ms):
            m = m & (P != "")[None, :, None] & (s["tape"] >= 0)[None]
            if first: m = m & (np.cumsum(m, 2) == 1)
            i, t, k = np.nonzero(m); out.append(pd.DataFrame(dict(ev=ev, side=sd, i=i, t=t, k=k)))
    d = pd.concat(out, ignore_index=True); d["date"] = s["days"][d.t]; d["symbol"] = np.array(s["sym"])[d.i]; d["per"] = P[d.t]; d["tape"] = s["tape"][d.t, d.k]; d["slot"] = np.array(SLOT)[d.k]
    for n in ("beta", "atr", "pf", "gap", "adv", "rawp"): d[n] = s[n][d.i, d.t]
    d["rg"] = rg; return d
def attach(d, rg, opened=False):
    """adds entry, r60 / r55 (stock return, unsigned), h60 / h55 (side x hedged move, bp), b60 (same-slot, same-side mean hedged move of all eligible stocks, bp), x60 = h60 - b60, cost_h / cost_u (bp, with / without the hedge)"""
    if not opened: d = d[d.per == "FIT"]
    else: assert (RES / "frozen.json").exists(), "push results/frozen.json first"
    d = d.copy(); z = np.load(D / f"out_{rg}.npz", allow_pickle=True); s = sig(rg); B = s["beta"][:, :, None]
    for n in ("60", "55"):
        r = z[f"r{n}"]; h = (r - B * r[0][None]) * 1e4; d[f"r{n}"] = r[d.i, d.t, d.k]; d[f"h{n}"] = d.side * h[d.i, d.t, d.k]
        if n == "60":
            m = {sd: np.nanmean(np.where(s["elig"] & (s["etb"][:, None, None] | (sd == 1)), h, np.nan), 0) for sd in (1, -1)}
            d["b60"] = np.where(d.side == 1, m[1][d.t, d.k], -m[-1][d.t, d.k])
    d["x60"] = d.h60 - d.b60; d["entry"] = z["entry"][d.i, d.t, d.k]; tier = np.where(d.gap.abs() >= .2, 3, 1)
    d["cost_u"] = tier * (2 * (1e4 * .01 / d.pf / d.entry + 1)) + 1.4; d["cost_h"] = d.cost_u + 2.2 * d.beta; return d.dropna(subset=["h60"])
def daily(d, col, mn=3): g = d.groupby("date")[col].agg(["mean", "size", "sum"]); return g[g["size"] >= mn]
def tstat(x): x = np.asarray(x, float); n = len(x); return (x.mean(), x.mean() / (x.std(ddof=1) / n ** .5) if n > 2 else np.nan, n)
def score(d, col="h60", mn=3):
    """mean of day averages (days with >= mn events) and its t, 95% range, trade-weighted mean, w/o best day, best-day share"""
    g = daily(d, col, mn); m, t, n = tstat(g["mean"]); s = m / t if t else np.nan; q = np.sort(g["mean"].to_numpy())[::-1]
    return dict(n=int(g["size"].sum()), days=n, mean=m, t=t, lo=m - 1.96 * s, hi=m + 1.96 * s, tw=d[col].mean(), wo_best=q[1:].mean(), wo_top2=q[2:].mean(), best_share=q[0] / q.sum() if q.sum() > 0 else np.nan)
def holm(p):
    k = sorted(p, key=p.get); o, m = {}, 0.
    for i, x in enumerate(k): m = max(m, min(1., p[x] * (len(k) - i))); o[x] = m
    return o
