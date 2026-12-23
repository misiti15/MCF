import sys, os, json
import pandas as pd
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, B); os.chdir(B)
import diag
out = {}
for tool, pred, sig, cov in [("Session replay (as-traded, calibrated)", "tools/replay_aslive_pred.parquet", "tools/replay_aslive_signals.parquet", "tools/replay_aslive_cover.csv"),
                             ("Shadow (of_live, fills B)", "tools/shadow_pred.parquet", "tools/shadow_signals.parquet", "tools/shadow_cover.csv")]:
    tab, part, D = diag.diagnose(pd.read_parquet(pred), pd.read_parquet(sig), pd.read_csv(cov), which="calibration")
    print("=====", tool); print(tab.sort_values("n", ascending=False).round(3).to_string(index=False)); print(json.dumps(part, indent=1, default=str))
    out[tool] = {"causes": tab.round(4).to_dict("records"), "matched_gap": part}
json.dump(out, open("tools/mismatch_causes_calibration.json", "w"), indent=1, default=str)
