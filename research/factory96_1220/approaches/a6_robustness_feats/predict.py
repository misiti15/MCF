"""A6 backtest-robustness vetting score (frozen 2026-12-20, fit on TRAIN only). Educational only - not financial advice.
Inputs: shared/features.csv (setup, side, group) + rob_feats.csv (built by build_rob.py from the factory_1218 2-year
backtest trade lists, data <= 2026-10-05, locked block never present). Uses 0 live sessions.
Score ROB = mean percentile rank of (backtest avg R w/o top-2 days, day-block bootstrap 10th pct of avg R,
same-group sibling plateau of w/o-top-2). Only shorts get a slope (no signal for longs in TRAIN CV)."""
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
SH = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/f96/shared"
F = pd.read_csv(os.path.join(SH, "features.csv"))[["setup", "side", "group"]]
R = pd.read_csv(os.path.join(HERE, "rob_feats.csv"))[["setup", "rb_wo2", "rb_boot10"]].merge(F, on="setup", how="left")
s = R.groupby("group").rb_wo2.transform("sum"); c = R.groupby("group").rb_wo2.transform("count")
R["fam"] = ((s - R.rb_wo2) / (c - 1)).where(c > 1)
R["rob"] = (R.rb_wo2.rank(pct=True) + R.rb_boot10.rank(pct=True) + R.fam.rank(pct=True).fillna(0.5)) / 3
D = F.merge(R[["setup", "rob"]], on="setup", how="left")
# frozen TRAIN calibration (fit.py): side means of first-<=30-day avg R; shorts slope 0.493 halved for shrinkage
BASE = {"short": -0.165, "long": -0.159}; PG = {"short": (-1.979, 0.236), "long": (-3.327, 0.116)}
pa, pg = [], []
for r in D.itertuples():
    b = BASE.get(r.side, -0.16); a, k = PG.get(r.side, (-2.5, 0.0))
    if pd.isna(r.rob):
        pa.append(b); pg.append(1 / (1 + np.exp(-a))); continue
    x = r.rob - 0.5
    pa.append(b + (0.2465 * x if r.side == "short" else 0.0)); pg.append(1 / (1 + np.exp(-(a + k * x))))
D["pred_avg_r"] = np.round(pa, 4); D["p_good"] = np.round(pg, 4)
D["pred_label"] = np.where(D.p_good >= 0.5, "GOOD", np.where(D.pred_avg_r > -0.06, "MIXED", "BAD"))
D["uses_live_sessions"] = 0
D[["setup", "p_good", "pred_label", "pred_avg_r", "uses_live_sessions", "rob"]].to_csv(os.path.join(HERE, "predictions.csv"), index=False)
print(len(D), D.pred_label.value_counts().to_dict())
