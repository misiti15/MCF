"""Daily SIP bars (split-adjusted) for ATR14 / gaps; two segments around the locked block. Educational only."""
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import idlib as L, common as C
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
parts = []
for a, b in [("2023-11-01", "2024-10-31"), ("2025-03-01", "2026-12-04")]:
    D = L.stock_bars(C.NAMES, a, b, "1Day", adjustment="split")
    D["seg"] = a[:4]; parts.append(D)
D = pd.concat(parts, ignore_index=True)
D["date"] = D.t.dt.strftime("%Y-%m-%d")
D = D[(D.date < "2024-11-01") | (D.date > "2025-02-28")].drop(columns="t")
D.to_parquet(OUT / "daily.parquet"); print(D.groupby("sym").size().to_string(), L.STATS)
