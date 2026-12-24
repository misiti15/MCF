"""1-minute SIP bars for every symbol-day that has a target exit (GET only, outside market hours). usage: pull_bars.py live.pkl outdir"""
import os, sys, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pull_events import get
t = pd.read_pickle(sys.argv[1]); t = t[t.exit_reason == "target"]; out = sys.argv[2]
def day(d):
    f = f"{out}/{d}.parquet"
    if os.path.exists(f): return
    S = sorted(t[t.date == d].symbol.unique()); R = []
    for i in range(0, len(S), 50):
        tok = None
        while True:
            p = dict(symbols=",".join(S[i:i+50]), timeframe="1Min", limit=10000, adjustment="raw",
                     start=pd.Timestamp(f"{d} 09:30", tz="America/New_York").isoformat(), end=pd.Timestamp(f"{d} 15:59", tz="America/New_York").isoformat())
            if tok: p["page_token"] = tok
            j = get("bars", **p)
            R += [(s, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"]) for s, x in (j.get("bars") or {}).items() for b in x]
            tok = j.get("next_page_token")
            if not tok: break
    pd.DataFrame(R, columns="symbol t o h l c v".split()).to_parquet(f); print(d, len(S), len(R), flush=True)
with ThreadPoolExecutor(6) as ex: list(ex.map(day, sorted(t.date.unique())))
