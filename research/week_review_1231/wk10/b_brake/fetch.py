"""WK-10 B step 2: Alpaca bars (GET only, keys from env, never printed) for the pool names + SPY: daily bars and the
09:30-09:49 1-minute window of every session 2026-10-15..2026-12-30 -> the MOVEHUNT K6 raw inputs per symbol-day.
Usage: python fetch.py <out_dir>   (reads <out_dir>/pool.csv). Educational only - not financial advice."""
import os, sys, time
import pandas as pd, requests
OUT = sys.argv[1]
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
FEED = os.environ.get("ALPACA_DATA_FEED", "sip"); URL = "https://data.alpaca.markets/v2/stocks/bars"
syms = sorted(set(pd.read_csv(f"{OUT}/pool.csv").symbol) | {"SPY"})


def get(symbols, start, end, tf):
    out, tok = [], None
    while True:
        p = {"symbols": ",".join(symbols), "timeframe": tf, "start": start, "end": end, "feed": FEED, "adjustment": "split", "limit": 10000}
        if tok:
            p["page_token"] = tok
        for a in range(6):
            r = requests.get(URL, headers=H, params=p, timeout=60)
            if r.status_code == 200:
                break
            time.sleep(2 + 3 * a)
        r.raise_for_status(); j = r.json()
        for s, bs in (j.get("bars") or {}).items():
            for b in bs:
                out.append((s, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"]))
        tok = j.get("next_page_token")
        if not tok:
            return out


D = []
for i in range(0, len(syms), 100):
    D += get(syms[i:i + 100], "2026-09-01", "2026-12-31", "1Day")
D = pd.DataFrame(D, columns=["symbol", "t", "o", "h", "l", "c", "v"]); D["date"] = D.t.str[:10]
D.to_parquet(f"{OUT}/alp_daily.parquet", index=False)
days = sorted(D[D.symbol == "SPY"].date.unique()); days = [d for d in days if "2026-10-15" <= d <= "2026-12-30"]
print("daily", len(D), "sessions", len(days), flush=True)
M = []
for d in days:
    off = pd.Timestamp(d + " 09:30", tz="America/New_York")
    s, e = off.isoformat(), (off + pd.Timedelta(minutes=19, seconds=59)).isoformat()
    n0 = len(M)
    for i in range(0, len(syms), 450):
        M += get(syms[i:i + 450], s, e, "1Min")
    print(d, len(M) - n0, flush=True)
M = pd.DataFrame(M, columns=["symbol", "t", "o", "h", "l", "c", "v"])
M.to_parquet(f"{OUT}/alp_min20.parquet", index=False); print("minute", len(M))
