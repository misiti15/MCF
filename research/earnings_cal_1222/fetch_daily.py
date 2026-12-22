"""earnings_cal_1222: daily bars (Alpaca SIP 1Day, split-adjusted, GET only) for the whole MCF universe, 2026-03-01..2026-12-21,
used only to pick each earnings cluster's reaction session by its volume spike (build_calendar.py) and for validate.py.
~100 multi-symbol requests; run after 16:05 ET. Keys from env, never printed.
    python research/earnings_cal_1222/fetch_daily.py <universe.csv> <out.parquet>
Educational only - not financial advice."""
import os
import sys
import time

import pandas as pd
import requests

URL = "https://data.alpaca.markets/v2/stocks/bars"
syms = sorted(set(pd.read_csv(sys.argv[1]).symbol.dropna().astype(str)))
s = requests.Session()
s.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
rows, nreq = [], 0
for k in range(0, len(syms), 100):
    p = {"symbols": ",".join(syms[k:k + 100]), "timeframe": "1Day", "start": "2026-03-01T00:00:00Z",
         "end": "2026-12-22T00:00:00Z", "feed": "sip", "adjustment": "split", "limit": 10000}
    while True:
        r = s.get(URL, params=p, timeout=60); nreq += 1
        if r.status_code == 429:
            time.sleep(20); continue
        r.raise_for_status(); j = r.json()
        for sym, bars in (j.get("bars") or {}).items():
            rows += [(sym, b["t"][:10], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in bars]
        time.sleep(0.4)
        if not j.get("next_page_token"):
            break
        p["page_token"] = j["next_page_token"]
D = pd.DataFrame(rows, columns=["symbol", "date", "open", "high", "low", "close", "volume"])
D.to_parquet(sys.argv[2], index=False)
print(f"{len(D)} bars, {D.symbol.nunique()} symbols, {nreq} requests")
