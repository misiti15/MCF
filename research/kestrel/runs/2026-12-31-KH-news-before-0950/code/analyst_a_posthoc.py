"""Educational only - not financial advice.

KH-10 analyst A, EXPLORATORY POST-HOC row PH-A1 (counted, cannot be a finalist): mover rate by s9 rank band x hl_any,
DEV only (bar study on Live session bars with live-ingested news stamps). Explains why the re-order form (A2) does not add.
Opens only universe10_dev.parquet.
"""
import os
import pandas as pd

SRC = "/home/user/kh10-scratch/universe10_dev.parquet"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "analyst_a")
U = pd.read_parquet(SRC)
assert U.session.max() <= "2026-11-10" and U.session.nunique() == 16
U["band"] = pd.cut(U.s9_rank, [0, 50, 100, 200, 10**6], labels=["1-50", "51-100", "101-200", "201+"])
t = U.groupby(["band", "hl_any"], observed=True).agg(n=("y", "size"), movers=("y", "sum"), sessions=("session", "nunique"))
t["rate_pct"] = 100 * t.movers / t.n
t.to_csv(os.path.join(OUT, "posthoc_rate_by_band.csv"))
print(t.round(2).to_string())
