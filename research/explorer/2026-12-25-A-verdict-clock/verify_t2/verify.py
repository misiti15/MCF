"""Educational only - not financial advice. Independent re-check of T2 (own code; Polya-urn form of F3)."""
import json, sys
import numpy as np, pandas as pd
from scipy.stats import poisson
D = "/home/user/rx/research/explorer/2026-12-24-A-seat-use/data/setup_sessions.csv.gz"
raw = pd.read_csv(D)
g = raw.assign(test=(raw.account != "graveyard") & (raw.seat_inferred == 0), real=raw.seat_inferred == 0)
g = g.groupby(["setup", "date"], as_index=False).agg(trades=("trades", "sum"), test=("test", "max"), real=("real", "max"), family=("family", "first"))
def side(s): return "long" if "-long" in s else "short" if "-short" in s else "?"
g["fam"] = [f + "-" + side(s) if f == "GEN" else f for f, s in zip(g.family, g.setup)]
MOV0 = ("GEN-261019-08", "GEN-261020-08", "GEN-261023-10", "GEN-261026-04", "MF2-open-rsimidhi-flowsell")
MOV = [s for s in g.setup.unique() if s.startswith(MOV0[:4]) or s == MOV0[4]]
SIMS = 4000

def urn(own, pool, k, h, rng, n=SIMS):
    """h exchangeable days per simulation from the Dirichlet-process predictive."""
    m = len(own); out = np.zeros((n, h))
    for i in range(h):
        u = rng.random(n) * (m + k + i)
        x = np.where(u < m, own[rng.integers(0, m, n)], pool[rng.integers(0, len(pool), n)])
        if i:
            prev = out[np.arange(n), rng.integers(0, i, n)]
            x = np.where(u >= m + k, prev, x)
        out[:, i] = x
    return out.sum(1)

def table(cut, end, drop_last=False, ks=(5,), seed=1, start_past=None, poolmode="prereg", drop=()):
    rng = np.random.default_rng(seed)
    past = g[g.date <= cut]; fut = g[(g.date > cut) & (g.date <= end)]
    P = past[past.real]
    if start_past: P = P[P.date >= start_past]
    tot = past.groupby("setup").trades.sum(); days = past[past.real].groupby("setup").size()
    on = set(past[(past.date == cut) & past.test].setup); fd = fut[fut.test].groupby("setup").size()
    el = [s for s in sorted(on) if days.get(s, 0) >= 5 and tot[s] < 30 and fd.get(s, 0) >= 5]
    if drop_last: fut = fut[fut.date < end]
    if len(drop): fut = fut[~fut.date.isin(drop)]
    f0 = P.trades.mean(); f0b = P[P.setup.isin(el)].trades.mean(); rows = []
    base = P if poolmode == "prereg" else P[P.setup.isin([s for s in tot.index if tot[s] < 30])]
    for s in el:
        own = P[P.setup == s].sort_values("date").trades.to_numpy(float); fam = past[past.setup == s].fam.iloc[0]
        others = base[base.setup != s]; pf = others[others.fam == fam].trades.to_numpy(float); isf = len(pf) >= 100
        pool = pf if isf else others.trades.to_numpy(float)
        w = fut[fut.setup == s]; w = w[w.real]; h = len(w); need = 30 - tot[s]; y = w.trades.sum()
        r = dict(setup=s, fam=fam, cur=tot[s], h=h, y=y, x=int(y >= need), isf=isf)
        for nme, mu in dict(F0=f0, F0b=f0b, F1=own.mean(), F2=own[-10:].mean()).items():
            r[nme + "_m"] = mu * h; r[nme + "_p"] = poisson.sf(need - 1, mu * h)
        for k in ks:
            z = np.sort(urn(own, pool, k, h, rng)); q = {a: z[int(np.ceil(a * SIMS)) - 1] for a in (.1, .5, .9)}
            r.update({f"m{k}": z.mean(), f"p{k}": (z >= need).mean(), f"lo{k}": q[.1], f"med{k}": q[.5], f"hi{k}": q[.9],
                      f"self{k}": ((z >= q[.1]) & (z <= q[.9])).mean(),
                      f"pin{k}": np.mean([max(a * (y - v), (a - 1) * (y - v)) for a, v in q.items()])})
        rows.append(r)
    return pd.DataFrame(rows)

