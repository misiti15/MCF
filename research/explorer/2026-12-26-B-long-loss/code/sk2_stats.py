"""B15 skeptic 2 (statistics): exact / studentised / week flips, dedupe, outliers, leave-one-out, share-of-loss range, long v short, P6/P8 relabelling. Source: Live.
Educational only - not financial advice."""
import numpy as np, pandas as pd
import lib15
from lib15 import stat, holm
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); rng = np.random.default_rng(2)
x = lib15.load().merge(pd.read_csv(lib15.RES / "a1_exit1_lots.csv"), on="lot", how="left"); x["mkt_grp"] = x.market + x.group; x["pick_grp"] = x.pick + x.group; x["nettr"] = x.r - x.trading; x["trading_bp"] = x.trading * x.D / x.entry * 1e4; x["neg_cost"] = -x.cost
BAD = ["2026-12-02", "2026-12-15"]; A = x[x.arena & (x.side == 1)]; P = x[~x.arena & (x.side == 1)]; C = A[~A.date.isin(BAD)]; SH = x[x.arena & (x.side == -1)]; CSH = SH[~SH.date.isin(BAD)]; N = 0; out = []
def rec(kind, what, **k): out.append(dict(kind=kind, what=what, **k))
def signs(G): return np.array(np.meshgrid(*[[-1., 1.]] * G, copy=False)).reshape(G, -1).T if G <= 17 else rng.choice([-1., 1.], (50000, G))
SG = {}
def flips(v, g):
    """exact flip p on day totals, and the same with a studentised statistic; both over whole clusters"""
    q = pd.Series(np.asarray(v, float)).groupby(np.asarray(g)).agg(["sum", "size"]); T = q["sum"].to_numpy(); G = len(T); W = SG.setdefault(G, signs(G)); s = W @ T; p = (np.abs(s) >= abs(T.sum()) - 1e-9).mean()
    n = q["size"].to_numpy(); tt = lambda m_, S_: S_ / np.sqrt(np.maximum((T ** 2).sum() - 2 * (S_ / n.sum()) * m_ + (S_ / n.sum()) ** 2 * (n ** 2).sum(), 1e-12)); t0 = tt((T * n).sum(), T.sum()); ts = tt(W @ (T * n), s); return p, (np.abs(ts) >= abs(t0) - 1e-9).mean()
week = lambda q: pd.to_datetime(q.date).dt.strftime("%G-%V")
PT = ["r", "market", "group", "mkt_grp", "pick", "pick1", "pick_grp", "fill", "neg_cost", "trading", "trading1", "nettr", "trading_bp"]
for nm, q in (("ARENA long 17d", A), ("ARENA long 15 clean", C), ("ARENA short 15 clean", CSH)):
    for c in PT:
        s = stat(q[c], q.date); p, ps = flips(q[c], q.date); pw, _ = flips(q[c], week(q)); dd = q.groupby(["date", "symbol"])[c].mean().reset_index(); z = stat(dd[c], dd.date); pd_, _ = flips(dd[c], dd.date); m = q.groupby("date")[c].mean(); peq, _ = flips(m, m.index)
        lo = q[c].clip(*q[c].quantile([.01, .99])); T = q.groupby("date")[c].sum(); nn = q.groupby("date").size(); L = (T.sum() - T) / (nn.sum() - nn); S = q.groupby("setup")[c].agg(["sum", "size"]); LS = (S["sum"].sum() - S["sum"]) / (S["size"].sum() - S["size"])
        rec("test", f"{nm} {c}", n=s["n"], days=s["days"], avg=s["avg"], wo_best=s["wo_best"], share=s["best_share"], day_t=s["day_t"], cl_t=s["t"], p_exact=p, p_stud=ps, p_eqday=peq, p_week=pw, symday_avg=z["avg"], symday_p=pd_, wins1=lo.mean(), trim=q[c].sort_values().iloc[int(.05 * len(q)):int(.95 * len(q))].mean(), median=q[c].median(), lodo_lo=L.min(), lodo_hi=L.max(), loso_lo=LS.min(), loso_hi=LS.max(), neg_days=int((T < 0).sum()))
o = pd.DataFrame(out); o.to_csv(lib15.RES / "sk2_tests.csv", index=False); print(o.drop(columns="kind").round(4).to_string()); N += len(o)
# Holm family under 4 constructions (P6, P7, P8 p from the primary table)
pr = pd.read_csv(lib15.RES / "a1_primary.csv").set_index("test").p; g = o.set_index("what")
for nm, per, pk, tr, k in (("as built", "ARENA long 17d", "pick", "trading", "p_exact"), ("studentised", "ARENA long 17d", "pick", "trading", "p_stud"), ("exit+1", "ARENA long 17d", "pick1", "trading1", "p_exact"), ("clean days exit+1", "ARENA long 15 clean", "pick1", "trading1", "p_exact")):
    v = [g.loc[f"{per} {c}", k] for c in ("r", "market", "group", pk, tr)] + [pr.P6, pr.P7, pr.P8]; print("Holm", nm, dict(zip(["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"], holm(v).round(4)))); N += 5
# share of loss: day bootstrap
def boot(q, B=20000):
    T = q.groupby("date")[["r", "trading", "trading1", "market", "group", "pick"]].sum(); T["n"] = q.groupby("date").size(); w = rng.multinomial(len(T), np.ones(len(T)) / len(T), B); Z = w @ T.to_numpy(); return Z[:, :6] / Z[:, 6:]
