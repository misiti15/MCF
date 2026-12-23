import sys, os, json
import pandas as pd
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, B); os.chdir(B)
import score_method as SM
bt = pd.read_csv("tools/bt2y_per_setup_factory1218.csv")
nl = pd.read_csv("tools/neverlive_vs_live_factory1218.csv")
res = {}
for lab, col in [("2-year backtest avg R (factory 12-18 rerun, dates <= 10-05)", "bt_avg"), ("2-year backtest avg R at 2x costs", "bt_avg_2xcost"), ("2-year backtest avg R w/o best day", "bt_wo_best")]:
    p = bt[["setup", col]].rename(columns={col: "avg_r"})
    for which in ["calibration", "holdout", "all"]:
        m = SM.score_setup_level(p, which=which); res[f"{lab}/{which}"] = m
        print(lab, which, {k: round(v, 3) if isinstance(v, float) else v for k, v in m.items() if k != "per_setup"})
print("never-live replay covers baseline setups:", sorted(set(nl.iloc[:, 0]) & set(SM.setups_for("all"))))
json.dump(res, open("tools/bt2y_scores.json", "w"), indent=1, default=str)
