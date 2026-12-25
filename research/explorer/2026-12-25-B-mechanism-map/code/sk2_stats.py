"""B8 skeptic 2 (statistics). ALL POST HOC (not in PREREG): re-weighting, leave-one-out, bootstrap size check, random-dose nulls, power. 2-year screen, main window.
Usage: python sk2_stats.py prep | run | check. Educational only - not financial advice."""
import json, sys, time
import numpy as np, pandas as pd
from lib import *
OUT = Path(__file__).parents[1] / "results"; TMP = Path(os.environ["B8_PANEL"]).parent / "sk2_cache.pkl"; T0 = time.time()
if sys.argv[1] == "prep":      # rebuild T1 inputs independently of its loop: y, dose rank, controls, day, symbol-day
    P = Panel(); main = np.array([d <= MAIN_END for d in P.days]); D_ = {}
    for rank, key, fam, K, (D, sg), *_ in SU.S:
        if rank in SU.NOT_TESTABLE: continue
        r, i = P.trades(rank, key); i = i[main[P.day[i]]]; g = np.asarray(P.a[f"g_{r.side}_{r.geom}"][i], float); g[~np.isfinite(g)] = np.nan; g = np.clip(g, -3, 3); c = P.ctrl(r)[P.slot[i]]
        if key == "HV1X":
            o = np.flatnonzero(np.isin(P.syms[P.sym], list(etfs())) & (P.adv >= r.adv) & (P.tod >= 1400) & np.asarray(P.a["m_full"])); o = o[~np.asarray(P.a["m_HV1X"])[o]]
            q = pd.Series(np.clip(np.asarray(P.a["g_short_t05s1c"][o], float), -3, 3)).groupby(P.slot[o]).agg(["mean", "size"]); q = q["mean"][q["size"] >= 3].reindex(P.slot[i]).to_numpy(); c = np.where(np.isfinite(q), q, c)
        z = rk(sg * P.val(D, i)); X = controls(P, i, c, skip=(D,)); y = g - c; ok = np.isfinite(y) & np.isfinite(z) & np.isfinite(X).all(1); o = np.argsort(P.day[i][ok], kind="stable")
        D_[rank] = dict(key=key, fam=fam, y=y[ok][o], z=z[ok][o], X=X[ok][o], day=P.day[i][ok][o], sd=P.sd[i][ok][o])
    pd.to_pickle((D_, P.days), TMP); print("prep", round(time.time() - T0)); sys.exit()
if sys.argv[1] == "check":     # SUPPORTED checklist, letter by letter; T4b composition
    F = pd.read_csv(OUT / "t1_dose.csv").set_index("rank"); T = pd.read_csv(OUT / "t2_knock.csv").set_index("rank"); L = pd.read_csv(OUT / "t3_live.csv").set_index("rank"); C = pd.read_csv(OUT / "t4b_comparators.csv"); F = F[F.n.notna()]
    print(C[C.testable].groupby(["src", "side"]).b.agg(["size", "median", "mean"]).to_string()); pm = C[C.testable & (C.src == "pool")].groupby("side").b.median()
    q = pd.DataFrame(dict(key=F.key, side=F.side, p=F.p_boot.round(4), bh=False, within=F.b_within > 0, wo_best=F.b_wo_best > 0, late=F.b_late > 0, t1b=np.where(F.b_ext.isna(), "n/a", F.b_ext > 0), top20=F.pct_of_random >= .8, t2_testable=T.testable, t2_vs_random=np.where(T.rand_median.isna(), "no random rule", T.b > T.rand_median), t2_vs_pool=T.b > T.side.map(pm), live_ok=np.where(L.reading.reindex(F.index) == True, ~((L.b < 0) & (L.t <= -1)).reindex(F.index), "no reading")), index=F.index)
    q["fails_besides_bh"] = [sum(str(q.at[k, c]) == "False" for c in ("within", "wo_best", "late", "t1b", "top20", "t2_testable", "t2_vs_random", "live_ok")) for k in q.index]
    print(q.to_string()); print("count True", {c: int((q[c].astype(str) == "True").sum()) for c in q.columns[4:-1]}); m = [c for c in ("within", "wo_best", "late")]; print("robust trio", q.index[q[m].all(axis=1)].tolist())
    o = T.sort_values("p"); print("T2 BH right", [(k, round(o.p[k], 4), round(.1 * (i + 1) / 30, 4)) for i, k in enumerate(o.index[:5])], "min p_wrong", T.p_wrong.min()); q.to_csv(OUT / "sk2_checklist.csv"); sys.exit()
