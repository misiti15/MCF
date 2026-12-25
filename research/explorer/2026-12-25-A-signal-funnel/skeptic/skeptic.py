"""A9 final skeptic: does each gate verdict survive reasonable alternatives? Yardstick R after costs (offline estimate), never Live.
Reuses the track's own yard.csv.gz / mask.csv.gz and verifier 1's one-bar-later prices. Educational only - not financial advice."""
import json, sys, ast, re
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
H = Path(__file__).resolve().parent; A = H.parent; S = Path("/tmp/claude-0/-home-user-MCF/b03ec55f-b97e-5313-87fe-06ca5bec3d9b/scratchpad")
G6 = ["SPREAD", "SPREAD-STOP", "COST", "DAILY-STOP"]
o = pd.read_csv(A/"build/opps.csv.gz", low_memory=False); y = pd.read_csv(A/"t2_yardstick/yard.csv.gz").drop(columns="taken")
m = pd.read_csv(A/"t4_mask/mask.csv.gz"); m = m[m.kind == "blocked"][["opp_id", "masked", "unknown"]]
o = o[~o.date.isin(["2026-12-02", "2026-12-15"]) & o.arena].merge(y, on="opp_id").merge(m, on="opp_id", how="left")
my = pd.read_pickle(S/"ver1/my.pkl"); my = my[my.kind == "main"][["oid", "r_late"]].rename(columns={"oid": "opp_id"}); o = o.merge(my, on="opp_id", how="left")
d = o[(o.status == "ok") & ((o.gate == "TAKEN") | (o.gate.isin(G6) & (o.masked == 0)))].copy(); d["r"] = d.r_yard
d["risk"] = (d.ref_price - d.stop).abs(); hs = d.spread_bps_used/2e4; ex = np.where(d.exit_reason_y == "target", 0, d.exit_y)
d["exit_half"] = hs*ex/d.risk; d["entry_half"] = hs*d.entry_y/d.risk
# enter at the quoted ask / bid read at the decision instead of the next bar's open plus half spread (exits unchanged)
qp = np.where(d.side == 1, d.ask, d.bid); d["r_quote"] = d.r + d.entry_half + d.side*(d.entry_y - qp)/d.risk
d.loc[d.spread_src != "own", "r_quote"] = np.nan
CNT = 0
def T(x, col="r", how="mean", floor=5, eq=True):
    global CNT; CNT += 1
    x = x.dropna(subset=[col]).sort_values("ts_et"); g = x.groupby(["date", "symbol"])[col]; sd = g.mean() if how == "mean" else g.first()
    n = sd.groupby("date").size(); s = sd.groupby("date").mean()[n >= floor]; k = len(s)
    if k < 3: return dict(sess=k, symdays=len(sd))
    se = s.std()/k**.5; t = s.mean()/se; p = 2*stats.t.sf(abs(t), k-1); z = np.zeros(1)
    for v in s.abs(): z = np.concatenate([z+v, z-v])
    p = max(p, float((abs(z) >= abs(s.sum())-1e-12).mean()))
    return dict(sess=k, symdays=len(sd), mean=round(s.mean(), 4), t=round(t, 2), p=round(p, 5), n=len(x))
def holm(res):
    P = sorted(((v.get("p", 1.), g) for g, v in res.items())); run = 0
    for i, (p, g) in enumerate(P): run = max(run, min(1, (6-i)*p)); res[g]["holm"] = round(run, 4)
    return res
