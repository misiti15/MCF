"""T3 step 2: score the CAL sample for every model, pick by the rule, write frozen.json. TEST not touched. Educational only - not financial advice."""
import hashlib, json, sys, time
from pathlib import Path
import numpy as np, pandas as pd
from clock import Clock; from lib import *; from sip import Sip
S = Path(sys.argv[1]); O = Path(__file__).parent
assert not (O / "frozen.json").exists(), "already frozen"
p = json.loads((O / "k1s.json").read_text()); X = pd.read_parquet(S / "t3_clock/cal_models.parquet")
X = X[[c for c in X.columns if not c.startswith("K") and c != "how"]]; X = add_models(X, Clock(params=p))
q = Sip(str(S / "sip")); q.fetch([(a, int(k)) for m in MODELS for a, k in zip(X.sym, X[m])])
X = score_rows(X, q.c); X.to_parquet(S / "t3_clock/cal_scored.parquet"); r = summary(X)
r["anchored"] = summary(X[X.how != "fallback"]); r["fallback_rows"] = summary(X[X.how == "fallback"]); r["age_positive"] = summary(X[X.age_s > 0])
A = {m: 100 * X[m + "_ok"].mean() for m in ("K0", "K1", "K2")}; best = max(A.values()); choice = next(m for m in ("K0", "K1", "K2") if A[m] >= best - 0.3)
r["daily"] = {d: {m: round(100 * g[m + "_ok"].mean(), 1) for m in MODELS} for d, g in X.groupby("day")}
json.dump(r, open(O / "cal.json", "w"), indent=1)
sha = lambda f: hashlib.sha256((O / f).read_bytes()).hexdigest()
fr = {"choice": choice, "rule": "simplest within 0.3 pt of the best pooled CAL gate agreement among K0/K1/K2", "K1_lag_s": p["K1_lag_s"], "s_gap_s": p["s_gap_s"], "cal_agree": {k: round(v, 3) for k, v in A.items()},
      "added_not_eligible": {m: round(100 * X[m + "_ok"].mean(), 3) for m in ("K3a", "K3b")}, "K3": json.loads((O / "k3.json").read_text())["par"], "frozen_at": pd.Timestamp.now(tz="America/New_York").isoformat(),
      "cal_rows": len(X), "sha256": {f: sha(f) for f in ("clock.py", "lib.py", "sip.py", "ka_root.py", "prep.py", "fit_cal.py", "scan.py", "freeze.py", "score_test.py", "anchors.parquet", "order.json", "places.json", "k3.json")},
      "note": "Not committed to git by this agent (it may not commit). TEST scored after this file was written. Educational only - not financial advice."}
json.dump(fr, open(O / "frozen.json", "w"), indent=1); print(json.dumps(r, indent=1)); print({k: v for k, v in fr.items() if k != "sha256"})