def boot(t, a, b, by=None, n=10000, seed=2):
    d = ((t[a] - t.x) ** 2 - (t[b] - t.x) ** 2); rng = np.random.default_rng(seed)
    if by is None: ss, nn = d.to_numpy(), np.ones(len(d))
    else: q = d.groupby(t[by]); ss, nn = q.sum().to_numpy(), q.size().to_numpy()
    i = rng.integers(0, len(ss), (n, len(ss))); v = ss[i].sum(1) / nn[i].sum(1)
    return [round(float(c), 4) for c in (d.mean(), *np.quantile(v, [.025, .975]))]

def summary(t, k=5):
    br = {n: round(float(((t[c] - t.x) ** 2).mean()), 4) for n, c in dict(F3=f"p{k}", F0="F0_p", F0b="F0b_p", F1="F1_p", F2="F2_p").items()}
    c = (t.y >= t[f"lo{k}"]) & (t.y <= t[f"hi{k}"]); big = t[f"m{k}"] >= 3
    o = dict(n=len(t), h=sorted(set(t.h.tolist())), cover=c.mean(), self_cover=t[f"self{k}"].mean(), width=(t[f"hi{k}"] - t[f"lo{k}"]).median(), below=(t.y < t[f"lo{k}"]).sum(),
             above=(t.y > t[f"hi{k}"]).sum(), cover_ge3=c[big].mean(), n_ge3=big.sum(), cover_fam=c[t.isf].mean(), n_fam=t.isf.sum(), cover_all=c[~t.isf].mean(),
             actual=t.y.sum(), ratio=t[f"m{k}"].sum() / t.y.sum(), med_ratio=t[f"med{k}"].sum() / t.y.sum(), **{n + "_ratio": t[n + "_m"].sum() / t.y.sum() for n in ("F0", "F0b", "F1", "F2")},
             top5=t.y.nlargest(5).sum() / t.y.sum(), crossers=t.x.sum(), exp={n: round(float(t[c].sum()), 1) for n, c in dict(F3=f"p{k}", F0="F0_p", F0b="F0b_p", F1="F1_p", F2="F2_p").items()}, brier=br)
    for m in ("F0", "F0b", "F1", "F2"): o["diff_" + m] = dict(setup=boot(t, f"p{k}", m + "_p"), family=boot(t, f"p{k}", m + "_p", "fam"))
    z = t[t.cur >= 15]; o["z15_29"] = dict(n=len(z), x=int(z.x.sum()), **{n: round(float(((z[c] - z.x) ** 2).mean()), 3) for n, c in dict(F3=f"p{k}", F0="F0_p", F0b="F0b_p", F1="F1_p", F2="F2_p").items()})
    b = pd.cut(t[f"p{k}"], [-1, .05, .2, .5, .8, 1.01], right=False); o["calib"] = {str(i): [len(q), round(float(q[f"p{k}"].mean()), 2) if len(q) else None, int(q.x.sum())] for i, q in t.groupby(b, observed=False)}
    return {a: (round(float(v), 4) if isinstance(v, (float, np.floating)) else int(v) if isinstance(v, np.integer) else v) for a, v in o.items()}

