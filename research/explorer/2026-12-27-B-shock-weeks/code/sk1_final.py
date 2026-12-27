"""sk1: scramble test on the study's OWN scorer (score.tests) incl. random missing prints; I2 with forward fill; interval; episode gaps. Educational only - not financial advice."""
import numpy as np, pandas as pd, sk1_rebuild as k, score, lib
R = k.R; g = np.random.default_rng(9); sh = pd.read_csv(R + "/sk1_shockdays.csv"); B = k.bars(set(sh.date)); E = pd.read_parquet(k.D + "/elig.parquet"); E = E[E.date.isin(set(B))]; ed = {a: q.set_index("sym") for a, q in E.groupby("date")}
t = lib.shock(); t = t[t.shock]; print("shock set equal:", set(t.date) == set(sh.date), len(t), "lib episodes", t.ep.nunique(), "strict <10:", sh.ep.nunique())
pr = t.assign(gap=t.n.diff()); print("episode gaps of 7-13 sessions:", pr[pr.gap.between(7, 13)][["date", "ep", "gap"]].values.tolist())
class P:  # record which stocks are picked: give the scorer returns that encode nothing, compare via argsort inputs
    pass
orig = np.argsort; log = []
def spy_sort(a, *q, **w): r = orig(a, *q, **w); log.append((a.copy(), r.copy())); return r
T = [("S1", 9), ("S2", 3), ("S3", 3), ("S4", 3), ("S5", 33)]; bad = {q: 0 for q, _ in T}; lost = 0; idx_bad = 0; tot = 0; rows = []
def prep(x): c = score.ff(x[:, 1].copy()); o = x[:, 0].copy(); return np.where(np.isfinite(o), o, np.c_[np.full(len(o), np.nan), c[:, :-1]]), c
for day in sorted(B):
    s, x = B[day]; e = ed[day]; mi = [list(s).index(q) for q in ("SPY", "QQQ")]; j = np.array([i for i, a in enumerate(s) if a not in ("SPY", "QQQ") and a in e.index]); ee = e.loc[s[j]].assign(gapm=e.loc["SPY", "gap"])
    def run(y):
        o, c = prep(y); log.clear(); np.argsort = spy_sort
        try: score.tests(o[j], c[j], ee, (o[mi], c[mi]))
        finally: np.argsort = orig
        return [q for q in log], np.sign(c[mi][:, 8] / c[mi][:, 1] - 1), np.sign(c[mi][:, 34] / c[mi][:, 1] - 1)
    a = run(x)
    for n, (q, b) in enumerate(T):
        y = x.copy(); m = np.exp(g.normal(0, .03, y[:, :2, b:].shape)); y[:, :2, b:] *= m; h = g.random((len(y), 39 - b)) < float(__import__("os").environ.get("SK1_DROP", ".1")); h[mi] = False; y[:, :, b:][np.repeat(h[:, None], 3, 1)] = np.nan
        z = run(y); tot += 1; bad[q] += not (np.array_equal(a[0][n][0], z[0][n][0], equal_nan=True) and np.array_equal(a[0][n][1], z[0][n][1]))
        if b == 9: idx_bad += not np.array_equal(a[1], z[1])
    y = x.copy(); y[:, :2, 35:] *= 1.05; idx_bad += not np.array_equal(a[2], run(y)[2])
    o, c = prep(x); sg = np.sign(c[mi, 8] / c[mi, 1] - 1); rows.append((day, -1e4 * np.mean(sg * (o[mi, 38] / o[mi, 9] - 1))))
print("scrambled runs", tot, "S rankings changed", bad, "index signs changed", idx_bad)
v = pd.DataFrame(rows, columns=["date", "rev"]).merge(sh, on="date"); r = pd.read_csv(R + "/sk1_days.csv"); v = v.merge(r[(r.test == "I2") & (r.delay == 0)][["date", "rng"]], on="date"); v["net"] = v.rev - 2.4
def ept(x, ep): u = (x - x.mean()).groupby(ep).sum(); n = len(u); return x.mean() * len(x) / np.sqrt((u ** 2).sum() * n / (n - 1))
for nm, q in (("FIT", v[v.date < "2021"]), ("HOLD", v[(v.date > "2021") & ~v.date.between("2025-04-07", "2025-04-21")])):
    w = q.groupby("ep").rev.agg(["sum", "size"]).values; i = g.integers(0, len(w), (20000, len(w))); bs = w[i, 0].sum(1) / w[i, 1].sum(1)
    for lab, ep in (("strict", q.ep), ("merged", q.ep.replace(6, 5))): print(nm, lab, "days", len(q), "eps", ep.nunique(), "move %.3f net %.3f t_gross %.3f t_net %.3f" % (q.rev.mean(), q.net.mean(), ept(q.rev / q.rng, ep), ept(q.net / q.rng, ep)), "90%% [%.1f, %.1f]" % tuple(np.quantile(bs, [.05, .95])))
    print(nm, "net by episode", (q.groupby("ep").net.agg(["mean", "size"]).round(1)).values.tolist(), "best day", q.loc[q.net.idxmax(), ["date", "net"]].tolist(), "wo", round(q.net.drop(q.net.idxmax()).mean(), 3))
