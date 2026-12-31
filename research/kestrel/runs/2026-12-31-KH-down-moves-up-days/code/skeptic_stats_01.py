# Educational only — not financial advice
"""KH-06 skeptic (STATISTICS lens). Everything here is POST-HOC (the holdout was already scored once): counted,
never a finalist. Bar study: DEV = 2-year history bars; HOLDOUT = 2-year history bars (88) + Live session bars (53).
Reads only the builder's scratch parquet + per-session CSVs. No Alpaca / MarcoFlow. Locked block asserted."""
import importlib.util, json, math, os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); RUN = os.path.dirname(HERE)
OUT = os.path.join(RUN, "skeptic_stats"); DATA = "/home/user/kh06-scratch"
def imp(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(HERE, n + ".py")); m = importlib.util.module_from_spec(sp)
    sys.modules[n] = m; sp.loader.exec_module(m); return m
A = imp("analyst_a_who"); B = imp("analyst_b_anatomy")
day_t, nw_t, fit_lr, X_of, rank_in, recall, prep, coefs_of, score_with = A.day_t, A.nw_t, A.fit_lr, A.X_of, A.rank_in, A.recall, A.prep, A.coefs_of, A.score_with
RSF, RDN = A.RSF950, A.RDN950
RES = {}; NCONF = [0]
def st(v, lab=None):
    v = pd.Series(v).dropna().astype(float); s = v.sort_values(ascending=False); tot = v.sum()
    r = dict(sessions=len(v), avg=round(v.mean(), 4), wo_best=round(s.iloc[1:].mean(), 4), wo_top2=round(s.iloc[2:].mean(), 4),
             best_share=(round(s.iloc[0] / tot, 3) if tot > 0 else None), day_t=round(day_t(v.values), 2), carry_t=round(nw_t(v.values), 2),
             pos=round((v > 0).mean(), 3), neg=round((v < 0).mean(), 3))
    return r
def put(k, r, count=1):
    RES[k] = r; NCONF[0] += count; print(k, json.dumps(r, default=str)); sys.stdout.flush()
def boot(v, n=10000, block=5, seed=1):
    v = np.asarray(pd.Series(v).dropna(), float); N = len(v); rng = np.random.default_rng(seed); nb = math.ceil(N / block)
    s = rng.integers(0, N, size=(n, nb)); idx = (s[:, :, None] + np.arange(block)[None, None, :]) % N
    m = v[idx.reshape(n, -1)[:, :N]].mean(1); return [round(float(np.quantile(m, q)), 3) for q in (0.025, 0.05, 0.95, 0.975)]

EXTRA = ["y_up950_pct", "atr_pct", "tide", "dn950_left_atr", "a950_mv_d_atr", "a950_mv_u_atr", "a950_mv_d_pct", "dn950_rank", "up950_rank",
         "spy_ret", "beta", "etb", "shortable950", "ts_valid", "ts_R_strict", "ts_gross_R", "or20", "or20_q5", "atr_t3", "ladv_t3", "n_E1030",
         "or20_q5_1030", "atr_t3_1030", "ladv_t3_1030", "y_daydn", "dd_made950", "dd_made1030", "dn1030_left_atr", "a950_mdec_d", "a950_mdec_u"] \
        + [f"F{i}_{a}" for i in range(4, 16) for a in ("950", "1030")]
def load(name):
    cols = sorted(set(["session", "symbol", "split", "dev_part", "tier", "kind", "gidx", "n_E950", "shock", "in_last20_packs"] + A.FLAGS + A.YS + RDN + A.RDN1030 + A.RAW + EXTRA))
    u = pd.read_parquet(os.path.join(DATA, f"universe06_{name}.parquet"), columns=cols)
    assert u.session.min() >= "2025-03-01" and not ((u.session >= "2024-11-01") & (u.session <= "2025-02-28")).any()
    return prep(u)
