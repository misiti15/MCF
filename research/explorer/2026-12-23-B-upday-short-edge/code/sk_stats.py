"""Skeptic (statistics/selection) checks for B1. Post hoc, changes no verdict. 2-year screen. Educational only - not financial advice."""
import os, sys, json, pickle
sys.path[:0] = ["/home/user/MCF", os.path.dirname(os.path.abspath(__file__))]
import numpy as np, pandas as pd
from types import SimpleNamespace
from common import Panel, stats
from mcf.research.generator import screen as SC
from mcf.research.generator.spec import Spec
S0 = "/tmp/claude-0/-home-user-MCF/d5002f0b-ea09-58dc-89da-810b1339a6e7/scratchpad"
P = Panel(); ND = P.n_days; up = P.daytype == "up"; va = np.array([d >= "2026-01-01" for d in P.days]); fi = ~va
X = P.days == "2025-04-07"; Y = P.days == "2026-04-02"; J = {}
rng = np.random.default_rng(7)
def boot(s, n, B=10000):
    """ratio-mean day bootstrap; s,n per day sums (days with n>0)."""
    k = n > 0; s, n = s[k], n[k]; w = rng.integers(0, len(s), (B, len(s))); m = s[w].sum(1) / n[w].sum(1)
    return dict(avg=round(s.sum() / n.sum(), 4), days=int(k.sum()), eff_days=round(n.sum() ** 2 / (n ** 2).sum(), 1), ci=[round(x, 4) for x in np.percentile(m, [2.5, 97.5])], p_le0=round((m <= 0).mean(), 4),
                eqday=round((s / n).mean(), 4), eqday_t=round((s / n).mean() / ((s / n).std(ddof=1) / len(s) ** .5), 2) if len(s) > 2 else None)
bs = lambda r, d: (np.bincount(d, r, minlength=ND), np.bincount(d, minlength=ND))
# ---- A. S1 day bootstrap
t = pd.read_csv(f"{S0}/tmp/s1_all_exits_trades.csv"); di = {d: i for i, d in enumerate(P.days)}; td = t.date.map(di).to_numpy()
for g in ("t05s1", "t1s1", "holdtr"):
    s, n = bs(t[g], td); sx, _ = bs(t[g] - t[g + "_ctl"], td)
    J[f"S1_{g}"] = {"raw": boot(s, n), "up": boot(s[up], n[up]), "excess": boot(sx, n), "valid_ex_0402": boot(s[va & ~Y], n[va & ~Y]), "ex_both": boot(s[~X & ~Y], n[~X & ~Y])}
