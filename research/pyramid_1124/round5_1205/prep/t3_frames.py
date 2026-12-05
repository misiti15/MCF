"""Round 5 lane 5 prep (copy of t2_frames.py): lab frames + context for the T3 window (2021-01-04..2022-12-30) from the rebuilt 1-minute cache.
Same code as research/history2y/build_frames.py (one_chunk / build_context), only CACHE / DATA / FIRST patched; the
T2 window ends 2024-09-13 so the locked block cannot appear (asserted). Educational only - not financial advice.
    python t2_frames.py CACHE_ROOT OUT_DATA [workers]"""
import sys, time
from multiprocessing import Pool
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "research" / "history2y")); sys.path.insert(0, str(ROOT))
import build_frames as BF
import pandas as pd
BF.CACHE = Path(sys.argv[1]); BF.DATA = Path(sys.argv[2]); BF.FIRST = "2021-01-04"

if __name__ == "__main__":
    from mcf.data.store import BarStore
    nw = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    syms = BarStore(BF.CACHE).symbols()
    (BF.DATA / "daily_parts").mkdir(parents=True, exist_ok=True)
    jobs = [(i // 20, syms[i:i + 20]) for i in range(0, len(syms), 20)]
    t0 = time.time()
    with Pool(nw) as p:
        for k, n in p.imap_unordered(BF.one_chunk, jobs):
            print("chunk", k, n, f"{time.time()-t0:.0f}s", flush=True)
    d = pd.concat([pd.read_parquet(q) for q in sorted((BF.DATA / "daily_parts").glob("*.parquet"))])
    assert d["date"].astype(str).max() <= "2022-12-30"
    d.to_parquet(BF.DATA / "daily.parquet", index=False)
    assert not (BF.DATA / "locked").exists() or not any((BF.DATA / "locked").iterdir())
    # context (spy_fo, qqq_fo, breadth, ...) per month via the same function, lib pointed at OUT_DATA
    import lib
    lib.DATA = BF.DATA
    BF.build_context(lib.months())
    print("done", f"{time.time()-t0:.0f}s", flush=True)
