"""Alpaca GET-only 1-min SIP bars (split-adjusted) for Hunch's 200 names -> one parquet per symbol, session by month.
usage: fetch.py OUTDIR START END    Starts after the locked block; refuses anything inside it. Run outside 09:25-16:05 ET."""
import os, sys, time, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd, requests
ROOT = Path(os.environ.get("MCF_ROOT", "/home/user/MCF"))
OUT, START, END = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
assert START > "2025-02-28", "locked block"
now = pd.Timestamp.now(tz="America/New_York")
assert now.dayofweek > 4 or not (565 <= now.hour * 60 + now.minute <= 965), "market hours: no bulk pulls"
syms = [l.split("#")[0].strip() for l in open(ROOT / "research/hunch/universe200.txt")]
syms = [s for s in syms if s]
syms = syms[int(os.environ.get("PART", "0"))::int(os.environ.get("PARTS", "1"))]
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
lock, last = threading.Lock(), [0.0]
GAP = 60 / float(os.environ.get("RPM", "180"))
def get(sess, p):
    for a in range(8):
        with lock:
            w = last[0] + GAP - time.time()
            if w > 0: time.sleep(w)
            last[0] = time.time()
        try:
            r = sess.get("https://data.alpaca.markets/v2/stocks/bars", params=p, headers=H, timeout=60)
            if r.status_code == 200: return r.json()
            print("http", r.status_code, p["symbols"], flush=True)
        except requests.RequestException as e: print("err", type(e).__name__, flush=True)
        time.sleep(3 * (a + 1))
    raise RuntimeError("gave up")
def one(s):
    f = OUT / f"{s}.parquet"
    if f.exists(): return
    sess, tok, rows = requests.Session(), None, []
    while True:
        p = dict(symbols=s, timeframe="1Min", start=START + "T00:00:00Z", end=END + "T23:59:00Z", limit=10000, adjustment="split", feed="sip")
        if tok: p["page_token"] = tok
        j = get(sess, p)
        b = pd.DataFrame((j.get("bars") or {}).get(s) or [])
        if len(b):
            t = pd.to_datetime(b["t"], utc=True).dt.tz_convert("America/New_York")
            m = t.dt.hour * 60 + t.dt.minute
            k = ((m >= 570) & (m < 960)).to_numpy()
            d = b.loc[k, ["o", "h", "l", "c", "v"]].astype("float32"); d["v"] = b.loc[k, "v"].astype("float64")
            d.columns = ["open", "high", "low", "close", "volume"]; d.index = pd.DatetimeIndex(t[k]); rows.append(d)
        tok = j.get("next_page_token")
        if not tok: break
    if rows: (pd.concat(rows).to_parquet(f.with_suffix(".tmp")), f.with_suffix(".tmp").rename(f))
    print(s, sum(map(len, rows)), flush=True)
with ThreadPoolExecutor(int(os.environ.get("THREADS","8"))) as ex: list(ex.map(one, syms))
print("DONE", len(list(OUT.glob("*.parquet"))))
