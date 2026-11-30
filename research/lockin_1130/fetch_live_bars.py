"""LOCKIN-1130: 1-minute SIP closes (Alpaca market data, GET only) for live lots on days without poll marks (10-23..11-05)
whose symbol-day is not in data/cache_hist, plus SPY / QQQ for the whole live window. Scratch only.
Usage: python fetch_live_bars.py LIVE_DIR. Writes LIVE_DIR/bars_pre.parquet, LIVE_DIR/idx_live.parquet.
Educational only - not financial advice."""
import os, sys
from datetime import datetime
import pandas as pd
from mcf.data.alpaca_data import fetch_bars

LIVE = sys.argv[1]; HIST = "/home/user/MCF/data/cache_hist/1Min"
J = pd.read_parquet(f"{LIVE}/journals.parquet")
pre = J[(J.date < "2026-11-06") & J.acct.isin(["primary", "testing", "testing2", "explore1", "livelab"])]
H = set(f[:-8] for f in os.listdir(HIST))
need = sorted(set(pre[(pre.date == "2026-11-05") | ~pre.symbol.isin(H)].symbol))
print("symbols to fetch", len(need), flush=True)
parts = []
for i in range(0, len(need), 100):
    try:
        got = fetch_bars(need[i:i + 100], datetime(2026, 10, 23), datetime(2026, 11, 6), feed="sip")
    except Exception as e:
        print("batch failed", i, type(e).__name__, str(e)[:120], flush=True); continue
    for s, b in got.items():
        x = b[["close", "high", "low"]].copy(); x["symbol"] = s; parts.append(x)
    print(i, len(got), flush=True)
B = pd.concat(parts); B.index.name = "ts"; B.reset_index().to_parquet(f"{LIVE}/bars_pre.parquet", index=False)
I = fetch_bars(["SPY", "QQQ"], datetime(2026, 10, 23), datetime(2026, 11, 28), feed="sip")
pd.concat([b[["close"]].assign(symbol=s) for s, b in I.items()]).rename_axis("ts").reset_index().to_parquet(f"{LIVE}/idx_live.parquet", index=False)
print("done", len(B))
