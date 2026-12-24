"""[added] K3 scan clock, fitted on CAL lags only (no gate). lag = c_account + m_account * place(symbol) [+ b * bar-fetch s]; place = symbol's place in the
A-Z list of the 2026-11-17 bar pack (before every scored session). K3b additionally warps that prediction through other-family anchors of the same poll.
Educational only - not financial advice."""
import json, sys
from bisect import bisect_left
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); from clock import Clock
S = Path(sys.argv[1]); O = Path(__file__).parent
import glob
f = sorted(glob.glob(str(S / "packs_all/*1min-2026-11-17*")))[0]; d = pd.read_parquet(f); print(f, d.columns.tolist(), d.index.names)
syms = sorted(set(d["symbol"] if "symbol" in d else d.index.get_level_values(0))); print("symbols", len(syms))
R = pd.read_parquet(S / "t3_clock/rows.parquet"); C = R[R.split == "CAL"].copy()
P = pd.read_parquet(S / "tables/polls.parquet"); P["k"] = P.day + " " + P.t.str[:8]
ny = P[["account", "day", "k", "ms"]].drop_duplicates(["account", "k"]).copy(); ny["ts"] = pd.to_datetime(ny.k).dt.tz_localize("America/New_York")
ny = ny.sort_values(["account", "ts"]); ny["gap"] = ny.groupby(["account", "day"]).ts.shift(-1).sub(ny.ts).dt.total_seconds()
from importlib import import_module
cal = ny[ny.day.isin(C.day.unique()) & (ny.account != "graveyard")]
print("poll-to-poll s", cal.gap.quantile([.1, .5, .9, .99]).to_dict()); 
hh = cal.ts.dt.hour * 60 + cal.ts.dt.minute; print("polls with gap by band", cal.groupby(pd.cut(hh, [570, 590, 600, 630, 690, 780, 900, 955])).gap.median().to_dict())
C["place"] = [bisect_left(syms, s) / len(syms) for s in C.sym]; C["k"] = C.t.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d %H:%M:%S")
C = C.merge(ny[["account", "k", "ms", "gap"]], on=["account", "k"], how="left")
par = {}
for a, x in C.groupby("account"):
    b, *_ = np.linalg.lstsq(np.column_stack([np.ones(len(x)), x.place]), x.lag, rcond=None); par[a] = [round(float(v), 3) for v in b]
print(par)
json.dump({"par": par}, open(O / "k3.json", "w")); (O / "places.json").write_text(json.dumps(syms, separators=(",", ":")))
C["K3a"] = [max(0, par[a][0] + par[a][1] * p) for a, p in zip(C.account, C.place)]
