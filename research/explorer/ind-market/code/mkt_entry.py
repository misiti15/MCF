"""I11 / T3: the market readings at a setup's entry, from the SAME code as the pack (build.py dense() + market_minute(), PREREG "The 16 readings").
grid(B1, days) -> ({reading: (n_days, 390)}, days): the 13 market-wide readings minute by minute on the given sessions, built from the 1-min bars of Hunch's 200 names
(SPY, QQQ, IWM legs; the 200 names for the Compass breadth vote). A reading "at minute k" uses only 1-min bars that START at or before minute k (closed by 09:31 + k).
minute_at(sig_ns, date) -> k = the last 1-min bar COMPLETE at the signal time (its minute had ended), -1 if none.   Nothing here reads an outcome.
Educational only - not financial advice."""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd
READ = ["mk_spy950", "mk_w60v", "mk_qqq950", "mk_qmS950", "mk_bkt_held", "mk_c30"]; PRIM = READ[:2]      # x = side x reading; x1, x2 primary (PREREG T3)
NY = "America/New_York"; _B = {}


def build_mod(b1):
    """import build.py (it reads its bars folder from argv) without running a build"""
    if "m" not in _B:
        a = sys.argv; sys.argv = ["build.py", str(b1), "/nonexistent"]; sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/mcf-code"))
        import build as B; sys.argv = a; _B["m"] = B
    return _B["m"]
def grid(b1, days, step=25):
    B = build_mod(b1); assert min(days) > "2025-02-28", "locked block"; out = {}
    for i in range(0, len(days), step):
        d = days[i:i + step]; m1 = B.load(d); assert all(s in m1 for s in B.IDX), "SPY, QQQ, IWM needed"; mm = B.market_minute(B.dense(m1, d))
        for k in READ + ["x_c_spy", "x_p950_spy"]: out.setdefault(k, []).append(mm[k])
        out.setdefault("n_names", []).append(np.full(len(d), len(m1)))
    return {k: np.concatenate(v) for k, v in out.items()}, list(days)
def minute_at(sig_ns, date):
    """sig_ns: datetime64[ns] UTC-naive; minute index of the last complete 1-min bar (0 = the 09:30 bar), -1 before 09:31:00"""
    d0 = pd.Timestamp(date + " 09:30", tz=NY).tz_convert("UTC").tz_localize(None).to_datetime64(); return (np.floor((np.asarray(sig_ns, "datetime64[ns]") - d0) / np.timedelta64(60, "s")) - 1).astype(int)
def at(G, di, date, k):
    """readings of session `date` at minute indices k (NaN outside 0..389 or when the session is not in the grid)"""
    k = np.asarray(k); ok = (k >= 0) & (k < 390) & (date in di); i = di.get(date, 0); return {r: np.where(ok, G[r][i, np.clip(k, 0, 389)], np.nan) for r in READ}
