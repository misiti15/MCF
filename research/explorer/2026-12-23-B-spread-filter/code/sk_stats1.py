"""B3 skeptic (statistics), POST HOC: planted-edge power of R1-R6, implied signal variance, duplicates, gross-ranked carry-over, FIT+VALID interval.
Educational only - not financial advice.   sk_stats1.py <score dir> <results dir> <t3 dir> <scratch>"""
import sys, json
T3, SCR = sys.argv[3], sys.argv[4]
import relative as RL, filters as B, numpy as np, pandas as pd
from common import day_stats
N, S, X, days, side, cell, FIT, VAL = B.N, B.S, B.X, B.days, B.side, B.cell, B.FIT, B.VAL
J = {}; W = B.day_draws(VAL.sum(), 2000)
nf = FIT.sum(); f0 = day_stats(N[:, FIT], S[:, FIT]); el, base, _ = B.OLD(f0, nf) if hasattr(B, "OLD") else B.make(f0, nf)
E = np.flatnonzero(el); NF, SF, NV, SV, XV = N[E][:, FIT].astype(float), S[E][:, FIT].astype(float), N[E][:, VAL], S[E][:, VAL], X[E][:, VAL]; ce = cell[E]
nv = NV.sum(1); xv = XV.sum(1) / nv; rv = SV.sum(1) / nv; print("okout all", B.okout(NV).all(), flush=True); ok = B.okout(NV)

def sel(fs, NF, SF):
    b = ((fs.avg > 0).to_numpy()) & ok; pos = pd.Series((SF > 0).sum(1) / (NF > 0).sum(1))
    sv = RL.cell; RL.cell = ce; out = RL.rel(b, fs, pos); RL.cell = sv
    c = ce[b]
    for k, v in (("T", -fs.t), ("AVG", -fs.avg)):
        r = v[b].groupby(c).rank(pct=True); g = np.zeros(len(b), bool); g[np.flatnonzero(b)] = (r <= 1/3 + 1e-9).to_numpy(); out[k] = g
    return b, out

fs = day_stats(NF, SF); b, F = sel(fs, NF, SF)
J["obs"] = {}
for k, g in F.items():
    w, cov = B.q1w(b, g, ce); r = B.report(w, NV, XV, W, days[VAL]); r2 = B.report(w, NV, SV, W, days[VAL])
    J["obs"][k] = dict(X=r["v"], seX=r["se"], pX=r["p2"], R=r2["v"], seR=r2["se"], pR=r2["p2"], fit_avg_gap=float(w @ fs.avg.to_numpy()), fit_X_gap=float(w @ (X[E][:, FIT].sum(1) / NF.sum(1))), wo2_gap=float(w @ np.nan_to_num(fs.wo2.to_numpy())))
print(json.dumps(J["obs"]), flush=True)

# planted recurring edge: fraction p of eligible specs earn +e R on every trade in FIT and VALID
rng = np.random.default_rng(7); J["plant"] = []
for e in (.05, .10, .20):
    for p in (.05, .20):
        a = {k: [] for k in F}; q = {k: [] for k in F}; f6 = []; f1 = []; share = []
        for d in range(6):
            pl = rng.random(len(E)) < p; s2 = SF + e * pl[:, None] * NF; f2 = day_stats(NF, s2); b2, F2 = sel(f2, NF, s2); x2 = xv + e * pl
            share.append(pl[b2].mean()); f1.append(((f2.share < .5) & b2).sum()); f6.append(((f2.share < .2) & (f2["eq"] > 0) & (f2.eff >= 60) & b2).sum())
            for k, g in F2.items():
                w, _ = B.q1w(b2, g, ce); a[k].append(w @ x2); q[k].append(w @ (e * pl))
        r = dict(e=e, p=p, base_planted=float(np.mean(share)), F1=float(np.mean(f1)), F6=float(np.mean(f6)), true_lift={k: round(float(np.mean(v)), 4) for k, v in q.items()}, z={k: round(float(np.mean(v)) / J["obs"][k]["seX"], 2) for k, v in q.items()})
        J["plant"].append(r); print(json.dumps(r), flush=True)

# duplicates: correlation of daily excess on VALID and FIT R among BASE and R6
for lab, g in (("BASE", b), ("R6", F["R6"])):
    M = SV[g] - NV[g] * rv[g][:, None]; M = M / np.linalg.norm(M, axis=1, keepdims=True); C = M @ M.T; ev = np.linalg.eigvalsh(C); iu = np.triu_indices(len(C), 1)
    M2 = XV[g] - NV[g] * xv[g][:, None]; M2 = M2 / np.linalg.norm(M2, axis=1, keepdims=True); C2 = M2 @ M2.T; e2 = np.linalg.eigvalsh(C2)
    J["dup_" + lab] = dict(n=int(g.sum()), eff_R=float(ev.sum() ** 2 / (ev ** 2).sum()), eff_X=float(e2.sum() ** 2 / (e2 ** 2).sum()), mean_abs_corr_R=float(np.abs(C[iu]).mean()), pairs_gt9_R=int((C[iu] > .9).sum()), pairs_gt9_X=int((C2[iu] > .9).sum()), specs_with_twin=int(((C - np.eye(len(C))) > .9).any(1).sum()))
