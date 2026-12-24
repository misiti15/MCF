"""CAL: what fills the time between two consecutive quoted decisions of one poll; and scan time by account / session. Educational only - not financial advice."""
import json, sys
from bisect import bisect_left
from pathlib import Path
import numpy as np, pandas as pd
S = Path(sys.argv[1]); R = pd.read_parquet(S / "t3_clock/rows.parquet"); C = R[R.split == "CAL"].sort_values("row").copy(); pl = json.load(open("places.json"))
C["p"] = [bisect_left(pl, s) for s in C.sym]; g = C.groupby(["account", "t"]); C["gap"] = g.fetch.diff().dt.total_seconds(); C["dp"] = g.p.diff(); C["ps"] = g.status.shift()
D = C[C.gap.notna() & (C.dp >= 0) & C.ps.isin(["submitted", "skipped"])]; s = (D.ps == "submitted").astype(float)
b, *_ = np.linalg.lstsq(np.column_stack([np.ones(len(D)), D.dp, s]), D.gap, rcond=None); res = D.gap - np.column_stack([np.ones(len(D)), D.dp, s]) @ b
same = D[(D.dp == 0) & s.astype(bool)].gap
out = {"pairs": len(D), "gap_model": {"const_s": round(b[0], 3), "s_per_1000_symbols": round(1000 * b[1], 2), "extra_after_submitted_s": round(b[2], 3), "R2": round(1 - res.var() / D.gap.var(), 3)},
       "order_cost_same_symbol_s": {"n": len(same), "median": round(same.median(), 2), "p90": round(same.quantile(.9), 2), "p99": round(same.quantile(.99), 2)}}
o = json.load(open("order.json"))["order"]; F = []
for (a, d), x in C.groupby(["account", "day"]):
    if len(x) < 30: continue
    m, c = np.polyfit(x.p / len(pl), x.lag, 1); F.append((a, d, len(o[f"{a}|{d}"]), m, c))
F = pd.DataFrame(F, columns=["account", "day", "n_setups", "scan_s", "start_s"])
out["per_session"] = {"n": len(F), "full_scan_s_q10_50_90": F.scan_s.quantile([.1, .5, .9]).round(1).tolist(), "start_s_median": round(F.start_s.median(), 1), "corr_scan_vs_enabled_setups": round(F.scan_s.corr(F.n_setups), 2), "n_setups_median": float(F.n_setups.median())}
h = C.t.dt.tz_convert("America/New_York"); C["band"] = pd.cut(h.dt.hour * 60 + h.dt.minute, [570, 600, 660, 780, 900, 960]).astype(str)
out["scan_s_by_time"] = {k: round(float(np.polyfit(x.p / len(pl), x.lag, 1)[0]), 1) for k, x in C.groupby("band")}
json.dump(out, open("loopcost_cal.json", "w"), indent=1); print(json.dumps(out, indent=1))