D_, days = pd.read_pickle(TMP); ND = len(days); R = list(D_); n = len(R); F = pd.read_csv(OUT / "t1_dose.csv").set_index("rank"); S = {}
rng = np.random.default_rng(20261229)
num, den, sc = np.zeros((ND, n)), np.zeros((ND, n)), np.zeros((ND, n)); b = np.zeros(n); se = np.zeros(n); se3 = np.zeros(n)
for j, k in enumerate(R):
    d = D_[k]; q, _ = np.linalg.qr(d["X"]); d["q"] = q; e = d["y"] - q @ (q.T @ d["y"]); zt = d["z"] - q @ (q.T @ d["z"]); d["e"], d["zt"] = e, zt
    num[:, j] = np.bincount(d["day"], zt * e, minlength=ND); den[:, j] = np.bincount(d["day"], zt * zt, minlength=ND); Q = den[:, j].sum(); b[j] = num[:, j].sum() / Q; sc[:, j] = np.bincount(d["day"], zt * (e - b[j] * zt), minlength=ND) / Q
    a = den[:, j] > 0; G = a.sum(); se[j] = np.sqrt((sc[:, j] ** 2).sum() * G / (G - 1)); Lj = (num[:, j].sum() - num[a, j]) / (Q - den[a, j]); se3[j] = np.sqrt(((Lj - Lj.mean()) ** 2).sum() * (G - 1) / G)
