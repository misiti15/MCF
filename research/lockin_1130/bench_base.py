"""LOCKIN-1130: run the base Primary book (engine.base_day) on every bench day; store taken mask and per-minute curves.
Usage: python bench_base.py BUILD_DIR. Writes BUILD_DIR/base.npz. Educational only - not financial advice."""
import os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import Lots, base_day  # noqa: E402

B = sys.argv[1]
P4 = ["L3-gap-slope-fromopen-FD", "RW3-gapdn-rsi5pop-flowsell-short-FD", "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD",
      "NM-ETF-late-dip-di-long"]


def load():
    c = pd.read_parquet(f"{B}/lots.parquet")
    d = c.date.astype(str)
    assert not ((d >= "2024-11-01") & (d <= "2025-02-28")).any(), "locked block row found"
    c["si"] = c.setup.map({s: i for i, s in enumerate(P4)})
    c = c.sort_values(["date", "em", "si", "symbol"], kind="mergesort").reset_index(drop=True)
    return c


def run(args):
    d, ix = args
    c = C.iloc[ix]
    L = Lots(c, PC, PA)
    tk, cu, rc, no, ns = base_day(L, 4)
    return d, ix, tk, cu, rc, no, ns


C = load(); PC = np.load(f"{B}/pc.npy", mmap_mode="r"); PA = np.load(f"{B}/pa.npy", mmap_mode="r")
if __name__ == "__main__":
    days = list(C.groupby("date").indices.items())
    taken = np.zeros(len(C), bool); D, CU, RC, NO, NS = [], [], [], [], []
    with Pool(3) as p:
        for d, ix, tk, cu, rc, no, ns in p.imap(run, days, chunksize=8):
            taken[ix] = tk; D.append(d); CU.append(cu); RC.append(rc); NO.append(no); NS.append(ns)
    np.savez(f"{B}/base.npz", taken=taken, dates=np.array(D), curve=np.array(CU, np.float32), rcurve=np.array(RC, np.float32),
             nopen=np.array(NO, np.int16), nshort=np.array(NS, np.int16))
    per = C.groupby("date").per.first()
    R = pd.Series([cu[-1] for cu in CU], index=D)
    for p in ("FIT", "CHECK", "T2"):
        x = R[per.reindex(R.index) == p]
        print(p, len(x), "R/day %.2f" % x.mean(), "lots/day %.1f" % (taken[(C.per == p).to_numpy()].sum() / len(x)))
