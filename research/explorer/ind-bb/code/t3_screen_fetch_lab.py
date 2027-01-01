"""I14 / T3 2-year screen, step 0 (full-universe route): Alpaca GET-only 1-min SIP bars (split-adjusted, 09:30-16:00 ET) for the lab-universe names that are not among
Hunch's 200 already on disk, for the screen blocks only (2025-12-01..2026-03-31 and 2026-07-01..2026-09-15; first month of each = warm-up). Adapted from ../../ind-vwap/code/fetch.py
(same request, same columns and dtypes as BARS1). Keys from the environment, never printed or written. Refuses the locked block and market hours. No outcome is read here.
usage: t3_screen_fetch_lab.py BARS1 OUTDIR        env RPM (default 240), THREADS (default 4; network-bound). Educational only - not financial advice."""
import os, sys, time, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd, requests
ROOT = Path(os.environ.get("MCF_ROOT", "/home/user/MCF")); B1, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
RANGES = [("2025-12-01", "2026-03-31"), ("2026-07-01", "2026-09-15")]; assert all(a > "2025-02-28" for a, _ in RANGES), "locked block"
now = pd.Timestamp.now(tz="America/New_York"); HOL = {"2027-01-01"}
assert now.dayofweek > 4 or str(now.date()) in HOL or not (565 <= now.hour * 60 + now.minute <= 965), "market hours: no bulk pulls"
have = {p.stem for p in B1.glob("*.parquet")}; syms = sorted(set(open(ROOT / "research/lab_symbols.txt").read().split()) - have)
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
lock, last, nreq = threading.Lock(), [0.0], [0]; GAP = 60 / float(os.environ.get("RPM", "240"))
def get(sess, p):
    for a in range(8):
        with lock:
            w = last[0] + GAP - time.time()
            if w > 0: time.sleep(w)
            last[0] = time.time(); nreq[0] += 1
        try:
            r = sess.get("https://data.alpaca.markets/v2/stocks/bars", params=p, headers=H, timeout=60)
            if r.status_code == 200: return r.json()
            print("http", r.status_code, p["symbols"], flush=True)
            if r.status_code in (400, 404, 422): return {}
        except requests.RequestException as e: print("err", type(e).__name__, flush=True)
        time.sleep(3 * (a + 1))
    raise RuntimeError("gave up")
def one(s):
    f = OUT / f"{s}.parquet"
    if f.exists() or (OUT / f"{s}.none").exists(): return
    sess, rows = requests.Session(), []
    for A, Z in RANGES:
        tok = None
        while True:
            p = dict(symbols=s, timeframe="1Min", start=A + "T00:00:00Z", end=Z + "T23:59:00Z", limit=10000, adjustment="split", feed="sip")
            if tok: p["page_token"] = tok
            j = get(sess, p); b = pd.DataFrame((j.get("bars") or {}).get(s) or [])
            if len(b):
                t = pd.to_datetime(b["t"], utc=True).dt.tz_convert("America/New_York"); m = t.dt.hour * 60 + t.dt.minute; k = ((m >= 570) & (m < 960)).to_numpy()
                d = b.loc[k, ["o", "h", "l", "c", "v"]].astype("float32"); d["v"] = b.loc[k, "v"].astype("float64"); d.columns = ["open", "high", "low", "close", "volume"]; d.index = pd.DatetimeIndex(t[k], name="t"); rows.append(d)
            tok = j.get("next_page_token")
            if not tok: break
    if rows: x = pd.concat(rows); x.to_parquet(f.with_suffix(".tmp"), compression="zstd"); f.with_suffix(".tmp").rename(f)
    else: (OUT / f"{s}.none").write_text("no bars")
    print(s, sum(map(len, rows)), nreq[0], flush=True)
t0 = time.time()
with ThreadPoolExecutor(int(os.environ.get("THREADS", "4"))) as ex: list(ex.map(one, syms))
print("DONE", len(list(OUT.glob("*.parquet"))), "of", len(syms), "| none", len(list(OUT.glob("*.none"))), "| requests", nreq[0], round(time.time() - t0), "s")
