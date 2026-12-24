"""Robustness of b and data sanity for T2 (prints only). Educational only - not financial advice."""
import numpy as np, pandas as pd, lib, t23_run as r
ct, ev = r.load("ct"), r.load("ev"); C, E = ct[ct.grp == "common"], ev[ev.grp == "common"]
c, e = r.spread(C, "F1", "c"), r.spread(E, "F1", "c"); c["cal"] = c.index.str[-10:]; b0 = r.slope(c[["raw", "x"]])
print("largest |x| control pairs\n", c.reindex(c.x.abs().sort_values(ascending=False).index).head(8).round(1)); big = c.x.abs().rank(ascending=False, method="first")
print("events largest |x|\n", e.reindex(e.x.abs().sort_values(ascending=False).index).head(6).round(1)); print("events most extreme raw - b x\n", (e.raw - b0 * e.x).sort_values().round(1).iloc[[0, 1, 2, -3, -2, -1]])
for n in (0, 5, 20): b = r.slope(c.loc[big > n, ["raw", "x"]]); print("b w/o", n, "biggest pairs", round(b, 3), {w: (q["mean"], q["t"]) for w, m in (("pooled", e.x == e.x), ("FIT", e.index < "2026"), ("TEST", e.index >= "2026")) for q in [lib.stats((e.raw - b * e.x)[m])]})
rng = np.random.default_rng(1); cd = {d: g[["raw", "x"]].to_numpy() for d, g in c.groupby("cal")}; K = list(cd); X = e[["raw", "x"]].to_numpy(); B = []
for _ in range(4000):
    q = np.concatenate([cd[K[i]] for i in rng.integers(0, len(K), len(K))]); b = np.polyfit(q[:, 1], q[:, 0], 1)[0]; w = X[rng.integers(0, len(X), len(X))]; B.append((b, w[:, 0].mean() - b * w[:, 1].mean()))
B = np.array(B); print("bootstrap by calendar day: b sd", B[:, 0].std().round(3), "adjusted mean se", B[:, 1].std().round(2), "95%", np.percentile(B[:, 1], [2.5, 97.5]).round(2))
g = E.groupby("day"); print("mean s x hedged return, all common, pooled/FIT/TEST", *[(lambda q: (q["mean"], q["t"]))(lib.stats((E.s * E.hc).groupby(E.day).mean().loc[m])) for m in (slice(None), slice("2025-12-31"), slice("2026-01-01", None))])
print("rows/day", g.size().describe().round(0).to_dict(), "clipped rows", int((E.rc.abs() >= 2000).sum())); print("unknown rows/day", ev[ev.grp == "unknown"].groupby("day").size().describe().round(0).to_dict())
D = lib.days(); bad = []; prev = None
for d in D:
    z = lib.day(d); f = [np.isfinite(z["o"][:, j]).mean() for j in (0, 40, 77)]; q = str(z["prev"]); jump = np.nanmax(np.abs(z["c"][lib.spy_m(z)[0]] / z["o"][lib.spy_m(z)[0]] - 1))
    if min(f) < .85 or (prev and q != prev and (pd.Timestamp(d) - pd.Timestamp(q)).days > 4) or jump > .03 or len(z["sym"]) < 700: bad.append((d, len(z["sym"]), q, np.round(f, 2).tolist(), round(float(jump), 3)))
    prev = d
print("odd sessions", len(bad), bad[:15])
