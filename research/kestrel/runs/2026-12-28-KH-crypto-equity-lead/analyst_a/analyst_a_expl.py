"""KH-03 Analyst A, EXPLORATORY post-hoc rows (counted, never finalists). DEV only. Educational only - not financial advice.
X2 side split of cells 7/8; X3 side split of cell 22; X4 raw carry minus LR8-strict for cells 7, 8, 22; X5 halves of 7, 8, 22."""
import json, sys
import pandas as pd
sys.path.insert(0, ".")
from analyst_a import stats, SETS, MINF, DEV_HI
S = sys.argv[1]
rows = pd.read_parquet(f"{S}/rows_dev.parquet")
assert set(rows.split) == {"dev"} and rows.session.max() <= DEV_HI and rows.session.min() >= "2025-03-31"
r2 = rows[rows.delay == 2]
out = {}
def ev(d, sname, h, sub=None):
    r = r2[(r2.def_id == d) & r2.symbol.isin(SETS[sname]) & r2[f"valid_{h}"].astype(bool)].copy()
    r["net"] = r[f"raw_bp_{h}"] - r.cost_strict_bp
    g = r.groupby("event_id").agg(session=("session", "first"), k=("symbol", "size"), side=("side", "first"),
                                  H=(f"H_bp_{h}", "mean"), raw=(f"raw_bp_{h}", "mean"), net=("net", "mean"),
                                  trig=(f"trig_bp_{h}", "mean"), cost=("cost_strict_bp", "mean"))
    return g[g.k >= MINF[sname]].reset_index()
for no, d, sname, h in [(7, "IBIT_1m_K4", "STK", 5), (8, "IBIT_1m_K4", "STK", 15), (22, "ETHA_1m_K3", "ETH", 5)]:
    e = ev(d, sname, h)
    ss = sorted(e.session.unique()); mid = ss[len(ss) // 2]
    o = {"up": stats(e[e.side == 1], "H"), "down": stats(e[e.side == -1], "H"),
         "raw": stats(e, "raw"), "net_strict": stats(e, "net"), "trig": stats(e, "trig"), "cost_strict_bp": float(e.cost.mean()),
         "first_half": stats(e[e.session < mid], "H"), "second_half": stats(e[e.session >= mid], "H"), "mid": mid,
         "by_month": {m: [int(len(g)), float(g.H.mean())] for m, g in e.groupby(e.session.str[:7])}}
    out[str(no)] = o
    for k in ("up", "down", "raw", "net_strict", "trig", "first_half", "second_half"):
        s = o[k]
        print(no, k, s["n"], s["sessions"], f"avg {s['avg_day']:+.2f} ev {s['avg_event']:+.2f} wo1 {s['wo_best']:+.2f} wo2 {s['wo_top2']:+.2f} share {s['best_share']} t {s['day_t']:+.2f}")
    print(no, "cost", o["cost_strict_bp"], "mid", mid, o["by_month"])
json.dump(out, open("results_expl.json", "w"), indent=1, default=float)
