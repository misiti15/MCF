"""B18 analyst 1, post hoc description: average eligible stock 10:00-15:50 (long against short, unhedged) and size of the hedged move against cost. Educational only - not financial advice."""
import glob, warnings
import numpy as np, pandas as pd, lib, stats
from score import ff, T, OUT
warnings.filterwarnings("ignore"); H = stats.HERE; s = lib.sample().set_index("date"); E = dict(list(pd.read_parquet(lib.D + "/elig.parquet").groupby("date"))); R = []
for f in sorted(glob.glob(lib.D + "/bars/*.npz")):
    z = np.load(f); d, X, sy = z["day"], z["x"], z["sym"]
    for q in np.unique(d[np.isin(d, s.index)]):
        k = d == q; y, n = X[k], sy[k]; e = E[q].set_index("sym"); c = ff(y[:, 1].astype(float)); g = lambda b: np.where(np.isfinite(y[:, 0, b]), y[:, 0, b].astype(float), c[:, b - 1]); r = g(OUT) / g(T("10:00")) - 1
        m = r[n == "SPY"][0]; j = (n != "SPY") & (n != "QQQ") & np.isin(n, e.index.to_numpy(str)); a = e.loc[n[j]]; rr = r[j]; rg = np.abs(y[j, 0, 0] / a.rc.to_numpy() - 1); ok = np.abs(a.gap.to_numpy()) <= rg + .05   # scorer's drop rule
        nn = int(ok.sum()); ok &= np.isfinite(rr); b = 2 / 3 * a.beta.to_numpy()[ok] + 1 / 3; rr = rr[ok]; cent = 100 / a.rc.to_numpy()[ok]; cs = (1 + cent) * 1.4 + np.maximum(1, cent) + .4; h = np.abs(rr - b * m) * 1e4
        R.append((q, s.use[q], s.ep[q], nn, 1e4 * rr.mean(), 1e4 * m, cs.mean(), (cs + 2 * b).mean(), h.mean(), np.median(h), (h > cs + 2 * b).mean(), (rr > 0).mean()))
r = pd.DataFrame(R, columns="date use ep n avg spy cost cost_h absh absh_med beat up".split()); r["per"] = lib.period(r.date)
k = pd.concat([stats.load(w)[["date", "test", "delay", "n", "spy"]] for w in ("fit", "hold", "apr")]); k = k[(k.test == "S2") & (k.delay == 0)].set_index("date"); assert (r.n.to_numpy() == k.n.reindex(r.date).to_numpy()).all() and np.abs(r.spy.to_numpy() - k.spy.reindex(r.date).to_numpy()).max() < .01   # same stocks and SPY move as the scorer
t = lib.shock(); t = t[t.shock]; r["pos"] = r.date.map(dict(zip(t.date, t.groupby("ep").cumcount() + 1))); r.to_csv(f"{H}/results/an1_side_days.csv", index=False, float_format="%.4f")
def line(g, x, name):
    cl = x.ep if g != "calm" else pd.Series(pd.factorize(x.date.str[:7])[0], x.index); m = x.avg.groupby(cl).mean(); L, S = x.avg - x.cost, -x.avg - x.cost; best = L if L.mean() > S.mean() else S; b = best.idxmax()
    return dict(period=name, group=g, days=len(x), clusters=m.size, avg_long=x.avg.mean(), day_t=x.avg.mean() / x.avg.std() * len(x) ** .5, cluster_t=stats.ept(x.avg, cl), median_day=x.avg.median(), days_long_won=(x.avg > 0).mean(), clusters_long_won=int((m > 0).sum()), mean_of_clusters=m.mean(), cost=x.cost.mean(), long_net=L.mean(), short_net=S.mean(), better_net_wo_best_day=best.drop(b).mean(), best_day=x.date[b], best_share=best[b] / best.sum() if best.sum() > 0 else np.nan, spy=x.spy.mean(), absh=x.absh.mean(), absh_med=x.absh_med.mean(), cost_h=x.cost_h.mean(), ratio=x.absh.mean() / x.cost_h.mean(), ratio_med=x.absh_med.mean() / x.cost_h.mean(), beat=x.beat.mean())
O = []
for name, x in (("FIT", r[r.per == "FIT"]), ("HOLD", r[r.per == "HOLD"]), ("FIT+HOLD", r[r.per != "APR25"])):
    sh = x[x.use == "shock"]; O += [line("shock", sh, name), line("calm", x[x.use == "calm"], name)] + [line(a, sh[sh.pos.between(l, u)], name) for a, l, u in (("first", 1, 1), ("s2-5", 2, 5), ("later", 6, 999))]
O.append(line("shock", r[(r.per == "APR25") & (r.use == "shock")], "APR25 not counted")) if (r.per == "APR25").any() else None
O = pd.DataFrame(O); O.to_csv(f"{H}/results/an1_side.csv", index=False, float_format="%.4f"); print(O.round(2).T.to_string())
x = r[r.use == "shock"]; e = x.groupby("ep").agg(start=("date", "first"), end=("date", "last"), per=("per", "first"), days=("avg", "size"), avg_long=("avg", "mean"), spy=("spy", "mean"), cost=("cost", "mean"), ratio=("absh", "mean")); e["ratio"] /= x.groupby("ep").cost_h.mean()
d = pd.concat([stats.load(w) for w in ("fit", "hold", "apr")]); d = d[(d.test == "I2") & (d.use == "shock") & (d.delay == 0)]; e["fade_gross"] = (-d.bp).groupby(d.ep).mean(); e["fade_net"] = (-d.bp - d.cost).groupby(d.ep).mean(); e.to_csv(f"{H}/results/an1_episodes.csv", float_format="%.3f"); print(e.round(1).to_string())
print("\ncalm re-weighted to the shock days' year mix")
W = []
for name, x in (("FIT", r[r.per == "FIT"]), ("HOLD", r[r.per == "HOLD"]), ("FIT+HOLD", r[r.per != "APR25"])):
    sh, ca = x[x.use == "shock"], x[x.use == "calm"]; y = sh.date.str[:4].value_counts(normalize=True); ca = ca[ca.date.str[:4].isin(y.index)]; w = ca.date.str[:4].map(y / ca.date.str[:4].value_counts()); m = lambda c: (ca[c] * w).sum() / w.sum()
    i = stats.G.integers(0, sh.ep.nunique(), (5000, sh.ep.nunique())); mm = ca.date.str[:7]
    a = stats.boot(sh.avg, sh.ep); q = pd.DataFrame(dict(x=ca.avg * w, w=w)).groupby(mm).sum().to_numpy(); i = stats.G.integers(0, len(q), (5000, len(q))); d = a - q[i, 0].sum(1) / q[i, 1].sum(1)
    W.append(dict(period=name, shock_long=sh.avg.mean(), calm_long=m("avg"), diff=sh.avg.mean() - m("avg"), lo90=np.quantile(d, .05), hi90=np.quantile(d, .95), shock_absh=sh.absh.mean(), calm_absh=m("absh"), shock_ratio=sh.absh.mean() / sh.cost_h.mean(), calm_ratio=m("absh") / m("cost_h")))
W = pd.DataFrame(W); W.to_csv(f"{H}/results/an1_side_yearmix.csv", index=False, float_format="%.4f"); print(W.round(2).T.to_string())
