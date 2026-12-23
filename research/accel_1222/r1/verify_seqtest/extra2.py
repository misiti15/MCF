"""ADDED AFTER SCORING (A4): is the OOT flag discrimination arena-specific? Same flag (cumulative avg<=0 & w/o best<=0,
>= k active before the cutoff), forward window = next 10 sessions, cutoffs pre-ARENA and post. Educational only."""
import json
import numpy as np, pandas as pd
from seq import *
from score import boot_diff
dates = sorted(tr.date.unique())
out = {}
for cut in ["2026-10-27", "2026-11-04", "2026-11-11", "2026-11-18", "2026-12-02", "2026-12-08"]:
    i = dates.index(cut); fwdd = dates[i:i + 10]
    for k in [5, 8]:
        tlp = timelines(tr, ss, maxdate=cut)
        post = truth.record(tr[tr.date.isin(fwdd)]).set_index("setup")
        A, B = [], []
        for s, rows in tlp.items():
            act = [r for r in rows if r[2] > 0]
            if len(act) < k or s not in post.index: continue
            S = sum(r[1] for r in rows); n = sum(r[2] for r in rows); b = max(act, key=lambda r: r[1])
            f = S / n <= 0 and (S - b[1]) / (n - b[2]) <= 0
            (A if f else B).append((float(post.loc[s, "total_r"]), int(post.loc[s, "trades"])))
        out[f"{cut}_k{k}_fwd{fwdd[0]}..{fwdd[-1]}"] = boot_diff(A, B)
        print(cut, k, fwdd[-1], out[f"{cut}_k{k}_fwd{fwdd[0]}..{fwdd[-1]}"], flush=True)
json.dump(out, open("extra2.json", "w"), indent=1, default=float)
