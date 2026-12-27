"""B18 skeptic (statistics), POST HOC. Robustness of the verdict, label permutation, pooled intervals, max-t over 7 tests x 2 signs. Educational only - not financial advice."""
import numpy as np, pandas as pd, stats as S
from scipy.stats import t as Tq
G = np.random.default_rng(202); S.G = np.random.default_rng(203); V = S.V; OUT = S.HERE + "/results/sk2_"
r = pd.concat([S.load("fit").assign(per="FIT"), S.load("hold").assign(per="HOLD")], ignore_index=True); r = r[r.delay == 0]
def tab(R, f): R = pd.DataFrame(R); R.to_csv(OUT + f + ".csv", index=False, float_format="%.4f"); print("\n==", f, len(R)); print(R.round(3).to_string(index=False))
def cl(v, k):
    m = v.mean(); s = (v - m).groupby(np.asarray(k)).sum(); g = len(s); se = np.sqrt((s**2).sum() * g / (g - 1)) / len(v); return m, m / se, 2 * Tq.sf(abs(m / se), g - 1), g, se
def eq(v, ep): e = v.groupby(ep).mean(); m = e.mean(); se = e.std() / len(e)**.5; return m, m / se, 2 * Tq.sf(abs(m / se), len(e) - 1), len(e), se
SG = {t: (-1 if t in ("I2", "S2", "S5") else 1) for t in V}
sh = r[r.use == "shock"]; P = {"FIT": sh.per == "FIT", "HOLD": sh.per == "HOLD", "POOL": sh.per != "", "POOL_xCovid": ~sh.date.between(*S.COVID), "FIT_xCovid": (sh.per == "FIT") & ~sh.date.between(*S.COVID), "HOLD_xNov26": (sh.per == "HOLD") & (sh.date < "2026-11-01")}
# A: weights / scale / clusters, all 7 tests, sign = FIT sign
R = []
for t in V:
    for p, k in P.items():
        d = sh[k & (sh.test == t)]; g = SG[t] * d.bp; n = g - d.cost; a = cl(g, d.ep); b = eq(g, d.ep); c = cl(g / d.rng, d.ep); e = eq(g / d.rng, d.ep); nn = cl(n, d.ep); q = eq(n, d.ep); w = cl(n / d.rng, d.ep); z = eq(n / d.rng, d.ep)
        R.append(dict(test=t, sign=SG[t], per=p, days=len(d), eps=a[3], gross=a[0], t_g=a[1], gross_eq=b[0], t_g_eq=b[1], t_g_sc=c[1], t_g_sc_eq=e[1], net=nn[0], t_n=nn[1], net_eq=q[0], t_n_eq=q[1], t_n_sc=w[1], t_n_sc_eq=z[1]))
tab(R, "weights")
R = []
for t in ("I2", "S1", "S4"):
    for p in ("FIT", "HOLD", "POOL"):
        d = sh[P[p] & (sh.test == t)]; D = pd.to_datetime(d.date); i = pd.factorize(d.ep)[0]; K = dict(day=np.arange(len(d)), week=D.dt.strftime("%G%V"), month=d.date.str[:7], episode=d.ep, year=d.date.str[:4])
        for c, k in K.items(): a = cl(SG[t] * d.bp, k); b = cl(SG[t] * d.bp - d.cost, k); R.append(dict(test=t, per=p, cluster=c, n=a[3], gross=a[0], t_gross=a[1], net=b[0], t_net=b[1]))
tab(R, "clusters")
# B: shock label permuted over shock + calm days: within year, and as a circular shift of the time-ordered label row (keeps the spells)
R = []
for t in V:
    for p in ("FIT", "HOLD", "POOL"):
        q = r[(r.test == t) & ((r.per == p) | (p == "POOL"))].sort_values("date"); y = q.date.str[:4].to_numpy(); s = (q.use == "shock").to_numpy(); o = dict(test=t, per=p, sign=SG[t], shock=s.sum(), calm=(~s).sum())
        for nm, v in (("raw", SG[t] * q.bp.to_numpy()), ("sc", (SG[t] * q.bp / q.rng).to_numpy())):
            Y = np.unique(y); W = np.array([(s & (y == u)).sum() for u in Y])
            def diff(M):   # year-matched shock minus calm; M = [perm, day]
                x = 0; w = 0
                for u, k in zip(Y, W):
                    j = y == u; A = M[:, j]; na = A.sum(1); nb = j.sum() - na; ok = (na > 0) & (nb > 0); x = x + np.where(ok, na * ((A @ v[j]) / np.maximum(na, 1) - ((~A) @ v[j]) / np.maximum(nb, 1)), 0); w = w + np.where(ok, na, 0)
                return x / w
            z0 = diff(s[None])[0]; M = np.repeat(s[None], 4000, 0)
            for u in Y: j = np.flatnonzero(y == u); M[:, j] = G.permuted(M[:, j], axis=1)
            z = diff(M); C = np.array([np.roll(s, k) for k in range(1, len(s))]); zc = diff(C)
            o |= {"d_" + nm: z0, "p1_" + nm: ((z >= z0).sum() + 1) / 4001, "p2_" + nm: ((abs(z) >= abs(z0)).sum() + 1) / 4001, "p1shift_" + nm: ((zc >= z0).sum() + 1) / (len(zc) + 1)}
        R.append(o)
