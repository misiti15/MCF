"""GW17 Part A: gate-skipped vs control-skipped Live signals, SIMULATED what-if R (PREREG + AMEND-1).
Usage: python part_a.py SCRATCH OUTDIR (from the code worktree). Educational only - not financial advice."""
import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, ".")
from mcf.analytics.robust import day_t, wo_top_days
from mcf.report.missed_whatif import livel_r
D, O = sys.argv[1], sys.argv[2]
w = pd.read_parquet(f"{D}/whatif.parquet"); l = pd.read_parquet(f"{D}/lots.parquet")
m = w.meta.fillna("").astype(str)
w["status"] = m.str.extract(r"status=([^;]*)")[0]; w["reason"] = m.str.extract(r"why=(.*)$")[0].fillna("")
w = w[w.status == "skipped"].copy()
w["date"] = w["date"].astype(str).str[:10]
w["hm"] = pd.to_datetime(w.signal_time, utc=True, format="mixed").dt.tz_convert("America/New_York").dt.strftime("%H:%M")
rr = w.reason.str.lower()
def bucket(r):
    if "shortable" in r or "etb" in r or "shorts disabled" in r or "borrow" in r: return "G-BORROW"
    if r.startswith("spread"): return "G-SPREAD"
    if r.startswith("cost filter"): return "G-COST"
    if r.startswith(("max concurrent positions", "max positions for this setup", "max lots per symbol for this setup", "lot cap",
                     "opposite side held", "already in symbol", "twin held", "max trades/day")): return "CONTROL"
    if r.startswith("setup daily loss limit") or r == "halted": return "C-LATCH"
    if r.startswith("burst brake"): return "C-BURST"
    return "excluded"
w["b"] = rr.map(bucket)
w["r0"] = w.r_multiple.astype(float); w["rL"] = livel_r(w).astype(float).values
w["rkey"] = w.reason.str.replace(r"[0-9.]+", "#", regex=True)
n0 = len(w); w = w.drop_duplicates(["strategy", "symbol", "date", "hm", "rkey"]); print("dupes dropped", n0 - len(w))
w = w[np.isfinite(w.r0)]
def _r(v):
    return None if v is None else round(float(v), 4)
def st(g, c="r0"):
    if not len(g): return {"n": 0}
    d = g.groupby("date")[c].agg(["size", "sum", "mean"]); n, tot = len(g), g[c].sum(); b = d["sum"].idxmax()
    return dict(n=int(n), days=int(len(d)), avg=round(tot / n, 4),
                wo_best=round((tot - d.loc[b, "sum"]) / max(1, n - d.loc[b, "size"]), 4),
                best_share=round(d.loc[b, "sum"] / tot, 3) if tot > 0 else None, day_t=round(day_t(d["mean"].tolist()), 2),
                wo_top2=_r(wo_top_days({k: [int(v["size"]), float(v["sum"])] for k, v in d.iterrows()}, 2)),
                total=round(tot, 1))
res = {"buckets": {}, "buckets_liveL": {}}
for b, g in w.groupby("b"):
    res["buckets"][b] = st(g); res["buckets_liveL"][b] = st(g, "rL")
w["G"] = w.b.str.startswith("G-")
res["buckets"]["G-ALL"] = st(w[w.G]); res["buckets_liveL"]["G-ALL"] = st(w[w.G], "rL")
def diff(gm, cm, c="r0"):
    a = w[gm].groupby("date")[c].mean(); b = w[cm].groupby("date")[c].mean(); j = a.index.intersection(b.index)
    dd = (a[j] - b[j]).tolist()
    pooled = w[gm][c].mean() - w[cm][c].mean()
    return dict(days=len(j), day_mean_diff=round(float(np.mean(dd)), 4) if dd else None, day_t=round(day_t(dd), 2) if len(dd) > 1 else None,
                pooled_diff=round(float(pooled), 4))
res["A1"] = {}
for gname in ["G-ALL", "G-BORROW", "G-SPREAD", "G-COST"]:
    gm = w.G if gname == "G-ALL" else (w.b == gname)
    for cn in ["CONTROL", "C-LATCH", "C-BURST"]:
        x = diff(gm, w.b == cn); x["pass"] = bool(x["day_mean_diff"] is not None and x["day_mean_diff"] <= -0.03 and x["day_t"] is not None and x["day_t"] <= -2.0)
        res["A1"][f"{gname} vs {cn}"] = x
# A2 per setup: gate skips vs (CONTROL + C-LATCH + C-BURST pooled, AMEND-1 controls) - per-setup counts
ctl = w.b.isin(["CONTROL", "C-LATCH", "C-BURST"])
rows = []
for s, g in w.groupby("strategy"):
    gg, cc = g[g.G], g[ctl.loc[g.index]]
    if len(gg) >= 10 and len(cc) >= 10:
        rows.append(dict(setup=s, n_gate=len(gg), gate_avg=gg.r0.mean(), n_ctl=len(cc), ctl_avg=cc.r0.mean(), diff=gg.r0.mean() - cc.r0.mean()))
a2 = pd.DataFrame(rows)
if len(a2):
    a2.round(4).to_csv(f"{O}/a2_per_setup.csv", index=False)
    res["A2"] = dict(setups=len(a2), gate_worse=int((a2["diff"] < 0).sum()), gate_better=int((a2["diff"] > 0).sum()),
                     mean_diff=round(a2["diff"].mean(), 4), median_diff=round(a2["diff"].median(), 4),
                     worse_mean=round(a2.loc[a2["diff"] < 0, "diff"].mean(), 4), better_mean=round(a2.loc[a2["diff"] > 0, "diff"].mean(), 4))
# per-setup gate-skipped table (>= 15 gate skips)
rows = []
for s, g in w[w.G].groupby("strategy"):
    if len(g) >= 15:
        rows.append({"setup": s, **st(g)})
pd.DataFrame(rows).sort_values("n", ascending=False).to_csv(f"{O}/a_gate_per_setup.csv", index=False)
# A3 descriptive: Live traded lots (LR8) - different cost basis
l = l[np.isfinite(l.r)]
l["k"] = l.strategy + "|" + l.symbol + "|" + l.date + "|" + l.tod
l = l.drop_duplicates("k")
res["A3_live_traded_LR8"] = st(l, "r")
gs = set(w[w.G].strategy)
res["A3_live_traded_LR8_same_setups"] = st(l[l.strategy.isin(gs)], "r")
res["A3_note"] = "Live traded R pays the quoted spread + LR8; what-if rows pay engine costs only (GW4: ~0.07R spread). Not comparable 1:1."
# ST3 check (GW11 lead)
st3 = "ST3-rsi5up-short-pm-t1s1-FD"
res["ST3"] = {"gate_skipped": st(w[w.G & (w.strategy == st3)]), "live_traded": st(l[l.strategy == st3], "r")}
json.dump(res, open(f"{O}/part_a.json", "w"), indent=1, default=float)
print(json.dumps(res, indent=1, default=float))
