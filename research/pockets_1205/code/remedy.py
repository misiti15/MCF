"""Remedy view (report only): per live setup, avg LIVE-L R with vs without the negative pocket's trades.
Educational only - not financial advice."""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/pk/code")
from grid import derive
OUT = "/tmp/claude-0/s/804116598332/scratchpad/pk/out/"
T = pd.read_parquet(OUT + "live_feat.parquet"); T, L = derive(T)
NEG = [(["mopp"], ["0-2"]), (["spyal"], ["<-0.5"]), (["atrp"], ["<2"]), (["rpos"], ["<0.2"]), (["dow"], ["Wed"])]
res = {}
for f, c in NEG:
    m = np.ones(len(T), bool)
    for a, b in zip(f, c): m &= (L[a] == b).to_numpy()
    T["_m"] = m
    rows = []
    for s, g in T.groupby("strategy"):
        k = int(g._m.sum())
        if k < 10: continue
        w, wo = g.rl.mean(), g.loc[~g._m, "rl"].mean() if (~g._m).any() else np.nan
        rows.append(dict(setup=s, acct=g.acct.mode()[0], n=len(g), n_pocket=k, avg_all=round(w, 3), avg_pocket=round(g.loc[g._m, "rl"].mean(), 3),
                         avg_without=round(wo, 3), delta=round(wo - w, 3), r_saved=round(-g.loc[g._m, "rl"].sum(), 1)))
    df = pd.DataFrame(rows).sort_values("delta")
    key = "x".join(f) + ":" + "|".join(c)
    imp = df[df.delta > 0]; worse = df[df.delta < 0]
    res[key] = dict(trades=int(m.sum()), pocket_avg=round(T.loc[m, "rl"].mean(), 3), rest_avg=round(T.loc[~m, "rl"].mean(), 3), setups=len(df),
                    improve=len(imp), worse=len(worse), mean_gain_improvers=round(imp.delta.mean(), 3) if len(imp) else 0,
                    mean_loss_worse=round(worse.delta.mean(), 3) if len(worse) else 0, total_R_if_skipped=round(-T.loc[m, "rl"].sum(), 1),
                    worst5=df.tail(5)[["setup", "n_pocket", "avg_pocket", "delta"]].to_dict("records"),
                    top5=df.sort_values("delta", ascending=False).head(5)[["setup", "n_pocket", "avg_pocket", "delta"]].to_dict("records"))
    df.to_csv(OUT + f"remedy_{key.replace(':','_').replace('|','_').replace('<','lt')}.csv", index=False)
    print(key, {k: v for k, v in res[key].items() if k not in ("worst5", "top5")})
json.dump(res, open(OUT + "remedy.json", "w"), indent=1, default=float)
