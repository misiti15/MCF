"""B17: B12's fires.py unchanged, limited to the 200 pool rules on the old range. MCF_ROOT=<trunk> B12_DATA=<scratch> python pool_fires.py hits|merge. Educational only - not financial advice."""
import sys, time
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "2026-12-25-B-signal-pileups/code"))
import fires as F
_r = F.rules; F.rules = lambda: [r for r in _r() if r["src"] == "POOL"]
if __name__ == "__main__":
    if sys.argv[1] == "merge": F.merge("old"); sys.exit()
    R = F.rules(); assert len(R) == 200; names = sorted({c[0] for r in R for c in r["conds"] if c[0] not in F.CONTEXT}); syms = open(F.HERE / "research/lab_symbols.txt").read().split(); J = [(i // 24, "old", syms[i:i + 24], R, names) for i in range(0, len(syms), 24)]; t = time.time()
    with Pool(4, maxtasksperchild=4) as p:
        for k, m in p.imap_unordered(F.block, J): print(k, m, round(time.time() - t), flush=True)
