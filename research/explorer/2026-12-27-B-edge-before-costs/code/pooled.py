"""B16 post hoc: E10 DOWN bought, both periods pooled, every trade equal, after costs, day-clustered t. python pooled.py (B16_DATA). Educational only - not financial advice."""
import numpy as np, pandas as pd, score as s
e = pd.concat([s.load(a, b).query("ev==10 and dir==-1") for a, b in (("old", "MAIN"), ("new", "RECENT"))])
for h in (60, 120):
    e["n"] = -e[f"h{h}"] - e.cost; m = e.n.mean(); d = (e.n - m).groupby(e.date).sum(); se = np.sqrt((d ** 2).sum()) / len(e); g = e.groupby("date").n.sum().sort_values(ascending=False); print(h, len(e), "trades", e.date.nunique(), "days", "net bp %.2f t %.2f w/o best day %.2f total %.0f best day %.0f" % (m, m / se, e[e.date != g.index[0]].n.mean(), g.sum(), g.iloc[0]))
