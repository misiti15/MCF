"""Pull SPY + QQQ SIP 5-minute bars (raw prices), 2016-01..2026-12-23, one symbol per process, one request per ~3.4 s
(< 20 a minute each, < 40 together; ~500 requests in all). Usage: fetch.py SYM.
The locked block 2024-11-01..2025-02-28 is never requested. GET only; keys from env. Educational only - not financial advice."""
import os, sys, time, requests, pandas as pd
OUT = os.environ["B11_DATA"]
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
PER = [(f"{y}-01-01", f"{y}-12-31") for y in range(2016, 2024)] + [("2024-01-01", "2024-10-31"), ("2025-03-01", "2025-12-31"), ("2026-01-01", "2026-12-23")]
N = 0
def get(sym, a, b):
    global N; rows, tok = [], None
    while True:
        p = dict(timeframe="5Min", start=a + "T00:00:00-05:00", end=b + "T23:59:00-05:00", limit=10000, feed="sip", adjustment="raw")
        if tok: p["page_token"] = tok
        for k in range(5):
            time.sleep(3.2 * (1 + k)); N += 1
            r = requests.get(f"https://data.alpaca.markets/v2/stocks/{sym}/bars", headers=H, params=p, timeout=60)
            if r.status_code == 200: break
        else: raise RuntimeError((sym, a, r.status_code))
        j = r.json(); rows += j.get("bars") or []; tok = j.get("next_page_token")
        if not tok: return pd.DataFrame(rows)
sym = sys.argv[1]
for a, b in PER:
    f = f"{OUT}/{sym}_{a[:7]}.parquet"
    if os.path.exists(f): continue
    d = get(sym, a, b); t = pd.to_datetime(d.t, utc=True).dt.tz_convert("America/New_York")
    d["m"] = t.dt.hour * 60 + t.dt.minute; d["date"] = t.dt.strftime("%Y-%m-%d"); d = d[(d.m >= 570) & (d.m < 960)]
    assert not ((d.date >= "2024-11-01") & (d.date <= "2025-02-28")).any()
    d[["date", "m", "o", "h", "l", "c", "v", "vw"]].to_parquet(f); print(sym, a, len(d), d.date.nunique(), "requests", N, flush=True)
print("DONE", N)