R = pd.DataFrame(R); tab(R, "perm")
# C: 90% interval of the pooled gross move against cost (both signs) in the FIT direction
R = []
for t in V:
    for p in ("POOL", "HOLD", "POOL_xCovid"):
        d = sh[P[p] & (sh.test == t)]; g = SG[t] * d.bp; m, _, _, n, se = cl(g, d.ep); lo, hi = np.quantile(S.boot(g, d.ep), [.05, .95]); h = Tq.ppf(.95, n - 1) * se; a = eq(g, d.ep); he = Tq.ppf(.95, n - 1) * a[4]; c = d.cost.mean(); L = d.ep.value_counts()
        R.append(dict(test=t, sign=SG[t], per=p, eps=n, eff_eps=L.sum()**2 / (L**2).sum(), gross=m, cost=c, boot_lo=lo, boot_hi=hi, t_lo=m - h, t_hi=m + h, eq_mean=a[0], eq_lo=a[0] - he, eq_hi=a[0] + he, fit_side_out=max(hi, m + h) < c, rev_side_out=min(lo, m - h) > -c, both_out_eq=(a[0] + he < c) and (a[0] - he > -c)))
tab(R, "intervals")
# D: joint sign-flip over episodes, max over 7 tests x 2 signs (gross: any effect; net: best of 14 signed net t)
R = []
for p in ("FIT", "HOLD", "POOL", "POOL_xCovid"):
    for sc in ("raw", "scaled"):
        for wt in ("day", "episode"):
            X = []; N = []
            for t in V:
                d = sh[P[p] & (sh.test == t)].sort_values("date"); f = d.rng if sc == "scaled" else 1.; ag = "sum" if wt == "day" else "mean"
                X.append((SG[t] * d.bp / f).groupby(d.ep).agg(ag).to_numpy()); N += [((s * SG[t] * d.bp - d.cost) / f).groupby(d.ep).agg(ag).to_numpy() for s in (1, -1)]
            X, N = np.array(X), np.array(N); st = lambda A: A.sum(1) / np.sqrt((A**2).sum(1)); K = G.choice([-1., 1.], (20000, X.shape[1])); T0, Tn = st(X), st(N); Z = abs(X @ K.T / np.sqrt((X**2).sum(1))[:, None]); Zn = N @ K.T / np.sqrt((N**2).sum(1))[:, None]; mx = Z.max(0); mn = Zn.max(0)
            for i, t in enumerate(V):
                j = 2 * i + int(Tn[2 * i + 1] > Tn[2 * i]); R.append(dict(per=p, scale=sc, weight=wt, test=t, z_gross=T0[i], p2=((Z[i] >= abs(T0[i]) - 1e-9).sum() + 1) / 20001, p_max7x2=((mx >= abs(T0[i]) - 1e-9).sum() + 1) / 20001, best_net_sign=SG[t] * (-1 if j % 2 else 1), z_net=Tn[j], p1_net=((Zn[j] >= Tn[j] - 1e-9).sum() + 1) / 20001, p_net_max14=((mn >= Tn[j] - 1e-9).sum() + 1) / 20001))
tab(R, "maxt")
# E: S1 and S4 (and I1/I2) anatomy pooled
R = []
for t in V:
    d = sh[sh.test == t]; g = SG[t] * d.bp; e = g.groupby(d.ep).agg(["sum", "mean", "size"]); n = g - d.cost; en = n.groupby(d.ep).sum(); b = e["sum"].idxmax(); w = d.ep != b; loo = [cl(g[d.ep != k], d.ep[d.ep != k])[:2] for k in e.index]; dif, pd_ = S.vs_calm(d, r[(r.test == t) & (r.use == "calm")], SG[t])
    R.append(dict(test=t, gross=g.mean(), day_t=g.mean() / g.std() * len(g)**.5, ep_pos=int((e["sum"] > 0).sum()), eps_net_pos=int((en > 0).sum()), best_ep=b, best_ep_share=e["sum"].max() / g.sum(), wo_best_ep=g[w].mean(), wo_best_day=g.drop(g.idxmax()).mean(), best_day_share=g.max() / g.sum(), loo_min=min(x[0] for x in loo), loo_max=max(x[0] for x in loo), loo_tmin=min(x[1] for x in loo), median_day=g.median(), pct_pos=(g > 0).mean() * 100, long=d.long.mean() * 1., short=d.short.mean(), calm=SG[t] * r[(r.test == t) & (r.use == "calm")].bp.mean(), diff_sc=dif, p_diff=pd_, net=n.mean()))
tab(R, "anatomy")
E = sh.pivot_table(index="ep", columns="test", values="bp")[["I2", "S1", "S4"]].assign(n=sh[sh.test == "S1"].groupby("ep").size(), start=sh.groupby("ep").date.min()); E.to_csv(OUT + "episodes.csv", float_format="%.2f"); print(E.round(1).to_string())
print(sh.pivot_table(index="date", columns="test", values="bp")[V].corr().round(2).to_string())
