"""VPRIMARY-1130: 1-minute SIP closes (Alpaca market data, GET only) for every lot symbol-day in the scored weeks
(11-02..11-27). Usage: python fetch_bars.py WORK -> WORK/bars.parquet (symbol, date, m, close). Educational only."""
import sys
from datetime import datetime
import pandas as pd
from mcf.data.alpaca_data import fetch_bars

W = sys.argv[1]
J = pd.read_parquet(f"{W}/lots.parquet"); J = J[J.date >= "2026-11-02"]
need = set(zip(J.symbol, J.date)); syms = sorted(J.symbol.unique()); parts = []
for i in range(0, len(syms), 100):
    try:
        got = fetch_bars(syms[i:i + 100], datetime(2026, 11, 2), datetime(2026, 11, 28), feed="sip")
    except Exception as e:
        print("batch failed", i, type(e).__name__, str(e)[:100], flush=True); continue
    for s, b in got.items():
        ts = pd.DatetimeIndex(b.index).tz_convert("America/New_York")
        x = pd.DataFrame({"symbol": s, "date": ts.strftime("%Y-%m-%d"), "m": (ts.hour * 60 + ts.minute).astype("int16"),
                          "close": b.close.to_numpy("float32")})
        x = x[[(s, d) in need for d in x.date.unique() for _ in [0]] and x.date.isin({d for (ss, d) in need if ss == s})]
        parts.append(x)
    print(i, len(got), flush=True)
B = pd.concat(parts, ignore_index=True); B.to_parquet(f"{W}/bars.parquet", index=False)
print("rows", len(B), "symbol-days", B[["symbol", "date"]].drop_duplicates().shape[0], "of", len(need))
