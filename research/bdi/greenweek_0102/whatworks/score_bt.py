"""GW11 step 5: score the 2-year backtest trades of ST3 parent + D1-D3 against the AMEND-1 bars. Educational only - not financial advice."""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/MCF")
from mcf.analytics.robust import day_t, wo_top_days
D, W = sys.argv[1], sys.argv[2]
x = pd.read_parquet(f"{D}/bt_trades.parquet")
sess = x.date.nunique()
def stats(g):
    d = g.groupby("date").r.agg(["size", "sum", "mean"]); n, tot = len(g), g.r.sum(); b = d["sum"].idxmax()
    return dict(n=n, per_day=round(n / NS, 2), days=len(d), avg=round(tot / n, 4), wo_best=round((tot - d.loc[b, "sum"]) / (n - d.loc[b, "size"]), 4),
                best_share=round(d.loc[b, "sum"] / tot, 3) if tot > 0 else None, day_t=round(day_t(d["mean"].tolist()), 2),
                wo_top2=round(wo_top_days({k: [int(v["size"]), float(v["sum"])] for k, v in d.iterrows()}, 2), 4), win=round((g.r > 0).mean(), 3))
NS = 0
import importlib; sys.path.insert(0, "/home/user/MCF/research/history2y"); from lib import daily
dd = daily(); NS = dd.date.astype(str).nunique()
res = {}
par = x[x.v == "P"]; pk = set(par.symbol + "|" + par.date)
for v, g in x.groupby("v"):
    s = stats(g); s["unseen"] = round(g[g.date < "2026-03-10"].r.mean(), 4); s["unseen_n"] = int((g.date < "2026-03-10").sum())
    s["later"] = round(g[g.date >= "2026-03-10"].r.mean(), 4); s["later_n"] = int((g.date >= "2026-03-10").sum())
    s["live_window_10_06_on"] = round(g[g.date >= "2026-10-06"].r.mean(), 4); s["live_window_n"] = int((g.date >= "2026-10-06").sum())
    new = g[~(g.symbol + "|" + g.date).isin(pk)]; s["new_symbol_days"] = len(new); s["new_avg"] = round(new.r.mean(), 4) if len(new) else None
    res[v] = s
P = res["P"]
for v in ["D1", "D2", "D3"]:
    s = res[v]
    s["pass"] = bool(s["avg"] > 0 and s["wo_best"] > 0 and s["day_t"] >= 1.5 and s["avg"] >= P["avg"] - 0.02 and s["unseen"] > 0 and s["later"] > 0)
res["sessions_in_history"] = NS
print(pd.DataFrame({k: v for k, v in res.items() if isinstance(v, dict)}).T.to_string())
json.dump(res, open(f"{W}/bt_results.json", "w"), indent=1)
