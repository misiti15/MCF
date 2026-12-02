"""T2 bars for round 5: 5-minute SIP bars (split-adjusted, RTH bar starts 09:30-15:55) for the lab universe,
2022-10-03..2024-09-14 (3 months of warm-up before T2 = 2023-01..2024-09). Alpaca market-data GET only; keys from the
environment, never printed. The locked block 2024-11-01..2025-02-28 is never requested (end date 2024-09-14).
A 5-minute SIP bar aggregates the same trades as the five 1-minute bars inside it, so this equals
mcf.data.bars.resample(1-minute bars, "5min") used by the 2-year frame builder (parity checked in t2build.py).
    python t2fetch.py <outdir> [workers]
Educational only - not financial advice."""
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from mcf.data.bars import normalize, rth  # noqa: E402

URL = "https://data.alpaca.markets/v2/stocks/bars"
START, END = os.environ.get("R5START", "2022-10-03"), os.environ.get("R5END", "2024-09-14")
assert END < "2024-11-01" or START > "2025-02-28", "never request the locked block"
OUT = None


def _get(sess, params):
    wait = 1.0
    for _ in range(8):
        try:
            r = sess.get(URL, params=params, timeout=60)
        except requests.RequestException:
            time.sleep(wait); wait = min(wait * 2, 60); continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(wait); wait = min(wait * 2, 60); continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("gave up")


def fetch(sym):
    p = OUT / f"{sym}.parquet"
    if p.exists():
        return sym, "skip", 0
    sess = requests.Session()
    sess.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
    params = {"symbols": sym, "timeframe": "5Min", "start": f"{START}T00:00:00Z", "end": f"{END}T00:00:00Z", "feed": "sip",
              "adjustment": "split", "limit": 10000}
    rows = []
    try:
        while True:
            j = _get(sess, params)
            rows += (j.get("bars") or {}).get(sym, [])
            tok = j.get("next_page_token")
            if not tok:
                break
            params["page_token"] = tok
    except Exception as e:  # noqa: BLE001
        return sym, f"failed: {type(e).__name__}", 0
    if not rows:
        return sym, "empty", 0
    df = pd.DataFrame({k: [b[c] for b in rows] for k, c in (("open", "o"), ("high", "h"), ("low", "l"), ("close", "c"), ("volume", "v"))},
                      index=pd.DatetimeIndex(pd.to_datetime([b["t"] for b in rows], utc=True)))
    df = rth(normalize(df)).astype("float32")
    if not len(df):
        return sym, "empty", 0
    df.to_parquet(p, compression="zstd")
    return sym, "ok", len(df)


def _init(o):
    global OUT
    OUT = Path(o)


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    syms = (ROOT / "research" / "lab_symbols.txt").read_text().split()
    t0, n, bad = time.time(), 0, []
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 8, initializer=_init, initargs=(str(out),)) as p:
        for s, st, k in p.imap_unordered(fetch, syms):
            n += 1
            if st not in ("ok", "skip"):
                bad.append(f"{s}\t{st}")
            if n % 100 == 0:
                print(n, len(syms), round(time.time() - t0), flush=True)
    (out / "_notok.txt").write_text("\n".join(bad) + "\n")
    print("done", n, "not ok", len(bad), round(time.time() - t0), flush=True)
