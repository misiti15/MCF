"""Lag error in seconds on CAL (all rows; no quotes, no gate). Educational only - not financial advice."""
import json, sys
from pathlib import Path
import pandas as pd
from clock import Clock; from lib import *
S = Path(sys.argv[1]); R = pd.read_parquet(S / "t3_clock/rows.parquet"); C = R[R.split == "CAL"]
X = add_models(C, Clock(params=json.load(open("k1s.json")))); out = {}
print(X.how.value_counts(normalize=True).round(3).to_dict())
for m, l in (("K0", 0), ("K1", 54.05), ("K2", X.K2_lag), ("K3a", X.K3a_lag), ("K3b", X.K3b_lag)):
    e = (l - X.lag).abs(); out[m] = {"median_abs_s": round(e.median(), 1), "mean_abs_s": round(e.mean(), 1), "within_5s": round((e <= 5).mean(), 3), "median_abs_anchored": round(e[X.how != "fallback"].median(), 1), "median_abs_fallback": round(e[X.how == "fallback"].median(), 1)}
json.dump(out, open("lag_error_cal.json", "w"), indent=1); print(json.dumps(out, indent=1))
