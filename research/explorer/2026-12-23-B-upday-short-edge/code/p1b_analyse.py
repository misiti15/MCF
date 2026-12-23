"""B1 Part 1b, step 2: verdict + null of "6 of 28". Reads p1b_score.py output. Educational only - not financial advice."""
import os, sys, json, pickle
sys.path[:0] = ["/home/user/MCF", os.path.dirname(os.path.abspath(__file__))]
import numpy as np, pandas as pd
from types import SimpleNamespace
from scipy.stats import spearmanr, binom
from common import Panel, stats
from mcf.research.generator import screen as SC
from mcf.research.generator.spec import CONTEXT, Spec
T = os.environ["B1_TMP"]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")
P = Panel(); ND = P.n_days; days = P.days
up = P.daytype == "up"; va = np.array([d >= "2026-01-01" for d in days]); fi = ~va
X = days == "2025-04-07"; J = {}
def load(arm):
    z = {k: v for k, v in np.load(f"{T}/{arm}.npz").items()}; p = pickle.load(open(f"{T}/{arm}.pkl", "rb"))
    z["ctx"] = np.array([next(c for c in s[1]["conds"] if c[0] in CONTEXT)[1] == ">" for s in p["specs"]])
    return z, p
def A(S, N, m):
    n = N[:, m].sum(1)
    with np.errstate(all="ignore"): return S[:, m].astype(float).sum(1) / n, n
def sm(S, N, m):
    """stats for day sums"""
    S, N = S[m].astype(float), N[m]; k = N > 0; S, N = S[k], N[k]; n = N.sum(); mu = S.sum() / n
    o = np.argsort(-S)
    return dict(n=int(n), days=int(k.sum()), avg=mu, t=mu / (np.sqrt(((S - N * mu) ** 2).sum()) / n), wo_best=(S.sum() - S[o[0]]) / (n - N[o[0]]),
                best_share=S[o[0]] / S.sum() if S.sum() > 0 else None)
def tier1(S, N):
    a, n = A(S, N, fi); b, nv = A(S, N, va); pd_ = N.sum(1) / ND
    return (a > 0) & (b > 0) & (pd_ >= 1) & (pd_ <= 40) & (n >= 30) & (nv >= 15)

z, p = load("main"); N, S, Sp, C, ctx = z["N"], z["S"], z["Sp"], z["C"], z["ctx"]
# --- check a few specs against the generator's own mask code
shim = SimpleNamespace(a=P.a); rng = np.random.default_rng(1); chk = 0
for i in rng.choice(np.flatnonzero(N.sum(1) > 50), 5, replace=False):
    c = p["specs"][i][1]; s = Spec(c["side"], c["window"], c["geom"], c["min_adv"], [tuple(x) for x in c["conds"]])
    idx = P.first(SC.spec_mask_idx(shim, s)); r = P.r(s.geom, idx); ct = P.control(s.geom, idx[np.isfinite(r)], True, s.min_adv); r = r[np.isfinite(r)]
    assert len(r) == N[i].sum() and abs(r.sum() - S[i].sum()) < 1e-2 * max(1, len(r) / 1e3), (i, len(r), N[i].sum(), r.sum(), S[i].sum())
    assert abs(ct.sum() - C[i].sum()) < 1e-2 * max(1, len(r) / 1e3); P._c.clear(); chk += 1
J["check_specs_match_generator_code"] = chk
# --- shares
fu, nfu = A(S, N, fi & up); vu, nvu = A(S, N, va & up); au, nau = A(S, N, up); aup, _ = A(Sp, N, up); al, nal = A(S, N, slice(None))
rows = []
for nm, g in (("up_context", ctx), ("other", ~ctx)):
    for basis, SS, u in (("LR8", S, au), ("pool", Sp, aup)):
        t1 = tier1(SS, N); e = g & (nau >= 30); al_, _ = A(SS, N, slice(None))
        rows.append(dict(group=nm, basis=basis, shorts=int(g.sum()), with30up=int(e.sum()), up_pos=int((u[e] > 0).sum()), up_pos_share=(u[e] > 0).mean(), median_up_avg=np.median(u[e]),
                         overall_pos=int((g & (al_ > 0)).sum()), tier1=int((g & t1).sum()), tier1_with30up=int((e & t1).sum()), tier1_up_pos=int((u[e & t1] > 0).sum())))
