"""I1 / T3 Live: daily SIP bars (raw and split-adjusted) for every Live-traded symbol, 2026-08-24..12-24, for the prior-14-day ATR. Alpaca GET only, outside 09:25-16:05 ET.
usage: t3_live_daily.py JOURNALS OUT_DIR     Educational only - not financial advice."""
import glob, os, sqlite3, sys, time
from pathlib import Path
import pandas as pd, requests
now = pd.Timestamp.now(tz="America/New_York"); assert now.dayofweek > 4 or not 560 <= now.hour * 60 + now.minute <= 970, "market hours"
S = sorted(set().union(*[{r[0] for r in sqlite3.connect(f"file:{f}?mode=ro", uri=True).execute("select distinct symbol from trades where run_id in (select id from runs where kind='paper')")} for f in glob.glob(sys.argv[1] + "/*.db")]))
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}; O = Path(sys.argv[2]); print(len(S), "symbols")
for adj in ("raw", "split"):
    out = []
    for i in range(0, len(S), 100):
        tok = None
        while True:
            p = dict(symbols=",".join(S[i:i + 100]), timeframe="1Day", start="2026-08-24", end="2026-12-24", limit=10000, adjustment=adj, feed="sip"); p.update(page_token=tok) if tok else None
            for a in range(6):
                r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=p, headers=H, timeout=60)
                if r.status_code == 200: break
                time.sleep(3 * (a + 1))
            r.raise_for_status(); j = r.json(); time.sleep(.35)
            for s, b in (j.get("bars") or {}).items(): out.append(pd.DataFrame(b)[["t", "o", "h", "l", "c"]].assign(symbol=s))
            tok = j.get("next_page_token")
            if not tok: break
    x = pd.concat(out); x["date"] = pd.to_datetime(x.t, utc=True).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d"); x.drop(columns="t").to_parquet(O / f"daily_{adj}.parquet"); print(adj, len(x), x.symbol.nunique(), x.date.min(), x.date.max(), flush=True)
