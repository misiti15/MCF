"""GEN-POOL-1222: research/bdi/cwt/test_b/data/headtail.parquet (+ rvol12) with the original prep.one per lab symbol
(prep.main without its daily-features step, which the generator does not read). Educational only - not financial advice."""
import sys, time
from multiprocessing import Pool
from pathlib import Path
import pandas as pd
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "research" / "bdi" / "cwt" / "test_b"))
import prep  # noqa: E402

def job(s):
    if not (prep.CACHE / f"{s}.parquet").exists():
        return None
    a, b = prep.one(s)
    if a is not None:
        for c in ("h", "l", "c", "vwap"):
            a[c] = a[c].astype("float32")
    return a, b

if __name__ == "__main__":
    prep.OUT.mkdir(exist_ok=True)
    syms = [s.strip() for s in open(ROOT / "research" / "lab_symbols.txt") if s.strip()]
    t0 = time.time()
    with Pool(4) as p:
        res = [r for r in p.map(job, syms, chunksize=20) if r is not None and r[0] is not None]
    x = pd.concat([r[0] for r in res], ignore_index=True)
    x["symbol"] = x["symbol"].astype("category")
    x.to_parquet(prep.OUT / "headtail.parquet", index=False, compression="zstd")
    pd.concat([r[1] for r in res], ignore_index=True).to_parquet(prep.OUT / "rvol12.parquet", index=False)
    print("rows", len(x), "symbols", len(res), round(time.time() - t0), "s")