pd.DataFrame(rows).to_csv(f"{OUT}/p1b_shares.csv", index=False); print(pd.DataFrame(rows).to_string())
# --- persistence
el = (nfu >= 30) & (nvu >= 15); fux, nfux = A(S, N, fi & up & ~X)
Cf, _ = A(C, N, fi & up); Cv, _ = A(C, N, va & up)
g_ = {}
for nm, g in (("up", ctx), ("oth", ~ctx)):
    e = el & g; h = e & (fu > 0); l = e & (fu <= 0); hx = e & (nfux >= 30) & (fux > 0)
    d = dict(eligible=int(e.sum()), sel=int(h.sum()), selx=int(hx.sum()), spearman=spearmanr(fu[e], vu[e])[0], spearman_excess=spearmanr((fu - Cf)[e], (vu - Cv)[e])[0],
             valid_up_pos_share_sel=(vu[h] > 0).mean(), valid_up_pos_share_rest=(vu[l] > 0).mean(), valid_up_pos_share_selx=(vu[hx] > 0).mean(),
             median_valid_up_sel=np.median(vu[h]) if h.any() else None, median_valid_up_rest=np.median(vu[l]), equalwt_valid_up_sel=vu[h].mean(), equalwt_valid_up_rest=vu[l].mean())
    # FIT up-day deciles -> VALID (monotone?)
    q = pd.qcut(fu[e], 5, labels=False); d["valid_up_avg_by_FIT_quintile"] = [float(np.median(vu[e][q == k])) for k in range(5)]
    J[f"persist_{nm}"] = d; g_[nm] = (e, h, l, hx)
# --- pooled groups, deduplicated
sd2day = np.zeros(int(P.sd[-1]) + 1, np.int32); f0 = np.flatnonzero(np.r_[True, np.diff(P.sd) != 0]); sd2day[P.sd[f0]] = P.day[f0]
def merge(names):
    n = len(sd2day); s, x, c = np.zeros(n), np.zeros(n), np.zeros(n); fr = np.full(n, 2**31 - 1); fs, fc = np.zeros(n), np.zeros(n)
    for g in p["groups"]:
        for k in names:
            if k not in g: continue
            v = g[k]; i = v["sd"]; s[i] += v["s"]; x[i] += v["x"]; c[i] += v["c"]
            e = v["fr"] < fr[i]; fs[i[e]] = 0; fc[i[e]] = 0; fr[i[e]] = v["fr"][e]
            e = v["fr"] == fr[i]; fs[i[e]] += v["fs"][e]; fc[i[e]] += v["fc"][e]
    i = np.flatnonzero(c); return i, s[i] / c[i], fs[i] / fc[i], x[i] / c[i]
pool = []; keep = {}
def add(group, how, period, st): pool.append(dict(group=group, how=how, period=period, **st))
for t in ("up", "oth"):
    e, h, l, hx = g_[t]
    for gn, names, mask in (("SEL", ["_SEL"], h), ("REST", ["_REST"], l), ("ALL_ELIGIBLE", ["_SEL", "_REST"], e), ("SEL_without_0407", ["_SELX"], hx)):
        i, r1, r2, x1 = merge([t + k for k in names]); d = sd2day[i]
        for per, m in (("VALID_up", va), ("FIT_up", fi)):
            k = m[d]
            add(f"{t}:{gn}", "dedup_mean (PRIMARY)", per, stats(r1[k], d[k])); add(f"{t}:{gn}", "dedup_earliest", per, stats(r2[k], d[k])); add(f"{t}:{gn}", "dedup_excess_vs_random_short", per, stats(x1[k], d[k]))
            add(f"{t}:{gn}", "raw_pooled", per, sm(S[mask].sum(0), N[mask].sum(0), up & m))
        add(f"{t}:{gn}", "raw_pooled", "VALID_alldays", sm(S[mask].sum(0), N[mask].sum(0), va))
        k = va[d]; keep[t + gn] = pd.Series(r1[k]).groupby(d[k]).mean()
    b = pd.concat([keep[t + "SEL"], keep[t + "REST"]], axis=1).dropna(); q = b[0] - b[1]
    J[f"{t}_SEL_minus_REST_paired_by_valid_up_day"] = dict(days=len(q), diff=q.mean(), t=q.mean() / (q.std(ddof=1) / len(q) ** .5))
    # per-spec-equal excess test: day bootstrap of the eligible-spec Spearman and of the SEL equal-weight VALID avg
    rb = np.random.default_rng(5); vd = np.flatnonzero(va & up); ei = np.flatnonzero(e); hs = h[ei]; Se, Ne = S[ei][:, vd].astype(float), N[ei][:, vd].astype(float); bs = []
    for _ in range(300):
        w = np.bincount(rb.integers(0, len(vd), len(vd)), minlength=len(vd)); n = Ne @ w; ok = n > 0; v = (Se @ w)[ok] / n[ok]
        bs.append((spearmanr(fu[ei][ok], v)[0], v[hs[ok]].mean() if hs[ok].any() else np.nan, (v[hs[ok]].mean() - v[~hs[ok]].mean()) if hs[ok].any() else np.nan))
    J[f"{t}_day_bootstrap_95ci"] = {k: list(np.nanpercentile(np.array(bs)[:, j], [2.5, 97.5])) for j, k in enumerate(("spearman", "equalwt_sel", "equalwt_sel_minus_rest"))}