D = load("dev"); H = load("holdout")
sess = pd.read_csv(os.path.join(RUN, "build", "sessions.csv"), dtype=str).set_index("session")
dt = pd.read_csv(os.path.join(RUN, "build", "daytype_holdout.csv"), dtype=str).set_index("session")
sess.loc[dt.index, "expost_type"] = dt.expost_type; sess.loc[dt.index, "expost_ret"] = dt.expost_ret
Ffit = prep(D[D.dev_part == "fit"].reset_index(drop=True)); Dsc = prep(D[D.dev_part == "score"].reset_index(drop=True))
def sx(S, col): return sess[col].reindex(pd.Index(sorted(S.session.unique())))
def rec(S, score, y, k=50): return recall(S, rank_in(S, score), S[y].values.astype(float) if isinstance(y, str) else y, k)
def pairfit(F, S, ca, cb, y, yscore=None):
    ma = coefs_of(F, ca, y); mb = coefs_of(F, cb, y); ys = yscore or y
    ra, rb = rec(S, score_with(S, ma), ys), rec(S, score_with(S, mb), ys); return ra - rb, ra, rb

# ---------------------------------------------------------------- 0. reproduce
blocks = {"dev": (Ffit, Dsc), "holdout": (D, H)}
base = {}
for b, (F, S) in blocks.items():
    d, ra, rb = pairfit(F, S, RDN, RSF, "y_dn950"); base[b] = (d, ra, rb)
    put(f"S0_repro_A1_{b}", st(d), 0)
    d6, ra6, rb6 = pairfit(F, S, RDN, RSF, "y_dn950_pct"); base[b + "_pct"] = (d6, ra6, rb6)
    put(f"S0_repro_A6_{b}", {**st(d6), "lhs": round(ra6.mean(), 2), "rhs": round(rb6.mean(), 2)}, 0)

# ---------------------------------------------------------------- 1. A1: pooled, CI, can +2 be excluded
a1 = pd.concat([base["dev"][0], base["holdout"][0]])
put("S1_A1_pooled_316", {**st(a1), "boot_ci_2.5_5_95_97.5": boot(a1)}, 0)
put("S1_A1_holdout_ci", {"boot": boot(base["holdout"][0]), "t_vs_plus2": round((base["holdout"][0].mean() - 2) / (base["holdout"][0].std(ddof=1) / math.sqrt(141)), 2)}, 0)
up = (sx(H, "S950") == "up").values; a3 = base["holdout"][0][up]
put("S1_A3_holdout_ci", {"boot": boot(a3), "t_vs_plus2": round((a3.mean() - 2) / (a3.std(ddof=1) / math.sqrt(len(a3))), 2)}, 0)
a3p = pd.concat([base["dev"][0][(sx(Dsc, "S950") == "up").values], a3]); put("S1_A3_pooled_upstate", {**st(a3p), "boot": boot(a3p)}, 0)
# 12 pure-noise features added to RSF (is A1's loss just the cost of 12 extra weights?)
for b, (F, S) in blocks.items():
    outs = []
    for seed in range(5):
        rng = np.random.default_rng(900 + seed)
        def noise(T):
            M = np.empty((len(T), 12))
            for j in range(12):
                M[np.lexsort((rng.random(len(T)), T._ses.values)), j] = T.or20_pr.values
            return M
        m = fit_lr(np.column_stack([X_of(F, RSF), noise(F)]), F.y_dn950.values.astype(int))
        outs.append(float((rec(S, m.decision_function(np.column_stack([X_of(S, RSF), noise(S)])), "y_dn950") - base[b][2]).mean()))
    put(f"S1_noise12_{b}", {"mean_diff_5seeds": [round(x, 3) for x in outs]}, 1)
# symmetric (folded) version: both ends matter -> add |rank-0.5| of each side fact (post-hoc)
SIDE = [c for c in RDN if c not in RSF and c != "ssr_f"]
for T in (D, H, Ffit, Dsc):
    for c in SIDE: T[c + "_abs"] = (T[c] - 0.5).abs()
for b, (F, S) in blocks.items():
    d, ra, rb = pairfit(F, S, RDN + [c + "_abs" for c in SIDE], RSF, "y_dn950"); put(f"S1_folded_plus_signed_{b}", {**st(d), "lhs": round(ra.mean(), 2)}, 1)
    d, ra, rb = pairfit(F, S, RSF + [c + "_abs" for c in SIDE], RSF, "y_dn950"); put(f"S1_folded_only_{b}", {**st(d), "lhs": round(ra.mean(), 2)}, 1)
    # mirror on the up list with the SAME down-fitted rankers (is it who or which side)
    ma = coefs_of(F, RDN + [c + "_abs" for c in SIDE], "y_dn950"); mb = coefs_of(F, RSF, "y_dn950")
    d = rec(S, score_with(S, ma), "y_up950") - rec(S, score_with(S, mb), "y_up950"); put(f"S1_folded_plus_signed_on_UP_{b}", st(d), 1)

