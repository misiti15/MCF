"""Secondary D0 = 11-16 using the livecal Session replay 11-02..11-16 (per-setup aggregates only). Educational only."""
import json, numpy as np, pandas as pd
import step1 as S
from scipy.stats import spearmanr
R = pd.read_csv("/home/user/MCF/research/replay_cal/heldout/per_setup.csv")
R["rs"] = R.replay_avg_r * R.replay_trades
g = R.groupby("setup").agg(nr=("replay_trades", "sum"), rs=("rs", "sum")); g["mb"] = g.rs / g.nr - 0.036
D = "2026-11-16"
pre = S.DARR <= D; post = (S.DARR > D) & (S.DARR <= S.END)
a = S.stats(S.LC, S.LS, np.ones(S.ND), np.broadcast_to(pre, S.LC.shape))
y = S.stats(S.LC, S.LS, np.ones(S.ND), np.broadcast_to(post, S.LC.shape))
rows = []
for s, r in g.iterrows():
    if s not in S.si: continue
    i = S.si[s]
    if a["n"][i] >= 5 and r.nr >= 5 and y["n"][i] >= 10 and y["G"][i] >= 3:
        sa = max(a["se"][i], .05); sb = np.sqrt(S.tau(s) ** 2 + (0.8 / np.sqrt(r.nr)) ** 2)
        mc = (a["m"][i] / sa ** 2 + r.mb / sb ** 2) / (1 / sa ** 2 + 1 / sb ** 2)
        rows.append(dict(setup=s, ma=a["m"][i], mb=r.mb, mc=mc, y_avg=y["m"][i], y_wo=y["wo"][i] > 0))
T = pd.DataFrame(rows)
out = {"note": "Secondary D0=11-16; livecal Session replay 11-02..11-16 aggregates, VA -0.036; (c) uses an approximate replay SE 0.8R/sqrt(n). Not in the pass test.",
       "rows": len(T), "live_good_share": float(T.y_wo.mean())}
for p in ["ma", "mb", "mc"]:
    out[p] = dict(auc=float(S.auc(T[p].values, T.y_wo.values)), spearman=float(spearmanr(T[p], T.y_avg).statistic),
                  sign_agree_avg=float((np.sign(T[p]) == np.sign(T.y_avg)).mean()))
json.dump(out, open("step1_d0.json", "w"), indent=1); print(json.dumps(out, indent=1))
