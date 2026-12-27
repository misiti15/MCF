"""B17 skeptic 2 (statistics), step 1: own rebuild of day sums per cell from trades_*.parquet. python sk2_sums.py old|new. Does not use score.py.
Writes $SK2/sums_<rg>.npz (scratch). Educational only - not financial advice."""
import os, sys, pickle
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq
D = Path(os.environ["B16_DATA"]); OUT = Path(os.environ["SK2"]); ROOT = Path(__file__).resolve().parents[4]
rg = sys.argv[1]; lo, hi = dict(old=("2021-04-01", "2024-09-30"), new=("2025-05-28", "2026-12-23"))[rg]
days = np.load(D / f"days_{rg}.npy", allow_pickle=True).astype(str); keep = np.flatnonzero((days >= lo) & (days <= hi)); T = len(keep); a, b = int(keep[0]), int(keep[-1])
p = pd.read_csv(ROOT / "research/gen_pool_1222/pool.csv"); grp = (p.mechanism_class + " " + p.side).to_numpy(); names = sorted(set(grp)); gi = np.array([names.index(x) for x in grp])
ST = ("25", "50", "100"); acc = {}; NC = 700      # cell id: event*20 + up*2 + follow (<400); 400 + group for pool; 500 short / 501 long control
def add(k, c, d, v): acc[k] = acc.get(k, 0) + np.bincount(c * T + d, v, minlength=NC * T).reshape(NC, T)
cols = ["src", "fam", "t", "k", "side", "style", "cent", "atrbp", "gap3"] + [f"{w}{x}{s}" for w in "ghk" for x in "HT" for s in ST]
f = pq.ParquetFile(D / f"trades_{rg}.parquet"); tot = drop = 0; imp = []
for g in range(0, f.num_row_groups, 60):
    e = f.read_row_groups(range(g, min(g + 60, f.num_row_groups)), columns=cols).to_pandas(); e = e[(e.t >= a) & (e.t <= b)]; ok = e[[f"g{x}{s}" for x in "HT" for s in ST]].notna().all(axis=1); tot += len(e); drop += int((~ok).sum()); e = e[ok]
    src, fam = e.src.to_numpy(), e.fam.to_numpy(int); d = e.t.to_numpy(int) - a; fo = (e["style"].to_numpy() > 0).astype(int)
    c = np.where(src == 0, fam // 10 * 20 + fam % 10 * 2 + fo, np.where(src == 1, 400 + gi[np.minimum(fam, 199)], 500 + (e.side.to_numpy() > 0)))
    imp.append(pd.DataFrame(dict(c=c, s=e.side.to_numpy())).drop_duplicates()); one = np.ones(len(e)); add("n", c, d, one)
    cent, atr = e.cent.to_numpy(float), e.atrbp.to_numpy(float); tier = np.where(e.gap3, 3., 1.); ent = (cent + 1) * np.where(e.k.to_numpy() < 11, 1.4, 1.); add("cost", c, d, tier * (ent + np.maximum(cent, 1)) + 1.4)
    for x in "HT":
        base = None
        for s in ST:
            gr = e[f"g{x}{s}"].to_numpy(float); h = e[f"h{x}{s}"].to_numpy(float); k = e[f"k{x}{s}"].to_numpy(); C = tier * (ent + np.where(k == 2, np.maximum(2 * cent, 4), np.where(k == 1, 0, np.maximum(cent, 1)))) + 1.4; R = (gr - C) / (float(s) / 100 * atr)
            add(f"N{x}{s}", c, d, R)
            if base is None: base = (gr, h, gr - C, R, k); add(f"K{x}", c, d, (k == 2) * 1.)
            else: add(f"P{x}{s}", c, d, gr - base[0]); add(f"Q{x}{s}", c, d, h - base[1]); add(f"B{x}{s}", c, d, gr - C - base[2]); add(f"D{x}{s}", c, d, R - base[3]); add(f"PP{x}{s}", c, d, (gr - base[0]) ** 2)
from panel import HALF, BAD
cal = pickle.load(open(D / f"meta_{rg}.pkl", "rb"))["days"]; U = np.array([z not in HALF | BAD for z in cal]); q = np.load(D / f"cube_{rg}.npy", mmap_mode="r")[0, 0]; spy = (q[U][:, 77] / q[U][:, 4] - 1)[keep]
im = pd.concat(imp).drop_duplicates(); assert im.c.is_unique, "a cell mixes long and short"
u = np.flatnonzero(acc["n"].sum(1) > 0); side = im.set_index("c").s.reindex(u).to_numpy(); print(rg, "rows", tot, "dropped", drop, "days", T, "cells", len(u)); assert not ((days[keep] >= "2024-11-01") & (days[keep] <= "2025-02-28")).any()
np.savez_compressed(OUT / f"sums_{rg}.npz", cell=u, side=side, days=days[keep], spy=spy, names=np.array(names), **{k: v[u] for k, v in acc.items()})