# ---------------------------------------------------------------- 2. A6 (% label)
for b, (F, S) in blocks.items():
    d6, ra6, rb6 = base[b + "_pct"]
    ma = coefs_of(F, RDN, "y_dn950_pct"); mb = coefs_of(F, RSF, "y_dn950_pct"); sa, sb = score_with(S, ma), score_with(S, mb)
    # mirror: same down-% rankers on the UP % list
    d = rec(S, sa, "y_up950_pct") - rec(S, sb, "y_up950_pct"); put(f"S2_A6_mirror_UPpct_{b}", st(d), 1)
    # counted within common / non-lev names
    for lab, w in (("common", S.common.values.astype(float)), ("not_lev_inv", (~S.lev_inv.values).astype(float)), ("lev_inv", S.lev_inv.values.astype(float))):
        y = S.y_dn950_pct.values * w
        d = rec(S, sa, y) - rec(S, sb, y); put(f"S2_A6_counted_over_{lab}_{b}", {**st(d), "movers_per_session": round(y.sum() / S.session.nunique(), 2)}, 1)
    # refit without tide and without lev_inv rows
    Fn = prep(F[~F.lev_inv].reset_index(drop=True)); Sn = prep(S[~S.lev_inv].reset_index(drop=True))
    d, ra, rb = pairfit(Fn, Sn, [c for c in RDN if c != "tide_pr"], RSF, "y_dn950_pct"); put(f"S2_A6_notide_nolev_{b}", {**st(d), "lhs": round(ra.mean(), 2), "rhs": round(rb.mean(), 2)}, 1)
    # which feature carries it: drop-one groups
    for lab, drop in (("no_tide", ["tide_pr"]), ("no_ssr", ["ssr_f"]), ("no_rs", ["rs_spy_pr", "rs_sec_pr", "sec_mv_pr"]), ("no_pd", ["pd_ret_pr", "pd_drop_pr", "ru5_pr"]), ("no_intraday", ["mo_s_pr", "vw_s_pr", "lo_d_pr", "gap_s_pr"])):
        d, ra, rb = pairfit(F, S, [c for c in RDN if c not in drop], RSF, "y_dn950_pct"); put(f"S2_A6_{lab}_{b}", st(d), 1)
    d, ra, rb = pairfit(F, S, RSF + ["tide_pr"], RSF, "y_dn950_pct"); put(f"S2_A6_tide_only_{b}", st(d), 1)
    d, ra, rb = pairfit(F, S, RSF + ["ssr_f"], RSF, "y_dn950_pct"); put(f"S2_A6_ssr_only_{b}", st(d), 1)
    d, ra, rb = pairfit(F, S, RSF + ["ru5_pr", "pd_ret_pr", "pd_drop_pr"], RSF, "y_dn950_pct"); put(f"S2_A6_priorday_only_{b}", st(d), 1)
# tier / time: Welch between tiers, monthly path, composition
d6 = base["holdout_pct"][0]; tier = sx(H, "tier").values
x, y = d6[tier == "2y"], d6[tier == "live"]
put("S2_A6_tier_gap", {"gap": round(x.mean() - y.mean(), 2), "welch_t": round((x.mean() - y.mean()) / math.sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y)), 2)}, 0)
mon = pd.concat([base["dev_pct"][0], d6]); mm = mon.groupby(mon.index.str[:7]).agg(["size", "mean"]).round(2)
mm.to_csv(os.path.join(OUT, "A6_by_month.csv")); print(mm.to_string())
a1m = a1.groupby(a1.index.str[:7]).agg(["size", "mean"]).round(2); a1m.to_csv(os.path.join(OUT, "A1_by_month.csv"))
comp = H.groupby("tier").apply(lambda g: pd.Series({"sessions": g.session.nunique(), "n_E950_med": g.groupby("session").size().median(),
        "lev_inv_share_of_elig": g.lev_inv.mean(), "lev_inv_share_of_D25pct": g[g.y_dn950_pct].lev_inv.mean(), "common_share_of_D25pct": g[g.y_dn950_pct].common.mean(),
        "lev_inv_share_of_D25atr": g[g.y_dn950].lev_inv.mean(), "atrpct_med_D25pct": g[g.y_dn950_pct].atr_pct.median(), "ssr_share_D25pct": g[g.y_dn950_pct].ssr_f.mean(),
        "in_last20_share": g.in_last20_packs.mean()})).round(3)
