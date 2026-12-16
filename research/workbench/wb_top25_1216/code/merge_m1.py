"""One 1-minute cache for the walk (WBT/m1/<SYM>.parquet): the 2-year pass (WBT/m1b: 2024-09-30..10-31 and
2025-03-01..2026-07-31, raw-hit symbol-days only) + the recent pass (WBT/m1a: 2026-08-01..2026-12-16, every lab symbol,
every session). Sources are removed per symbol once merged (disk). Locked block asserted absent.
Usage: python merge_m1.py WBT. Educational only - not financial advice."""
import sys
from pathlib import Path
import pandas as pd
SP = Path(sys.argv[1]); A, Bd, O = SP / "m1a", SP / "m1b", SP / "m1"
O.mkdir(exist_ok=True)
syms = sorted({p.stem for p in A.glob("*.parquet")} | {p.stem for p in Bd.glob("*.parquet")})
n = 0
for s in syms:
    parts = [pd.read_parquet(d / f"{s}.parquet") for d in (Bd, A) if (d / f"{s}.parquet").exists()]
    b = pd.concat(parts).sort_index()
    b = b[~b.index.duplicated()]
    d = pd.Series(b.index.date.astype(str))
    assert not ((d >= "2024-11-01") & (d <= "2025-02-28")).any(), s
    b.to_parquet(O / f"{s}.parquet", compression="zstd")
    for dd in (Bd, A):
        (dd / f"{s}.parquet").unlink(missing_ok=True)
    n += 1
print("merged", n)
