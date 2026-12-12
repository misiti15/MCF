"""GET-only Alpaca SIP bars for the diagnosis context: daily bars (split-adjusted) of every traded symbol 2026-08-01..12-11
and SPY 1-minute bars 2026-10-01..12-11. Keys from env, never logged. Usage: python fetch_ctx.py lots.parquet OUTDIR
Educational only - not financial advice."""
import os, sys, time
from pathlib import Path
import pandas as pd, requests
lots, out = pd.read_parquet(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
s = requests.Session()
s.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
U = "https://data.alpaca.markets/v2/stocks/bars"


def get(prm):
    rows, prm = [], dict(prm, limit=10000, feed="sip", adjustment="split")
    while True:
        for i in range(5):
            r = s.get(U, params=prm, timeout=60)
            if r.status_code == 200:
                break
            time.sleep(2 + 3 * i)
        r.raise_for_status(); j = r.json()
        for sym, bars in (j.get("bars") or {}).items():
            rows += [(sym, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in bars]
        if not j.get("next_page_token"):
            return pd.DataFrame(rows, columns=["symbol", "t", "o", "h", "l", "c", "v"])
        prm["page_token"] = j["next_page_token"]


syms = sorted(set(lots.symbol) | {"SPY"})
d = pd.concat([get({"symbols": ",".join(syms[i:i + 100]), "timeframe": "1Day", "start": "2026-08-01", "end": "2026-12-12"})
               for i in range(0, len(syms), 100)], ignore_index=True)
d.to_parquet(out / "daily.parquet"); print("daily", len(d), d.symbol.nunique())
m = get({"symbols": "SPY", "timeframe": "1Min", "start": "2026-10-01", "end": "2026-12-12"})
m.to_parquet(out / "spy_1m.parquet"); print("spy 1m", len(m))
