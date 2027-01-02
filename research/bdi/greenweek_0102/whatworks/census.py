"""GW11 step 2: per-setup census on Live lots with the pre-registered bars. Educational only - not financial advice."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/MCF")
from mcf.analytics.robust import day_t, wo_top_days
T = pd.read_parquet(sys.argv[1]); OUT = sys.argv[2]
WIN = sys.argv[3] if len(sys.argv) > 3 else None
if WIN:
    a, b = WIN.split(":"); T = T[(T.date >= a) & (T.date <= b)]
rows = []
for s, g in T.groupby("strategy"):
    d = g.groupby("date").r.agg(["size", "sum", "mean"])
    days = {k: [int(v["size"]), float(v["sum"])] for k, v in d.iterrows()}
    n, tot = len(g), g.r.sum()
    best = d["sum"].max()
    dd = sorted(d.index)
    h = len(dd) // 2
    rows.append(dict(setup=s, side=g.side.iloc[0], lots=n, days=len(d), total=round(tot, 2), avg=tot / n,
                     wo_best=(tot - best) / (n - d.loc[d["sum"].idxmax(), "size"]) if len(d) > 1 else np.nan,
                     best_share=best / tot if tot > 0 else np.nan, day_t=day_t(d["mean"].tolist()),
                     wo_top2=wo_top_days(days, 2), first=g[g.date.isin(dd[:h])].r.mean(), second=g[g.date.isin(dd[h:])].r.mean(),
                     arena=g[g.date >= "2026-12-02"].r.mean(), arena_n=int((g.date >= "2026-12-02").sum()),
                     first_day=dd[0], last_day=dd[-1], accts=",".join(sorted(g.acct.unique())),
                     tod_med=sorted(g.tod)[n // 2], tod_q1=sorted(g.tod)[n // 4], tod_q3=sorted(g.tod)[3 * n // 4]))
C = pd.DataFrame(rows)
C["elig"] = (C.days >= 15) & (C.lots >= 30)
C["survivor"] = C.elig & (C.wo_top2 > 0) & (C.day_t >= 1.5)
C = C.sort_values(["survivor", "day_t"], ascending=False)
C.round(4).to_csv(OUT, index=False)
print("setups", len(C), "eligible", int(C.elig.sum()), "survivors", int(C.survivor.sum()),
      "expected by chance ~", round(0.067 * C.elig.sum(), 1))
print("eligible with wo_top2>0:", int((C.elig & (C.wo_top2 > 0)).sum()), " day_t>=1.5:", int((C.elig & (C.day_t >= 1.5)).sum()))
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(C[C.elig].head(25)[["setup", "side", "lots", "days", "total", "avg", "wo_best", "best_share", "day_t", "wo_top2", "first", "second", "arena", "arena_n", "accts", "tod_med"]].round(3).to_string())
