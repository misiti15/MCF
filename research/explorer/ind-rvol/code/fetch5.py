"""5-min SIP bars (split-adjusted, 09:30-16:00 ET) for every symbol our paper accounts traded, for the volume norms of T3 Live. Alpaca GET only, outside market hours.
usage: fetch5.py JOURNALS OUTDIR START END      env PART / PARTS / RPM. Educational only - not financial advice."""
import glob, os, sqlite3, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import threading
import pandas as pd, requests
J, OUT, A, Z = sys.argv[1], Path(sys.argv[2]), sys.argv[3], sys.argv[4]; assert A > "2025-02-28", "locked block"
now = pd.Timestamp.now(tz="America/New_York"); assert now.dayofweek > 4 or not (565 <= now.hour * 60 + now.minute <= 965), "market hours"
p, P = int(os.environ.get("PART", 0)), int(os.environ.get("PARTS", 1)); GAP = 60 / float(os.environ.get("RPM", 150))
S = set()
for f in glob.glob(J + "/*.db"): S |= {r[0] for r in sqlite3.connect(f"file:{f}?mode=ro", uri=True).execute("select distinct symbol from trades where run_id in (select id from runs where kind='paper')")}
S = sorted(S | {"SPY", "QQQ"})[p::P]; H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}; lock, last = threading.Lock(), [0.0]
def get(q):
    for a in range(8):
        with lock:
            w = last[0] + GAP - time.time()
            if w > 0: time.sleep(w)
            last[0] = time.time()
        try:
            r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=q, headers=H, timeout=60)
            if r.status_code == 200: return r.json()
            print("http", r.status_code, flush=True)
        except requests.RequestException as e: print("err", type(e).__name__, flush=True)
        time.sleep(3 * (a + 1))
    raise RuntimeError("gave up")
def batch(k):
    f = OUT / f"b{p}_{k:03d}.parquet"
    if f.exists(): return
    o, tok = [], None
    while True:
        q = dict(symbols=",".join(S[k * 20:k * 20 + 20]), timeframe="5Min", start=A + "T00:00:00Z", end=Z + "T23:59:00Z", limit=10000, adjustment="split", feed="sip")
        if tok: q["page_token"] = tok
        j = get(q)
        for s, b in (j.get("bars") or {}).items(): x = pd.DataFrame(b)[["t", "o", "h", "l", "c", "v"]]; x.insert(0, "symbol", s); o.append(x)
        tok = j.get("next_page_token")
        if not tok: break
    x = pd.concat(o); t = pd.to_datetime(x.t, utc=True).dt.tz_convert("America/New_York"); m = t.dt.hour * 60 + t.dt.minute; x["date"] = t.dt.strftime("%Y-%m-%d"); x["b5"] = ((m - 570) // 5).astype("int16"); x = x[(m >= 570) & (m < 960)].drop(columns="t"); x.to_parquet(f, index=False); print(k, len(x), flush=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(batch, range((len(S) + 19) // 20)))
print("DONE")