print(comp.T.to_string()); comp.T.to_csv(os.path.join(OUT, "A6_tier_composition.csv"))
# DEV-score names by survivorship (in_last20_packs) for A6
for lab, w in (("survivors", Dsc.in_last20_packs.values.astype(float)), ("absent_last20", (~Dsc.in_last20_packs.values.astype(bool)).astype(float))):
    ma = coefs_of(Ffit, RDN, "y_dn950_pct"); mb = coefs_of(Ffit, RSF, "y_dn950_pct"); y = Dsc.y_dn950_pct.values * w
    put(f"S2_A6_dev_counted_{lab}", {**st(rec(Dsc, score_with(Dsc, ma), y) - rec(Dsc, score_with(Dsc, mb), y)), "movers_ps": round(y.sum() / 175, 2)}, 1)
# split-half inside the holdout 2y tier, and fit-recency: refit on DEV + holdout-2y, score Live (walk-forward by date)
F2 = prep(pd.concat([D, H[H.tier == "2y"]]).reset_index(drop=True)); SL = prep(H[H.tier == "live"].reset_index(drop=True))
d, ra, rb = pairfit(F2, SL, RDN, RSF, "y_dn950_pct"); put("S2_A6_live_refit_incl_2y_holdout", {**st(d), "lhs": round(ra.mean(), 2), "rhs": round(rb.mean(), 2)}, 1)
d, ra, rb = pairfit(F2, SL, RDN, RSF, "y_dn950"); put("S2_A1_live_refit_incl_2y_holdout", {**st(d), "lhs": round(ra.mean(), 2), "rhs": round(rb.mean(), 2)}, 1)

# ---------------------------------------------------------------- 3. level: base-rate / standing-name baselines / next-session placebo
for b, (F, S) in blocks.items():
    ma = coefs_of(F, RDN, "y_dn950"); mb = coefs_of(F, RSF, "y_dn950"); sa, sb = score_with(S, ma), score_with(S, mb)
    rka, rkb = rank_in(S, sa), rank_in(S, sb)
    g = S.gidx.groupby(S.session).first().astype(int); nxt = {s: g.index[g.values == v + 1] for s, v in g.items()}; nxt = {s: v[0] for s, v in nxt.items() if len(v)}
    dn = set(zip(S.session[S.y_dn950], S.symbol[S.y_dn950])); upset = set(zip(S.session[S.y_up950], S.symbol[S.y_up950]))
    def carry(rk, tgt):
        t = S.loc[rk < 50, ["session", "symbol"]]; t = t[t.session.isin(nxt)]
        h = pd.Series([(nxt[s], y) in tgt for s, y in zip(t.session, t.symbol)], index=t.session.values).groupby(level=0).sum()
        return 100 * h / 25
    same = rec(S, sa, "y_dn950")
    cA, cB = carry(rka, dn), carry(rkb, dn)
    put(f"S3_level_next_session_placebo_{b}", {"same_session_recall50_RDN": round(same.mean(), 2), "next_session_recall50_RDN_list": round(cA.mean(), 2),
        "next_session_recall50_RSF_list": round(cB.mean(), 2), "random": round((100 * 50 / S.groupby('session').size()).mean(), 2),
        "today_minus_stale": st(same.reindex(cA.index) - cA)}, 1)
    # standing single facts (no fit, prior-session information only)
    for f in ("atr_pct_pr", "prng_pr", "rr5_pr"):
        r_ = rec(S, S[f].values, "y_dn950"); put(f"S3_level_single_{f}_{b}", {"recall50": round(r_.mean(), 2), "RDN_minus_it": st(same - r_)}, 1)
    # fitted prior-day-only baseline (facts known at the prior close) vs full 09:50 list
    PD = ["atr_pct_pr", "ladv_pr", "prng_pr", "rr5_pr", "pdv_pr"]
    mp = coefs_of(F, PD, "y_dn950"); rp = rec(S, score_with(S, mp), "y_dn950")
    put(f"S3_level_priorclose_fitted_{b}", {"recall50_priorclose": round(rp.mean(), 2), "RSF950_minus_priorclose": st(rec(S, sb, "y_dn950") - rp)}, 1)
    # the up list share of the same 50 names, and side purity
    h_dn = pd.Series(np.where(rka < 50, S.y_dn950.values, 0.)).groupby(S.session.values).sum(); h_up = pd.Series(np.where(rka < 50, S.y_up950.values, 0.)).groupby(S.session.values).sum()
    put(f"S3_side_purity_{b}", {"dn_hits": round(h_dn.mean(), 2), "up_hits": round(h_up.mean(), 2), "dn_minus_up": st(h_dn - h_up),
        "both_lists_names_per_session": round((S.y_dn950 & S.y_up950).groupby(S.session).sum().mean(), 2)}, 1)

