"""GW16 supplementary (descriptive, not pre-registered): Live quiet vs other sessions by side and period; Part 2
robust stats per SPY-range tercile and Q3b by quarter. python -I supp.py <workdir>. Educational only - not financial advice."""
import sys
import numpy as np, pandas as pd
WK = sys.argv[1]
T = pd.read_parquet(f"{WK}/lots.parquet"); S = pd.read_csv(f"{WK}/spy_days.csv").set_index("date")
T = T[T.date.isin(S.index)].copy(); T["Q"] = T.date.map(S.rng950 <= 0.89)
T["per"] = np.where(T.date >= "2026-12-02", "ARENA", "pre-ARENA"); T["sd"] = T.side.map({1: "long", -1: "short"})
print("Live lots by period / quiet / side:\n", T.groupby(["per", "Q", "sd"]).r.agg(["size", "mean", "sum"]).round(3).to_string())
d = T.groupby(["date", "Q"]).r.sum().reset_index()
print("Live per-session R by quiet flag:\n", d.groupby("Q").r.agg(n="size", mean="mean", green=lambda x: (x > 0).mean()).round(3).to_string())
X = pd.read_parquet(f"{WK}/trades.parquet"); full = S[~S.half]; q1, q2 = np.percentile(full.rng950, [100 / 3, 200 / 3])
X["terc"] = pd.cut(X.day.map(S.rng950), [-1, q1, q2, 99], labels=["low", "mid", "high"]); X["split"] = np.where(X.day >= "2026-01-01", "HOLDOUT", "DEV")
def st(x):
    g = x.groupby("day").R.agg(["sum", "size", "mean"]); tot, n = g["sum"].sum(), g["size"].sum(); b = g["sum"].idxmax(); t2 = g["sum"].nlargest(2).index
    dm = g["mean"]; t = dm.mean() / (dm.std(ddof=1) / np.sqrt(len(dm)))
    return (f"n {n} days {len(g)} avg {tot/n:+.3f} w/o best {(tot-g.loc[b,'sum'])/(n-g.loc[b,'size']):+.3f} best-share "
            f"{(g.loc[b,'sum']/tot) if tot > 0 else float('nan'):.2f} w/o top2 {(tot-g.loc[t2,'sum'].sum())/(n-g.loc[t2,'size'].sum()):+.3f} day t {t:+.2f}")
for c in sorted(X.cfg.unique()):
    for sp in ("DEV", "HOLDOUT"):
        for tc in ("low", "mid", "high"):
            print(c, sp, tc, st(X[(X.cfg == c) & (X.split == sp) & (X.terc == tc)]))
x = X[X.cfg == "Q3b"].copy(); x["q"] = pd.PeriodIndex(x.day, freq="Q")
print("Q3b by quarter:\n", x.groupby("q").R.agg(["size", "mean"]).round(3).T.to_string())
