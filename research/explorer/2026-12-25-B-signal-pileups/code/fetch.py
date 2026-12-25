"""B12 bars: 5-minute SIP bars (split-adjusted) for the 1,226 lab symbols, and 1-minute SPY/QQQ/IWM, from Alpaca (GET only).
Two separate ranges, so the locked block 2024-11-01..2025-02-28 is never requested. Run outside 09:25-16:05 ET only.
Usage: B12_DATA=<scratch> python fetch.py . Educational only - not financial advice."""
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from pathlib import Path
import numpy as np, orjson, pandas as pd, requests
ROOT = Path(__file__).resolve().parents[4]; OUT = Path(os.environ["B12_DATA"])
RANGES = {"old": ("2020-11-20", "2024-10-31"), "new": ("2025-03-01", "2026-12-24")}
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
S = requests.Session(); S.headers.update(H); S.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=16))
def pull(sym, tf, a, b):
    assert not (a <= "2025-02-28" and b >= "2024-11-01"), "locked block"
    rows, tok = [], None
    while True:
        p = dict(timeframe=tf, start=a + "T09:00:00Z", end=b + "T22:00:00Z", limit=10000, feed="sip", adjustment="split")
        if tok: p["page_token"] = tok
        for k in range(8):
            try:
                r = S.get(f"https://data.alpaca.markets/v2/stocks/{sym}/bars", params=p, timeout=60)
                if r.status_code == 200: break
                if r.status_code in (400, 404, 422): return None
            except requests.RequestException: pass
            time.sleep(1.5 ** k)
        else: raise RuntimeError(sym)
        j = orjson.loads(r.content); rows += [(x["t"], x["o"], x["h"], x["l"], x["c"], x["v"]) for x in j.get("bars") or [] if "13:30" <= x["t"][11:16] < "21:00"]; tok = j.get("next_page_token")
        if not tok: break
    if not rows: return None
    d = pd.DataFrame(rows, columns=["ts", "open", "high", "low", "close", "volume"]); d["ts"] = pd.to_datetime(d.ts, format="%Y-%m-%dT%H:%M:%SZ", utc=True).dt.tz_convert("America/New_York")
    m = d.ts.dt.hour * 60 + d.ts.dt.minute; return d[(m >= 570) & (m < 960)].reset_index(drop=True)
def job(x):
    sym, tf, rg = x; f = OUT / f"{tf}_{rg}" / f"{sym.replace('/', '_')}.parquet"
    if f.exists(): return 0
    d = pull(sym, tf, *RANGES[rg])
    if d is None or not len(d): return 0
    d.astype({k: "float32" for k in ("open", "high", "low", "close")} | {"volume": "float64"}).to_parquet(f, index=False, compression="zstd"); return len(d)
def batch(b):
    with ThreadPoolExecutor(3) as ex: return sum(ex.map(job, b))
if __name__ == "__main__":
    t = pd.Timestamp.now(tz="America/New_York"); assert t.dayofweek > 4 or not 565 <= t.hour * 60 + t.minute <= 965 , "market hours"
    syms = open(ROOT / "research/lab_symbols.txt").read().split()[::-1 if os.environ.get("REV") else 1]; J = [(s, "1Min", r) for s in ("SPY", "QQQ", "IWM") for r in RANGES] + [(s, "5Min", r) for r in (sys.argv[1:] or RANGES) for s in syms]
    for _, tf, r in J: (OUT / f"{tf}_{r}").mkdir(parents=True, exist_ok=True)
    t0 = time.time(); n = 0
    with Pool(4) as p:                                                   # parsing is the bottleneck, so processes; 3 threads each
        for i, k in enumerate(p.imap_unordered(batch, [J[a:a + 6] for a in range(0, len(J), 6)])):
            n += k
            if i % 40 == 0: print(i * 6, len(J), n, round(time.time() - t0), flush=True)
    print("done", n, round(time.time() - t0))
