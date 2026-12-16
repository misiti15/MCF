"""Frame parity on the overlap sessions: the new build (WBT/frames_new, from this round's Alpaca bars) vs the
research/history2y frames for the same dates (as 1204 checked 11-03/11-04). Reports per column the share of rows equal
(abs diff <= 1e-4 x scale, NaN==NaN) on the matched (symbol, date, tod) keys. Usage: python frame_parity.py WBT DATE [DATE...]."""
import sys
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as pads
SP = Path(sys.argv[1]); days = sys.argv[2:]
old = pads.dataset("/home/user/MCF/research/history2y/data/frames/month=2026-12", format="parquet").to_table().to_pandas()
new = pads.dataset(str(SP / "frames_new/month=2026-12"), format="parquet").to_table().to_pandas()
for x in (old, new):
    x["date"] = pd.to_datetime(x["date"]).dt.date.astype(str); x["symbol"] = x["symbol"].astype(str)
old = old[old.date.isin(days)]; new = new[new.date.isin(days)]
k = ["symbol", "date", "tod"]
m = old.merge(new, on=k, suffixes=("_o", "_n"))
print("rows old", len(old), "new", len(new), "matched", len(m), "symbols old", old.symbol.nunique(), "new", new.symbol.nunique())
bad = []
for c in [c for c in old.columns if c not in k and c in new.columns]:
    a = pd.to_numeric(m[c + "_o"], errors="coerce").to_numpy(float); b = pd.to_numeric(m[c + "_n"], errors="coerce").to_numpy(float)
    tol = 1e-4 * np.maximum(1, np.abs(a))
    eq = (np.abs(a - b) <= tol) | (np.isnan(a) & np.isnan(b))
    r = eq.mean() if len(eq) else float("nan")
    if r < 0.9999:
        bad.append((c, round(float(r), 5)))
print("columns", len(old.columns), "not exact (share equal):", bad)
