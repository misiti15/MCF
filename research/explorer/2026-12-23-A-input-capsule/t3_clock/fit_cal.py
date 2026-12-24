"""T3 step 1: fit K1 and s on CAL, draw the CAL sample (seed 20261223), fetch, score CAL. Never touches TEST rows' quotes or gates."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from clock import Clock; from lib import *; from sip import Sip
S = Path(sys.argv[1]); O = Path(__file__).parent
R = pd.read_parquet(S / "t3_clock/rows.parquet"); C = R[R.split == "CAL"]
k1 = float(C.lag.median())
g = C.sort_values("row").groupby(["account", "t"]).fetch.diff().dt.total_seconds().dropna()   # recorded order
s = float(g.median()); p = {"K1_lag_s": round(k1, 3), "s_gap_s": round(s, 3)}
print("K1", k1, "s", s, "gaps", len(g), "neg gaps", round((g < -1).mean(), 4), g.quantile([.1, .25, .75, .9]).to_dict())
rng = np.random.default_rng(20261223); idx = []
for _, x in C.groupby(["account", "day"], sort=True): idx += list(rng.choice(x.index.values, size=min(120, len(x)), replace=False))
X = C.loc[sorted(idx)]; print("CAL sample", len(X), "account-sessions", C.groupby(["account", "day"]).ngroups)
X = add_models(X, Clock(params=p)); X.to_parquet(S / "t3_clock/cal_models.parquet"); print(X.how.value_counts(normalize=True).round(3).to_dict())
q = Sip(str(S / "sip")); q.fetch([(a, int(k)) for m in MODELS for a, k in zip(X.sym, X[m])])
X = score_rows(X, q.c); X.to_parquet(S / "t3_clock/cal_scored.parquet")
json.dump({"params": p, "cal": summary(X)}, open(O / "cal.json", "w"), indent=1); print(json.dumps(summary(X), indent=1))
