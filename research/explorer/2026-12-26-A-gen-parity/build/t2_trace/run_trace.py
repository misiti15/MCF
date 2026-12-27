"""Trace every recomputed lab hit (silent and active days); write scratch t2/traced.parquet. usage: run_trace.py DAY... Educational only."""
from tracer import *
H = pd.read_parquet(S / "hits.parquet")
def day(d):
    h = H[H.date == d].copy(); h["cm"] = h.tod // 100 * 60 + h.tod % 100; u = h[["account", "symbol", "cm"]].drop_duplicates()
    r = pd.DataFrame([dict(account=x.account, symbol=x.symbol, cm=x.cm, **trace(x.account, d, x.symbol, x.cm)) for x in u.itertuples()]); h.merge(r, on=["account", "symbol", "cm"]).to_parquet(T / f"traced_{d}.parquet"); print(d, len(u), flush=True)
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(2, maxtasksperchild=1) as p: p.map(day, sys.argv[1:] or sorted(H.date.unique()), 1)      # one session per process: poll logs are big in memory
