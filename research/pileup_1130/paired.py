"""PILEUP-1130: paired rho difference of each method vs A across walk-forward cells (H1 cells only: non-overlapping
test periods), mean and standard error. Usage: python research/pileup_1130/paired.py OUTDIR. Educational only - not financial advice."""
import sys

import numpy as np
import pandas as pd

out = sys.argv[1]
rows = []
for tag in ("live", "bench"):
    R = pd.read_csv(f"{out}/{tag}_wf_cells.csv", comment="#")
    for h in (1, 2):
        for tg in ("t_all", "t_cap"):
            x = R[(R.h == h) & (R.target == tg)].pivot(index="origin", columns="method", values="rho")
            y = R[(R.h == h) & (R.target == tg)].pivot(index="origin", columns="method", values="top10_avgR")
            for m in x.columns:
                d = x[m] - x["A"]
                rows.append(dict(data=tag, h=h, target=tg, method=m, cells=len(d), rho=x[m].mean(), d_rho=d.mean(),
                                 se=d.std(ddof=1) / np.sqrt(len(d)) if len(d) > 1 else np.nan, wins_vs_A=int((d > 0).sum()),
                                 top10_avgR=y[m].mean()))
P = pd.DataFrame(rows)
open(f"{out}/paired_vs_A.csv", "w").write("# Educational only - not financial advice. PILEUP-1130 paired rho vs A (paired.py).\n" + P.round(4).to_csv(index=False))
pd.set_option("display.width", 200)
print(P[P.h == 1].round(3).to_string(index=False))
