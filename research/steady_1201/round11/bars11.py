"""ROUND 11 (cost audit) step 3: SIP bars for the audited fills (Alpaca market-data GET via mcf.data.priors._bars).
 daily bars 2026-08-01..2026-12-01 (ADV, ATR, relative volume); 1-min bars of every traded symbol-day 09:30-16:00.
Usage: python bars11.py DATADIR TRADES_PARQUET (columns symbol, date).  Educational only - not financial advice."""
import os, sys
from datetime import datetime
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/../../..")
from mcf.data.priors import _bars, _client  # noqa: E402

D, TP = sys.argv[1], sys.argv[2]
t = pd.read_parquet(TP)[["symbol", "date"]].drop_duplicates()
assert t.date.min() >= "2026-08-01"
dc = _client()
syms = sorted(t.symbol.unique())
day = _bars(dc, syms, datetime.fromisoformat("2026-08-01T00:00:00+00:00"), datetime.fromisoformat("2026-12-02T00:00:00+00:00"), None, "sip")
day.reset_index().to_parquet(f"{D}/daily.parquet")
out = []
for d, g in t.groupby("date"):
    a = datetime.fromisoformat(d + "T13:25:00+00:00"); b = datetime.fromisoformat(d + "T21:01:00+00:00")
    raw = _bars(dc, sorted(g.symbol.unique()), a, b, 1, "sip")
    if not raw.empty:
        out.append(raw.reset_index())
    print(d, len(g), flush=True)
pd.concat(out).to_parquet(f"{D}/min1.parquet")
