"""SKEPTIC sk_repro2: own rebuild of BASE, F1-F6, relative filters R1-R6 (lift, matched on t, levels, reverse), finalists, why numbers.
No import of common.py / filters.py / relative.py. 2-year screen. Educational only - not financial advice."""
import sys, pickle, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore"); SC, RES = sys.argv[1], sys.argv[2]
z = np.load(f"{SC}/days.npz"); o = [i for i in np.argsort(z["days"]) if z["keep"][i]]; dd = z["days"][o]; N = z["N"][:, o].astype(float); S = z["S"][:, o].astype(float); X = S - z["C"][:, o]
sp = pickle.load(open(f"{SC}/specs.pkl", "rb")); long = np.array([s[1]["side"] == "long" for s in sp]); geom = np.array([s[4] for s in sp]); cap = np.isin(geom, ["t05s1", "t1s1", "t05s05"])
CT = ("spy_fo", "qqq_fo", "breadth", "breadth_open"); up = np.array([[c[1] for c in s[1]["conds"] if c[0] in CT][0] in (">", ">=") for s in sp]); cell = long * 4 + cap * 2 + up * 1
fi, va = dd < "2026", dd >= "2026"
def st(n, s):
    T = s.sum(1); A = n.sum(1); on = n > 0; k = on.sum(1); mu = T / A; res = s - n * mu[:, None]; t = mu * A / np.sqrt((res ** 2).sum(1))
    so = np.sort(np.where(on, s, -1e9), 1)[:, ::-1]; oi = np.argsort(np.where(on, s, -1e9), 1)[:, ::-1]; r = np.arange(len(n)); n1, n2 = n[r, oi[:, 0]], n[r, oi[:, 1]]
    dm = np.where(on, s / np.where(on, n, 1), np.nan); eq = np.nanmean(dm, 1)
    return pd.DataFrame(dict(n=A, days=k, avg=mu, t=t, share=np.where(T > 0, so[:, 0] / T, np.nan), wo1=(T - so[:, 0]) / (A - n1), wo2=(T - so[:, 0] - so[:, 1]) / (A - n1 - n2), eq=eq, eq_t=eq / (np.nanstd(dm, 1, ddof=1) / np.sqrt(k)), eff=A ** 2 / (n ** 2).sum(1), pos=(on & (s > 0)).sum(1) / np.maximum(k, 1), best=oi[:, 0]))