assert np.allclose(b, F.b[R], atol=1e-6), "slopes differ from t1_dose.csv"
print("rebuilt slopes match; max |diff|", np.abs(b - F.b[R]).max())
s0 = num / den.sum(0)       # null-imposed day scores, in slope units
B = 100_000
def signs(m): return rng.choice(np.array([-1, 1], np.int8), (m, ND)).astype(np.float32)
Zb = np.vstack([signs(10_000) @ s0.astype(np.float32) for _ in range(B // 10_000)]); p1 = (1 + (Zb >= b).sum(0)) / (B + 1); pw = (1 + (Zb <= b).sum(0)) / (B + 1)
def pool(w, name):
    w = np.asarray(w, float); w = w / w.sum(); m = w @ b; x = Zb @ w; s = np.sqrt(((sc @ w) ** 2).sum()); S[name] = dict(slope=m, se_null=x.std(), se_cr=s, p=float((1 + (x >= m).sum()) / (B + 1)), lo=m - 1.96 * x.std(), hi=m + 1.96 * x.std()); return m, x
one = np.ones(n); ix = {k: j for j, k in enumerate(R)}
def but(*ks): w = one.copy(); w[[ix[k] for k in ks]] = 0; return w
pool(one, "equal (PREREG)"); pool(1 / se ** 2, "inverse variance CR1"); pool(1 / se3 ** 2, "inverse variance jackknife SE"); pool(1 / (s0 ** 2).sum(0), "inverse variance null SE"); pool(1 / se, "1/SE weight")
pool([len(D_[k]["y"]) for k in R], "trade weighted"); pool(but(2), "equal without 2"); pool(but(14), "equal without 14"); pool(but(2, 14), "equal without 2,14"); pool(but(2, 14) / se ** 2, "IV without 2,14"); pool(but(29), "equal without 29"); pool(but(2, 14, 29), "equal without 2,14,29")
Qh = ((b - S["inverse variance CR1"]["slope"]) ** 2 / se ** 2).sum(); v = 1 / se ** 2; tau2 = max(0, (Qh - (n - 1)) / (v.sum() - (v ** 2).sum() / v.sum())); pool(1 / (se ** 2 + tau2), "random effects DL"); print("Cochran Q", Qh, "df", n - 1, "tau", tau2 ** .5)
print(pd.DataFrame(S).T.round(4).to_string())
loo = pd.DataFrame([dict(out=k, slope=b[one * np.arange(n) != ix[k]].mean() if ix[k] else b[1:].mean(), p=(1 + (Zb @ (but(k) / (n - 1)) >= b @ but(k) / (n - 1)).sum()) / (B + 1)) for k in R]); print("LOO slope range", loo.slope.min(), loo.slope.max(), "p max", loo.p.max(), "\n", loo.sort_values("slope").head(4).to_string())
print("median b", np.median(b), "10% trimmed", np.sort(b)[3:-3].mean(), "mean t", (b / se).mean(), "variance share of 2, 14, 11, 10 in pooled SE (independent)", {k: round(float(se[ix[k]] ** 2 / (se ** 2).sum()), 3) for k in (2, 14, 11, 10)}, "contribution of 2+14 to pooled", (b[ix[2]] + b[ix[14]]) / n)
print("independent-setups SE", np.sqrt((s0 ** 2).sum()) / n)
# date jackknife of pooled
Lo = (num.sum(0) - num) / (den.sum(0) - den); L = Lo.mean(1); o = np.argsort(L)[:5]; print("pooled w/o most helpful dates", [(days[i], round(L[i], 4)) for i in o], "date-jackknife SE", np.sqrt(((L - L.mean()) ** 2).sum()))
x = num.copy(); y_ = den.copy(); x[o] = 0; y_[o] = 0; print("pooled w/o the 5 most helpful dates together", (x.sum(0) / y_.sum(0)).mean())
pw_ = rng.multinomial(ND, np.ones(ND) / ND, 20000).astype(np.float32); pb = ((pw_ @ num.astype(np.float32)) / (pw_ @ den.astype(np.float32))); mb = pb.mean(1); iv = pb @ (v / v.sum()); print("date-resampling bootstrap 95%: equal", np.quantile(mb, [.025, .975]).round(4), "P(<=0)", (mb <= 0).mean(), " IV", np.quantile(iv, [.025, .975]).round(4)); z_ = s0.mean(1); print("pooled effective score days", (z_ ** 2).sum() ** 2 / (z_ ** 4).sum(), "top 10 dates share of score variance", np.sort(z_ ** 2)[-10:].sum() / (z_ ** 2).sum())
print("IV weight shares", {R[i]: round(float(v[i] / v.sum()), 2) for i in np.argsort(-v)[:8]}); sy = np.array([D_[k]["y"].std() for k in R]); m_, x_ = pool(1 / sy, "equal in SD-of-y units"); print("SD-scaled p", S["equal in SD-of-y units"]["p"]); print("precise half vs wide half (by SE)", b[np.argsort(se)[:15]].mean(), b[np.argsort(se)[15:]].mean(), "spearman b vs se", pd.Series(b).corr(pd.Series(se), "spearman"))
# sign flip given |b|
fl = rng.choice([-1., 1.], (B, n)) @ b / n; print("sign-flip p (story sign random, |b| fixed): equal", (fl >= b.mean()).mean(), " IV", ((rng.choice([-1., 1.], (B, n)) * b) @ v / v.sum() >= b @ v / v.sum()).mean(), "binomial P(>=20 of 29 right)", sum(__import__("math").comb(29, i) for i in range(20, 30)) / 2 ** 29)
print("signs dist (bootstrap): P(>=20)", ((Zb > 0).sum(1) >= 20).mean())
# T4a: random indicators
T = pd.read_csv(OUT / "t4a_indicators.csv"); T["w"] = T.b / T.t; M = 200_000; tot = np.zeros(M); totv = np.zeros(M); right = np.zeros(M)
for j, k in enumerate(R):
    q = T[(T["rank"] == k) & np.isfinite(T.t)]; pick = rng.integers(0, len(q), M); sg = rng.choice([-1., 1.], M); bb = q.b.to_numpy()[pick] * sg; tot += bb / n; totv += q.t.to_numpy()[pick] * sg / n; right += bb > 0
print("T4a random indicator+sign: sd of pooled", tot.std(), "P(pooled>=obs)", (tot >= b.mean()).mean(), "P(mean t>=obs)", (totv >= (b / se).mean()).mean(), "P(signs>=20)", (right >= 20).mean(), "95/99th", np.quantile(tot, [.95, .99]), "indicators per setup", T.groupby("rank").size().describe()[["min", "max"]].tolist())
pv = T.pivot(index="ind", columns="rank", values="b"); w = pv[pv.notna().sum(axis=1) >= 25].mean(axis=1); print("one indicator in all setups, same sign: |pooled|>=obs", int((w.abs() >= b.mean()).sum()), "of", len(w), w[w.abs() >= b.mean()].round(3).to_dict())
# overlap
sd = {k: set(D_[k]["sd"]) for k in R}; ov = sorted([(round(len(sd[a] & sd[c]) / min(len(sd[a]), len(sd[c])), 2), a, c) for a in R for c in R if a < c], reverse=True)[:6]; print("largest symbol-day overlap (share of the smaller)", ov); C = np.corrcoef(Zb[:20000].T); print("largest slope correlations", sorted([(round(float(C[i, j]), 2), R[i], R[j]) for i in range(n) for j in range(i)], reverse=True)[:4])
# null size: random doses
def size(kind, N=2000, m=1999):
    W = signs(m); A = np.zeros((N, n, ND), np.float32); r2 = np.random.default_rng(5); f = r2.standard_normal((ND, N)); bs = np.zeros((N, n))
    for j, k in enumerate(R):
        d = D_[k]; u, i, ct = np.unique(d["day"], return_inverse=True, return_counts=True); st = np.r_[0, np.cumsum(ct)[:-1]]; zm = np.bincount(i, d["zt"]) / ct; w_ = d["zt"] - zm[i]; icc = min(.99, max(0, (ct * zm ** 2).sum() / (d["zt"] ** 2).sum() - len(u) / len(i)))
        for a in range(0, N, 250):
            c = min(250, N - a); 
            if kind == "iid": z = r2.random((len(i), c))
            elif kind == "own-day": z = np.sqrt(icc) * r2.standard_normal((len(u), c))[i] + np.sqrt(1 - icc) * r2.standard_normal((len(i), c))
            elif kind == "permute": z = np.column_stack([zm[r2.permutation(len(u))][i] + w_[r2.permutation(len(i))] for _ in range(c)])
            elif kind == "within": 
                ky = np.argsort(i[:, None] + r2.random((len(i), c)), axis=0); z = d["zt"][ky]; z = z - (np.add.reduceat(z, st, axis=0) / ct[:, None])[i]
            else: z = np.sqrt(icc) * f[u][:, a:a + c][i] + np.sqrt(1 - icc) * r2.standard_normal((len(i), c))
            if kind not in ("permute", "within"): z = (np.argsort(np.argsort(z, 0), 0) + .5) / len(i) - .5
            z = z - d["q"] @ (d["q"].T @ z); s = np.add.reduceat(z * d["e"][:, None], st, axis=0) / (z ** 2).sum(0); A[a:a + c, j, u] = s.T; bs[a:a + c, j] = s.sum(0)
    e_ = A.mean(1); po = e_.sum(1); pp = np.array([(1 + (W @ e_[s] >= po[s]).sum()) / (m + 1) for s in range(N)]); sdv = np.sqrt((A ** 2).sum(2)); tt = bs / sdv
    wj = 1 / sdv ** 2; wj /= wj.sum(1, keepdims=True); e2 = np.einsum("sjd,sj->sd", A, wj); pi = e2.sum(1); p2 = np.array([(1 + (W @ e2[s] >= pi[s]).sum()) / (m + 1) for s in range(N)])
    j29 = ix[29]; pt29 = np.array([(1 + (W @ A[s, j29] <= bs[s, j29]).sum()) / (m + 1) for s in range(N)])
    print(f"null {kind:9s} N={N}: equal-weight size at 5% {(pp <= .05).mean():.3f}, at 1% {(pp <= .01).mean():.4f}; IV size 5% {(p2 <= .05).mean():.3f}; sd pooled {po.std():.4f}; P(pooled>=obs) {(po >= b.mean()).mean():.4f}; P(IV>=obs) {(pi >= S['inverse variance null SE']['slope']).mean():.4f}; P(signs>=20) {((bs > 0).sum(1) >= 20).mean():.3f}; rank29 P(b<=obs) {(bs[:, j29] <= b[j29]).mean():.4f}, its size at .0033 {(pt29 <= .1 / 30).mean():.4f}; rank2 P(b>=obs) {(bs[:, ix[2]] >= b[ix[2]]).mean():.4f}; rank14 {(bs[:, ix[14]] >= b[ix[14]]).mean():.4f}", round(time.time() - T0), flush=True); return bs
for kd in ("iid", "own-day", "permute", "common", "within"): size(kd)
# min attainable p, exclusions, BH power
th = np.quantile(Zb, 1 - .1 / 30, axis=0)
q = pd.DataFrame(dict(b=b, se=se, se_jack=se3, p=p1, p_wrong=pw, lo=b - 1.96 * se, hi=b + 1.96 * se, need_for_bh1=th, mde80_bh=th + .84 * se, days=(den > 0).sum(0), eff_score_days=(s0 ** 2).sum(0) ** 2 / (s0 ** 4).sum(0)), index=R); q.index.name = "rank"; q["min_p"] = 2.0 ** -(den > 0).sum(0).astype(float)
q["excl_0.10"] = q.hi < .1; q["excl_0.20"] = q.hi < .2; q["excl_0.30"] = q.hi < .3; print(q.round(4).to_string()); print("excluded", q.filter(like="excl").sum().to_dict(), "MDE80 at first BH step: min/median/max", q.mde80_bh.quantile([0, .5, 1]).tolist())
def nbh(p): p = np.sort(p, 1); ok = p <= .1 * np.arange(1, n + 1) / 30; return np.where(ok.any(1), n - np.argmax(ok[:, ::-1], 1), 0)
srt = np.sort(Zb, 0)
for dl in (0, .1, .15, .2, .3, .5):
    h = Zb[:5000] + dl; p = np.column_stack([1 - np.searchsorted(srt[:, j], h[:, j]) / B for j in range(n)]).clip(1 / B); c = nbh(p); print(f"true slope {dl} in all 29: P(>=1 BH pass) {(c >= 1).mean():.2f}, P(>=3) {(c >= 3).mean():.2f}, mean passes {c.mean():.1f}, pooled power {(h.mean(1) >= np.quantile(Zb.mean(1), .95)).mean():.2f}")
for m_ in (3, 10):
    big = np.argsort(se)[:m_]; dl = .3; h = Zb[:5000].copy(); mid = rng.permutation(n)[:m_]; h[:, mid] += dl; p = np.column_stack([1 - np.searchsorted(srt[:, j], h[:, j]) / B for j in range(n)]).clip(1 / B); c = nbh(p); print(f"slope 0.3 in {m_} random setups: P(>=1) {(c >= 1).mean():.2f}, P(>=3) {(c >= 3).mean():.2f}")
# rank 29 detail
j = ix[29]; p29 = np.concatenate([(signs(100_000) @ s0[:, j].astype(np.float32) <= b[j]) for _ in range(10)]); a = den[:, j] > 0; w_ = Lo[a, j]; o = np.argsort(w_)[::-1][:3]
print("rank 29: p_wrong with 1M draws", p29.mean(), "threshold", .1 / 30, "chance a 5000-draw run gives p<=.00333:", (rng.binomial(5000, p29.mean(), 100000) + 1 <= .1 / 30 * 5001).mean(), "jack t", b[j] / se3[j], "w/o most harmful date", w_.max(), [(days[np.flatnonzero(a)[i]], round(w_[i], 3)) for i in o])
x = num[:, j].copy(); y_ = den[:, j].copy(); g = np.flatnonzero(a)[o]; s_ = s0[:, j].copy(); s_[g[0]] = 0; x[g[0]] = 0; y_[g[0]] = 0; print("rank 29 w/o that date p_wrong", (signs(100000) @ s_.astype(np.float32) <= s_.sum()).mean(), "two-sided p full", 2 * p29.mean(), "effective score days", q.eff_score_days[29])
# T3 Live, from the csv only
t3 = pd.read_csv(OUT / "t3_live.csv"); t3 = t3[t3.reading == True]; w = 1 / t3.se ** 2; print("Live T3: equal", t3.b.mean(), "IV", (t3.b * w).sum() / w.sum(), "IV se (independent)", w.sum() ** -.5, "median", t3.b.median(), "days per setup", t3.days.min(), t3.days.median(), "w/o 1,3,6", t3[~t3["rank"].isin([1, 3, 6])].b.mean())
m = t3.set_index("rank").b; k = [i for i in R if i in m.index]; print("screen vs Live slopes, 15 readings: corr", np.corrcoef(m[k], b[[ix[i] for i in k]])[0, 1], "screen pooled on the same 15", b[[ix[i] for i in k]].mean())
q.to_csv(OUT / "sk2_setups.csv"); pd.DataFrame(S).T.to_csv(OUT / "sk2_pooled.csv", index_label="version"); print("done", round(time.time() - T0))
