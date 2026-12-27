"""B16 skeptic 1, POST HOC (4 cells: E10 DOWN, 60 and 120 min, both periods): when the exit bar has no print (halt), use the first real open after it instead of the last known price.
python sk1_halts.py . Educational only - not financial advice."""
import os, pickle
from pathlib import Path
import numpy as np, pandas as pd
from sk1_rebuild import DATA, read, SHORT_DAYS, DROPPED
R = []
for rg, lo, hi in (("old", "2021-04-01", "2024-09-30"), ("new", "2025-05-28", "2026-12-23")):
    e = pd.read_parquet(DATA / f"ev_{rg}.parquet"); x = pd.read_parquet(DATA / f"OUT_{rg}.parquet", columns=["h60", "h120"]); k = (e.ev == 10) & (e.dir == -1) & e.date.between(lo, hi) & (e.ter >= 0); z = pd.concat([e[k], x[k]], axis=1); sy = pickle.load(open(DATA / f"meta_{rg}.pkl", "rb"))["sym"]
    me = pickle.load(open(DATA / f"meta_{rg}.pkl", "rb")); A = np.load(DATA / f"cube_{rg}.npy", mmap_mode="r"); pos = {d: j for j, d in enumerate(me["days"])}
    z["miss"] = [any(np.isnan(A[r.i, 0, pos[r.date], r.k + 1 + w]) for w in (0, 12, 24)) for r in z.itertuples()]
    z["a60"], z["a120"] = z.h60, z.h120; fixes = {60: 0, 120: 0}; big = []; spy = read("SPY", rg).set_index(["date", "m"]).open
    for i, g in z[z.miss].groupby("i"):
        d = read(sy[i], rg); d = d[d.date.isin(g.date)]
        for r in g.itertuples():
            q = d[d.date == r.date].set_index("m"); en = 570 + 5 * (r.k + 1)
            nx = q.index[q.index >= en]
            for h in (60, 120):
                if en in q.index and en + h in q.index: continue
                out = q.index[q.index >= en + h]; m0 = nx[0] if len(nx) else None
                if m0 is None: continue
                px = float(q.open[out[0]]) if len(out) else float(q.close.iloc[-1]); m1 = out[0] if len(out) else 955
                v = 1e4 * (px / float(q.open[m0]) - 1 - r.beta * (float(spy[(r.date, m1)]) / float(spy[(r.date, m0)]) - 1)); old = z.at[r.Index, f"a{h}"]; z.at[r.Index, f"a{h}"] = v; fixes[h] += 1
                if abs(v - old) > 300: big.append((sy[i], r.date, h, round(old), round(v)))
    for h in (60, 120):
        row = dict(period=rg, min=h, events=len(z), repriced=fixes[h])
        for c in ("h", "a"):                    # printed for the BUYER of the drop (positive = the fade pays), before costs
            g = z.groupby("date")[f"{c}{h}"].agg(["mean", "size"]); g = np.sort(g["mean"][g["size"] >= 3])[::-1]
            row |= {f"{c}_days": len(g), f"{c}_move": g.mean(), f"{c}_t": g.mean() / (g.std(ddof=1) / len(g) ** .5), f"{c}_trade": z[f"{c}{h}"].mean(), f"{c}_wo_best": g[1:].mean(), f"{c}_best_share": g[0] / g.sum()}
        R.append(row)
    print(rg, big)
o = pd.DataFrame(R); print(o.to_string()); o.to_csv(Path(__file__).resolve().parents[1] / "results/sk1_halts.csv", index=False, float_format="%.3f")
