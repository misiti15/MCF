"""B15 follow-up checks on the primary tables: which day drives short fill in ARENA; exit+1 change by part; standing cost by period with equal days; weight of mix. Source: Live.
Educational only - not financial advice."""
import numpy as np, pandas as pd, lib15
from lib15 import stat
x = lib15.load().merge(pd.read_csv(lib15.RES / "a1_exit1_lots.csv"), on="lot"); a = x[x.arena]
g = a.groupby(["date", "side"])[["fill", "trading1", "pick", "r"]].mean().unstack(); print(g.round(3).to_string())
s = a[a.side == -1]; d = s.groupby("date")["fill"].sum().idxmax(); q = s[s.date == d]; print(d, len(q), "fill>0", (q["fill"] > 0).mean()); print(q["fill"].describe().round(3).to_dict()); print(q.groupby("setup").agg(n=("fill", "size"), fill=("fill", "sum"), med=("fill", "median"), es=("es", "median"), xs=("xs", "median")).sort_values("fill").tail(6).round(2).to_string()); print(q.nlargest(8, "fill")[["symbol", "setup", "entry", "exit", "stop", "es", "xs", "exit_reason", "gross", "pick", "fill", "fill1"]].to_string())
L = x[x.side == 1]; A, P = L[L.arena], L[~L.arena]
for c in ("market1", "group1", "pick1", "trading1"): u, v = stat(A[c], A.date), stat(P[c], P.date); print("change", c, round(u["avg"] - v["avg"], 4), "t", round((u["avg"] - v["avg"]) / np.hypot(u["se"], v["se"]), 2))
na, np_ = A.groupby("setup").size(), P.groupby("setup").size(); both = na.index[na >= 10].intersection(np_.index[np_ >= 10])
for nm, q in (("PRE in P8 setups", P[P.setup.isin(both)]), ("PRE other", P[~P.setup.isin(both)]), ("ARENA in P8 setups", A[A.setup.isin(both)]), ("ARENA other", A[~A.setup.isin(both)])): print(nm, {k: round(float(v), 3) for k, v in stat(q.r, q.date).items()})
