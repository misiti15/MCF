"""STEADY-1201 rules: 5-minute SIP bars (Alpaca market data, GET only, split-adjusted) for 2026-11-05..11-27 for the
2026-11 universe (cache_hist ends 2026-11-04), plus the 2026-10 lookback is already cached. Writes WORK/extra5/<SYM>.parquet.
Educational only - not financial advice."""
import json
import os
import sys
from datetime import datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import WORK  # noqa: E402
from mcf.data.alpaca_data import fetch_bars  # noqa: E402

U = json.load(open(f"{WORK}/universe.json"))
need = sorted(set(U["2026-11"]["stocks"] + U["2026-11"]["etfs"] + ["SPY", "QQQ"]))
os.makedirs(f"{WORK}/extra5", exist_ok=True)
n = 0
for i in range(0, len(need), 50):
    try:
        got = fetch_bars(need[i:i + 50], datetime(2026, 11, 5), datetime(2026, 11, 28), feed="sip", minutes=5)
    except Exception as e:
        print("batch failed", i, type(e).__name__, str(e)[:160], flush=True); continue
    for s, b in got.items():
        b[["open", "high", "low", "close", "volume"]].to_parquet(f"{WORK}/extra5/{s}.parquet"); n += 1
    print(i, len(got), flush=True)
print("saved", n, "of", len(need))
