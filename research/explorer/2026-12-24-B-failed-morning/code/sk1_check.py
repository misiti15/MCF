"""Skeptic 1 follow-up: the one off day, bootstrap t of the control differences, trigger alternative, daily-bar scan. Uses only sk1_rebuild.
Educational only - not financial advice"""
import numpy as np, pandas as pd, glob, sk1_rebuild as S
from sk1_rebuild import *
T = pd.read_parquet(f"{DATA}/ev_TEST.parquet"); T = T[(T.day == "2026-10-29") & (T.grp == "common")].set_index("sym"); d = "2026-10-29"
t = one(d, *EV[d], keep=True)[1].set_index("sym"); u = T.reindex(t.index); q = (t.beta - u.beta).abs().sort_values()[::-1]; print("largest beta gaps", q.head(4).to_dict(), "nb", u.nb[q.index[:4]].to_dict())
flt = lambda v: np.ceil(v.rank(method="first") / len(v) * 5); a, b = flt(u.beta), pd.Series(q5(u.beta.to_numpy()), t.index); m = pd.Series(q5(t.beta.to_numpy()), t.index); print("n", len(t), "beta fifth moves: float vs integer ceiling", int((a != b).sum()), "| my beta vs theirs", list(t.index[m != b]), "beta mine/theirs", t.beta[m != b].tolist(), u.beta[m != b].tolist())
E, K, bb = run()
for d in DAYS:
    n = Z[d]["d_ret"]
cal = sorted(set(E.index) | set(K.day)); ix = {c: i for i, c in enumerate(cal)}; nc = K.groupby("event").size(); Q = E[E.index.isin(nc.index)]; w = 1 / nc.reindex(K.event).to_numpy(); i1 = np.array([ix[c] for c in Q.index]); i2 = np.array([ix[c] for c in K.day])
for c in ("fin1", "fin2"):
    for p in ("TEST", "ALL"):
        r1 = (Q.index >= "2026") | (p == "ALL"); r2 = (K.event >= "2026").to_numpy() | (p == "ALL"); O = []
        for seed in (1, 2, 3):
            g = np.random.default_rng(seed); B = [np.bincount(g.integers(0, len(cal), len(cal)), minlength=len(cal)) for _ in range(4000)]
            D = [np.average(Q[c], weights=x[i1] * r1) - np.average(K[c], weights=x[i2] * w * r2) for x in B]; D0 = np.average(Q[c], weights=1. * r1) - np.average(K[c], weights=w * r2); O.append((round(D0 / np.std(D), 2), round(float(np.mean(np.array(D) <= 0)), 3)))
        print(c, p, "diff", round(D0, 2), "(boot t, share of draws <= 0) by seed", O)
def alt(m):                                                    # bar before judged with the extreme known at that time
    on = lambda k: (lambda j, x: abs(x) >= .2 and np.sign(x) * m[k] <= -.05)(*ext(m, k))
    for k in range(16, 54):
        if on(k) and not on(k - 1): return (k, *ext(m, k))
A = {d: q for d in DAYS if (q := alt(M[d]))}; print("alternative reading of 'the bar before was not': events", len(A), "changed", [(d, EV.get(d, (0,))[0], A.get(d, (0,))[0]) for d in sorted(set(A) | set(EV)) if A.get(d) != EV.get(d)])
mar = {d: abs(-np.sign(x) * M[d][k] - .05) for d, (k, j, x) in EV.items()}; print("events within 0.005 ATR of the trigger line:", sum(v < .005 for v in mar.values()), "| within 0.005 of the 0.20 floor:", sum(abs(q[2]) < .205 for q in EV.values()))
F = sorted(glob.glob(DATA + "/panel/????-??-??.npz")); L = {}; prev = ""; bad = []
for f in F:
    d = f[-14:-4]
    with np.load(f) as z:
        sy, pc, o, cl, r, pv = z["sym"], z["pc"], z["o"][:, 0], carry(z["c"].astype(float))[:, -1], z["d_ret"], str(z["prev"]); at, i = z["atr"], list(z["sym"]).index("SPY")
    if L:
        e = np.nanmedian([abs(p / L[s] - 1) * 1e4 for s, p in zip(sy, pc) if s in L]); 
        if pv != prev or e > 20: bad.append((d, pv, prev, round(float(e), 1), d in EV))
    if d in ("2026-12-03", "2026-12-16"): print(d, "SPY open", o[i], "pc", pc[i], "last daily returns", (r[i, -3:] * 1e4).round(0), "median |open/pc-1| bp", round(float(np.nanmedian(abs(o / pc - 1)) * 1e4), 1), "dup symbols", len(sy) - len(set(sy)))
    L = dict(zip(sy, cl)); prev = d
print("days whose previous close is not the previous panel close (day, prev, expected, median bp, is event):", bad)