def draws(nd, B, seed):
    g = np.random.default_rng(seed); W = np.zeros((B, nd))
    for b in range(B): np.add.at(W[b], ((g.integers(0, nd, nd // 5 + 1)[:, None] + np.arange(5)) % nd).ravel()[:nd], 1)
    return W
def sc(w, n, s, W):
    k = np.flatnonzero(w); m = (W @ s[k].T) / np.where((a := W @ n[k].T) > 0, a, np.nan); u = w[k]; out = 0
    for sg in (1, -1):
        j = u * sg > 0
        if j.any(): out = out + sg * (np.nan_to_num(m[:, j]) @ (u[j] * sg)) / (np.isfinite(m[:, j]) @ (u[j] * sg)) * (u[j] * sg).sum()
    return out
def rep(w, n, s, W, dts=None):
    v = sc(w, n, s, np.ones((1, n.shape[1])))[0]; d = sc(w, n, s, W); J = sc(w, n, s, 1 - np.eye(n.shape[1])); return dict(v=v, se=d.std(), p=2 * min((d <= 0).mean(), (d >= 0).mean()), p1=(d <= 0).mean(), lo=np.percentile(d, 2.5), hi=np.percentile(d, 97.5), wo=J.min())
fm = lambda r: " ".join(f"{k}={x:+.4f}" for k, x in r.items())
def lift(b, f):
    w = np.zeros(len(b)); u = 0; cs = []
    for c in range(8):
        a, q = b & f & (cell == c), b & ~f & (cell == c)
        if a.sum() >= 20 and q.sum() >= 20: cs.append((a, q)); u += a.sum()
    for a, q in cs: w[a] = 1 / u; w[q] = -a.sum() / u / q.sum()
    return w, u / max((b & f).sum(), 1), len(cs)
def matched(b, f, t):
    w = np.zeros(len(b)); pr = []
    for i in np.flatnonzero(b & f):
        q = np.flatnonzero(b & ~f & (cell == cell[i])); 
        if len(q) and (e := abs(t[q] - t[i])).min() <= .1: pr.append((i, q[e.argmin()]))
    for i, j in pr: w[i] += 1 / len(pr); w[j] -= 1 / len(pr)
    return w, len(pr) / (b & f).sum()
def elig(f, nf): return ((f.n >= 60) & (f.days >= 20) & (f.n >= nf) & (f.n <= 40 * nf)).to_numpy()
if __name__ == "__main__":
    np.seterr(all="ignore")
    def rel(b, f):
        q = pd.DataFrame({"R1": f.share, "R2": -f.eff, "R3": -f.wo2, "R4": -f["eq"], "R5": -f.pos})[b]; r = q.groupby(cell[b]).rank(pct=True); r["R6"] = r[["R1", "R2", "R4"]].mean(axis=1).groupby(cell[b]).rank(pct=True); o_ = {}
        for k in r: o_[k] = np.zeros(len(b), bool); o_[k][np.flatnonzero(b)] = r[k] <= 1 / 3 + 1e-9
        return o_
    F, V = st(N[:, fi], S[:, fi]), st(N[:, va], S[:, va]); WV, WF = draws(va.sum(), 4000, 5), draws(fi.sum(), 4000, 6)
    e = elig(F, fi.sum()); b = e & (F.avg > 0).to_numpy(); print("FIT", fi.sum(), "VALID", va.sum(), "eligible", e.sum(), "BASE", b.sum(), "VALID scored", int(((V.n >= 15) & (V.days >= 10))[b].sum()))
    f = dict(F1=F.share < .5, F2=F.share < .2, F3=F.wo2 > 0, F4=F["eq"] > 0, F5=F.eff >= 60); f["F6"] = f["F2"] & f["F4"] & f["F5"]; print({k: int((b & v).sum()) for k, v in f.items()}, "largest F1/F2/F3/F5 passers per cell", {k: int(max((b & f[k] & (cell == c)).sum() for c in range(8))) for k in ("F1", "F3", "F5")})
    print("F2&F4", int((b & f["F2"] & f["F4"]).sum()), "F2&F5", int((b & f["F2"] & f["F5"]).sum()), "eff>=60 & share<.5", int((b & f["F1"] & f["F5"]).sum()))
    i = np.flatnonzero(b & f["F2"])[0]; print("F2 passer FIT", F.loc[i].round(3).to_dict(), "VALID", V.loc[i].round(3).to_dict())
    w, c, k = lift(b, f["F4"].to_numpy()); print("F4 cover", c, "cells", k, "R", fm(rep(w, N[:, va], S[:, va], WV)), "| X", fm(rep(w, N[:, va], X[:, va], WV)))
    print("BASE VALID avg>0 share", (V.avg[b] > 0).mean())
    lev = lambda m: ((m & long) / (m & long).sum() + (m & ~long) / (m & ~long).sum()) / 2; print("F4 level", fm(rep(lev(b & f["F4"].to_numpy()), N[:, va], S[:, va], WV)))
    R = rel(b, F); evs = elig(V, va.sum()) & (V.avg > 0).to_numpy() & ((F.n >= 15) & (F.days >= 10)).to_numpy(); RV = rel(evs, V); no7 = (dd[fi] != "2025-04-07").astype(float)[None]
    for k in R:
        w, c, _ = lift(b, R[k]); m, sh = matched(b, R[k], F.t.to_numpy()); print(k, "pass", (b & R[k]).sum(), "cover %.3f" % c, "\n  R ", fm(rep(w, N[:, va], S[:, va], WV)), "\n  X ", fm(rep(w, N[:, va], X[:, va], WV)), "\n  matched X %.3f" % sh, fm(rep(m, N[:, va], X[:, va], WV)))
        print("   level pass/fail", *(round(sc(lev(b & a), N[:, va], S[:, va], np.ones((1, va.sum())))[0], 4) for a in (R[k], ~R[k]))); w, c, _ = lift(evs, RV[k]); print("   reverse X", fm(rep(w, N[:, fi], X[:, fi], WF)), "no0407 %.4f" % sc(w, N[:, fi], X[:, fi], no7)[0])
    # why
    B = F[b]; print("share med", B.share.median(), "ge50", (B.share >= .5).mean(), "ge100", (B.share >= 1).mean(), "eff med/days med/ratio", B.eff.median(), B.days.median(), (B.eff / B.days).median(), "| elig", F.eff[e].median(), F.days[e].median(), (F.eff / F.days)[e].median(), "max eff", F.eff[e].max())
    bd = pd.Series(dd[fi][B.best]); vc = bd.value_counts(normalize=True); print("top10 dates", vc.head(10).sum(), "04-07..10", bd.between("2025-04-07", "2025-04-10").mean())
    ap = (dd[fi] >= "2025-04-02") & (dd[fi] <= "2025-04-11"); q = st(N[:, fi][:, ~ap], S[:, fi][:, ~ap]); print("tariff days", ap.sum(), "still positive", (q.avg[b] > 0).sum())
    sig = (F.avg / F.t).abs() * np.sqrt(F.eff); print("eff days for t2 / 80%% at median noise %.0f %.0f" % ((2 * sig[e].median() / .05) ** 2, (2.84 * sig[e].median() / .05) ** 2), "specs with .05*sqrt(eff)/sig >=2: %.3f n=%d; >=2.84: %.3f n=%d" % tuple(x for a in (2, 2.84) for x in ((.05 * np.sqrt(F.eff) / sig >= a)[e].mean(), (.05 * np.sqrt(F.eff) / sig >= a)[e].sum())), "by exit", (.05 * np.sqrt(F.eff) / sig >= 2)[e].groupby(geom[e]).mean().round(3).to_dict())
    from itertools import permutations; rk = lambda a: a.rank().to_numpy(); y = rk(B.share); Z = dict(t=rk(B.t)[:, None], eff=rk(B.eff)[:, None], ex=pd.get_dummies(geom[b]).to_numpy(float)[:, 1:])
    def r2(ks):
        A = np.hstack([np.ones((len(y), 1))] + [Z[k] for k in ks]); u = y - A @ np.linalg.lstsq(A, y, rcond=None)[0]; return 1 - u.var() / y.var()
    sh = dict.fromkeys(Z, 0)
    for p in permutations(Z):
        for j in range(3): sh[p[j]] += (r2(p[:j + 1]) - r2(p[:j])) / 6
    print("R2", r2(list(Z)), sh)
    # finalists
    T = pd.read_csv(f"{RES}/finalists_frozen.csv"); ids = T.spec.to_numpy(); n, s, x = N[ids][:, va], S[ids][:, va], X[ids][:, va]; A, Q = st(n, s), st(n, x); isF = T.id.str[0].eq("F").to_numpy(); A.insert(0, "id", T.id); A["ex"] = Q.avg; print(A.round(3).drop(columns=["best", "pos"]).to_string())
    ok = (A.avg > 0) & (A.t >= 2.81) & (A.eq_t >= 2.81) & (A.eff >= 20) & (A.wo1 > 0) & (A.share < .5) & (A["eq"] > 0) & (A.ex > 0); print("pass F", ok[isF].sum(), "P", ok[~isF].sum())
    for l, m in (("R", s), ("X", x)):
        for nm, w in (("F", isF / 10), ("P", ~isF / 10), ("F-P", isF / 10 - (~isF) / 10)): print(l, nm, fm(rep(w, n, m, WV)))
    print("R6 members among F", int((R["R6"][ids[isF]]).sum()), "among P", int(R["R6"][ids[~isF]].sum()), "eq_t gap", (T.eq_t[isF].to_numpy() - T.eq_t[~isF].to_numpy()).round(2), "FIT share F", F.share[ids[isF]].round(3).tolist()); print("F01 FIT", F.loc[ids[0]].round(3).to_dict())
    # own re-pick by family and eq_t (overlap untested here)
    seen, pk = set(), []
    for i in sorted(np.flatnonzero(R["R6"]), key=lambda i: -F.eq_t[i]):
        if sp[i][3] not in seen: seen.add(sp[i][3]); pk.append(int(i))
        if len(pk) == 12: break
    print("own top by eq_t", pk, "frozen", ids[isF].tolist()); print("families distinct in frozen", len(set(sp[i][3] for i in ids[isF])))
