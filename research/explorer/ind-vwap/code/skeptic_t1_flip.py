"""Skeptic T4: monthly direction (up-rate of the high minus the low group) and time-of-day lean on the skeptic's own readings; descriptive, no new fit.
usage: skeptic_t1_flip.py SCRATCH RESULTS. 2-year backtest bars. Educational only - not financial advice."""
import json, sys; from pathlib import Path; import numpy as np, pandas as pd
S, R = Path(sys.argv[1]), sys.argv[2]; m = json.load(open(S / "pack/meta.json")); DT = m["dates"]; A = lambda n, h=0: np.load(S / f"sk1/{n}.npy", mmap_mode="r")[:, 6 + h:127 + h]
ok = (A("filled") == 0) & (A("filled", 1) == 0); up = np.asarray(A("c", 1) > A("c")); F1 = A("m1c", 1); sk = np.where(np.isfinite(F1), A("c", 1) > F1, np.nan); MO = np.array([d[:7] for d in DT]); o = []
def df(hi, lo, y, ds):
    k = np.isfinite(y); a, b, c, d = ((np.where(u & k, v, 0)).sum((1, 2)) for u, v in ((hi, y), (hi, 1), (lo, y), (lo, 1))); p, q = a.sum() / b.sum(), c.sum() / d.sum(); e = (a - p * b) / b.sum() - (c - q * d) / d.sum(); return 100 * (p - q), (p - q) / np.sqrt((e ** 2).sum() * len(e) / (len(e) - 1))
for q in sorted(set(MO)):
    if q < "2025-09": continue
    i = np.flatnonzero(MO == q); s = slice(i[0], i[-1] + 1); tr = slice(max(0, i[0] - 240), i[0]); k = ok[s]
    for v in ("v_reclaim", "v_touch", "v_sd"):
        x = A(v)[s]
        if v == "v_sd": z = A(v)[tr][ok[tr]]; lo, hi = np.nanquantile(z, [.2, .8])
        else: lo, hi = -1, 1
        d, t = df(k & (x >= hi), k & (x <= lo), up[s].astype(float), i); o.append((v, q, d, t))
M = pd.DataFrame(o, columns=["reading", "month", "hi_minus_lo_pts", "t"]); M.to_csv(R + "/skeptic_t1_flip.csv", index=False, float_format="%.5g")
for v, g in M.groupby("reading"): f = g[g.month < "2026-12"]; x = f.hi_minus_lo_pts.to_numpy(); print(v, "neg", (x < 0).sum(), "of", len(x), "mean", x.mean().round(2), "range", x.min().round(2), x.max().round(2), "sign changes", int((np.sign(x[1:]) != np.sign(x[:-1])).sum()), "sig+", (f.t > 1.96).sum(), "sig-", (f.t < -1.96).sum())
s = slice(np.flatnonzero(MO >= "2025-09")[0], None); x = A("v_sd")[s]; al = ok[s]; b = np.arange(6, 127)[None, :, None]
for nm, y in (("next bar", up[s].astype(float)), ("after first minute", sk[s])):
    for lb, w in (("all day", b > 0), ("12:03-14:00", (b >= 50) & (b <= 89))): print("below -2sd minus ALL rows", nm, lb, "%.2f t %.2f" % df(al & w & (x < -2), al & w, y, None), "| above +2sd", "%.2f t %.2f" % df(al & w & (x > 2), al & w, y, None))
