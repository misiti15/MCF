"""Round 5 lane 3 (copied from round4 prep/t1_fetch_w2.py): GET-only SIP 1-minute bars for HYG/LQD/IEF over T2 + T1, in THREE requests per symbol that skip the
locked block (2024-09-16..2024-10-31 and 2025-03-01..2026-12-04), so no locked byte is ever downloaded. Same request /
normalisation as research/history2y/download.py. Keys from env, never printed. Educational only - not financial advice.
    python t1_fetch_w2.py SYMS.txt OUTDIR"""
import os, sys, time
from multiprocessing import Pool
from pathlib import Path
import pandas as pd, requests
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "research" / "history2y")); sys.path.insert(0, str(ROOT))
import download as D
from mcf.data.bars import normalize, rth
RANGES = [("2022-12-01T00:00:00Z", "2024-09-14T00:00:00Z"), ("2024-09-16T00:00:00Z", "2024-11-01T00:00:00Z"), ("2025-03-01T00:00:00Z", "2026-12-04T00:00:00Z")]
OUT = None


def one(sym):
    p = OUT / f"{sym}.parquet"
    if p.exists():
        return sym, "skip"
    sess = requests.Session()
    sess.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
    rows = []
    for a, b in RANGES:
        params = {"symbols": sym, "timeframe": "1Min", "start": a, "end": b, "feed": "sip", "adjustment": "split", "limit": 10000}
        while True:
            j = D._get(sess, params)
            rows += (j.get("bars") or {}).get(sym, [])
            tok = j.get("next_page_token")
            if not tok:
                break
            params["page_token"] = tok
    if not rows:
        return sym, "empty"
    df = pd.DataFrame({k: [r[c] for r in rows] for k, c in (("open", "o"), ("high", "h"), ("low", "l"), ("close", "c"), ("volume", "v"))},
                      index=pd.DatetimeIndex(pd.to_datetime([r["t"] for r in rows], utc=True)))
    df = rth(normalize(df))
    d = df.index.tz_convert("America/New_York").strftime("%Y-%m-%d")
    assert not ((d >= "2024-11-01") & (d <= "2025-02-28")).any()
    df.to_parquet(p)
    return sym, "ok"


if __name__ == "__main__":
    OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
    syms = Path(sys.argv[1]).read_text().split()
    t0 = time.time()
    with Pool(2, initializer=lambda o: globals().__setitem__("OUT", Path(o)), initargs=(str(OUT),)) as p:
        for k, (s, st) in enumerate(p.imap_unordered(one, syms)):
            if k % 50 == 0 or st not in ("ok", "skip"):
                print(k, s, st, f"{time.time()-t0:.0f}s", flush=True)
    print("done", f"{time.time()-t0:.0f}s", flush=True)