# ---- B. trades of the six + 006, with an ATR-matched same-minute control
bar = lambda tod: ((tod // 100) * 60 + tod % 100 - 590) // 5
SLOT = np.asarray(P.day).astype(np.int32) * 63 + bar(np.asarray(P.a["tod"]).astype(np.int32))
def matched(idx, geom, adv):
    r = P.r(geom, idx); d = P.day[idx].astype(int); sl = d * 63 + bar(P.a["tod"][idx].astype(int)); c = np.full(len(idx), np.nan); c0 = c.copy(); cv = P.a["atr_d_pct"][idx].astype(float)
    us = np.unique(sl); hit = np.zeros(ND * 63, bool); hit[us] = True; rows = np.flatnonzero(hit[SLOT]); rows = rows[np.argsort(SLOT[rows], kind="stable")]; ks = SLOT[rows]
    for u in us:
        q = rows[np.searchsorted(ks, u):np.searchsorted(ks, u, "right")]; q = q[P.a["adv20"][q] >= adv]; q = np.sort(q); v = P.r(geom, q); at = P.a["atr_d_pct"][q].astype(float); ok = np.isfinite(v); v, at, q = v[ok], at[ok], q[ok]
        for i in np.flatnonzero(sl == u):
            c0[i] = v.mean(); o = np.argsort(abs(np.log(at / cv[i])))[:60]; o = o[q[o] != idx[i]]; c[i] = v[o].mean()
    return r, d, c0, c
pool = pd.read_csv(f"{S0}/res/research/gen_pool_1222/pool.csv").set_index("pool_id"); shim = SimpleNamespace(a=P.a); T = {}
for pid in ("006", "117", "128", "144", "166", "188"):
    q = pool.loc["POOL1222-" + pid]; c = json.loads(q.spec_json); s = Spec("short", c["window"], q.geom, c["min_adv"], [tuple(x) for x in c["conds"]])
    idx = P.first(SC.spec_mask_idx(shim, s)); idx = idx[np.isfinite(P.r(q.geom, idx))]; T[pid] = matched(idx, q.geom, c["min_adv"])
for g in ("t05s1",): T["S1_" + g] = matched(t.row.to_numpy(), g, 95e6)
f = lambda st: [round(st[k], 3) if st.get(k) is not None else None for k in ("n", "avg", "t", "wo_best", "best_share")]
for k, (r, d, c0, c) in T.items():
    s, n = bs(r, d)
    J["trades_" + k] = {"up_boot": boot(s[up], n[up]), "all_boot": boot(s, n), "excess_plain_all": f(stats(r - c0, d)), "excess_atr_all": f(stats(r - c, d)), "excess_plain_up": f(stats((r - c0)[up[d]], d[up[d]])),
        "excess_atr_up": f(stats((r - c)[up[d]], d[up[d]])), "excess_atr_VALID_up": f(stats((r - c)[(up & va)[d]], d[(up & va)[d]])), "excess_atr_FITup_x0407": f(stats((r - c)[(up & fi & ~X)[d]], d[(up & fi & ~X)[d]]))}
six = [T[k] for k in ("006", "117", "128", "144", "166", "188")]; r, d, c0, c = (np.concatenate([x[i] for x in six]) for i in range(4))
for nm, m in (("up", up), ("up_x0407", up & ~X), ("upFIT_x0407", up & fi & ~X), ("upVALID", up & va)):
    J["six_pooled_excess_" + nm] = {"plain": f(stats((r - c0)[m[d]], d[m[d]])), "atr_matched": f(stats((r - c)[m[d]], d[m[d]]))}
# ---- C. fresh specs
zs, ps = [], []
for arm in ("main", "supp"):
    a = np.load(f"{S0}/tmp/p1b/{arm}.npz"); p = pickle.load(open(f"{S0}/tmp/p1b/{arm}.pkl", "rb"))["specs"]
    zs.append({k: a[k].astype(np.float64) for k in ("N", "S", "Sp", "C")}); ps += [(arm, x) for x in p]
Z = {k: np.concatenate([q[k] for q in zs]) for k in zs[0]}; del zs; N, S, C, Sp = Z["N"], Z["S"], Z["C"], Z["Sp"]
from mcf.research.generator.spec import CONTEXT
ctx = np.array([next(c for c in s[1]["conds"] if c[0] in CONTEXT)[1] == ">" for _, s in ps]); main = np.array([a == "main" for a, _ in ps])
def A(M, m):
    with np.errstate(all="ignore"): return M[:, m].sum(1) / N[:, m].sum(1)
def tt(M, m):
    s, n = M[:, m], N[:, m]; nn = n.sum(1)
    with np.errstate(all="ignore"): mu = s.sum(1) / nn; return mu / (np.sqrt(((s - n * mu[:, None]) ** 2).sum(1)) / nn)
def nn(m): return N[:, m].sum(1)
al = np.ones(ND, bool); fu, vu = A(S, fi & up), A(S, va & up); el = ctx & (nn(fi & up) >= 30) & (nn(va & up) >= 15); tfu = tt(S, fi & up)
def pooled(sel, m, M=S):
    s, n = M[sel][:, m].sum(0), N[sel][:, m].sum(0); w = boot(s, n, 3000); w["specs"] = int(sel.sum()); v = A(M, m)[sel]; w["eqspec"] = round(float(np.mean(v)), 4) if sel.any() else None; w["pos"] = int((v > 0).sum()); return w
sels = {"main_prereg": el & main & (fu > 0), "supp_only_prereg_rule": el & ~main & (fu > 0), "both": el & (fu > 0), "both_FITup_t>=1": el & (tfu >= 1), "both_FITup_pos_and_FITall_pos": el & (fu > 0) & (A(S, fi) > 0),
        "both_x0407": el & (A(S, fi & up & ~X) > 0) & (nn(fi & up & ~X) >= 30)}
J["fresh_verdict"] = {k: pooled(v, va & up) for k, v in sels.items() if v.any()}
J["fresh_reverse_VALIDsel_to_FIT_x0407"] = pooled(el & (vu > 0), fi & up & ~X)
top = el & main & (fu > 0); n_ = nn(va & up)[top]; J["main_sel_top3_share_of_trades"] = float(np.sort(n_)[-3:].sum() / n_.sum())
# excess persistence: choose on FIT excess (no 0407) t>=2 -> VALID up-day excess
E = S - C; e1 = el & (tt(E, fi & up & ~X) >= 2) & (nn(fi & up & ~X) >= 30); J["fresh_FITexcess_t2_to_VALIDexcess"] = pooled(e1, va & up, E); J["fresh_FITexcess_t2_VALID_raw"] = pooled(e1, va & up)
J["fresh_all_VALIDexcess_eqspec"] = float(np.nanmean(A(E, va & up)[el]))
# ---- D. how often does a thin random short read PROMISING / t>=2.87 (all items except the draws)
am, fa, vaa = A(S, al), A(S, fi), A(S, va); b = S.argmax(1); i = np.arange(len(b))
with np.errstate(all="ignore"): wo = (S.sum(1) - S[i, b]) / (N.sum(1) - N[i, b])
pr = (am > 0) & (vaa > 0) & (wo > 0) & (A(S, up) > 0) & (A(E, fi) > 0) & (A(E, va) > 0); ta = tt(S, al); nt = N.sum(1)
for nm, m in (("up_ctx_n100_250", ctx & (nt >= 100) & (nt <= 250)), ("up_ctx_n>=400", ctx & (nt >= 400)), ("up_ctx_n50_400", ctx & (nt >= 50) & (nt <= 400))):
    k = m & (nn(fi) > 0) & (nn(va) > 0); J["null_PROMISING_" + nm] = dict(specs=int(k.sum()), promising=int((k & pr).sum()), t287_and_pos=int((k & (ta >= 2.87)).sum()), avg_ge_289=int((k & (am >= .289)).sum()), median_avg=round(float(np.median(am[k])), 3))
# ---- E. tier-1 six-of-28 null: seed (batch) bootstrap
def tier1(M):
    a, b_ = A(M, fi), A(M, va); pdm = nt / ND; return (a > 0) & (b_ > 0) & (pdm >= 1) & (pdm <= 40) & (nn(fi) >= 30) & (nn(va) >= 15)
t1 = tier1(Sp) & ctx; pos = t1 & (nn(up) >= 30) & (A(Sp, up) > 0); sd = np.array([s[0] for _, s in ps]); us = np.unique(sd); a_, b_ = np.array([[t1[sd == u].sum(), pos[sd == u].sum()] for u in us]).T
w = rng.integers(0, len(us), (20000, len(us))); sh = b_[w].sum(1) / a_[w].sum(1).clip(1); J["six_of_28"] = dict(tier1=int(t1.sum()), pos=int(pos.sum()), seed_boot_share_ci=list(np.percentile(sh, [2.5, 97.5]).round(3)), pred_P_ge6=float((rng.binomial(28, sh) >= 6).mean()))
from scipy.stats import fisher_exact, beta
J["six_of_28"]["fisher_main_vs_supp"] = fisher_exact([[7, 4], [7, 21]])[1]; J["six_of_28"]["fisher_pool6_28_vs_fresh"] = fisher_exact([[6, 22], [int(pos.sum()), int(t1.sum() - pos.sum())]])[1]
# drop 2025-04-07 from every day sum BEFORE the tier-1 filter
Sp2, k_ = Sp.copy(), N.copy(); Sp2[:, X] = 0; N[:, X] = 0; t2 = tier1(Sp2) & ctx; J["six_of_28"]["tier1_built_without_0407"] = [int(t2.sum()), int((t2 & (nn(up) >= 30) & (A(Sp2, up) > 0)).sum())]
json.dump(J, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "sk_stats.json"), "w"), indent=1, default=float)
for k, v in J.items(): print(k, json.dumps(v, default=float))
