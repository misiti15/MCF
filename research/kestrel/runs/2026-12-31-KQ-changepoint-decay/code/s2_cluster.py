"""KQ-07 SKEPTIC 2 - shared-day clustering and the dominant session in the false-alarm rate (POST HOC, in no bar).
Educational only - not financial advice.

Source: Live (paper run 1), R after LR8 costs, arena, DEV only (idx 0..39, before ARENA 12-02), X1, my worlds
(seed 91310000 + w, w = 2000..3999), FROZEN thresholds, no planted change.
  * s.e. of the pooled false-alarm rate: naive (pairs independent) vs clustered by world (shared days)
  * false-alarm rate of streams whose sessions 16..45 contain 11-25 (idx 36) vs those that do not
"""
import json
import numpy as np
import s2_core as C

names, VAL, LOTS, ACT = C.load_dev()
D = C.day_draws(C.MY_SEED, 2000, 4000)
W, S = D.shape[0], len(names)
fa = {c: np.zeros((S, W), bool) for c in C.CFG}
has = np.zeros((S, W), bool)
for i in range(S):
    X, N = C.streams(D, i, VAL, LOTS, ACT)
    for w in range(W):
        k = D[w][ACT[i][D[w]]][:60]
        has[i, w] = (k[15:45] == 36).any()
    st = C.all_stats(X, N)
    for c in C.CFG:
        fa[c][i] = st[c][:, 15:45].max(1) >= C.FROZEN[c]
out = {"streams_with_1125_in_16_45": float(has.mean())}
for c in C.CFG:
    p = fa[c].mean(); pw = fa[c].mean(0); cnt = fa[c].sum(0)
    naive = np.sqrt(p * (1 - p) / (S * W)); cl = pw.std(ddof=1) / np.sqrt(W)
    out[c] = dict(far=float(p), se_naive=float(naive), se_world_clustered=float(cl), design_effect=float((cl / naive) ** 2),
                  far_with_1125=float(fa[c][has].mean()), far_without_1125=float(fa[c][~has].mean()),
                  alarms_per_world_mean=float(cnt.mean()), alarms_per_world_var=float(cnt.var(ddof=1)),
                  worlds_with_8plus_of_42=float((cnt >= 8).mean()), binomial_8plus=float(1 - __import__("scipy.stats").stats.binom.cdf(7, S, p)))
(C.RES / "s2_cluster.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
