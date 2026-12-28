"""Step 0: dead tickers. Alpaca's asset list leaves out many delisted names (TWTR, SIVB, ATVI...) whose bars still exist, so every possible 1-4 letter
ticker that is not on the list is tested with yearly / monthly volume bars; those with >= $300M traded in some year (or $30M in some month) are kept.
Dead 5-letter tickers are not searched. Usage: EG_DATA=<dir> python s0_dead.py. Educational only - not financial advice."""
import itertools, os, string
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import pandas as pd, net
D = os.environ["EG_DATA"]; W = [("2016-01-01", "2023-12-31", "12Month", 3e8), ("2024-01-01", "2024-10-31", "1Month", 3e7), ("2025-03-01", "2026-11-30", "1Month", 3e7)]
def job(s):
    out = {}
    for a, b, tf, m in W:
        for k, v in net.pages("bars", s, a, b, timeframe=tf, adjustment="raw").items():
            if max(x["c"] * x["v"] for x in v) >= m: out[k] = max(out.get(k, ""), v[-1]["t"][:10])
    return out
def batch(b):
    with ThreadPoolExecutor(8) as ex: return list(ex.map(job, b))
if __name__ == "__main__":
    a = set(pd.read_parquet(D + "/assets.parquet").symbol); T = ["".join(p) for n in (1, 2, 3, 4) for p in itertools.product(string.ascii_uppercase, repeat=n)]; T = [t for t in T if t not in a]
    B = [T[i:i + 1000] for i in range(0, len(T), 1000)]; print(len(T), "tickers", len(B), "requests x 3", flush=True); R = {}
    with ProcessPoolExecutor(3) as ex:
        for x in ex.map(batch, [B[i:i + 16] for i in range(0, len(B), 16)]):
            for y in x: R.update(y)
    d = pd.DataFrame(sorted(R.items()), columns=["symbol", "last"]); d.to_parquet(D + "/dead.parquet"); print(len(d), "dead tickers with real volume"); print(d["last"].str[:4].value_counts().sort_index())
    print({s: s in R for s in ("TWTR", "SIVB", "ATVI", "BBBY", "SPLK", "CTXS")})
