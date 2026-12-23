"""Fetch Alpaca SIP NBBO (last quote at or before t) for the re-timed entries and flatten times not already in
r1/vendors/quotes.parquet. GET only (data.alpaca.markets); keys from env, never printed. Educational only."""
import sys, time, json
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import *
sys.path.insert(0, FV + "/r1/vendors/scripts")
import fetch_quotes_lib as F
from concurrent.futures import ThreadPoolExecutor

C = pd.read_parquet(HERE + "/data/cand.parquet")
VQ = pd.read_parquet(FV + "/r1/vendors/quotes.parquet")
have = set(zip(VQ.symbol, VQ.t))
pts = set()
for col in ("ent_T1g", "ent_T1q", "ent_T3g", "ent_T3q"):
    x = C[C[col].notna()]
    pts |= set(zip(x.symbol, SM._utc(x[col]).dt.floor("ms")))
x = C[C.kind == "etb_whatif"]
pts |= set(zip(x.symbol, (SM._utc(x.entry_time) + pd.Timedelta(seconds=30)).dt.floor("ms")))
for s, d in set(zip(C.symbol, C.date)):
    pts.add((s, (pd.Timestamp(f"{d} 15:55", tz=NY) + pd.Timedelta(seconds=57)).tz_convert("UTC").floor("ms")))
pts = sorted(p for p in pts if p not in have)
print("points", len(pts), flush=True)
t0 = time.time()
with ThreadPoolExecutor(24) as ex:
    rows = list(ex.map(F.get, pts))
el = time.time() - t0
N = pd.DataFrame(rows, columns=["symbol", "t", "bid", "ask", "bsz", "asz", "age_s"])
N.to_parquet(HERE + "/data/quotes_new.parquet")
json.dump({"points": len(pts), "seconds": el, "missing": int(N.bid.isna().sum())}, open(HERE + "/out/fetch_stats.json", "w"))
print(el, N.bid.isna().sum())
