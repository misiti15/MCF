"""GET-only Alpaca SIP 1-minute bars (split-adjusted, RTH) for the lab universe, sessions after the history2y cache
(2026-11-05 ..). Same format as data/cache_hist (America/New_York index = bar start). Writes WBT/m1new/<SYM>.parquet.
Usage: cwd = engine root; python fetch_new.py START END [workers]. Keys from env, never logged. Educational only."""
import os, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd, requests
sys.path.insert(0, str(Path.cwd()))
from research.history2y.download import _get, URL  # noqa
from mcf.data.bars import normalize, rth  # noqa
OUT = Path(os.environ.get("WBT", ".")) / "m1new"
A = {}


def fetch(sym):
    p = OUT / f"{sym}.parquet"
    if p.exists():
        return sym, "skip", 0
    s = requests.Session()
    s.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
    prm = {"symbols": sym, "timeframe": "1Min", "start": A["start"], "end": A["end"], "feed": "sip", "adjustment": "split", "limit": 10000}
    ts, o, h, l, c, v = [], [], [], [], [], []
    try:
        while True:
            j = _get(s, prm)
            bars = (j.get("bars") or {}).get(sym, [])
            ts += [b["t"] for b in bars]; o += [b["o"] for b in bars]; h += [b["h"] for b in bars]
            l += [b["l"] for b in bars]; c += [b["c"] for b in bars]; v += [b["v"] for b in bars]
            tok = j.get("next_page_token")
            if not tok:
                break
            prm["page_token"] = tok
    except Exception as e:  # noqa
        return sym, "failed " + type(e).__name__, 0
    if not ts:
        return sym, "empty", 0
    df = pd.DataFrame({"open": o, "high": h, "low": l, "close": c, "volume": v}, index=pd.DatetimeIndex(pd.to_datetime(ts, utc=True)))
    df = rth(normalize(df))
    df = df.astype({"open": "float32", "high": "float32", "low": "float32", "close": "float32", "volume": "float32"})
    df.to_parquet(p, compression="zstd")
    time.sleep(0.15)
    return sym, "ok", len(df)


def init(a):
    A.update(a)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    syms = Path(os.environ["WBT"], "universe.txt").read_text().split()
    a = {"start": sys.argv[1] + "T00:00:00Z", "end": sys.argv[2] + "T00:00:00Z"}
    t0 = time.time(); bad = []
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 2, initializer=init, initargs=(a,)) as p:
        for i, (sym, st, n) in enumerate(p.imap_unordered(fetch, syms)):
            if st not in ("ok", "skip"):
                bad.append(f"{sym} {st}")
            if i % 100 == 0:
                print(i, sym, st, n, round(time.time() - t0), flush=True)
    print("done", len(syms), "bad", bad, round(time.time() - t0), flush=True)
