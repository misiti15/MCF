"""ROUND 8 FIT exploration (FIT only): every grid cell (book8.grid) under the normal fill rule, with the pessimistic
rule and diagnostics alongside. Writes out/explore_fit.csv and out/diag_fit.json. Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import r8lib as L
import book8 as B

sim, days = B.load("FIT")
rows = []
for g in B.grid():
    T = L.trades_from(sim, g, "N"); TP = L.trades_from(sim, g, "P")
    s = L.dstats(T, days); sp = L.dstats(TP, days)
    d = B.diag(T)
    rows.append({"cfg": B.cname(g), **g, **{k: s.get(k) for k in ("n", "r", "t", "green_days", "green_weeks", "pos_months", "tpd", "up", "down", "flat", "best_share")},
                 **{f"d_{k}": v for k, v in d.items()}, "P_r": sp.get("r"), "P_t": sp.get("t"), "P_fill": float(TP.filled.mean()) if len(TP) else np.nan,
                 "R_adj_t": L.dstats(T, days, "R_adj").get("t")})
X = pd.DataFrame(rows)
X.to_csv(L.HERE / "out/explore_fit.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
print(X[["cfg", "n", "r", "t", "green_days", "green_weeks", "d_fill_rate", "d_gross", "d_spread_capt", "d_cost", "d_net_bps", "d_R_adj", "P_r", "P_fill", "d_mkt_gross_filled", "d_mkt_gross_unfilled"]].round(3).to_string())
json.dump({"cells": len(X)}, open(L.HERE / "out/fit_counts.json", "w"))
