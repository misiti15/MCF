"""B15 power: smallest visible effect of P1-P8 from PRE day noise and ARENA lot COUNTS only (no ARENA outcome is read).
Noise model: per lot = day shock + own noise, both estimated on PRE; plus a bootstrap of real PRE days with the study's own flip test.
Educational only - not financial advice."""
import numpy as np, pandas as pd
from scipy import stats
import lib15
x = lib15.load(); COL = ["r", "market", "group", "pick", "trading"]; pre = x[~x.arena]; ar = x.loc[x.arena, ["date", "side", "setup"]]        # counts only
rng = np.random.default_rng(15); GA = ar.date.nunique(); mult = lambda df, a: stats.t.ppf(1 - a / 2, df) + stats.t.ppf(.8, df)
def comp(v, day):
    """(day-shock variance, own-noise variance) by the unbalanced one-way ANOVA"""
    g = pd.DataFrame(dict(v=np.asarray(v), d=np.asarray(day))).groupby("d").v; n, m = g.size(), g.mean(); N, G = n.sum(), len(n); msw = ((n - 1) * g.var().fillna(0)).sum() / (N - G); msb = (n * (m - np.average(m, weights=n)) ** 2).sum() / (G - 1); return max(0, (msb - msw) / ((N - (n ** 2).sum() / N) / (G - 1))), msw
def proj(v, day, c, cday):
    b, w = comp(v, day); q = pd.DataFrame(dict(c=np.asarray(c), d=np.asarray(cday))).groupby("d").c.agg(["sum", lambda z: (z ** 2).sum()]); return float((b * q.iloc[:, 0] ** 2 + w * q.iloc[:, 1]).sum() ** .5)
def boot(dev, n, alpha, reps=3000, B=2000):
    """LOSS found 80% of the time by the whole-day sign flip: PRE day-mean deviations dealt at random to ARENA's day sizes"""
    dev = dev - dev.mean(); E = rng.choice(dev, (reps, len(n))); W = rng.choice([-1., 1.], (B, len(n)))
    def power(d):
        T = (E - d) * n; s = np.abs(T.sum(1)); return ((1 + (np.abs(T @ W.T) >= s[:, None] - 1e-12).sum(1)) / (B + 1) <= alpha).mean()
    lo, hi = 0., 3.
    for _ in range(11):
        m = (lo + hi) / 2; lo, hi = (m, hi) if power(m) < .8 else (lo, m)
    return hi
rows = []
for lab, P in (("all PRE", pre), ("PRE without 11-25", pre[pre.date != "2026-11-25"])):
    L, H = P[P.side == 1], P[P.side == -1]; nL = ar[ar.side == 1].groupby("date").size(); aL = ar[ar.side == 1]; one = np.ones(len(aL)) / len(aL)
    def add(k, what, se, df, se_day=np.nan, b5=np.nan, bh=np.nan): rows.append(dict(noise=lab, test=k, what=what, pre_days=P.date.nunique(), arena_days=GA, arena_lots=len(aL), se=se, mde_5pct=mult(df, .05) * se, mde_holm_first=mult(df, .05 / 8) * se, mde_flip_5pct=b5, mde_flip_holm=bh, pre_day_sd=se_day))
    for k, c in zip(("P1", "P2", "P3", "P4", "P5"), COL):
        g = L.groupby("date")[c].agg(["mean", "size"]); dev = (g["mean"] - np.average(g["mean"], weights=g["size"])).to_numpy(); add(k, c, proj(L[c], L.date, one, aL.date), GA - 1, dev.std(ddof=1), boot(dev, nL.to_numpy(float), .05), boot(dev, nL.to_numpy(float), .05 / 8))
    sp = lib15.stat(L.r, L.date)["se"]; add("P6", "r, ARENA minus PRE", (sp ** 2 + proj(L.r, L.date, one, aL.date) ** 2) ** .5, P.date.nunique() + GA - 2)
    # P7: day value = long total / all long lots - short total / all short lots; day pairs drawn together
    aS = ar[ar.side == -1]; nS = aS.groupby("date").size().reindex(nL.index); gl, gs = L.groupby("date").pick.mean(), H.groupby("date").pick.mean(); dl, ds = gl - np.average(gl, weights=L.groupby("date").size()), gs - np.average(gs, weights=H.groupby("date").size()); days = dl.index.intersection(ds.index)
    wl, ws = (nL / nL.sum()).to_numpy(), (nS / nS.sum()).to_numpy(); i = rng.integers(0, len(days), (20000, GA)); se7 = ((dl[days].to_numpy()[i] * wl) - (ds[days].to_numpy()[i] * ws)).sum(1).std(); add("P7", "pick, long minus short", se7, GA - 1, (dl[days] - ds[days]).std())
    # P8: harmonic-lot weights over setups with >= 10 long lots in each period
    a, b = L.groupby("setup").size(), aL.groupby("setup").size(); s = a.index[a >= 10].intersection(b.index[b >= 10]); h = 1 / (1 / a[s] + 1 / b[s]); h = h / h.sum(); Q = L[L.setup.isin(s)]; R = Q.r - Q.groupby("setup").r.transform("mean"); A8 = aL[aL.setup.isin(s)]
    v1 = (R * Q.setup.map(h / a[s])).groupby(Q.date).sum(); G = len(v1); v2 = proj(R, Q.date, A8.setup.map(h / b[s]), A8.date); add("P8", f"r inside {len(s)} setups ({len(Q)} PRE, {len(A8)} ARENA lots)", ((v1 ** 2).sum() * G / (G - 1) + v2 ** 2) ** .5, G + A8.date.nunique() - 2)
o = pd.DataFrame(rows); o.to_csv(lib15.RES / "a0_power.csv", index=False); print(o.round(4).to_string()); print("ARENA long lots per day", nL.to_dict()); print("PRE long totals (context)"); print(pd.DataFrame({c: lib15.stat(pre[pre.side == 1][c], pre[pre.side == 1].date) for c in COL}).T.round(4).to_string())
