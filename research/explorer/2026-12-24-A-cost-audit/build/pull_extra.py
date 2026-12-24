"""A5 (AMENDMENTS 8): 1-min SIP bars for the symbol-days pull_bars.py leaves out (non-target exits), so paper's missed
stop touches can be checked on flatten / time-stop (and, as a count, stop) lots too. GET only, outside 09:25-16:05 ET (assert in pull_events).
usage: pull_extra.py live.pkl bars_extra_dir"""
import os, sys, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from pull_events import get
t = pd.read_pickle(sys.argv[1]); t["multi"] = t.meta.fillna("").str.contains("exit_parts="); out = sys.argv[2]
have = set(map(tuple, t.loc[t.exit_reason == "target", ["date", "symbol"]].values))
need = t[~t.multi]   # stop lots too: touches earlier than the 90 s print window
def day(d):
    f = f"{out}/{d}.parquet"
    if os.path.exists(f): return
    S = sorted(s for s in need[need.date == d].symbol.unique() if (d, s) not in have); R = []
    end = "12:59" if d == "2026-11-27" else "15:59"
    for i in range(0, len(S), 50):
        tok = None
        while True:
            p = dict(symbols=",".join(S[i:i+50]), timeframe="1Min", limit=10000, adjustment="raw",
                     start=pd.Timestamp(f"{d} 09:30", tz="America/New_York").isoformat(), end=pd.Timestamp(f"{d} {end}", tz="America/New_York").isoformat())
            if tok: p["page_token"] = tok
            j = get("bars", **p)
            R += [(s, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"]) for s, x in (j.get("bars") or {}).items() for b in x]
            tok = j.get("next_page_token")
            if not tok: break
    pd.DataFrame(R, columns="symbol t o h l c v".split()).to_parquet(f + ".tmp"); os.replace(f + ".tmp", f)
    print(d, len(S), len(R), flush=True)
with ThreadPoolExecutor(6) as ex: list(ex.map(day, sorted(t.date.unique())))
