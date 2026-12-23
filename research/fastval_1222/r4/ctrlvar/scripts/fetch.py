"""CTRLVAR factor data fetch (Alpaca market data, GET only). Educational only - not financial advice.
Ranges skip the locked block 2024-11-01..2025-02-28 entirely."""
import os, sys, time, json, requests, pandas as pd
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
FEED = os.environ.get("ALPACA_DATA_FEED", "sip")
RANGES = [("2024-01-02", "2024-10-31"), ("2025-03-03", "2026-12-21")]
URL = "https://data.alpaca.markets/v2/stocks/bars"
def get(symbols, tf, start, end):
    out = []; tok = None
    while True:
        p = {"symbols": ",".join(symbols), "timeframe": tf, "start": start + "T00:00:00Z", "end": end + "T23:59:59Z",
             "limit": 10000, "adjustment": "split", "feed": FEED}
        if tok: p["page_token"] = tok
        for a in range(5):
            r = requests.get(URL, headers=H, params=p, timeout=60)
            if r.status_code == 200: break
            time.sleep(2 + 3 * a)
        r.raise_for_status(); j = r.json()
        for s, bars in (j.get("bars") or {}).items():
            for b in bars: b["symbol"] = s; out.append(b)
        tok = j.get("next_page_token")
        if not tok: return out
L = pd.read_parquet(W + "/../../baseline/_all_live.parquet", columns=["symbol"])
top = L.symbol.value_counts().index[:800].tolist()
ETF = ["SPY", "QQQ", "IWM", "XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC"]
syms = list(dict.fromkeys(ETF + top))
rows = []
for a, b in RANGES:
    for i in range(0, len(syms), 100):
        rows += get(syms[i:i + 100], "1Day", a, b)
    print("daily", a, len(rows), flush=True)
D = pd.DataFrame(rows); D.to_parquet(W + "/data/daily.parquet")
rows = []
for a, b in RANGES:
    rows += get(["SPY"], "5Min", a, b)
pd.DataFrame(rows).to_parquet(W + "/data/spy5.parquet")
print("done", len(D), len(rows))