# plain base: every short in the up tape (spy_fo>0.25) on VALID up days
pd.DataFrame(pool).round(4).to_csv(f"{OUT}/p1b_pooled.csv", index=False)
print(pd.DataFrame(pool).round(4).to_string())
pr = next(x for x in pool if x["group"] == "up:SEL" and "PRIMARY" in x["how"] and x["period"] == "VALID_up")
J["verdict"] = "REAL" if pr["avg"] > 0 and pr["t"] >= 2 else "ARTEFACT" if pr["avg"] <= 0 else "NEITHER (avg > 0 but t < 2)"
# --- null for 6 of 28
nul = []
def nullrow(name, S_, N_, m, fam=None):
    t = tier1(S_, N_) & m; u, n = A(S_, N_, up); t30 = t & (n >= 30); 
    if fam is not None:
        seen = set(); k = np.zeros(len(t), bool)
        for i in np.flatnonzero(t):
            if fam[i] not in seen: seen.add(fam[i]); k[i] = True
        t = k; t30 = t & (n >= 30)
    pos = t30 & (u > 0); q = pos.sum() / max(1, t.sum()); share = N_[:, up].sum(1) / N_.sum(1).clip(1)
    r = dict(name=name, specs=int(m.sum()), tier1=int(t.sum()), up_pos=int(pos.sum()), share=q, P_ge6_of28=float(binom.sf(5, 28, q)), P_le6_of28=float(binom.cdf(6, 28, q)),
             med_up_share_of_trades_pos=np.median(share[pos]) if pos.any() else None, med_up_share_of_trades_neg=np.median(share[t & ~pos]) if (t & ~pos).any() else None)
    # pos specs that stay up-day positive without 2025-04-07 / without their own best up day
    ux, _ = A(S_, N_, up & ~X); Su = np.where(up, S_, -1e9); b = Su.argmax(1); a = np.arange(len(b))
    with np.errstate(all="ignore"): ub = (S_[:, up].sum(1) - S_[a, b]) / (N_[:, up].sum(1) - N_[a, b])
    r.update(pos_wo_0407=int((ux[pos] > 0).sum()), pos_wo_best_up_day=int((ub[pos] > 0).sum())); nul.append(r); return t, pos
arms = [("main", z, p)]
if os.path.exists(f"{T}/supp.npz"): arms.append(("supp", *load("supp")))
for nm, zz, pp in arms:
    c = zz["ctx"]; fam = [s[3] for s in pp["specs"]]
    nullrow(f"{nm}: up-context, pool basis", zz["Sp"], zz["N"], c); nullrow(f"{nm}: up-context, pool basis, one per family", zz["Sp"], zz["N"], c, fam)
    nullrow(f"{nm}: up-context, LR8", zz["S"], zz["N"], c)
    k = c & zz["hasZ"]; nullrow(f"{nm}: LUCK (random stock, same minutes), pool basis", zz["Z"], zz["N"], k); nullrow(f"{nm}: LUCK, LR8", zz["Zl"], zz["N"], k)
    if nm == "main": nullrow("main: other shorts, pool basis", zz["Sp"], zz["N"], ~c)
if len(arms) == 2:
    zz, pp = arms[1][1:]; kk = ctx; cat = lambda k: np.concatenate([z[k][kk], zz[k]]); NN = cat("N"); al1 = np.ones(len(NN), bool)
    t, pos = nullrow("main+supp: up-context, pool basis", cat("Sp"), NN, al1); nullrow("main+supp: up-context, LR8", cat("S"), NN, al1); nullrow("main+supp: LUCK, pool basis", cat("Z"), NN, cat("hasZ"))
    # tier-1 passers: P(up-day positive) by share of trades on up days (the mechanical link), and FIT-only filter -> VALID (not circular)
    SS = cat("Sp"); sh = NN[:, up].sum(1) / NN.sum(1).clip(1); J["tier1_up_pos_by_up_share_of_trades"] = [dict(lo=a, hi=b, tier1=int((t & (sh >= a) & (sh < b)).sum()), up_pos=int((pos & (sh >= a) & (sh < b)).sum())) for a, b in ((0, .5), (.5, .7), (.7, .8), (.8, 1.01))]
    q = pd.read_csv(os.environ["B1_POOL"]); q = q[q.side == "short"]; q = q[[next(c for c in json.loads(s)["conds"] if c[0] in CONTEXT)[1] == ">" for s in q.spec_json]]
    J["pool_28_by_up_share"] = [dict(lo=a, hi=b, n=int(((q.up_share >= a) & (q.up_share < b)).sum()), up_pos=int((q[(q.up_share >= a) & (q.up_share < b)].up_status == "positive").sum())) for a, b in ((0, .5), (.5, .7), (.7, .8), (.8, 1.01))]
pd.DataFrame(nul).round(4).to_csv(f"{OUT}/p1b_null_6of28.csv", index=False); print(pd.DataFrame(nul).round(4).to_string())
J["arms"] = {nm: pp["meta"] for nm, _, pp in arms}
json.dump(J, open(f"{OUT}/p1b.json", "w"), indent=1, default=float); print(json.dumps({k: v for k, v in J.items() if k != "arms"}, indent=1, default=float))
