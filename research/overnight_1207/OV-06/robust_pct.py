"""OV-06 descriptive robustness (1 extra config, counted): stale-ATR check. Re-label L2 in PERCENT (top 25 long + 25 short
per day by 90-min max excursion from 09:50 in %, not ATR) and re-score the 3 named precursors on the TEST half.
    python robust_pct.py SCORED.parquet PANEL.parquet. Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
x = pd.read_parquet(sys.argv[1]); p = pd.read_parquet(sys.argv[2])[["symbol", "day", "px", "fh", "fl"]]
x = x.merge(p, on=["symbol", "day"])
x["upp"] = x.fh / x.px - 1; x["dnp"] = 1 - x.fl / x.px
x["L2pct"] = (x.groupby("day").upp.rank(ascending=False, method="first") <= 25) | (x.groupby("day").dnp.rank(ascending=False, method="first") <= 25)
days = sorted(x.day.unique()); T = x[x.day.isin(days[len(days) // 2:])].copy()
out = {}
for f in ("f_range20_atr", "f_rvol0950", "f_earn_1d", "f_atr_pct"):
    sel = (T[f] == 1) if f == "f_earn_1d" else (T.groupby("day")[f].rank(pct=True) >= 0.9)
    d = T.assign(s=sel).groupby("day").apply(lambda g: g.loc[g.s, "L2pct"].mean() - g.L2pct.mean(), include_groups=False).dropna()
    out[f] = {"test_precision": round(float(T.loc[sel, "L2pct"].mean()), 4), "base": round(float(T.L2pct.mean()), 4),
              "lift_x": round(float(T.loc[sel, "L2pct"].mean() / T.L2pct.mean()), 2),
              "day_t": round(float(d.mean() / (d.std(ddof=1) / np.sqrt(len(d)))), 2)}
# range20 in percent of price (no ATR at all)
T["r20pct"] = 0
print(json.dumps(out, indent=1)); json.dump(out, open(HERE / "robust_pct.json", "w"), indent=1)
