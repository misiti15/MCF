"""B14 skeptic 1, step 4: Part 1a, Part 2 primary and Part 3 averages from my own events, trades and statistics code. Educational only - not financial advice."""
import numpy as np, pandas as pd, sk1_core as K
from scipy import stats as st
def dayscore(d, col, floor):
    """equal-day average of day means, t = mean / (sd / sqrt days)"""
    by = {}
    for a, b in zip(d.date.to_numpy(), d[col].to_numpy(float)):
        if np.isfinite(b): by.setdefault(a, []).append(b)
    x = np.array([np.mean(v) for v in by.values() if len(v) >= floor]); n = sum(len(v) for v in by.values() if len(v) >= floor); se = np.std(x, ddof=1) / np.sqrt(len(x)); tot = x.sum(); return dict(n=n, days=len(x), mean=x.mean(), t=x.mean() / se, p=2 * st.t.sf(abs(x.mean() / se), len(x) - 1), lo=x.mean() - 1.96 * se, hi=x.mean() + 1.96 * se, wo_best=(tot - x.max()) / (len(x) - 1), share=x.max() / tot if tot > 0 else np.nan)
def pooled(d, col):
    y = d[np.isfinite(d[col])]; g = y.groupby("date")[col]; T, N, m = g.sum(), g.count(), g.mean(); b = T.idxmax(); return dict(n=len(y), days=len(T), mean=y[col].mean(), t=m.mean() / (m.std() / len(m) ** .5), wo_best=(T.sum() - T[b]) / (N.sum() - N[b]), share=T[b] / T.sum() if T.sum() > 0 else np.nan)
if __name__ == "__main__":
    out = []; E = pd.concat([pd.read_pickle(K.X / f"ev_{r}.pkl") for r in ("old", "new")]); E["n60"] = E.h60 - E.cost_h; FC = ["FIT", "CHECK"]
    for lv, nm in ((1, "study rule"), (0, "without the 15-minute print filter (post hoc)")):
        for w, p in (("FIT+CHECK", FC), ("FIT", ["FIT"]), ("CHECK", ["CHECK"]), ("RECENT", ["RECENT"])):
            for v in "ABC":
                d = E[(E.livefilter == lv) & (E.tape == 0) & E.per.isin(p) & (E.ev == v) & E.h60.notna()]
                for c in ("h60", "x60", "n60", "cost_h"): out.append(dict(part="T2", variant=nm, event=v, period=w, col=c, **dayscore(d, c, 3), trade_weighted=d[c].mean()))
    T = pd.concat([pd.read_pickle(K.X / f"t3_{r}.pkl") for r in ("old", "new")])
    for w, p in (("FIT", ["FIT"]), ("POOLED", ["CHECK", "RECENT"]), ("CHECK", ["CHECK"]), ("RECENT", ["RECENT"])):
        for v in "ABC":
            d = T[T.per.isin(p) & (T.ev == v)]
            for c in ("g", "c", "r", "dif"): out.append(dict(part="T3", variant="study rule", event=v, period=w, col=c, **pooled(d, c)))
    o = pd.DataFrame(out); o.round(4).to_csv(K.RES / "sk1_stats.csv", index=False); pd.set_option("display.width", 250, "display.max_rows", 300); print(o.round(3).to_string())
    # 1a from raw SPY bars, blocks of 10 sessions
    fr = []
    for rg in ("old", "new"):
        S = K.spy_state(rg); P = S["P"]; u = S["use"]
        for j, c in enumerate(K.CS): fr.append(pd.DataFrame(dict(date=S["days"], c=c, lab=S["lab"][:, j], flat=(np.abs(P.open(955) / P.open(c + 5) - 1)[u] <= .003) * 1.)))
    s = pd.concat(fr); s = s[s.lab >= 0]; rng = np.random.default_rng(99)
    for nm, a, b in (("FIT+CHECK", "2021-04-01", "2024-09-30"), ("RECENT", "2025-03-03", "2026-12-23")):
        x = s[s.date.between(a, b)]; A = x.pivot(index="date", columns="c", values="flat").to_numpy(); Q = x.pivot(index="date", columns="c", values="lab").to_numpy() == 0; n = len(A); f = lambda i: np.mean([A[i, j][Q[i, j]].mean() - A[i, j][~Q[i, j]].mean() for j in range(9)]); bs = [f(((rng.integers(0, n, n // 10 + 1)[:, None] + np.arange(10)) % n).ravel()[:n]) for _ in range(2000)]; print("1a", nm, len(x), Q.sum(), n, "diff", round(f(np.arange(n)), 4), np.percentile(bs, [2.5, 97.5]).round(4))
