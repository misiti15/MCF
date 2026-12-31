"""SETUP PULSE 3: rebuild lab frames for sessions after the stored 2-year history ends (12-03), same pipeline as
research/history2y (download.py + build_frames.py): 1-minute SIP bars (GET only, split-adjusted, RTH) -> 5-minute ->
mcf.research.setup_lab.build, adv20 from the prior 20 sessions. Nothing is written into the repo or the history store.

Usage: fetch_build.py <code worktree> <out dir> <symbols file> [start YYYY-MM-DD] [end YYYY-MM-DD] [keep-from YYYY-MM-DD]
Defaults = the run scored in RESULTS.md (warm-up from 2026-10-26, rows kept from 2026-12-01).
Keys from ALPACA_API_KEY / ALPACA_SECRET_KEY (never logged). Educational only - not financial advice."""
import os, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd, requests
CODE = sys.argv[1]; OUT = Path(sys.argv[2])
sys.path.insert(0, CODE)
from mcf.data.bars import normalize, rth, resample
from mcf.research.setup_lab import build
URL = "https://data.alpaca.markets/v2/stocks/bars"
A = sys.argv[4:] + [None] * 3
START, END, KEEP = (A[0] or "2026-10-26") + "T00:00:00Z", (A[1] or "2027-01-01") + "T00:00:00Z", A[2] or "2026-12-01"

def _get(sess, params):
    wait = 1.0
    for _ in range(8):
        try:
            r = sess.get(URL, params=params, timeout=60)
        except requests.RequestException:
            time.sleep(wait); wait = min(wait * 2, 60); continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(wait + (3 if r.status_code == 429 else 0)); wait = min(wait * 2, 60); continue
        r.raise_for_status(); return r.json()
    raise RuntimeError("gave up")

def daily_table(df):
    d = pd.DataFrame({"dollar_volume": (df["close"] * df["volume"]).groupby(df.index.date).sum()})
    d["adv20"] = d["dollar_volume"].shift(1).rolling(20, min_periods=5).mean()
    d.index.name = "date"; return d.reset_index()

def one(sym):
    p = OUT / "parts" / f"{sym}.parquet"
    if p.exists() or (OUT / "parts" / f"{sym}.none").exists():
        return sym, "skip"
    sess = requests.Session()
    sess.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
    params = {"symbols": sym, "timeframe": "1Min", "start": START, "end": END, "feed": "sip", "adjustment": "split", "limit": 10000}
    rows = []
    try:
        while True:
            j = _get(sess, params)
            rows += (j.get("bars") or {}).get(sym, [])
            tok = j.get("next_page_token")
            if not tok: break
            params["page_token"] = tok
    except Exception as e:
        return sym, f"failed {type(e).__name__}"
    if not rows:
        (OUT / "parts" / f"{sym}.none").write_text(""); return sym, "empty"
    df = pd.DataFrame({"open": [b["o"] for b in rows], "high": [b["h"] for b in rows], "low": [b["l"] for b in rows],
                       "close": [b["c"] for b in rows], "volume": [b["v"] for b in rows]},
                      index=pd.DatetimeIndex(pd.to_datetime([b["t"] for b in rows], utc=True)))
    df = rth(normalize(df))
    dd = daily_table(df)
    d5 = resample(df, "5min")
    if sym == "SPY":
        d5.to_parquet(OUT / "spy5.parquet")
    try:
        x = build({sym: d5}, log=lambda *_: None)
    except ValueError:
        x = None
    if x is None or not len(x):
        (OUT / "parts" / f"{sym}.none").write_text(""); return sym, "nobuild"
    x = x.reset_index(names="ts").merge(dd[["date", "adv20"]], on="date", how="left")
    x["adv20"] = x["adv20"].astype("float32")
    x = x[x["date"].astype(str) >= KEEP]
    x.to_parquet(p)
    return sym, "ok"

if __name__ == "__main__":
    syms = Path(sys.argv[3]).read_text().split()
    (OUT / "parts").mkdir(parents=True, exist_ok=True)
    t0 = time.time(); bad = []
    with Pool(4) as pool:
        for n, (s, st) in enumerate(pool.imap_unordered(one, syms)):
            if st.startswith("failed"): bad.append(s)
            if n % 50 == 0 or st.startswith("failed"): print(n, s, st, round(time.time() - t0), flush=True)
    print("done", len(syms), "failed", bad, round(time.time() - t0), flush=True)
