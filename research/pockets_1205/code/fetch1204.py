"""GET-only: 1-min bars for 2026-12-04 for symbols traded that day + SPY + sector ETFs. Educational only."""
import os, requests, pandas as pd
T = pd.read_parquet("/tmp/claude-0/s/804116598332/scratchpad/pk/out/live_trades.parquet")
syms = sorted(set(T[T.date == "2026-12-04"].symbol) | {"SPY","XLK","XLY","XLC","XLV","XLF","XLP","XLE","XLI","XLB","XLU","XLRE"})
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
feed = os.environ.get("ALPACA_DATA_FEED", "sip")
out = {}
for i in range(0, len(syms), 50):
    ch = syms[i:i+50]; tok = None
    while True:
        p = dict(symbols=",".join(ch), timeframe="1Min", start="2026-12-04T14:30:00Z", end="2026-12-04T21:00:00Z", limit=10000, feed=feed, adjustment="raw")
        if tok: p["page_token"] = tok
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=p, headers=H, timeout=60); r.raise_for_status(); j = r.json()
        for s, bars in (j.get("bars") or {}).items(): out.setdefault(s, []).extend(bars)
        tok = j.get("next_page_token")
        if not tok: break
for s, b in out.items():
    d = pd.DataFrame(b); d.index = pd.to_datetime(d.t).dt.tz_convert("America/New_York"); d.index.name=None
    d = d.rename(columns=dict(o="open", h="high", l="low", c="close", v="volume"))[["open","high","low","close","volume"]].astype(float)
    d.to_parquet(f"/tmp/claude-0/s/804116598332/scratchpad/pk/b1204/{s}.parquet")
print(len(syms), len(out))
