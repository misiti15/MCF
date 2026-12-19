"""GET-only Alpaca fetch: SPY/QQQ 1-min (split adj, SIP) for 2016-01-01..2020-09-30 and 2026-12-04..2026-12-18,
plus daily bars (split and all) 2015-12..2026-12-18 for dividend factors. Locked block never requested."""
import os, sys, time, requests, pandas as pd
OUT = sys.argv[1]
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
URL = "https://data.alpaca.markets/v2/stocks/bars"
def get(sym, tf, start, end, adj):
    rows, tok = [], None
    while True:
        p = {"symbols": sym, "timeframe": tf, "start": start, "end": end, "feed": "sip", "adjustment": adj, "limit": 10000}
        if tok: p["page_token"] = tok
        for k in range(5):
            r = requests.get(URL, headers=H, params=p, timeout=60)
            if r.status_code == 200: break
            time.sleep(3 * (k + 1))
        r.raise_for_status(); j = r.json()
        rows += (j.get("bars") or {}).get(sym, [])
        tok = j.get("next_page_token")
        if not tok: break
    df = pd.DataFrame(rows)
    df["t"] = pd.to_datetime(df["t"], utc=True).dt.tz_convert("America/New_York")
    return df.set_index("t").rename(columns={"o": "open", "h": "high", "l": "low", "c": "close", "v": "volume"})[["open","high","low","close","volume"]]
for s in ["SPY", "QQQ"]:
    parts = []
    for a, b in [("2016-01-01", "2020-09-30T23:59:59Z"), ("2026-12-04", "2026-12-18T23:59:59Z")]:
        d = get(s, "1Min", a, b, "split"); m = d.index.hour * 60 + d.index.minute
        parts.append(d[(m >= 570) & (m < 960)])
    m1 = pd.concat(parts); assert not ((m1.index >= "2024-11-01") & (m1.index < "2025-03-01")).any()
    m1.to_parquet(f"{OUT}/{s}_1m_extra.parquet"); print(s, len(m1), m1.index.min(), m1.index.max())
    for adj in ["split", "all"]:
        d = get(s, "1Day", "2015-12-01", "2026-12-18T23:59:59Z", adj)
        d.to_parquet(f"{OUT}/{s}_1d_{adj}.parquet")
