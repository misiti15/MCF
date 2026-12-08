"""OV-06 step 2: premarket (04:00-09:30 ET) share volume per symbol-day from Alpaca SIP 30-minute bars (market-data GET
only, keys from the environment, never printed). Sessions 2026-10-29..2026-12-03 only (locked block not touched).
    python premarket.py SYMBOLS.txt OUT.parquet. Educational only - not financial advice."""
import sys
from datetime import datetime
import pandas as pd
sys.path.insert(0, "/home/user/MCF")
from mcf.data.priors import _bars, _client  # noqa: E402
syms = [s.strip() for s in open(sys.argv[1]) if s.strip()]
raw = _bars(_client(), syms, datetime(2026, 10, 29, 8), datetime(2026, 12, 3, 15), 30, "sip")
x = raw.reset_index()
x["ts"] = pd.to_datetime(x.timestamp, utc=True).dt.tz_convert("America/New_York")
x = x[(x.ts.dt.hour >= 4) & ((x.ts.dt.hour * 60 + x.ts.dt.minute) < 570)]
x["day"] = x.ts.dt.strftime("%Y-%m-%d")
x.groupby(["symbol", "day"]).volume.sum().rename("pmv").reset_index().to_parquet(sys.argv[2])
print(len(x), x.symbol.nunique())
