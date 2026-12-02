"""GET-only Alpaca 1-minute SIP bars for 2026-11-05..2026-11-27 (CHECK tail the caches lack) for the hedge ETFs and the
Oct/Nov 2026 universe names. Never requests the locked block. Educational only - not financial advice."""
import sys, os
from datetime import datetime
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ncommon as N
from mcf.data.alpaca_data import fetch_bars
U = pd.read_parquet(N.ND + "/univ.parquet")
syms = sorted(set(N.HEDGES) | set(U[U.month >= "2026-10"].sym))
parts = []
for i in range(0, len(syms), 20):
    got = fetch_bars(syms[i:i + 20], datetime(2026, 11, 5), datetime(2026, 11, 28), feed="sip")
    parts += [b[["open", "high", "low", "close", "volume"]].assign(symbol=s) for s, b in got.items() if len(b)]
    print(i, flush=True)
pd.concat(parts).rename_axis("ts").reset_index().to_parquet(N.ND + "/etf_tail.parquet", index=False)
print(len(syms))
