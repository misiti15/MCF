"""an1 (POST HOC, description): every eligible stock-bar 09:55-13:50 with its distance already travelled and hedged 60-min return. python an1_rows.py old|new
env B16_DATA, AN1_TMP. Definitions reused from panel.py. Educational only - not financial advice."""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd, panel as p
rg = sys.argv[1]; TMP = Path(os.environ["AN1_TMP"]); p.load(rg); A, ME, m = p.A, p.ME, p.SP; W, MINW = p.W, p.MINW; K = slice(p.K0, p.K1 + 1); nk = p.K1 - p.K0 + 1
days = np.array([x for x in ME["days"] if x not in p.HALF | p.BAD]); d0, d1 = ("2021-04-01", "2024-09-30") if rg == "old" else ("2025-05-28", "2026-12-23"); per = (days >= d0) & (days <= d1)
ev = pd.read_parquet(p.D / f"ev_{rg}.parquet", columns=["ev", "dir", "i", "t", "k"]); ev = ev[~ev.ev.isin([0, 4, 16])]; G = {i: g for i, g in ev.groupby("i")}
mC = p.ffill(m["c"]); m5 = mC / np.concatenate([m["o"][:, :1], mC[:, :-1]], 1) - 1; mv = np.r_[1:3]; out = []; pct = np.full((len(ME["sym"]), len(days)), np.nan, np.float32)
MO = np.where(np.isfinite(m["o"]), m["o"], np.c_[np.full((len(days), 1), np.nan), mC[:, :-1]]); fwd = lambda O: O[:, p.K0 + 13:p.K1 + 14] / O[:, p.K0 + 1:p.K1 + 2] - 1; MF = fwd(MO)
for i in range(1, len(ME["sym"])):
    if not ME["etb"][i]: continue
    q = p.daily(A[i], ME["days"], ME["f"][i]); o9, o950 = q["o"][:, 0], q["o"][:, 4]; a = q["atr"] / q["pc"]; T = len(a)
    ok = (q["rawp"] >= 5) & (q["adv"] >= 50e6) & (a >= .015) & (a <= .12) & np.isfinite(o9) & np.isfinite(o950) & (q["jump"] <= .4); good = np.isfinite(o9) & (q["jump"] <= .4)
    C0 = p.ffill(q["c"]); C = C0.copy(); C[~good] = np.nan; r5 = C / np.concatenate([o9[:, None], C[:, :-1]], 1) - 1; g = np.isfinite(r5).all(1)
    beta = np.clip(p.roll(np.where(g, (r5 * m5).sum(1), np.nan)[:, None], W, MINW)[:, 0] / p.roll(np.where(g, (m5 ** 2).sum(1), np.nan)[:, None], W, MINW)[:, 0], .2, 2.5); ok &= np.isfinite(beta); pct[i, ok] = a[ok]; ok &= per
    if not ok.any(): continue
    f = np.isfinite(q["c"]); live = f | np.c_[np.zeros((T, 1), bool), f[:, :-1]] | np.c_[np.zeros((T, 2), bool), f[:, :-2]]
    O = np.where(np.isfinite(q["o"]), q["o"], np.c_[np.full((T, 1), np.nan), C0[:, :-1]]); h = (fwd(O) - beta[:, None] * MF) * 1e4
    vw = np.nancumsum((q["h"] + q["l"] + q["c"]) / 3 * q["v"], 1) / np.maximum(np.cumsum(q["v"], 1), 1); at = q["atr"][:, None]
    fl = np.zeros((T, p.NB), np.int8); near = np.zeros((T, p.NB), np.int8)                      # fl = an event fires for the first time on this bar; near = within the last 30 minutes
    if i in G: fl[G[i].t, G[i].k] = 1
    for s in range(6): near[:, s:] |= fl[:, :p.NB - s]
    u = (ok[:, None] & live)[:, K] & np.isfinite(h); t, k = np.nonzero(u); x = lambda y: y[:, K][t, k]
    out.append(dict(i=np.full(len(t), i, np.int16), t=t.astype(np.int16), k=(k + p.K0).astype(np.int8), h=h[t, k].astype(np.float32), pc=x((C - q["pc"][:, None]) / at).astype(np.float32), o950=x((C - o950[:, None]) / at).astype(np.float32), vw=x((C - vw) / at).astype(np.float32), fl=x(fl), near=x(near)))
R = {c: np.concatenate([o[c] for o in out]) for c in out[0]}; del out
ter = np.full(pct.shape, -1, np.int8)
for t in np.flatnonzero(per):
    v = np.isfinite(pct[:, t]); ter[v, t] = np.searchsorted(np.quantile(pct[v, t], [1 / 3, 2 / 3]), pct[v, t]) if v.sum() >= 30 else -1
R["ter"] = ter[R["i"], R["t"]]; key = (R["t"].astype(np.int64) * nk + R["k"] - p.K0) * 3 + R["ter"]; n = np.bincount(key, minlength=len(days) * nk * 3); b = np.bincount(key, R["h"], len(n)) / np.where(n >= 10, n, np.nan); R["b"] = b[key].astype(np.float32)
for c, v in R.items(): np.save(TMP / f"{rg}_{c}.npy", v)
np.save(TMP / f"{rg}_days.npy", days); print(rg, len(key), "rows", per.sum(), "days", "event bars", R["fl"].mean().round(4), "near", R["near"].mean().round(4))
