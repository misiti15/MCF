"""Live trades (journal run kind 'paper') -> 1-min SIP bars 09:30 .. 16:00 for every traded symbol-day. Alpaca GET only.
usage: fetch_live.py JOURNAL_DIR OUTDIR"""
import glob, os, sqlite3, sys, time, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd, requests
J, OUT = sys.argv[1], Path(sys.argv[2]); OUT.mkdir(exist_ok=True)
now = pd.Timestamp.now(tz="America/New_York")
assert now.dayofweek > 4 or not (565 <= now.hour * 60 + now.minute <= 965), "market hours"
sd = pd.concat([pd.read_sql("select distinct symbol,date from trades where run_id in (select id from runs where kind='paper')", sqlite3.connect(f)) for f in glob.glob(J + "/*.db") + glob.glob(J + "/graveyard/*.db")]).drop_duplicates()
sd = pd.concat([sd, pd.DataFrame([(s, d) for d in sd.date.unique() for s in ("SPY", "QQQ")], columns=["symbol", "date"])]).drop_duplicates()
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
lock, last = threading.Lock(), [0.0]
def get(p):
    for a in range(8):
        with lock:
            w = last[0] + 0.1 - time.time()
            if w > 0: time.sleep(w)
            last[0] = time.time()
        try:
            r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=p, headers=H, timeout=60)
            if r.status_code == 200: return r.json()
            print("http", r.status_code, r.text[:80], flush=True)
        except requests.RequestException as e: print("err", type(e).__name__, flush=True)
        time.sleep(3 * (a + 1))
    raise RuntimeError("gave up")
def day(d):
    f = OUT / f"{d}.parquet"
    if f.exists(): return
    syms, out = sorted(sd[sd.date == d].symbol), []
    a = pd.Timestamp(d + " 09:30", tz="America/New_York").tz_convert("UTC"); z = a + pd.Timedelta(minutes=389)
    for i in range(0, len(syms), 60):
        tok = None
        while True:
            p = dict(symbols=",".join(syms[i:i + 60]), timeframe="1Min", start=a.isoformat(), end=z.isoformat(), limit=10000, adjustment="raw", feed="sip")
            if tok: p["page_token"] = tok
            j = get(p)
            for s, b in (j.get("bars") or {}).items():
                x = pd.DataFrame(b)[["t", "o", "h", "l", "c", "v"]]; x.insert(0, "symbol", s); out.append(x)
            tok = j.get("next_page_token")
            if not tok: break
    x = pd.concat(out); x["t"] = pd.to_datetime(x.t, utc=True).dt.tz_convert("America/New_York"); x.to_parquet(f); print(d, len(syms), len(x), flush=True)
print(len(sd), "symbol-days")
with ThreadPoolExecutor(12) as ex: list(ex.map(day, sorted(sd.date.unique())))
print("DONE")
