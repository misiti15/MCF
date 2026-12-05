"""REWORK-1205 cards: per config and window, n / tr per session / gross / prod(LR8-style) / LIVE-L / w/o best day / w/o top 2 /
best-day share / day t / worst day; green % and median day information only (rule 26).
    python summ.py OUTDIR       Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
O = Path(sys.argv[1]); SESS = {"T3": 503, "T2": 427}
rows = []
for kind, pat, lr8 in (("ER", "er_{}.parquet", "prod"), ("S2", "sqzr2_{}.parquet", "lr8")):
    for w in ("T3", "T2"):
        p = O / pat.format(w)
        if not p.exists():
            continue
        T = pd.read_parquet(p)
        for c, g in T.groupby("cfg"):
            d = g.groupby("date").livel.sum(); n = len(g); tot = g.livel.sum()
            ds = d.sort_values(ascending=False)
            nb = (g.date == ds.index[0]).sum(); nb2 = g.date.isin(ds.index[:2]).sum()
            rows.append(dict(cfg=c, win=w, n=n, tr_sess=round(n / SESS[w], 3), gross=g.gross.mean(), lr8=g[lr8].mean(), livel=tot / n,
                             wo_best=(tot - ds.iloc[0]) / max(1, n - nb), wo_top2=(tot - ds.iloc[:2].sum()) / max(1, n - nb2),
                             best_share=ds.iloc[0] / tot if tot > 0 else np.nan,
                             day_t=d.mean() / (d.std(ddof=1) / np.sqrt(len(d))) if len(d) > 2 else np.nan, worst_day=d.min(),
                             green_info=(d > 0).mean(), median_day_info=d.median()))
R = pd.DataFrame(rows).round(3)
R["finalist_T3"] = (R.win == "T3") & (R.n >= 50) & (R.livel > 0) & (R.wo_best > 0) & (R.best_share < 0.5)
pd.set_option("display.width", 250)
print(R.to_string(index=False)); R.to_csv(O / "cards.csv", index=False)