B = {g: d[d.gate == g] for g in G6}; busy = {g: x.setup.value_counts().index[0] for g, x in B.items()}; bs = {g: x.symbol.value_counts().index[0] for g, x in B.items()}
ratio = {"SPREAD": .70, "SPREAD-STOP": .79}; add = {"SPREAD": .0103, "SPREAD-STOP": .0046}
dup = o[o.gate == "TAKEN"].groupby(["date", "symbol", "side"]).size()
V = {"base (plain symbols)": lambda g, x: (x, "r", {}), "entry one bar later": lambda g, x: (x, "r_late", {}), "entry at own quoted ask/bid": lambda g, x: (x, "r_quote", {}),
 "own quote or <=30min only (no fallback)": lambda g, x: (x[x.spread_src.isin(["own", "30min_before", "30min_after"])], "r", {}),
 "quotes not after the signal only": lambda g, x: (x[x.spread_src.isin(["own", "30min_before"])], "r", {}),
 "first signal per symbol-day": lambda g, x: (x, "r", dict(how="first")), "no session floor": lambda g, x: (x, "r", dict(floor=1)),
 "w/o busiest setup": lambda g, x: (x[x.setup != busy[g]], "r", {}), "w/o most frequent symbol": lambda g, x: (x[x.symbol != bs[g]], "r", {}),
 "w/o symbol-days already filled same side": lambda g, x: (x[[k not in dup.index for k in zip(x.date, x.symbol, x.side)]], "r", {}),
 "clip at +/-2R": lambda g, x: (x.assign(c=x.r.clip(-2, 2)), "c", {}),
 "exit spread narrowed by V1 ratio": lambda g, x: (x.assign(c=x.r + x.exit_half*(1-ratio.get(g, 1))), "c", {}),
 "exit narrowed + bias added back": lambda g, x: (x.assign(c=x.r + x.exit_half*(1-ratio.get(g, 1)) + add.get(g, 0)), "c", {}),
 "before costs": lambda g, x: (x, "r_gross", {})}
R = {"busiest": {g: [busy[g], round(float((B[g].setup == busy[g]).mean()), 3)] for g in G6}, "variants": {}}
for n, f in V.items():
    r = {}
    for g in G6: a, c, k = f(g, B[g]); r[g] = T(a, c, **k)
    R["variants"][n] = holm(r)
# drop any one day
L = {}
for day in sorted(d.date.unique()): L[day] = holm({g: T(B[g][B[g].date != day]) for g in G6})
R["leave_one_day"] = {g: dict(mean_min=min(v[g]["mean"] for v in L.values()), mean_max=max(v[g]["mean"] for v in L.values()), worst_p=max((v[g]["p"], k) for k, v in L.items()), worst_holm=max((v[g]["holm"], k) for k, v in L.items()), days_failing_holm=[k for k, v in L.items() if v[g]["holm"] >= .05]) for g in G6}
# drop any one setup: does EARNS die?
R["leave_one_setup"] = {}
for g in G6[:2]:
    q = {s: T(B[g][B[g].setup != s]) for s in B[g].setup.value_counts().index[:40]}; mult = 5 if g == "SPREAD" else 6
    w = max(q, key=lambda s: q[s]["p"]); R["leave_one_setup"][g] = dict(worst=w, **q[w], holm=round(mult*q[w]["p"], 4), n_fail=[s for s in q if mult*q[s]["p"] >= .05], setups=int(B[g].setup.nunique()))
# session halves, and against taken (same day), unpaired day differences
tk = d[d.gate == "TAKEN"]; days = sorted(d.date.unique()); R["halves"] = {g: [T(B[g][B[g].date.isin(q)]) for q in (days[:8], days[8:])] for g in G6}
def day(x, c="r"): s = x.dropna(subset=[c]).groupby(["date", "symbol"])[c].mean(); n = s.groupby("date").size(); return s.groupby("date").mean()[n >= 5]
R["minus_taken_same_day"] = {}
for c in ("r", "r_gross"):
    for g in G6:
        z = (day(B[g], c) - day(tk, c)).dropna(); t = stats.ttest_1samp(z, 0); CNT += 1; R["minus_taken_same_day"][f"{g} {c}"] = [round(z.mean(), 4), round(t.statistic, 2), round(t.pvalue, 4), len(z)]
R["median_charge"] = {g: dict(spread_bps=round(x.spread_bps_used.median(), 1), charge_R=round((x.entry_half+x.exit_half).mean(), 3)) for g, x in list(B.items()) + [("TAKEN", tk)]}
R["n_tests"] = CNT; json.dump(R, open(H/"results.json", "w"), indent=1, default=str)
for k, v in R["variants"].items(): print(k, "|", " | ".join(f"{g} {x.get('mean')} p{x.get('p')} H{x.get('holm')} n{x.get('n')} s{x['sess']}" for g, x in v.items()))
for k in R:
    if k != "variants": print(k, json.dumps(R[k], default=str))
