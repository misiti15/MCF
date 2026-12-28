"""Skeptic, TEST 2: refit with another seed (row draw AND trees), own logistic code, plus placebos. 2-year backtest bars. Educational only.
Versions: FULL, NOVWAP, PLUS; PLACEBO = PLUS with the 13 v_* columns taken from another session of the same block (train sessions swap among
themselves, test sessions among themselves; same name, same bar, one swap per day so day-level clumping is kept); PLUS10 = [added] PLUS without the 3 market readings.
usage: PACK= SK= python skeptic_t2_fit.py month..."""
import json, os, sys, time
from pathlib import Path
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as H
PK, O = Path(os.environ["PACK"]), Path(os.environ["SK"]); m = json.load(open(PK / "meta.json")); dates = m["dates"]; g0 = m["g0"]; mon = np.array([d[:7] for d in dates]); W = 121 * 200
C, F, A = (np.load(PK / f"raw_{n}.npy", mmap_mode="r") for n in ("c", "filled", "atr")); b = slice(g0, g0 + 121); b1 = slice(g0 + 1, g0 + 122)
live = ((F[:, b] == 0) & np.isfinite(A[:, b]) & (F[:, b1] == 0) & np.isfinite(C[:, b1])).ravel(); Y = (C[:, b1] > C[:, b]).ravel().astype(np.float32)
VW, mi, cx = m["vwap"], m["micro"], m["ctx"]; OLD = {"vwap_atr", "vwap_z"}; MK = {"v_breadth", "v_spy_sd", "v_qqq_pct"}; allc = list(dict.fromkeys(mi + cx + VW)); SEED = 11
lg = lambda p: np.log(p / (1 - p)); ex = lambda z: 1 / (1 + np.exp(-z))
load = lambda c, i: np.load(PK / f"{c}.npy", mmap_mode="r").reshape(-1)[i].astype(np.float32)
def logistic(X, y, tod, s, Xt, todt, st, l2=100.):
    """own code: standardise on TRAIN only, 5 time dummies, optional name intercepts (block elimination), ridge, IRLS"""
    mu, sd = np.nanmean(X, 0, dtype=float), np.nanstd(X, 0, dtype=float); sd[~(sd > 0)] = 1
    d = lambda Z, t: np.concatenate([np.nan_to_num(np.clip((Z - mu) / sd, -5, 5)), t[:, None] == np.arange(5)], 1).astype(np.float32)
    D = d(X, tod); n = D.shape[1]; be = np.zeros(n); G = 200 if s is not None else 1; s = s if s is not None else np.zeros(len(y), int); st = st if st is not None else np.zeros(len(Xt), int); u = np.zeros(G); b0 = lg(y.mean(dtype=float))
    for _ in range(8):
        p = ex(b0 + D @ be + u[s]); w = p * (1 - p); r = y - p; WD = D * w[:, None].astype(np.float32); K = (D.T @ WD).astype(float) + l2 * np.eye(n); dg = np.bincount(s, w, G) + l2
        B = np.stack([np.bincount(s, WD[:, j], G) for j in range(n)]); ga, gu = D.T @ r - l2 * be, np.bincount(s, r, G) - l2 * u; da = np.linalg.solve(K - (B / dg) @ B.T, ga - B @ (gu / dg)); du = (gu - B.T @ da) / dg; be += da; u += du
        if max(abs(da).max(), abs(du).max()) < 1e-5: break
    return ex(b0 + d(Xt, todt) @ be + u[st])
for x in sys.argv[1:]:
    t0 = time.time(); t = np.flatnonzero(mon == x); a = max(0, t[0] - 240); tr = np.flatnonzero(live[a * W:t[0] * W]) + a * W; te = np.flatnonzero(live[t[0] * W:(t[-1] + 1) * W]) + t[0] * W; assert tr.max() < te.min()
    rg = np.random.default_rng(SEED); s = np.sort(rg.choice(tr, 1_000_000, replace=False)); y = Y[s]; q = np.arange(len(dates)); q[a:t[0]] = a + rg.permutation(t[0] - a); q[t] = t[0] + rg.permutation(len(t))
    sw = lambda i: q[i // W] * W + i % W; td = lambda i: np.searchsorted([60, 150, 270, 330], ((i // 200) % 121 + g0 + 1) * 3)
    X = np.column_stack([load(c, s) for c in allc] + [load(c, sw(s)) for c in VW]); Xt = np.column_stack([load(c, te) for c in allc] + [load(c, sw(te)) for c in VW]); ix = {c: j for j, c in enumerate(allc + ["P_" + c for c in VW])}
    V = dict(FULL=[], PLUS=VW, PLACEBO=["P_" + c for c in VW], NOVWAP=None, PLUS10=[c for c in VW if c not in MK])
    for v, add in V.items():
        if (O / f"{v}_{x}.npy").exists(): continue
        k1 = [ix[c] for c in ([c for c in mi if c not in OLD] if add is None else mi + add)]; k2 = [ix[c] for c in ([c for c in cx if c not in OLD] if add is None else cx + add)]
        g = H(max_iter=300, learning_rate=.04, max_leaf_nodes=31, min_samples_leaf=5000, l2_regularization=1., early_stopping=False, random_state=SEED).fit(X[:, k1], y).predict_proba(Xt[:, k1])[:, 1]
        l = logistic(X[:, k1], y, td(s), None, Xt[:, k1], td(te), None); c = logistic(X[:, k2], y, td(s), s % 200, Xt[:, k2], td(te), te % 200); np.save(O / f"{v}_{x}.npy", ex((lg((g + l) / 2) + lg(c)) / 2).astype(np.float32)); np.save(O / f"L{v}_{x}.npy", ex((lg(l) + lg(c)) / 2).astype(np.float32))
    print(x, round(time.time() - t0), "s", flush=True)
print("DONE")