# ---------------------------------------------------------------- 4. lane B: F1 earnings — placebo and fitted baseline; B1 robustness
c = pd.read_parquet(os.path.join(DATA, "catalyst06_holdout.parquet"))
keep = ["F1_950", "F1_950_shift5", "earn_bad_950", "earn_good_950", "earn_bad_950_shift5", "earn_good_950_shift5", "F3_950", "news_live", "earn_cal_covered", "F2_950"]
Hc = H.merge(c[["session", "symbol"] + keep], on=["session", "symbol"], how="left", validate="one_to_one"); Hc = prep(Hc)
for k in keep: Hc[k] = Hc[k].astype(bool)
pairs = B.match_controls(Hc, "950")
def ba(col, Sx=Hc, P=pairs):
    v = Sx[col].values.astype(float); mv = pd.Series(v[P.i.unique()], index=Sx.session.values[P.i.unique()]).groupby(level=0).mean()
    cj = pd.Series(v[P.j.values], index=P.i.values).groupby(level=0).mean(); ct = pd.Series(cj.values, index=Sx.session.values[cj.index.values]).groupby(level=0).mean()
    return 100 * (mv - ct), 100 * mv, 100 * ct
for col in ("F1_950", "F1_950_shift5"):
    d, m_, c_ = ba(col); put(f"S4_BA_{col}", {**st(d), "D25": round(m_.mean(), 2), "controls": round(c_.mean(), 2)}, 1 if "shift" in col else 0)
# U25 vs its own controls, same matcher (swap roles): is earnings "who" on both sides equally
Hs = Hc.copy(); Hs["y_dn950"], Hs["y_up950"] = Hc.y_up950.values, Hc.y_dn950.values; pu = B.match_controls(Hs, "950")
d, m_, c_ = ba("F1_950", Hs, pu); put("S4_BA_F1_on_UP_list", {**st(d), "U25": round(m_.mean(), 2), "controls": round(c_.mean(), 2)}, 1)
# fitted baseline: does F1 add recall to the side-free 09:50 ranker?  Walk-forward INSIDE the holdout: fit on the
# first 70 holdout sessions (+ all DEV has no F1), score the last 66 after a 5-session purge.
hs = sorted(Hc.session.unique()); f_s, s_s = set(hs[:70]), set(hs[75:])
Fh = prep(Hc[Hc.session.isin(f_s)].reset_index(drop=True)); Sh = prep(Hc[Hc.session.isin(s_s)].reset_index(drop=True))
for T in (Fh, Sh): T["F1x"] = T.F1_950.astype(float); T["F3x"] = T.F3_950.astype(float)
for y in ("y_dn950", "y_up950"):
    d, ra, rb = pairfit(Fh, Sh, RSF + ["F1x"], RSF, y); put(f"S4_F1_added_to_RSF_{y}_wf_in_holdout", {**st(d), "lhs": round(ra.mean(), 2), "rhs": round(rb.mean(), 2), "boot": boot(d)}, 1)
    d, ra, rb = pairfit(Fh, Sh, RDN + ["F1x"], RDN, y); put(f"S4_F1_added_to_RDN_{y}_wf_in_holdout", {**st(d), "lhs": round(ra.mean(), 2), "rhs": round(rb.mean(), 2)}, 1)
