"""Fetch SIP NBBO (last quote at/before t) for replay entries at the ensemble offsets + flatten 15:55:57. GET only."""
import os, sys, time
import numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
import common as C
sys.path.insert(0, C.F + "/r1/vendors/scripts")
import fetch_quotes_lib as FL
pop = C.populations()
P = C.replay(); P = P[P.setup.isin(set(pop["CAL16"]) | set(pop["WIDE"]))]
pts = set()
for o in C.OFFS:
    for s, t in zip(P.symbol, (P.entry_utc + pd.Timedelta(seconds=o)).dt.floor("ms")):
        pts.add((s, t))
fl = P[P.exit_reason.astype(str).str.contains("flatten")]
for s, d in zip(fl.symbol, fl.date):
    pts.add((s, (pd.Timestamp(f"{d} 15:55", tz=C.NY) + pd.Timedelta(seconds=57)).tz_convert("UTC")))
Q0 = pd.read_parquet(C.F + "/r1/vendors/quotes.parquet")
have = set(zip(Q0.symbol, Q0.t.dt.floor("ms")))
out = C.V + "/quotes_v.parquet"
done = set()
if os.path.exists(out):
    Qd = pd.read_parquet(out); done = set(zip(Qd.symbol, Qd.t))
need = sorted(p for p in pts if p not in have and p not in done)
print("points", len(pts), "have", len(pts) - len(need), "need", len(need), flush=True)
t0 = time.time(); rows = []
chunk = 5000
for i in range(0, len(need), chunk):
    with ThreadPoolExecutor(24) as ex:
        rows += list(ex.map(FL.get, need[i:i + chunk]))
    df = pd.DataFrame(rows, columns=["symbol", "t", "bid", "ask", "bsz", "asz", "age_s"])
    if os.path.exists(out):
        df = pd.concat([pd.read_parquet(out), df]).drop_duplicates(["symbol", "t"])
    df.to_parquet(out); rows = []
    print(i + chunk, round(time.time() - t0), flush=True)
    if time.time() - t0 > 1900: print("cap reached"); break
print("done", round(time.time() - t0))
