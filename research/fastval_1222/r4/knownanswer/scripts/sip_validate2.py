"""Diagnostic (not a selection input): SIP as of the moment live actually fetched its quote (recorded qts), and as of
decision + 51 s (the median fetch delay), on a 4,000-row subsample of the validation set. GET only.
Educational only - not financial advice."""
import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
KA = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KA / "scripts")); import ka_lib as K
K.CUR["stats"] = {"own_dropped": 0, "other_family_quote": 0, "sip_fetched": 0, "sip_cached": 0}
R = pd.read_parquet(KA / "data/sip_validation.parquet")
R = R[R.qts.notna()].sample(4000, random_state=20261223).copy()
def gate(bid, ask, ref, stop):
    mid = (bid + ask) / 2; sp = ask - bid
    return (sp / mid * 1e4 > 30) | (sp / np.maximum(np.abs(ref - stop), 1e-9) > 0.25)
out = {}
for name, tt in (("at_qts", [pd.Timestamp(q).tz_convert("America/New_York").floor("s") for q in R.qts]),
                 ("at_t_plus_51s", [(pd.Timestamp(t) + pd.Timedelta(seconds=51)).tz_convert("America/New_York").floor("s") for t in R.t])):
    with ThreadPoolExecutor(16) as ex:
        Q = list(ex.map(lambda a: K.sip_quote(a[0], a[1]), zip(R.sym, tt)))
    b = np.array([q[0] if q else np.nan for q in Q]); a = np.array([q[1] if q else np.nan for q in Q])
    g = gate(b, a, R.ref.values, R.stop.values)
    ok = np.isfinite(b)
    out[name] = {"n": int(ok.sum()), "gate_agree_vs_recorded": float((g[ok] == R.g_rec.values[ok]).mean()),
                 "skip_rate": float(g[ok].mean())}
out["at_decision_second_same_rows"] = {"gate_agree_vs_recorded": float((R.g_sip == R.g_rec).mean()), "skip_rate_recorded": float(R.g_rec.mean())}
json.dump(out, open(KA / "out/sip_validation_diag.json", "w"), indent=1); print(json.dumps(out, indent=1))
