"""A3 data: SIP daily bars (split+dividend adjusted) for live-traded symbols (>= 3 trades, price >= $5) + ETFs,
2020-12-01..2024-10-31 and 2025-03-01..2026-12-04 (locked block never requested). Educational only - not financial advice."""
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import idlib as L
T = pd.read_parquet(sys.argv[1]); out = Path(sys.argv[2])
vc = T[T.entry >= 5].symbol.value_counts()
syms = sorted(set(vc[vc >= 3].index) | {"SPY", "QQQ", "IWM", "DIA"})
parts = []
for a, b in [("2020-12-01", "2024-10-31"), ("2025-03-01", "2026-12-04")]:
    chunks = [syms[i:i + 100] for i in range(0, len(syms), 100)]
    parts += L.pmap(lambda c: L.stock_bars(c, a, b, "1Day", adjustment="all"), chunks, 8)
D = pd.concat(parts, ignore_index=True)
D["date"] = D.t.dt.strftime("%Y-%m-%d")
D = D[~D.date.between("2024-11-01", "2025-02-28")]
D.drop(columns="t").to_parquet(out)
print(len(D), D.sym.nunique(), D.date.min(), D.date.max(), L.STATS)