print({k: v for k, v in J.items() if k.startswith("dup")}, flush=True)
# matching reuse
w, sh, dt = 0, 0, 0
t = fs.t.to_numpy(); J["reuse"] = {}
for k in RL.KEYS:
    js = []; g = F[k]
    for c in np.unique(ce):
        a_, b_ = np.flatnonzero(b & g & (ce == c)), np.flatnonzero(b & ~g & (ce == c))
        if len(a_) and len(b_): d = np.abs(t[a_][:, None] - t[b_]); m = d.min(1) <= .1; js += list(b_[d.argmin(1)][m])
    vc = pd.Series(js).value_counts(); J["reuse"][k] = dict(pairs=len(js), unique_controls=len(vc), max_reuse=int(vc.max()), ess=float(len(js) ** 2 / (vc ** 2).sum()))
print(J["reuse"], flush=True)

# components: gross ranks
q = np.load(T3 + "/decomp.npz"); ids = q["ids"]; pos = np.full(len(N), -1); pos[ids] = np.arange(len(ids)); o = B.o
Kc, K = (q[k][pos[E]][:, o].astype(np.float32) for k in ("Kc", "K")); Eec = q["E"][pos[E]][:, o].astype(np.float32); n_, s_, x_ = N[E], S[E], X[E]
V = {"R": s_, "GR": s_ + K, "GX": x_ - Kc + K, "X": x_, "K": K}
import carry as CA; CA.cell = ce
J["gross_rank"] = {}
Bt = {}
for k in ("R", "GR", "GX", "X", "K"): Bt[k] = CA.Boot(np.arange(len(E)), n_[:, VAL], days[VAL], W[:1000], {k: V[k][:, VAL]})
for m in ("GR", "GX"):
    fz = day_stats(n_[:, FIT], V[m][:, FIT])
    for stat in ("t", "avg", "eq_t", "wo2"):
        d = CA.decile(fz[stat].to_numpy(float), ok); w = CA.cellw(d, 9, ok) - CA.cellw(d, 0, ok); r = {}
        for y in ("GR", "GX", "R", "X", "K"): z = Bt[y](w, y); r[y] = [round(z["v"], 4), round(z["se"], 4), z["p2"], round(z["h1"], 4), round(z["h2"], 4)]
        z = Bt["R"](CA.cellw(d, 9, ok), "R"); r["top_R"] = [round(z["v"], 4), round(z["se"], 4)]; J["gross_rank"][m + "_" + stat] = r; print(m, stat, r, flush=True)

# implied persistent signal: within-cell covariance of FIT and VALID component means, variance share
J["signal"] = {}; dm = lambda v: v - pd.Series(v).groupby(ce).transform("mean").to_numpy()
blk = lambda nd: ((rng.integers(0, nd, nd // 5 + 1)[:, None] + np.arange(5)) % nd).ravel()[:nd]
def cv(m, ia, ib, mask):
    a = V[m][:, ia].sum(1) / np.maximum(n_[:, ia].sum(1), 1); c = V[m][:, ib].sum(1) / np.maximum(n_[:, ib].sum(1), 1); a, c = dm(a)[mask], dm(c)[mask]; return (a * c).mean() - a.mean() * c.mean(), a.var(), c.var()
fi, va = np.flatnonzero(FIT), np.flatnonzero(VAL)
for m in ("R", "X", "GR", "GX"):
    v0 = cv(m, fi, va, ok); dr = []
    for _ in range(150): i, j = fi[blk(len(fi))], va[blk(len(va))]; dr.append(cv(m, i, j, ok)[0])
    J["signal"][m] = dict(cov=v0[0], cov_ci=np.percentile(dr, [2.5, 97.5]).tolist(), sd_fit=v0[1] ** .5, sd_valid=v0[2] ** .5, slope=v0[0] / v0[1], tau_point=float(np.sqrt(max(v0[0], 0))), tau_hi=float(np.sqrt(max(np.percentile(dr, 97.5), 0))))
    print(m, J["signal"][m], flush=True)
json.dump(J, open(str(B.OUT / "sk_stats1.json"), "w"), indent=1, default=float)