# two-sided mover target (D25 or U25): F1 added
for T in (Fh, Sh): T["y_any"] = (T.y_dn950 | T.y_up950)
d, ra, rb = pairfit(Fh, Sh, RSF + ["F1x"], RSF, "y_any"); put("S4_F1_added_to_RSF_two_sided50_wf", {**st(d), "lhs": round(ra.mean(), 2), "rhs": round(rb.mean(), 2)}, 1)
# precision of F1 conditional on the side-free score: among top-50 RSF names vs others
mb = coefs_of(D, RSF, "y_dn950"); Hc["rk_sf"] = rank_in(Hc, score_with(Hc, mb))
t = Hc.assign(top=Hc.rk_sf < 50).groupby(["top", "F1_950"]).agg(n=("y_dn950", "size"), p_dn=("y_dn950", "mean"), p_up=("y_up950", "mean")).round(4)
print(t.to_string()); t.to_csv(os.path.join(OUT, "F1_precision_by_sidefree_top50.csv"))
put("S4_F1_share_already_in_sidefree_top50", {"share": round(float(Hc[Hc.F1_950].rk_sf.lt(50).mean()), 3), "n_F1": int(Hc.F1_950.sum())}, 0)
# B1 robustness
def b1(mark, plus="y_dn950", minus="y_up950", S=Hc, kmin=3):
    m = S[S[mark]]; g = m.groupby("session"); k = g.size(); return ((g[plus].sum() - g[minus].sum()) / k * 100)[k >= kmin], m
v, m = b1("earn_bad_950"); put("S4_B1_repro", {**st(v), "boot": boot(v)}, 0)
put("S4_B1_sign_test", {"neg": int((v < 0).sum()), "pos": int((v > 0).sum()), "zero": int((v == 0).sum())}, 0)
# pooled, weighted by marks (no >=3 filter): cluster by session
g = Hc[Hc.earn_bad_950].groupby("session"); num = (g.y_dn950.sum() - g.y_up950.sum()); den = g.size()
ratio = 100 * num.sum() / den.sum(); e = 100 * num - ratio * den; se = math.sqrt((e ** 2).sum() * len(den) / (len(den) - 1)) / den.sum()
put("S4_B1_pooled_ratio_all_marks", {"marks": int(den.sum()), "sessions": len(den), "ratio_pts": round(ratio, 2), "cluster_se": round(se, 2), "t": round(ratio / se, 2),
     "P_dn": round(100 * g.y_dn950.sum().sum() / den.sum(), 2), "P_up": round(100 * g.y_up950.sum().sum() / den.sum(), 2)}, 1)
for kmin in (1, 5): put(f"S4_B1_kmin{kmin}", st(b1("earn_bad_950", kmin=kmin)[0]), 1)
live = sx(Hc, "tier"); nl = Hc.groupby("session").news_live.first()
put("S4_B1_backfilled_sessions", st(v[~nl.reindex(v.index).values]), 0); put("S4_B1_live_ingested_sessions", st(v[nl.reindex(v.index).values]), 0)
# common stocks only; first-reaction size split (post-hoc)
put("S4_B1_common_only", st(b1("m_c", S=Hc.assign(m_c=Hc.earn_bad_950 & Hc.common))[0]), 1)
# fitted baseline for B1: expected (P_dn - P_up) for the marked names from side-free two rankers fitted on DEV (who-only expectation)
mdn = coefs_of(D, RSF, "y_dn950"); mup = coefs_of(D, RSF, "y_up950")
Hc["p_dn"] = 1 / (1 + np.exp(-score_with(Hc, mdn))); Hc["p_up"] = 1 / (1 + np.exp(-score_with(Hc, mup)))
mk = Hc[Hc.earn_bad_950]
put("S4_B1_sidefree_expected_gap", {"exp_P_dn": round(100 * mk.p_dn.mean(), 2), "exp_P_up": round(100 * mk.p_up.mean(), 2), "obs_P_dn": round(100 * mk.y_dn950.mean(), 2), "obs_P_up": round(100 * mk.y_up950.mean(), 2)}, 1)
# all-names benchmark: any name under prior close at 09:49 with top-decile or20 (no earnings): same D-U ratio -> is "bounce" generic?
Hc["dn_open"] = Hc.ret_pc < 0 if "ret_pc" in Hc else Hc.gap_s + Hc.mo_s < 0
gen = Hc[(Hc.or20_pr >= 0.9) & Hc.dn_open & ~Hc.F1_950]; g = gen.groupby("session"); vg = (g.y_dn950.sum() - g.y_up950.sum()) / g.size() * 100
put("S4_B1_generic_no_earnings_big_range_below_prior_close", {**st(vg), "n": len(gen), "P_dn": round(100 * gen.y_dn950.mean(), 2), "P_up": round(100 * gen.y_up950.mean(), 2)}, 1)
put("S4_B1_minus_generic_paired", st((v - vg.reindex(v.index))), 0)

