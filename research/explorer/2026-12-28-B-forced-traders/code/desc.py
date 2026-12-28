"""B19 description only (after the verdict): seasons, day values, T2 split and overnight, T4b against same-volatility stocks, halts by period. Educational only - not financial advice."""
import numpy as np, pandas as pd, score as s
R = []
for per in ("FIT", "CHECK"):
    X = s.trades(per); x = X[(X.test == "T4b") & (X.role == "event")]; d = s.days(x, "T4b"); print(per, "T4b by season gross / net", {k: (round(v.m.mean(), 1), round((v.m - v.cost).mean(), 1)) for k, v in d.groupby(d.index.str[:4])}); d.assign(per=per).to_csv(s.P + f"t4b_days_{per}.csv", float_format="%.2f")
    y = X[(X.test == "T2") & (X.role == "event")]; dd = s.days(y, "T2"); k = s.evmap(y).reindex(dd.index); print(per, "T2 quarterly / Russell gross", dd.m[k.str[0] == "Q"].mean().round(1), dd.m[k.str[0] == "R"].mean().round(1), "| Q2020-03", dd.m[k == "Q2020-03"].round(1).tolist(), "| close to 09:50, story side, unhedged", round((y.side * y.overnight).groupby(y.date).mean().mean(), 1))
    for t in ("T1a", "T1b"):
        z = s.unit(X, t); v = z.side * z.r; print(per, t, "median trade", round(v.median(), 1), "win share", round((v > z.cost).mean(), 3), "clipped +-1000 bp, day mean", round(v.clip(-1000, 1000).groupby(z.date).mean().mean(), 1), "crosses another halt", round(z.crosses.mean(), 2), "jump at reopening vs last price", round((np.sign(z.mv) * z.jump).mean() * 1e4, 1))
