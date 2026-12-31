"""B22 Analyst 3 - EXPLORATORY, AFTER THE FACT (4 extra cells, counted in configs_tried.md). Source: "10-year bars event study".
X1, X2: is the treated fade larger than the same rule on control names? Gross R, treated minus control, C23 and C29 rules.
X3, X4: the same rule on the 30 control names after LR8 costs (measured spreads), hedged and unhedged, threshold 0.5, exit 15:55.
Educational only - not financial advice."""
import math, numpy as np, pandas as pd
import a3_trades as A

p = A.load(); rows = []
for name, hd in (("C23 rule (hedged)", 1), ("C29 rule (no hedge)", 0)):
    for period in ("FIT", "CONFIRM", "ALL"):
        per = ["FIT", "CONFIRM"] if period == "ALL" else [period]
        t = pd.concat([A.trades(A.universe(p, "stocks", q), 0.5, "1555", hd) for q in per])
        c = pd.concat([A.trades(A.baseline(p, "stocks", q)["control"], 0.5, "1555", hd) for q in per])
        dt, dc = t.groupby("date").gross_R.mean(), c.groupby("date").gross_R.mean(); both = dt.index.intersection(dc.index); d = dt[both] - dc[both]
        se = math.sqrt(A.stats(t, "gross_R")["se_cl"] ** 2 + A.stats(c, "gross_R")["se_cl"] ** 2)
        rows.append(dict(cell="X1" if hd else "X2", what=name + ": treated minus control, gross R", period=period, n=len(t), days=t.date.nunique(), n_ctrl=len(c), days_ctrl=c.date.nunique(),
                         treated=t.gross_R.mean(), control=c.gross_R.mean(), diff=t.gross_R.mean() - c.gross_R.mean(), se_diff=se, t_diff=(t.gross_R.mean() - c.gross_R.mean()) / se,
                         paired_days=len(d), paired_diff=d.mean(), paired_day_t=d.mean() / (d.std(ddof=1) / math.sqrt(len(d)))))
        s = A.stats(c); 
        rows.append(dict(cell="X3" if hd else "X4", what=name + " on the 30 control names, after LR8 cost", period=period, n=s["n"], days=s["days"], gross_bp=c.gross_bp.mean(), cost_bp=c.cost_total_bp.mean(),
                         net_bp=c.net_bp.mean(), avg_R=s["avg"], se_R=s["se_cl"], avg_R_eqday=s["avg_eqday"], day_t=s["day_t"], wo_best_R=s["wo_best"], wo_top2_R=s["wo_top2"], best_share=s["best_share"]))
r = pd.DataFrame(rows).sort_values(["cell", "period"]); r.to_csv(A.OUT + "/a3_explore.csv", index=False, float_format="%.5f")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); print(r.round(3).to_string())
