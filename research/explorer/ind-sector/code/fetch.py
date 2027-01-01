"""I13 fetch: Alpaca GET-only 1-min SIP bars (split-adjusted), regular session 09:30-15:59 ET -> one parquet per symbol.
usage: fetch.py OUTDIR START END
Symbols = Hunch's 200 names (research/hunch/universe200.txt) + the I12 pack context names (mcf.hunch.v2 ETFS, BULL, BEAR)
          + XLB and XLRE (the two sector ETFs missing from v2.ETFS).
Adapted from research/explorer/ind-vwap/code/fetch.py. Changes:
 (a) wider symbol list (above);
 (b) the wall-clock market-hours assert is replaced by the Alpaca clock endpoint: runs only if is_open is false
     (re-checked every 200 requests; stops if the market opens), and ONE shared limiter fixed at 55 requests/minute;
 (c) dates must lie in 2025-03-03 .. 2026-12-31 (locked block 2024-11-01..2025-02-28 is refused);
 (d) resumable: finished symbols are skipped; writes .tmp then renames.
Never places, cancels or modifies orders. Keys from env, never printed."""
import os, sys, time, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd, requests
ROOT = Path(os.environ.get("MCF_ROOT", "/home/user/MCF-code"))
OUT, START, END = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
assert "2025-03-03" <= START <= END <= "2026-12-31", "dates must be 2025-03-03..2026-12-31 (locked block / pre-2025-03-03 never read)"
OUT.mkdir(parents=True, exist_ok=True)
RPM = 55                                    # fixed: total requests/minute, single shared limiter (clock calls included)
GAP = 60 / RPM
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
lock, last, nreq = threading.Lock(), [0.0], [0]
def throttle():
    with lock:
        w = last[0] + GAP - time.time()
        if w > 0: time.sleep(w)
        last[0] = time.time(); nreq[0] += 1
        return nreq[0]
def market_closed():
    for a in range(5):
        throttle()
        try:
            r = requests.get("https://api.alpaca.markets/v2/clock", headers=H, timeout=30)
            if r.status_code == 200: return r.json()["is_open"] is False
            print("clock http", r.status_code, flush=True)
        except requests.RequestException as e: print("clock err", type(e).__name__, flush=True)
        time.sleep(3 * (a + 1))
    return False                            # cannot confirm closed -> do not run
assert market_closed(), "market is open (or clock unreadable): no bulk pulls"
def symbols():
    from mcf.hunch import v2
    u = [l.split("#")[0].strip() for l in open(ROOT / "research/hunch/universe200.txt")]
    out = []
    for s in [s for s in u if s] + list(v2.ETFS) + list(v2.BULL) + list(v2.BEAR) + ["SPY", "QQQ", "XLB", "XLRE"]:
        if s not in out: out.append(s)
    return out
syms = symbols()
print("symbols", len(syms), "start", START, "end", END, "rpm", RPM, flush=True)
stop = threading.Event()
def get(sess, p):
    for a in range(8):
        if stop.is_set(): raise RuntimeError("stopped: market open")
        n = throttle()
        if n % 200 == 0 and not market_closed():
            stop.set(); raise RuntimeError("stopped: market open")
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
    try:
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
        if rows:
            tmp = f.with_suffix(".tmp"); pd.concat(rows).to_parquet(tmp); tmp.rename(f)
        print(s, sum(map(len, rows)), flush=True)
    except Exception as e:
        print("FAIL", s, type(e).__name__, str(e)[:80], flush=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(one, syms))
done = [s for s in syms if (OUT / f"{s}.parquet").exists()]
print("DONE", len(done), "of", len(syms), "requests", nreq[0], "missing", [s for s in syms if s not in done], flush=True)
