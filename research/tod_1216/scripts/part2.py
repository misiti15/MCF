"""Part 2: 2-year backtest time-of-day split for the Workbench parents whose per-trade 2-year lists exist (read only)."""
import glob, sys, numpy as np, pandas as pd
W = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/tod1216work"
D = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/wbs1216/scored"
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/tod1216code")
from mcf.analytics.robust import day_t
live = pd.read_csv(f"{W}/p1_setup_bucket.csv")
rows = []
for f in sorted(glob.glob(f"{D}/*.parquet")):
    x = pd.read_parquet(f, columns=["var", "setup", "date", "tod", "r"])
    p = x[x["var"].str.endswith("||PARENT||2Y")].copy()
    p["date"] = p["date"].astype(str).str[:10]
    p = p[~((p.date >= "2024-11-01") & (p.date <= "2025-02-28"))]          # locked block never read
    assert not ((p.date >= "2024-11-01") & (p.date <= "2025-02-28")).any()
    tod = p.tod.astype(int); m = tod // 100 * 60 + tod % 100
    p["bucket"] = np.select([m < 630, m < 750], ["open-10:30", "10:30-12:30"], "12:30-close")
    s = p.setup.iloc[0]
    for b, g in p.groupby("bucket"):
        d = g.groupby("date").r.agg(["size", "sum", "mean"]); bd = d["sum"].idxmax()
        l = live[(live.setup == s) & (live.bucket == b)]
        rows.append(dict(setup=s, bucket=b, bt2y_n=len(g), bt2y_days=len(d), bt2y_avg=g.r.mean(),
                         bt2y_wo_best=(g.r.sum() - d.loc[bd, "sum"]) / (len(g) - d.loc[bd, "size"]) if len(g) > d.loc[bd, "size"] else np.nan,
                         bt2y_day_t=day_t(d["mean"]) if len(d) > 2 else 0.0, bt2y_first=p.date.min(), bt2y_last=p.date.max(),
                         live_n=int(l.n.iloc[0]) if len(l) else 0, live_avg=float(l.avg_r.iloc[0]) if len(l) else np.nan,
                         live_day_t=float(l.day_t.iloc[0]) if len(l) else np.nan))
R = pd.DataFrame(rows)
R["same_sign"] = np.where(R.live_n > 0, np.sign(R.bt2y_avg) == np.sign(R.live_avg), np.nan)
R.round(4).to_csv(f"{W}/p2_2y_bucket.csv", index=False)
pd.set_option("display.width", 250)
print(R.round(3).to_string())
# within-setup: is the midday bucket worse than the setup's other hours on the 2-year backtest?
for s, g in R.groupby("setup"):
    g = g.set_index("bucket")
    if "10:30-12:30" in g.index and len(g) > 1:
        o = g.drop("10:30-12:30"); mid = g.loc["10:30-12:30"]
        print(s[:50], "mid", round(mid.bt2y_avg, 3), "others", round((o.bt2y_avg * o.bt2y_n).sum() / o.bt2y_n.sum(), 3), "n_mid", mid.bt2y_n)