# ---------------------------------------------------------------- 5. timing claim (BT3) — ex-post selection vs decision-time state
for b, S in (("dev", Dsc), ("holdout", H)):
    mv = S[S.y_dn950]; s = (mv.assign(v=(mv.dn950_left_atr >= 1.0).where(mv.dn950_left_atr.notna())).groupby("session").v.mean() * 100).astype(float)
    ex = sess.expost_type.reindex(s.index); s9 = sess.S950.reindex(s.index)
    r = {"expost_up": round(s[ex == "up"].mean(), 1), "expost_down": round(s[ex == "down"].mean(), 1), "expost": B.two_group(s, ex, "up", "down"),
         "S950_up": round(s[s9 == "up"].mean(), 1), "S950_down": round(s[s9 == "down"].mean(), 1), "S950": B.two_group(s, s9, "up", "down")}
    r["expost"] = {k: round(x, 2) for k, x in r["expost"].items() if k in ("mean", "day_t", "carry_t", "sessions_a", "sessions_b")}
    r["S950"] = {k: round(x, 2) for k, x in r["S950"].items() if k in ("mean", "day_t", "carry_t", "sessions_a", "sessions_b")}
    put(f"S5_BT3_left1atr_{b}", r, 1)
    # mechanical check: the size of the 25th down move (ATR) and the mean D25 move by ex-post type; mirror for the up list
    thr = S[S.dn950_rank == 25].set_index("session").a950_mv_d_atr.astype(float); thu = S[S.up950_rank == 25].set_index("session").a950_mv_u_atr.astype(float)
    md = mv.groupby("session").a950_mv_d_atr.mean(); mdec = mv.groupby("session").a950_mdec_d.median()
    put(f"S5_mechanics_{b}", {"D25_cut_ATR": {t: round(float(thr[ex.reindex(thr.index) == t].abs().mean()), 2) for t in ("up", "flat", "down")},
        "U25_cut_ATR": {t: round(float(thu[ex.reindex(thu.index) == t].abs().mean()), 2) for t in ("up", "flat", "down")},
        "D25_mean_move_ATR": {t: round(float(md[ex.reindex(md.index) == t].abs().mean()), 2) for t in ("up", "flat", "down")},
        "D25_cut_by_S950": {t: round(float(thr[s9.reindex(thr.index) == t].abs().mean()), 2) for t in ("up", "flat", "down")},
        "D25_median_decision_minute": {t: round(float(mdec[ex.reindex(mdec.index) == t].mean()), 1) for t in ("up", "flat", "down")}}, 1)
    # recall level by ex-post type vs by S950 (selection): A1 lhs
    ra = base[b][1]
    put(f"S5_recall_level_by_type_{b}", {"expost": {t: round(float(ra[sess.expost_type.reindex(ra.index) == t].mean()), 1) for t in ("up", "flat", "down")},
        "S950": {t: round(float(ra[sess.S950.reindex(ra.index) == t].mean()), 1) for t in ("up", "flat", "down")}}, 0)
# S950 -> ex-post cross-tab (counts; description, not a forecast test)
for b, S in (("dev_score", Dsc), ("holdout", H)):
    ss = sess.loc[sorted(S.session.unique())]; ct = pd.crosstab(ss.S950, ss.expost_type)
    put(f"S5_state_vs_expost_{b}", {"P_expost_up_given_S950_up": round(ct.loc["up", "up"] / ct.loc["up"].sum(), 3), "P_expost_up_base": round((ss.expost_type == "up").mean(), 3),
        "both_up_sessions": int(ct.loc["up", "up"]), "table": ct.to_dict()}, 0)

json.dump({"posthoc_configurations_this_script": NCONF[0], "results": RES}, open(os.path.join(OUT, "stats_01.json"), "w"), indent=1, default=str)
print("POSTHOC CONFIGS", NCONF[0])
