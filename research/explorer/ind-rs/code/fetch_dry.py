"""I5 / T3 dry run only: 1-min SIP bars of ONE past session for SPY, QQQ and up to 6 named symbols in ONE Alpaca GET (allowed in market hours: 1 request, < 4,000 bars).
Same file layout as fetch_live.py. usage: fetch_dry.py OUTDIR DATE SYM[,SYM..]     Educational only - not financial advice."""
import os, sys
from pathlib import Path
import pandas as pd, requests
OUT, d, syms = Path(sys.argv[1]), sys.argv[2], sorted(set(sys.argv[3].split(",")) | {"SPY", "QQQ"}); OUT.mkdir(parents=True, exist_ok=True); assert len(syms) <= 8 and d > "2025-02-28" and d < str(pd.Timestamp.now(tz="America/New_York").date())
a = pd.Timestamp(d + " 09:30", tz="America/New_York").tz_convert("UTC"); z = a + pd.Timedelta(minutes=389)
r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=dict(symbols=",".join(syms), timeframe="1Min", start=a.isoformat(), end=z.isoformat(), limit=10000, adjustment="raw", feed="sip"),
                 headers={"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}, timeout=60); r.raise_for_status(); j = r.json(); assert not j.get("next_page_token"), "more than one page"
x = pd.concat([pd.DataFrame(b)[["t", "o", "h", "l", "c", "v"]].assign(symbol=s) for s, b in (j.get("bars") or {}).items()]); x["t"] = pd.to_datetime(x.t, utc=True).dt.tz_convert("America/New_York")
x[["symbol", "t", "o", "h", "l", "c", "v"]].to_parquet(OUT / f"{d}.parquet"); print(d, x.groupby("symbol").size().to_dict(), "1 request")
