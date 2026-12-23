"""ADDED AFTER SCORING (labelled in NOTES.md). Educational only - not financial advice.
A1 conditional discrimination at k active: flagged (avg<=0 & w/o best<=0) vs passed, forward R after the k-th active day.
A2 sessions needed for a call (day-level noise).  A3 SPRT 'clear' calls and their forward R."""
import json
import numpy as np, pandas as pd
from seq import *
from score import boot_diff, fwd, trS
out = {}
tl = timelines(tr, ss)
test = set(SP["by_setup"]["test"]); fit = set(SP["by_setup"]["fit"])
def flag_at(rows, k):
    S = n = act = 0; ds = []
    for i, (d, s, c) in enumerate(rows):
        S += s; n += c
        if c > 0:
            act += 1; ds.append((s, c))
        if act == k and c > 0:
            wb = float("nan") if len(ds) < 2 else (S - max(ds)[0]) / (n - max(ds)[1])
            return d, (S / n <= 0 and wb <= 0)
    return None, None
for k in [3, 5, 8, 12]:
    for part, P in [("fit", fit), ("test", test)]:
        A, B = [], []
        for s in P:
            if s not in tl: continue
            d, f = flag_at(tl[s], k)
            if d is None: continue
            x = fwd(s, d)
            if x[1] == 0: continue
            (A if f else B).append(x)
        out[f"A1_bysetup_k{k}_{part}"] = boot_diff(A, B)
    # OOT: decision on data < cutoff (setups with >= k active before cutoff), forward = 12-02..12-21
    tlp = timelines(tr, ss, maxdate=CUT)
    post = truth.record(tr[tr.date >= CUT]).set_index("setup")
    A, B = [], []
    for s, rows in tlp.items():
        act = [r for r in rows if r[2] > 0]
        if len(act) < k or s not in post.index: continue
        S = sum(r[1] for r in rows); n = sum(r[2] for r in rows); b = max(act, key=lambda r: r[1])
        f = S / n <= 0 and (S - b[1]) / (n - b[2]) <= 0
        (A if f else B).append((float(post.loc[s, "total_r"]), int(post.loc[s, "trades"])))
    out[f"A1_oot_k{k}"] = boot_diff(A, B)
# A2: day-level noise
day = tr.groupby(["setup", "date"]).r.agg(["sum", "size", "mean"]).reset_index()
sd_mean = day.groupby("setup")["mean"].std()
nd = day.groupby("setup").size()
sdm = float(sd_mean[nd >= 10].median())
out["A2_median_sd_of_session_mean_R"] = round(sdm, 3)
out["A2_sessions_for_SE_0.05"] = round((sdm / 0.05) ** 2, 1)
out["A2_sessions_to_separate_0_vs_-0.10_(a=.10,power=.80)"] = round(((1.2816 + 0.8416) * sdm / 0.10) ** 2, 1)
# design effect cross-check: trades/session and within-day correlation
tps = day["size"].median(); out["A2_median_trades_per_active_session"] = float(tps)
# A3 SPRT clears
from seq import run_rule, hyper, FamPrior, RULES
H = hyper(tr[tr.setup.isin(fit)])
for nm in ["R2a", "R2b", "R2c", "R2d"]:
    res = run_rule(RULES[nm], tl, H)
    for part, P in [("fit", fit), ("test", test)]:
        cl = [s for s in P if s in res and res[s]["clear"] is not None]
        vc = V.loc[cl].verdict.value_counts().to_dict()
        x = [fwd(s, tl[s][res[s]["clear"]][0]) for s in cl]
        out[f"A3_{nm}_{part}_cleared"] = dict(n=len(cl), verdicts=vc, fwd_avg=round(sum(a[0] for a in x) / max(1, sum(a[1] for a in x)), 4),
                                             median_active=float(np.median([sum(1 for r in tl[s][:res[s]['clear'] + 1] if r[2] > 0) for s in cl])) if cl else None)
json.dump(out, open("extra.json", "w"), indent=1)
for k, v in out.items(): print(k, v)