if __name__ == "__main__":
    R = {}
    C1, E1, C2, E2, C3, E3 = "2026-11-13", "2026-11-27", "2026-12-01", "2026-12-11", "2026-12-11", "2026-12-24"
    # DEV k choice, five seeds
    R["dev"] = []
    for sd in range(1, 6):
        a, b = table(C1, E1, ks=(5, 10, 20), seed=sd), table(C2, E2, ks=(5, 10, 20), seed=sd + 50); j = pd.concat([a, b])
        R["dev"].append(dict(n=[len(a), len(b)], h=[sorted(set(a.h.tolist())), sorted(set(b.h.tolist()))], both={k: round(j[f"pin{k}"].mean(), 3) for k in (5, 10, 20)}, w1={k: round(a[f"pin{k}"].mean(), 3) for k in (5, 10, 20)}, w2={k: round(b[f"pin{k}"].mean(), 3) for k in (5, 10, 20)},
                        ratio5=[round(q.m5.sum() / q.y.sum(), 2) for q in (a, b)], F1=[round(q.F1_m.sum() / q.y.sum(), 2) for q in (a, b)]))
    # bootstrap of the k choice over setups
    d = j.pin10 - j.pin5; u = [d.sample(frac=1, replace=True, random_state=i).mean() for i in range(2000)]; R["dev_k10_minus_k5_ci"] = [round(float(x), 3) for x in np.quantile(u, [.025, .975])]
    H = table(C3, E3, ks=(5, 10, 20)); W = table(C3, E3, True, ks=(5, 10, 20)); H.to_csv("holdout_own.csv", index=False)
    R["hold"], R["wo1224"] = summary(H), summary(W)
    R["no_movers"], R["no_movers_wo1224"] = summary(H[~H.setup.isin(MOV)]), summary(W[~W.setup.isin(MOV)])
    R["other_k_postfreeze"] = {k: {n: (lambda s: [s["cover"], s["ratio"], s["brier"]["F3"], s["diff_F1"]])(summary(t, k)) for n, t in (("all", H), ("wo", W))} for k in (10, 20)}
    R["seeds"] = [[(lambda s: [s["cover"], s["ratio"], s["brier"]["F3"], s["brier"]["F1"], s["diff_F1"]["setup"][2], s["diff_F1"]["family"][2]])(summary(t)) for t in (table(C3, E3, seed=s), table(C3, E3, True, seed=s))] for s in range(10, 16)]
    nm = W[~W.setup.isin(MOV)]
    R["no_mover_cover_wo_by_seed"] = [round(summary(q[~q.setup.isin(MOV)])["cover"], 4) for q in (table(C3, E3, True, seed=s) for s in range(20, 30))]
    # same-day shocks: day totals, leave-one-day-out, day x setup resampling
    f = g[(g.date > C3) & g.setup.isin(H.setup)]; M = f.pivot_table(index="setup", columns="date", values="trades", aggfunc="sum").loc[H.setup].to_numpy(float)
    R["day_totals"] = dict(zip(sorted(f.date.unique()), M.sum(0).astype(int).tolist())); mean = H.m5.sum()
    R["loo_day_ratio"] = [round(float(mean * 8 / 9 / (M.sum() - M[:, i].sum())), 2) for i in range(9)]
    rng = np.random.default_rng(3); n = len(H); rat, r2, dif, cr, dfam = [], [], [], [], []; fams = H.fam.unique(); idx = {q: np.flatnonzero(H.fam == q) for q in fams}
    need = (30 - H.cur).to_numpy(); p3, p1, m3, m1 = (H[c].to_numpy() for c in ("p5", "F1_p", "m5", "F1_m"))
    for _ in range(10000):
        y = M[:, rng.integers(0, 9, 9)].sum(1); x = y >= need; cr.append(x.sum()); r2.append(m1.sum() / y.sum()); i = rng.integers(0, n, n); rat.append(m3[i].sum() / y[i].sum())
        e = (p3 - x) ** 2 - (p1 - x) ** 2; dif.append(e[i].mean()); i = np.concatenate([idx[q] for q in rng.choice(fams, len(fams))]); dfam.append(e[i].mean())
    qn = lambda v: [round(float(c), 3) for c in np.quantile(v, [.025, .5, .975])]
    R["day_x_setup"] = dict(F3_ratio=qn(rat), F1_ratio_days_only=qn(r2), crossers_days_only=qn(cr), brier_F3_F1=qn(dif), brier_F3_F1_day_x_family=qn(dfam))
    # how unusual are the nine days: rolling 9-session mean trades per seat for all testing setups
    a = g[g.real].groupby("date").trades.mean(); R["trades_per_seat_9d"] = a.rolling(9).mean().iloc[8::3].round(2).to_dict()
    # F3 bias split: own part vs pool; source of excess
    R["pool"] = dict(by_famflag={str(q): [len(t), round(t.m5.sum(), 1), int(t.y.sum()), round(t.F1_m.sum(), 1)] for q, t in H.groupby("isf")})
    U = table(C3, E3, poolmode="under30"); R["explor_pool_under30"] = [summary(U)[c] for c in ("cover", "ratio", "brier")]
    # duplicates: exact-same daily trade vectors (twins)
    R["twin_vectors"] = int(pd.DataFrame(M)[M.sum(1) > 0].duplicated(keep=False).sum()); R["fam_sizes"] = H.fam.value_counts().head(8).to_dict(); R["n_fam"] = len(fams)
    # order
    lt = H[H.p5 < .2]; R["lt20"] = [len(lt), int(lt.x.sum()), int(H.cur[H.p5 < .2].max()), round(float(lt.p5.sum()), 1)]
    from scipy.stats import rankdata
    auc = lambda s: round(float((rankdata(s)[H.x == 1].sum() - H.x.sum() * (H.x.sum() + 1) / 2) / (H.x.sum() * (n - H.x.sum()))), 3)
    R["auc"] = {c: auc(H[c]) for c in ("p5", "F1_p", "F2_p", "F0b_p", "cur")}; R["lt20_F1"] = [int((H.F1_p < .2).sum()), int(H.x[H.F1_p < .2].sum())]
    R["poisson_fair"] = "F0-F2 use Poisson"
    for nme, t in (("all", H), ("wo1224", W)):
        q = t[t.p5 < .2]; c = lambda p: np.clip(p, 1e-3, 1 - 1e-3); ll = lambda p: round(float(-(t.x * np.log(c(p)) + (1 - t.x) * np.log(1 - c(p))).mean()), 3)
        R["extra_" + nme] = dict(under20=[len(q), int(q.x.sum()), round(float(q.p5.sum()), 1)], closest_need_miss=int((30 - q.cur - q.y).min()), logloss={a: ll(t[b]) for a, b in dict(F3="p5", F1="F1_p", F2="F2_p").items()},
             F1_poisson80_cover=round(float(((t.y >= poisson.ppf(.1, t.F1_m)) & (t.y <= poisson.ppf(.9, t.F1_m))).mean()), 3))
    rg = np.random.default_rng(7); y = H.y.to_numpy()
    def rb(m): return qn([(lambda i: m[i].sum() / y[i].sum())(rg.integers(0, n, n)) for _ in range(10000)]), qn([(lambda i: m[i].sum() / y[i].sum())(np.concatenate([idx[q] for q in rg.choice(fams, len(fams))])) for _ in range(10000)])
    R["ratio_ci_setup_family"] = dict(F3=rb(m3), F1=rb(m1)); R["P_day_x_setup_ratio_le_1.2"] = round(float(np.mean(np.array(rat) <= 1.2)), 3)
    # shared-day forecast: every setup draws from the same calendar days (past 57 sessions) -> spread of the total
    pw = g[(g.date <= C3) & g.real]; dd0 = pw.groupby("date").trades.mean(); fac = (dd0 / dd0.mean()).to_numpy(); R["day_level_cv"] = round(float(fac.std() / fac.mean()), 2)
    R["DEV_pool_mean_vs_eligible"] = {c: [round(float(g[(g.date <= c) & g.real].trades.mean()), 2)] for c in (C1, C2, C3)}
    T = pd.read_csv("../t2_forecast/holdout.csv").set_index("setup"); O = H.set_index("setup")
    R["vs_track"] = dict(same_setups=set(T.index) == set(O.index), actual_diff=int((T.actual - O.y).abs().sum()), crossed_diff=int((T.crossed - O.x).abs().sum()), pool_same=bool(((T.pool == "family") == O.isf.reindex(T.index)).all()),
        F1_p_maxdiff=float((T.F1_p - O.F1_p).abs().max()), F3_p_maxdiff=round(float((T.F3k5_p - O.p5).abs().max()), 3), F3_mean_maxdiff=round(float((T.F3k5_mean - O.m5).abs().max()), 2),
        track_under20_wo1224=[int((T.F3k5_p_no1224 < .2).sum()), int(T.crossed_no1224[T.F3k5_p_no1224 < .2].sum())], track_n_dropin_for_bar1=int(T.F3k5_q90.size))
    a = json.load(open("/home/user/rx/docs/live/arena_reps.json")); u = next(v for v in a.values() if isinstance(v, dict) and len(v) > 50); L = g.groupby("setup").agg(d=("real", "sum"), t=("trades", "sum"))
    R["arena_reps"] = dict(day_mismatch=sum(L.d[q] != u[q]["active_days"] for q in L.index if q in u), trade_mismatch=[int(u[q]["trades"] - L.t[q]) for q in L.index if q in u and u[q]["trades"] != L.t[q]], missing=[q for q in L.index if q not in u][:9])
    s = g[(g.date <= E3)]; now = set(s[(s.date == E3) & s.test].setup); dd = s[s.real].groupby("setup").size(); tt = s.groupby("setup").trades.sum()
    R["counts1224"] = [len(now), sum(dd[q] >= 15 for q in now), sum(tt[q] >= 30 for q in now), sum(dd[q] >= 15 and tt[q] >= 30 for q in now)]
    json.dump(R, open("own.json", "w"), indent=1, default=lambda o: o.item()); print(json.dumps(R, indent=None, default=lambda o: o.item()).replace('"hold"', '\n"hold"').replace('"wo1224"', '\n"wo1224"').replace('"no_movers', '\n"no_movers').replace('"other_k', '\n"other_k').replace('"seeds', '\n"seeds').replace('"day_', '\n"day_'))