for nm, q in (("ARENA 17d", A), ("ARENA clean", C), ("PRE", P), ("PRE no 11-25", P[P.date != "2026-11-25"])):
    Z = boot(q); neg = Z[:, 0] < 0; sh = Z[neg, 1] / Z[neg, 0]; tot = q[["r", "trading", "market", "group", "pick"]].mean(); print("share", nm, "net>=0 in", round(1 - neg.mean(), 3), "| net 95%", np.quantile(Z[:, 0], [.025, .975]).round(3), "| share given loss 5/50/95%", np.quantile(sh, [.05, .5, .95]).round(2), "| trading >= half of loss", round((sh >= .5).mean(), 3), "| trading over negative parts", round(tot.trading / tot[["trading", "market", "group", "pick"]].clip(upper=0).sum(), 2)); N += 5
# worst days: what separates bad from good days
T = C.groupby("date")[["r", "market", "group", "mkt_grp", "pick", "trading"]].mean(); T0 = T.r.var(); print("share of BETWEEN-DAY variance of ARENA long net (cov/var), clean days", {c: round(np.cov(T[c], T.r)[0, 1] / T0, 2) for c in T.columns}); N += 5
# long minus short in ARENA clean days (is any part long-specific?)
for nm, a, b in (("ARENA clean", C, CSH), ("PRE", P, x[~x.arena & (x.side == -1)])):
    for c in ("r", "mkt_grp", "pick1", "trading", "trading1"):
        d = sorted(set(a.date) & set(b.date)); u, v = a[a.date.isin(d)], b[b.date.isin(d)]; e = (u[c] - u[c].mean()).groupby(u.date).sum() / len(u) - (v[c] - v[c].mean()).groupby(v.date).sum() / len(v); D = u[c].mean() - v[c].mean(); se = np.sqrt((e ** 2).sum() * len(e) / (len(e) - 1)); print("long-short", nm, c, round(D, 4), "t", round(D / se, 2)); N += 1
# ARENA minus PRE: day relabelling (studentised), parts
def cl(T, n): a = T.sum() / n.sum(); e = T - a * n; G = len(T); return a, (e ** 2).sum() * G / (G - 1) / n.sum() ** 2
for nm, a, b in (("all days", A, P), ("clean, no 11-25", C, P[P.date != "2026-11-25"])):
    for c in ("r", "mkt_grp", "group", "pick", "pick1", "fill", "fill1", "neg_cost", "trading", "trading1"):
        Q = pd.concat([a, b]).groupby("date")[c].agg(["sum", "size"]); L = Q.index >= "2026-12-02"; T, n = Q["sum"].to_numpy(), Q["size"].to_numpy(float)
        def f(l): p, q = cl(T[l], n[l]), cl(T[~l], n[~l]); return p[0] - q[0], np.sqrt(p[1] + q[1])
        d, se = f(L); z = np.array([(lambda r: r[0] / r[1])(f(rng.permutation(L))) for _ in range(4000)]); print("ARENA-PRE", nm, c, round(d, 4), "95% +/-", round(2 * se, 4), "t", round(d / se, 2), "perm p", round((np.abs(z) >= abs(d / se)).mean(), 4)); N += 1
# rolling 17-day blocks inside PRE: how often does pick / trading look as extreme as ARENA?
ds = sorted(P.date.unique()); B = pd.DataFrame([P[P.date.isin(ds[i:i + 17])][["r", "group", "pick", "pick1", "trading"]].mean() for i in range(len(ds) - 16)]); print("PRE 17-day blocks (24, overlapping) min/max", B.agg(["min", "max"]).round(3).to_dict()); N += 5
# P8 leave-one-out and sign test
def p8(a, p, k=10, drop=None):
    na, nb = a.groupby("setup").size(), p.groupby("setup").size(); s = na.index[na >= k].intersection(nb.index[nb >= k]); s = s.drop(drop) if drop else s; h = 1 / (1 / na[s] + 1 / nb[s]); d = (a.groupby("setup").r.mean() - p.groupby("setup").r.mean())[s]; return (d * h).sum() / h.sum(), d, h
b, d, h = p8(A, P); LO = {q: p8(A, P, drop=[q])[0] for q in d.index}; LD = {q: p8(A[A.date != q], P[P.date != q])[0] for q in sorted(set(A.date) | set(P.date))}; from scipy import stats
print("P8", round(b, 4), "LOSO", round(min(LO.values()), 3), round(max(LO.values()), 3), "LODO", sorted(((round(v, 3), q) for q, v in LD.items()))[:2], sorted(((round(v, 3), q) for q, v in LD.items()))[-2:], "sign test", (d < 0).sum(), len(d), round(stats.binomtest(int((d < 0).sum()), len(d)).pvalue, 3), "equal-weight setups", round(d.mean(), 3), "median", round(d.median(), 3)); N += len(LO) + len(LD) + 4
# are day totals serially correlated / skewed (flip assumptions)
for c in ("r", "group", "pick", "trading"): m = A.groupby("date")[c].sum(); print("day totals", c, "lag1", round(m.autocorr(), 2), "skew", round(m.skew(), 2)); N += 2
# tiny stops and side symmetry of fill
for nm, q in (("ARENA long clean", C), ("ARENA short clean", CSH), ("PRE long", P), ("PRE short", x[~x.arena & (x.side == -1)])): print("fill", nm, round(q["fill"].mean(), 4), "exit+1", round(q.fill1.mean(), 4), "cost", round(q.cost.mean(), 4), "| stop>=1% of price: trading", round(q[q.D / q.entry >= .01].trading.mean(), 4), "net", round(q[q.D / q.entry >= .01].r.mean(), 4), "n", int((q.D / q.entry >= .01).sum())); N += 5
print("configs", N)
