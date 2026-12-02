"""Fetch 1-minute SIP bars 2026-11-05..2026-11-27 for the universe (cache_hist ends 2026-11-04), via mcf's Alpaca data
client (GET market-data only; keys from the environment, never written). Usage: python fetch_extra.py universe.json OUT.parquet
Educational only - not financial advice."""
import json, os, sys
from datetime import datetime, timezone
import pandas as pd
sys.path.insert(0, os.getcwd())
from mcf.data.alpaca_data import fetch_bars, _client

syms = json.load(open(sys.argv[1]))["symbols"]
cl = _client(); parts = []
for i in range(0, len(syms), 40):
    got = fetch_bars(syms[i:i + 40], datetime(2026, 11, 5, tzinfo=timezone.utc), datetime(2026, 11, 28, 6, tzinfo=timezone.utc),
                     feed=os.environ.get("ALPACA_DATA_FEED", "sip"), client=cl)
    for s, df in got.items():
        d = df[["open", "high", "low", "close", "volume"]].copy(); d["sym"] = s; parts.append(d)
    print(i, len(got), flush=True)
out = pd.concat(parts)
out.index = pd.DatetimeIndex(out.index).tz_convert("America/New_York"); out.index.name = "ts"
out.to_parquet(sys.argv[2])
print(out.shape, out.index.min(), out.index.max(), out.sym.nunique())
