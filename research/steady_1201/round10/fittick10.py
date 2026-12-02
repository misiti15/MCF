"""ROUND 10 FIT direction 4: tick-simulated entry order types on the FIT entries of the five direction-1..3 candidates
(in sample). -> out/fit_ticks.json (per candidate x variant: n, fill rate, R, t, R change vs market entry; adverse
selection of resting fills). Educational only - not financial advice."""
import json, math
import numpy as np, pandas as pd
import r10lib as L, book10 as B, tick10 as TK
import final10 as F
CAND = {
 "C1": dict(sel="comp", K=5, score="rank", time=45, theta=0.5, agree=0, N=1, pair="none", rule="TR2"),
 "C2": dict(sel="agap", K=10, score="rank", time=90, theta=0.7, agree=1, N=1, pair="none", rule="TC"),
 "C3": dict(sel="agap", K=10, score="rank", time=90, theta=0.7, agree=1, N=1, pair="sec", rule="ST"),
 "C4": dict(sel="comp", K=5, score="rank", time=90, theta=0.5, agree=0, N=1, pair="bal", rule="ST"),
 "C5": dict(sel="comp", K=5, score="abs", time=120, theta=0.55, agree=0, N=3, pair="none", rule="TR3")}
R = pd.read_parquet(L.DATA / "rows_FIT.parquet").reset_index(drop=True)
QC = L.QuoteCache("FIT"); days = sorted(R.date.unique())
TT = {k: B.price(F.system(R, c), QC, c["rule"], c["pair"]) for k, c in CAND.items()}
E = pd.concat([t[["date", "sym", "g", "side", "be", "ae"]] for t in TT.values()]).rename(columns={"be": "bd", "ae": "ad"})
X = TK.run("FIT", E, "fitcand")
VAR = ["MKT", "MKTA"] + [f"{k}_{r}_{f}" for k in ("MLT0", "MLT25", "MID") for r in ("N", "P") for f in ("chase", "skip")]
out = {}
for k, T in TT.items():
    base = T.R.mean()
    for v in VAR:
        T2 = F.apply_entry(T, X, v)
        ds = T2.groupby("date").R.sum().reindex(days).fillna(0)
        out[f"{k}|{v}"] = dict(n=len(T2), fill=len(T2) / len(T), r=T2.R.mean(), t=ds.mean() / ds.std() * math.sqrt(len(ds)),
                               gd=(ds > 0).mean(), d_vs_mkt=T2.R.mean() - T.set_index(["date", "sym", "g"]).R.reindex(
                                   T2.set_index(["date", "sym", "g"]).index).mean())
# adverse selection of resting (non-marketable) orders: side x (mid at Ta + 60 s / limit - 1), filled vs unfilled
Xo = X[X.ok]
midc = (Xo.bc + Xo.ac) / 2
adv = {}
for kv in ("MLT0", "MLT25", "MID"):
    rest = ~Xo[f"mk_{kv}"].astype(bool)
    for rule in ("N", "P"):
        f = Xo[f"f_{kv}_{rule}"].astype(bool)
        drift = Xo.side * (midc / Xo[f"px_{kv}"] - 1) * 1e4
        adv[f"{kv}_{rule}"] = dict(marketable=float((~rest).mean()), rest_fill=float(f[rest].mean()),
                                   drift_filled_bps=float(drift[rest & f].mean()), drift_unfilled_bps=float(drift[rest & ~f].mean()))
json.dump({"variants": out, "adverse": adv, "entries": int(len(Xo))}, open(L.HERE / "out/fit_ticks.json", "w"), indent=1, default=float)
pd.set_option("display.width", 200)
print(pd.DataFrame(out).T.round(4).to_string()); print(pd.DataFrame(adv).T.round(3).to_string())
