"""B27 feature summary: sample sizes and the spread of the 11:00 forecaster pieces on the common sample (no afternoon return is read).
Source label: "2-year history bars". Writes results/feature_summary.csv. Usage: B27_DATA=<dir> python feature_summary.py
Educational only - not financial advice."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import features as F
R = []
for per in ["DEV", "2026"]:
    P = F.load_period(per); t, d = P["t"], P["days"]
    R.append(dict(period=per, item="sessions", value=len(d))); R.append(dict(period=per, item="first session", value=d.day.min())); R.append(dict(period=per, item="last session", value=d.day.max()))
    R.append(dict(period=per, item="stock-days (common sample)", value=len(t))); R.append(dict(period=per, item="stocks per day, median", value=int(d.n.median()))); R.append(dict(period=per, item="stocks per day, lowest", value=int(d.n.min())))
    for c in ["H1", "H2", "H3", "H4", "M1", "M2", "s", "q"]:
        for nm, v in [("mean", t[c].mean()), ("sd", t[c].std()), ("5%", t[c].quantile(.05)), ("median", t[c].median()), ("95%", t[c].quantile(.95))]: R.append(dict(period=per, item=f"{c} {nm} (raw)", value=round(v, 4)))
    for nm, v in [("share of |s| above 2 (limited)", (t.s.abs() > 2).mean()), ("share of raw H1 below 0.2 (clipped when scored)", (t.H1 < .2).mean()), ("share of raw H1 above 3", (t.H1 > 3).mean()),
                  ("mean weight w at kappa 12", (1 / (1 + 12 * t.q)).mean()), ("typical M1 error = sqrt(median q)", np.sqrt(t.q.median())),
                  ("afternoon step returns clipped at 1,000 bp", int(t.nclip.sum())), ("stock-days with no bar-19 print (out of Q4)", int(t.ent.isna().sum()))]: R.append(dict(period=per, item=nm, value=round(float(v), 4)))
pd.DataFrame(R).to_csv(F.RES + "/feature_summary.csv", index=False); print(pd.DataFrame(R).pivot(index="item", columns="period", values="value").to_string())
