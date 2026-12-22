"""DECAY-1222 ADDED AFTER SCORING: post-ARENA subset (cutoffs 11-20 / 11-27, future = trades from 12-02 only, >= 5 of
them): clustered slope and the shrink fit on that subset alone. Educational only - not financial advice."""
import json

import numpy as np
import pandas as pd

R = pd.read_csv("research/decay_1222/rows.csv")
D = R[(R.H == 15) & (R.cut >= "2026-11-20") & (R.fn_post >= 5)].dropna(subset=["fut_post"]).reset_index(drop=True)
D["fut"] = D["fut_post"]


def cr(d):
    X = np.c_[np.ones(len(d)), d.avg.values]; y = d.fut.values
    Xi = np.linalg.inv(X.T @ X); b = Xi @ X.T @ y; e = y - X @ b; M = np.zeros((2, 2))
    for _, idx in d.groupby("setup").indices.items():
        s = X[idx].T @ e[idx]; M += np.outer(s, s)
    G = d.setup.nunique(); V = G / (G - 1) * Xi @ M @ Xi
    return float(b[0]), float(b[1]), float(np.sqrt(V[1, 1]))


KS = np.r_[np.arange(0, 2001, 5), 1e9]; PRI = np.round(np.arange(-0.30, 0.2001, 0.005), 3)


def fit(d):
    n, a, y = d.n.values[:, None], d.avg.values[:, None], d.fut.values[:, None]; best = (np.inf, 0, 0)
    for p in PRI:
        mse = ((n / (n + KS) * a + KS / (n + KS) * p - y) ** 2).mean(0); j = int(mse.argmin())
        if mse[j] < best[0]: best = (float(mse[j]), float(KS[j]), float(p))
    return best


def mse(d, k, p):
    return float(((d.n / (d.n + k) * d.avg + k / (d.n + k) * p - d.fut) ** 2).mean())


a, b, se = cr(D); f = fit(D)
rng = np.random.default_rng(7); S = D.setup.unique(); bk = []
for _ in range(500):
    pick = rng.choice(S, len(S)); bd = pd.concat([D[D.setup == s] for s in pick]); bk.append(fit(bd)[1:])
ks = np.array([x[0] for x in bk]); ps = np.array([x[1] for x in bk])
G = D[(D.avg > 0) & (D.exbest > 0)]
out = dict(rows=len(D), setups=int(D.setup.nunique()), a=a, b=b, se_b=se, k=f[1], prior=f[2], mse_fit=f[0],
           mse_current=mse(D, 150, -0.10), mse_mean=float(((D.fut - D.fut.mean()) ** 2).mean()),
           k_p10=float(np.percentile(ks, 10)), k_p50=float(np.percentile(ks, 50)), k_p90=float(np.percentile(ks, 90)),
           k_inf_share=float((ks >= 1e9).mean()), prior_p10=float(np.percentile(ps, 10)), prior_p90=float(np.percentile(ps, 90)),
           cand_like=dict(rows=len(G), past=float(G.avg.mean()), future=float(G.fut.mean()), fut_pos=float((G.fut > 0).mean())))
res = json.load(open("research/decay_1222/results.json")); res["added_after_scoring"]["post_arena_fit"] = out
json.dump(res, open("research/decay_1222/results.json", "w"), indent=1, default=lambda o: None if o is None else float(o))
print(json.dumps(out, indent=1))
