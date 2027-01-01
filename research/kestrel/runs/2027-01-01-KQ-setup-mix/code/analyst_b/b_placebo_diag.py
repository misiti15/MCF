"""Educational only - not financial advice.

KQ-16 analyst B, POST-HOC diagnostic (not registered, written after T5 was seen; not a configuration, no word rests
on it). T5 as registered shuffles the flag inside (setup, session), which keeps each setup's session mix of A and B
lots. The level-2 fixed-effects gap F does not remove that mix, so the registered placebo need not centre on 0.
This script shuffles the flag inside the SETUP only (across sessions) to show where the placebo mean comes from.
  PYTHONPATH=$S/pylib python3 b_placebo_diag.py <b_outdir> <run folder>      (cwd = code-branch checkout)
"""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = sys.argv[:3] + ["--lib"]
from b_split import split

BD, RUN = sys.argv[1], sys.argv[2]
L = pd.read_parquet(os.path.join(BD, "lots_b.parquet"))
P = L[(L.date <= "2026-11-19") & (L.graveyard == 0)]
pops = {"C1": (P[(P.side_lbl == "short") & (P.c1_third != "mid")], lambda d: (d.c1_third == "wide").astype(int)),
        "C3": (P[P.c3_third.isin(["low", "high"])], lambda d: (d.c3_third == "low").astype(int)),
        "C2": (P[(P.acct == "primary") & (P.c2_core == 1)], lambda d: d.before13.astype(int))}
rng = np.random.default_rng(1602)
out = {}
for cut, (d, ff) in pops.items():
    flag = ff(d).to_numpy()
    cell = pd.factorize(d.strategy)[0]
    fs = flag[np.argsort(cell, kind="stable")]
    dates, grp, r = d.date.to_numpy(), d.strategy.to_numpy(), d.r.to_numpy()
    real = split(dates, grp, flag, r)
    F, T = [], []
    for _ in range(1000):
        o = np.lexsort((rng.random(len(cell)), cell))
        nf = np.empty(len(cell), int)
        nf[o] = fs
        s = split(dates, grp, nf, r)
        F.append(s["F"]); T.append(s["t_F"])
    F, T = np.array(F), np.array(T)
    out[cut] = {"real_F": real["F"], "within_setup_shuffle_mean_F": float(F.mean()), "sd_F": float(F.std()),
                "share_abs_t_gt_2.04": float((np.abs(T) > 2.04).mean()), "p99_abs_t": float(np.percentile(np.abs(T), 99))}
json.dump(out, open(os.path.join(RUN, "data", "analyst_b", "placebo_diag_b.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
