"""KM-02 skeptic (statistics and value): independent re-computation from the analyst's OOS scores.

    python research/kestrel/runs/2026-12-30-KM-never-worked/skeptic_stats.py <oos_scores_v2.parquet> <ds_v2.parquet> <out.json> fit
    python research/kestrel/runs/2026-12-30-KM-never-worked/skeptic_stats.py <oos_scores_v2.parquet> <ds_v2.parquet> <out.json>

The first line ("fit" stage) makes <out>_globalnull.json; the second makes every table and reads that file.

Source: Live lots (paper fills), R after LR8 costs, OOS sessions 2026-11-04..2026-12-24 (walk-forward by session).
Nothing after 2026-12-24 is loaded (asserted). Report only. One post-hoc diagnostic fit family is run here and
counted: the "global shuffle" null (10 refits x 8 folds), to see why the registered null is not centred on 0.5.
Educational only - not financial advice.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import nct, rankdata, spearmanr

LAST = "2026-12-24"
ARENA = "2026-12-02"
RNG = np.random.default_rng(20261230)
NB = 20000


def tstat(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) < 3 or x.std(ddof=1) == 0:
        return float("nan")
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x))))


def auc(y, s):
    y = np.asarray(y) > 0.5
    n1, n0 = int(y.sum()), int((~y).sum())
    r = rankdata(s)
    return (r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def day_auc(P, col, ycol="nw"):
    out = {}
    for d, g in P[[col, ycol, "date"]].dropna().groupby("date"):
        k = int(g[ycol].sum())
        if len(g) >= 20 and k >= 5 and len(g) - k >= 5:
            out[d] = auc(g[ycol].to_numpy(), g[col].to_numpy())
    return pd.Series(out, dtype=float)


def boot_ci(x, nb=NB):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    idx = RNG.integers(0, len(x), size=(nb, len(x)))
    m = x[idx].mean(axis=1)
    return [float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))]


def series_stats(s, fold_of, null=0.0, higher_is_better=True):
    """s = one value per session (already centred on `null` by the caller if needed)."""
    s = s.dropna()
    x = s.to_numpy() - null
    n = len(x)
    t = tstat(x)
    o = np.sort(x)[::-1] if higher_is_better else np.sort(x)
    f = s.groupby(fold_of.reindex(s.index)).mean() - null
    f7 = s.groupby(fold_of.reindex(s.index).replace({56: 51})).mean() - null
    lag1 = float(np.corrcoef(x[:-1], x[1:])[0, 1]) if n > 3 else float("nan")
    return {"sessions": n, "mean": float(s.mean()), "sd": float(np.std(x, ddof=1)), "se": float(np.std(x, ddof=1) / np.sqrt(n)),
            "day_t": t, "p_two_sided": float(2 * stats.t.sf(abs(t), n - 1)), "p_one_sided_gt": float(stats.t.sf(t, n - 1)),
            "ci95_t": [float(s.mean() - stats.t.isf(0.025, n - 1) * np.std(x, ddof=1) / np.sqrt(n)),
                       float(s.mean() + stats.t.isf(0.025, n - 1) * np.std(x, ddof=1) / np.sqrt(n))],
            "ci95_session_bootstrap": boot_ci(s.to_numpy()),
            "wo_best1": float(o[1:].mean() + null), "wo_best2": float(o[2:].mean() + null),
            "wo_worst1": float(o[:-1].mean() + null), "wo_worst2": float(o[:-2].mean() + null),
            "share_pos": float((x > 0).mean()), "min": float(s.min()), "max": float(s.max()),
            "fold_t_8": tstat(f.to_numpy()), "folds": int(len(f)), "fold_means": [round(float(v + null), 4) for v in f],
            "fold_t_7_last_session_merged": tstat(f7.to_numpy()),
            "p_fold8_two_sided": float(2 * stats.t.sf(abs(tstat(f.to_numpy())), len(f) - 1)),
            "lag1_autocorr": lag1}


def mde(se, n, alpha_one_sided=0.025, power=0.8):
    """smallest true effect detected with `power` by a one-sided t test at alpha (noncentral t), in the stat's units."""
    df = n - 1
    tc = stats.t.isf(alpha_one_sided, df)
    lo, hi = 0.0, 10.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if nct.sf(tc, df, mid) < power:
            lo = mid
        else:
            hi = mid
    return float(hi * se)


def power_at(effect, se, n, alpha_one_sided=0.025):
    df = n - 1
    return float(nct.sf(stats.t.isf(alpha_one_sided, df), df, abs(effect) / se))


def group_robust(Q, y="r"):
    D = Q.groupby("date")[y].agg(["sum", "size", "mean"]).sort_values("sum", ascending=False)
    tot, n = float(D["sum"].sum()), int(D["size"].sum())
    wo = lambda X: float(X["sum"].sum() / X["size"].sum()) if len(X) and X["size"].sum() else float("nan")  # noqa: E731
    return {"lots": n, "sessions": int(len(D)), "total_r": tot, "avg_r": tot / n if n else float("nan"),
            "avg_wo_best_day": wo(D.iloc[1:]), "avg_wo_top2_days": wo(D.iloc[2:]), "avg_wo_worst_day": wo(D.iloc[:-1]),
            "best_day_share": float(D["sum"].iloc[0] / tot) if tot > 0 else None,
            "day_t": tstat(D["mean"].to_numpy()), "day_mean_of_means": float(D["mean"].mean())}


def flag_top(P, col):
    q = P.groupby("date")[col].transform(lambda v: v.quantile(0.9))
    n = P.groupby("date")[col].transform("size")
    return (P[col] >= q).astype(float).where(n >= 20)


def gaps(P, col, y="r"):
    Q = P.copy()
    Q["f"] = flag_top(Q, col)
    Q = Q.dropna(subset=["f"])
    return (Q[Q.f == 1].groupby("date")[y].mean() - Q[Q.f == 0].groupby("date")[y].mean()).dropna()


def day_spear(P, a, b):
    out = {}
    for d, g in P[[a, b, "date"]].dropna().groupby("date"):
        if len(g) >= 20 and g[a].nunique() > 1 and g[b].nunique() > 1:
            out[d] = spearmanr(g[a], g[b]).correlation
    return pd.Series(out, dtype=float)


def cond_auc(P, col, key, ycol="nw", min_pairs=50):
    """AUC over pairs that share (session, key): share of same-cell (never-worked, other) pairs ranked the right way."""
    out, pairs = {}, {}
    for d, g in P[[col, ycol, "date", key]].dropna().groupby("date"):
        num = den = 0.0
        for _, c in g.groupby(key):
            y = c[ycol].to_numpy() > 0.5
            n1, n0 = int(y.sum()), int((~y).sum())
            if n1 and n0:
                r = rankdata(c[col].to_numpy())
                num += r[y].sum() - n1 * (n1 + 1) / 2
                den += n1 * n0
        if den >= min_pairs:
            out[d], pairs[d] = num / den, den
    return pd.Series(out, dtype=float), pd.Series(pairs, dtype=float)


def two_stage_boot(S, cols, nb=2000):
    """sessions resampled, then symbol-day clusters resampled inside each drawn session; mean per-session AUC."""
    per = []
    for d, g in S.groupby("date"):
        code = pd.factorize(g["symbol"])[0]
        per.append((code, int(code.max()) + 1, g["nw"].to_numpy() > 0.5, [g[c].to_numpy() for c in cols]))
    ns = len(per)
    res = np.full((nb, len(cols)), np.nan)
    for b in range(nb):
        acc = np.zeros(len(cols))
        cnt = 0
        for i in RNG.integers(0, ns, ns):
            code, nc, y, sc = per[i]
            w = np.bincount(RNG.integers(0, nc, nc), minlength=nc)
            idx = np.repeat(np.arange(len(code)), w[code])
            yy = y[idx]
            if yy.sum() < 1 or (~yy).sum() < 1:
                continue
            acc += [auc(yy, s[idx]) for s in sc]
            cnt += 1
        res[b] = acc / cnt
    return res


def sandwich(P, col, fold_of, ycol="nw"):
    Q = P[[col, ycol, "date", "symbol", "fold"]].dropna().copy()
    Q["x"] = Q.groupby("date")[col].rank(pct=True)
    Q["x"] -= Q.groupby("date")["x"].transform("mean")
    Q["y"] = Q[ycol] - Q.groupby("date")[ycol].transform("mean")
    sxx = float((Q.x ** 2).sum())
    b = float((Q.x * Q.y).sum() / sxx)
    Q["u"] = Q.x * (Q.y - b * Q.x)
    se = lambda keys: float(np.sqrt((Q.groupby(keys)["u"].sum() ** 2).sum()) / sxx)  # noqa: E731
    return {"slope": b, "t_by_lot": b / (float(np.sqrt((Q.u ** 2).sum())) / sxx), "t_by_symbol_day": b / se(["date", "symbol"]),
            "t_by_session": b / se(["date"]), "t_by_fold": b / se(["fold"]), "symbol_days": int(Q.groupby(["date", "symbol"]).ngroups)}


def global_shuffle_null(oos, ds, out):
    """Post-hoc diagnostic, not pre-registered, decides nothing (counted: 1 configuration, 10 refits x 8 folds, plus
    8 fits that re-make N1 seed 0 as a reproduction check). Labels are shuffled over the WHOLE training window.
    If N1's +0.017 comes from session mix (the rate differs by session and so does the lot mix), this sits at 0.5."""
    sys.path.insert(0, ".")
    sys.path.insert(0, "research/kestrel/model")
    import v2_train as v2  # noqa: E402
    P = pd.read_parquet(oos)
    P = P[(P.date <= LAST) & P.nw.notna()]
    T = pd.read_parquet(ds)
    T = T[T.date <= LAST].reset_index(drop=True)
    assert T.date.max() <= LAST and len(T) == 47822
    days = sorted(T.date.unique())
    G = []
    for s in range(v2.MIN_TRAIN + v2.PURGE, len(days), v2.BLOCK):
        te_d, tr_d = days[s:s + v2.BLOCK], days[:s - v2.PURGE]
        tr, te = T[T.date.isin(tr_d)].copy(), T[T.date.isin(te_d)].copy()
        tr["fam_code"], te["fam_code"] = v2.fam_codes(tr["family"], te["family"])
        p = float(tr["nw_j"].mean())
        trj, tej = v2.with_nwform(tr, "j", p), v2.with_nwform(te, "j", p)
        ok = trj["nw_j"].notna()
        X, y = trj[ok], trj.loc[ok, "nw_j"]
        o = te[["lot_id", "date", "nw_j"]].copy()
        for i in range(10):
            rg = np.random.default_rng(2000 + i)
            o[f"g{i}"] = v2.fit_clf(X, pd.Series(rg.permutation(y.to_numpy()), index=X.index), v2.F_FULL).predict_proba(tej[v2.F_FULL])[:, 1]
        rg = np.random.default_rng(1000)
        ysh = y.groupby(X["date"]).transform(lambda v: rg.permutation(v.to_numpy()))
        o["n1_00_refit"] = v2.fit_clf(X, ysh, v2.F_FULL).predict_proba(tej[v2.F_FULL])[:, 1]
        G.append(o)
        print("fold", s, "done", flush=True)
    G = pd.concat(G, ignore_index=True).rename(columns={"nw_j": "nw"})
    G = G[G.nw.notna()]
    gm = np.array([day_auc(G, f"g{i}").mean() for i in range(10)])
    gt = np.array([tstat(day_auc(G, f"g{i}").to_numpy() - 0.5) for i in range(10)])
    chk = G.merge(P[["lot_id", "p_shuf_00"]], on="lot_id")
    res = {"note": "post-hoc, not pre-registered, decides nothing; 1 configuration = 10 refits x 8 folds (+ 8 fits re-making "
                   "N1 seed 0 as a reproduction check)",
           "mean": float(gm.mean()), "sd_across_refits": float(gm.std(ddof=1)), "min": float(gm.min()), "max": float(gm.max()),
           "values": [round(float(v), 4) for v in gm],
           "refit_day_t": {"mean": float(gt.mean()), "sd": float(gt.std(ddof=1)), "min": float(gt.min()), "max": float(gt.max()),
                           "n_abs_ge_2.0": int((np.abs(gt) >= 2.0).sum())},
           "reproduction_N1_seed0_max_abs_diff": float((chk.n1_00_refit - chk.p_shuf_00).abs().max()),
           "reproduction_N1_seed0_auc": float(day_auc(G, "n1_00_refit").mean()),
           "published_N1_seed0_auc": float(day_auc(P, "p_shuf_00").mean()), "lots": int(len(G))}
    json.dump(res, open(out.replace(".json", "_globalnull.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


def main():
    oos, ds, out = sys.argv[1], sys.argv[2], sys.argv[3]
    if len(sys.argv) > 4 and sys.argv[4] == "fit":
        return global_shuffle_null(oos, ds, out)
    P = pd.read_parquet(oos)
    P = P[P.date <= LAST].reset_index(drop=True)
    assert P.date.max() <= LAST and P.date.min() >= "2026-11-04" and len(P) == 34811
    S = P[P.nw.notna()].copy()
    S["neg_p_nw"], S["neg_r_hat"], S["neg_mhat60"] = -S.p_nw, -S.r_hat, -S.mhat60
    fold_of = P.groupby("date")["fold"].first()
    n_s = S.date.nunique()
    R = {"source": "Live lots (paper fills), R after LR8 costs, OOS walk-forward by session 2026-11-04..2026-12-24; "
                   "ARENA rule change from session 2026-12-02 is inside the window",
         "lots_oos": int(len(P)), "lots_scored": int(len(S)), "sessions": int(n_s), "nw_rate": float(S.nw.mean()),
         "avg_r_scored": float(S.r.mean())}

    # ---------------- 1. primary statistic, re-computed
    scores = ["p_nw", "p_geo", "p_known", "p_nogeo", "b_setup_nw", "neg_r_hat", "neg_mhat60"]
    A = {c: day_auc(S, c) for c in scores}
    R["auc"] = {}
    for c in scores:
        st = series_stats(A[c], fold_of, null=0.5)
        Q = S[[c, "nw"]].dropna()
        n_lots = S.groupby("date").size().reindex(A[c].index)
        st["pooled_auc"] = float(auc(Q.nw.to_numpy(), Q[c].to_numpy()))
        st["lot_weighted_mean"] = float((A[c] * n_lots).sum() / n_lots.sum())
        R["auc"][c] = st
    pairs_ = {"M1-M2": ("p_nw", "p_geo"), "M1-B1": ("p_nw", "b_setup_nw"), "M1-M3": ("p_nw", "p_known"),
              "M1-M4": ("p_nw", "p_nogeo"), "M3-M2": ("p_known", "p_geo"), "M2-B1": ("p_geo", "b_setup_nw"),
              "M1-v0": ("p_nw", "neg_r_hat"), "M1-v1": ("p_nw", "neg_mhat60")}
    R["paired_auc"] = {}
    for k, (a, b) in pairs_.items():
        d = (A[a] - A[b]).dropna()
        st = series_stats(d, fold_of)
        n_lots = S.groupby("date").size().reindex(d.index)
        st["lot_weighted_mean"] = float((d * n_lots).sum() / n_lots.sum())
        st["mde80_one_sided_025"] = mde(st["se"], st["sessions"])
        st["mde80_fold_se"] = mde(float(np.std(st["fold_means"], ddof=1) / np.sqrt(st["folds"])), st["folds"])
        R["paired_auc"][k] = st
    R["auc"]["p_nw"]["mde80_one_sided_025"] = mde(R["auc"]["p_nw"]["se"], n_s)

    # symbol-day clustering
    bs = two_stage_boot(S, ["p_nw", "p_geo", "b_setup_nw", "p_known"])
    q = lambda v: [float(np.quantile(v, 0.025)), float(np.quantile(v, 0.975))]  # noqa: E731
    R["two_stage_bootstrap_sessions_then_symbol_days"] = {
        "reps": int(len(bs)), "M1_auc_ci95": q(bs[:, 0]), "M1_auc_boot_se": float(bs[:, 0].std(ddof=1)),
        "M1-M2_ci95": q(bs[:, 0] - bs[:, 1]), "M1-M2_boot_se": float((bs[:, 0] - bs[:, 1]).std(ddof=1)),
        "M1-M2_share_boot_gt0": float(((bs[:, 0] - bs[:, 1]) > 0).mean()),
        "M1-B1_ci95": q(bs[:, 0] - bs[:, 2]), "M1-B1_boot_se": float((bs[:, 0] - bs[:, 2]).std(ddof=1)),
        "M1-B1_share_boot_le0": float(((bs[:, 0] - bs[:, 2]) <= 0).mean()),
        "M1-M3_ci95": q(bs[:, 0] - bs[:, 3])}
    R["sandwich_slope"] = {c: sandwich(S, c, fold_of) for c in ["p_nw", "p_geo", "b_setup_nw"]}
    F1 = S.sort_values("entry_time").groupby(["date", "symbol"], as_index=False).first()
    a1, a2, ab = day_auc(F1, "p_nw"), day_auc(F1, "p_geo"), day_auc(F1, "b_setup_nw")
    R["first_lot_per_symbol_day"] = {"lots": int(len(F1)), "M1": series_stats(a1, fold_of, 0.5),
                                     "M1-M2": series_stats((a1 - a2).dropna(), fold_of),
                                     "M1-B1": series_stats((a1 - ab).dropna(), fold_of)}

    # ---------------- null N1 (registered: labels shuffled within each TRAINING session)
    shuf = [f"p_shuf_{i:02d}" for i in range(30)]
    NA = pd.DataFrame({c: day_auc(S, c) for c in shuf})
    nm = NA.mean()
    nt = np.array([tstat(NA[c].to_numpy() - 0.5) for c in shuf])
    m1 = float(A["p_nw"].mean())
    null_day = NA.mean(axis=1)                                        # per-session mean over the 30 refits
    S["shuf_mean"] = S[shuf].mean(axis=1)
    by_fold_null = NA.groupby(fold_of.reindex(NA.index)).mean().mean(axis=1)
    # test-side permutation null: M1's score, labels permuted inside each OOS session (lots exchangeable)
    perm = []
    grp = [(g["nw"].to_numpy(), g["p_nw"].to_numpy()) for _, g in S.groupby("date")]
    for _ in range(500):
        perm.append(np.mean([auc(RNG.permutation(y), s) for y, s in grp]))
    perm = np.array(perm)
    R["null_N1"] = {
        "mean": float(nm.mean()), "sd_across_refits": float(nm.std(ddof=1)), "min": float(nm.min()), "max": float(nm.max()),
        "t_null_mean_vs_0.5_over_30_refits(not independent)": tstat(nm.to_numpy() - 0.5),
        "refit_day_t": {"mean": float(nt.mean()), "sd": float(nt.std(ddof=1)), "min": float(nt.min()), "max": float(nt.max()),
                        "n_ge_2.0": int((nt >= 2.0).sum()), "n_ge_1.69(one-sided 5%)": int((nt >= stats.t.isf(0.05, n_s - 1)).sum()),
                        "n_le_-2.0": int((nt <= -2.0).sum())},
        "M1": m1, "M1_z_vs_null": float((m1 - nm.mean()) / nm.std(ddof=1)), "M1_rank": int((nm >= m1).sum()) + 1,
        "M1_day_t_rank_among_31": int((nt >= R["auc"]["p_nw"]["day_t"]).sum()) + 1,
        "M1_minus_null_per_session": series_stats((A["p_nw"] - null_day).dropna(), fold_of),
        "ensemble_of_30_null_scores_auc": series_stats(day_auc(S, "shuf_mean"), fold_of, 0.5),
        "null_mean_auc_by_fold": {int(k): round(float(v), 4) for k, v in by_fold_null.items()},
        "within_session_spearman_null_mean_score_vs": {
            k: {"mean": float(day_spear(S, "shuf_mean", k).mean()), "day_t": tstat(day_spear(S, "shuf_mean", k).to_numpy())}
            for k in ["p_geo", "p_nw", "b_setup_nw", "stop_pct"]},
        "test_side_permutation_null_M1(lots exchangeable)": {"mean": float(perm.mean()), "sd": float(perm.std(ddof=1)),
                                                             "max": float(perm.max()), "reps": 500},
        "M1_session_sd_based_se": R["auc"]["p_nw"]["se"]}

    # post-hoc diagnostic (counted: 1 configuration, 10 refits x 8 folds), made by the "fit" stage of this script
    try:
        R["posthoc_global_shuffle_null"] = json.load(open(out.replace(".json", "_globalnull.json")))
    except FileNotFoundError:
        R["posthoc_global_shuffle_null"] = {"error": "fit stage not run"}

    # ---------------- 3. inside setups: is it only "bad setups have more never-worked lots"?
    S["cell"] = S["strategy"]
    ins = {}
    CA = {}
    for c in ["p_nw", "p_geo", "p_known", "p_nogeo", "b_setup_nw", "neg_r_hat"]:
        CA[c], prs = cond_auc(S, c, "strategy")
        ins[c] = {**series_stats(CA[c], fold_of, 0.5), "same_cell_pairs": float(prs.sum()),
                  "pair_weighted": float((CA[c] * prs).sum() / prs.sum())}
    tot_pairs = sum(int(g.nw.sum()) * int(len(g) - g.nw.sum()) for _, g in S.groupby("date"))
    ins["share_of_all_within_session_pairs_that_are_same_setup"] = float(ins["p_nw"]["same_cell_pairs"] / tot_pairs)
    for k, (a, b) in {"M1-M2": ("p_nw", "p_geo"), "M1-B1": ("p_nw", "b_setup_nw"), "M1-M3": ("p_nw", "p_known"),
                      "M1-M4": ("p_nw", "p_nogeo")}.items():
        ins[k] = series_stats((CA[a] - CA[b]).dropna(), fold_of)
    # between-setup part: every lot scored by its (session, setup) cell mean of the score
    for c in ["p_nw", "p_geo"]:
        S[f"{c}_cellmean"] = S.groupby(["date", "strategy"])[c].transform("mean")
        ins[f"{c}_between_setups_only(cell mean as score)"] = series_stats(day_auc(S, f"{c}_cellmean"), fold_of, 0.5)
    # demeaned correlation (setup-demeaned score rank and label inside the session)
    dm = {}
    for c in ["p_nw", "p_geo", "p_known", "b_setup_nw"]:
        Q = S[[c, "nw", "date", "strategy"]].copy()
        Q["x"] = Q.groupby("date")[c].rank(pct=True)
        Q["x"] -= Q.groupby(["date", "strategy"])["x"].transform("mean")
        Q["y"] = Q["nw"] - Q.groupby(["date", "strategy"])["nw"].transform("mean")
        cr = Q.groupby("date").apply(lambda g: np.corrcoef(g.x, g.y)[0, 1] if g.x.std() > 0 and g.y.std() > 0 else np.nan,
                                     include_groups=False)
        dm[c] = series_stats(cr, fold_of)
        if c in ("p_nw", "p_geo"):
            S[f"_dm_{c}"] = cr.reindex(S.date).to_numpy()
    dmp = S.groupby("date")[["_dm_p_nw", "_dm_p_geo"]].first()
    dm["M1-M2"] = series_stats(dmp["_dm_p_nw"] - dmp["_dm_p_geo"], fold_of)
    ins["setup_demeaned_corr(score rank, label)"] = dm
    # inside families too
    FA = {c: cond_auc(S, c, "family")[0] for c in ["p_nw", "p_geo", "b_setup_nw"]}
    ins["inside_family"] = {"M1": series_stats(FA["p_nw"], fold_of, 0.5), "M2": series_stats(FA["p_geo"], fold_of, 0.5),
                            "M1-M2": series_stats((FA["p_nw"] - FA["p_geo"]).dropna(), fold_of),
                            "M1-B1": series_stats((FA["p_nw"] - FA["b_setup_nw"]).dropna(), fold_of)}
    R["inside_setups"] = ins

    # ---------------- 4. value honesty
    val = {}
    for c in ["p_nw", "p_geo", "r_hat", "mhat60"]:
        S[f"dec_{c}"] = S.groupby("date")[c].transform(lambda v: pd.qcut(v.rank(method="first"), 10, labels=False)) + 1
    dec = {}
    for c in ["p_nw", "p_geo", "r_hat"]:
        rows = []
        for k, g in S.groupby(f"dec_{c}"):
            gr = group_robust(g)
            rows.append({"decile": int(k), **{a: gr[a] for a in ["lots", "avg_r", "avg_wo_best_day", "best_day_share", "avg_wo_top2_days",
                                                               "avg_wo_worst_day", "day_t", "total_r"]},
                         "nw_rate": float(g.nw.mean()), "avg_r_if_nw": float(g.loc[g.nw == 1, "r"].mean()),
                         "avg_r_if_not_nw": float(g.loc[g.nw == 0, "r"].mean()), "median_stop_pct": float(g.stop_pct.median()),
                         "avg_cost_r": float((g.r_gross - g.r).mean()), "win_rate": float((g.r > 0).mean()),
                         "sd_r": float(g.r.std()), "mean_pred": float(g[c].mean())})
        dec[c] = rows
    val["per_session_deciles"] = dec
    # top - bottom decile gap per session and decile-trend
    for c in ["p_nw", "p_geo", "r_hat"]:
        M = S.groupby(["date", f"dec_{c}"])["r"].mean().unstack()
        val[f"{c}_decile10_minus_decile1_r"] = series_stats(M[10] - M[1], fold_of)
        val[f"{c}_decile10_minus_deciles1to9_r"] = series_stats(gaps(S, c), fold_of)
    sp = {"p_nw_vs_r": day_spear(S, "p_nw", "r"), "neg_p_nw_vs_r": day_spear(S, "neg_p_nw", "r"), "r_hat_vs_r": day_spear(S, "r_hat", "r"),
          "mhat60_vs_r": day_spear(S, "mhat60", "r"), "p_geo_vs_r": day_spear(S, "p_geo", "r"), "p_nw_vs_r_dm": day_spear(S, "p_nw", "r_dm"),
          "p_nw_vs_stop_pct": day_spear(S, "p_nw", "stop_pct"), "p_nw_vs_p_geo": day_spear(S, "p_nw", "p_geo"),
          "p_nw_vs_r_hat": day_spear(S, "p_nw", "r_hat"), "nw_vs_r(uses future)": day_spear(S, "nw", "r"),
          "p_nw_vs_r_gross": day_spear(S, "p_nw", "r_gross")}
    val["spearman"] = {k: series_stats(v, fold_of) for k, v in sp.items()}
    val["spearman_paired"] = {
        "(-p_nw vs r) minus (r_hat vs r)": series_stats(sp["neg_p_nw_vs_r"] - sp["r_hat_vs_r"], fold_of),
        "|p_nw vs r| minus |r_hat vs r| (sign-free)": series_stats(sp["p_nw_vs_r"] - sp["r_hat_vs_r"], fold_of),
        "(-p_nw vs r) minus (mhat60 vs r)": series_stats(sp["neg_p_nw_vs_r"] - sp["mhat60_vs_r"], fold_of)}
    # inside-setup rank correlation with r
    Q = S[["p_nw", "r", "date", "strategy"]].copy()
    Q["x"] = Q.groupby("date")["p_nw"].rank(pct=True)
    Q["x"] -= Q.groupby(["date", "strategy"])["x"].transform("mean")
    Q["ry"] = Q.groupby("date")["r"].rank(pct=True)
    Q["ry"] -= Q.groupby(["date", "strategy"])["ry"].transform("mean")
    val["p_nw_vs_r_rank_corr_inside_setups"] = series_stats(
        Q.groupby("date").apply(lambda g: np.corrcoef(g.x, g.ry)[0, 1], include_groups=False), fold_of)
    # flagged vs rest decomposition
    S["f"] = flag_top(S, "p_nw")
    Fg, Rg = S[S.f == 1], S[S.f == 0]
    pf, pr = float(Fg.nw.mean()), float(Rg.nw.mean())
    e = lambda G_, k: float(G_.loc[G_.nw == k, "r"].mean())  # noqa: E731
    val["flag_decomposition_pooled"] = {
        "flagged": {"lots": int(len(Fg)), "nw_rate": pf, "avg_r": float(Fg.r.mean()), "avg_r_if_nw": e(Fg, 1), "avg_r_if_not_nw": e(Fg, 0),
                    "median_stop_pct": float(Fg.stop_pct.median()), "avg_cost_r": float((Fg.r_gross - Fg.r).mean()),
                    "win_rate": float((Fg.r > 0).mean()), "sd_r": float(Fg.r.std()), "avg_r_gross": float(Fg.r_gross.mean()),
                    "share_r_gt_1": float((Fg.r > 1).mean()), "share_r_gt_2": float((Fg.r > 2).mean()),
                    "exit_mix": Fg.exit_reason.value_counts(normalize=True).round(3).head(4).to_dict()},
        "rest": {"lots": int(len(Rg)), "nw_rate": pr, "avg_r": float(Rg.r.mean()), "avg_r_if_nw": e(Rg, 1), "avg_r_if_not_nw": e(Rg, 0),
                 "median_stop_pct": float(Rg.stop_pct.median()), "avg_cost_r": float((Rg.r_gross - Rg.r).mean()),
                 "win_rate": float((Rg.r > 0).mean()), "sd_r": float(Rg.r.std()), "avg_r_gross": float(Rg.r_gross.mean()),
                 "share_r_gt_1": float((Rg.r > 1).mean()), "share_r_gt_2": float((Rg.r > 2).mean()),
                 "exit_mix": Rg.exit_reason.value_counts(normalize=True).round(3).head(4).to_dict()},
        "pooled_gap": float(Fg.r.mean() - Rg.r.mean()),
        "part_more_never_worked_lots": (pf - pr) * (e(Rg, 1) - e(Rg, 0)),
        "part_never_worked_lots_lose_differently": pf * (e(Fg, 1) - e(Rg, 1)),
        "part_working_lots_pay_differently": (1 - pf) * (e(Fg, 0) - e(Rg, 0)),
        "naive_gap_if_flagged_lots_were_typical": (pf - pr) * (e(Rg, 1) - e(Rg, 0))}
    val["flagged_group"], val["rest_group"] = group_robust(Fg), group_robust(Rg)
    val["V1_gap"] = series_stats(gaps(S, "p_nw"), fold_of)
    val["V2_gap"] = series_stats(gaps(S, "p_nw", "r_dm"), fold_of)
    val["V1_gap_r_gross"] = series_stats(gaps(S, "p_nw", "r_gross"), fold_of)
    for c in ["p_geo", "p_known", "b_setup_nw", "neg_r_hat", "neg_mhat60"]:
        val[f"V1_gap_{c}"] = series_stats(gaps(S, c), fold_of)
        val[f"V2_gap_{c}"] = series_stats(gaps(S, c, "r_dm"), fold_of)
    R["value"] = val

    # ---------------- 5. stability
    def block(Q):
        a, g_, b_ = day_auc(Q, "p_nw"), day_auc(Q, "p_geo"), day_auc(Q, "b_setup_nw")
        v1, v2_ = gaps(Q, "p_nw"), gaps(Q, "p_nw", "r_dm")
        s_ = day_spear(Q, "p_nw", "r")
        short = lambda z, null=0.0: {"n": int(z.notna().sum()), "mean": float(z.mean()), "t": tstat(z.to_numpy() - null)}  # noqa: E731
        return ({"lots": int(len(Q)), "nw_rate": float(Q.nw.mean()), "avg_r": float(Q.r.mean()), "M1_auc": short(a, 0.5), "M2_auc": short(g_, 0.5),
                 "B1_auc": short(b_, 0.5), "M1-M2": short((a - g_).dropna()), "M1-B1": short((a - b_).dropna()), "V1_gap": short(v1),
                 "V2_gap": short(v2_), "spearman_p_nw_r": short(s_)},
                {"M1_auc": a, "M1-M2": (a - g_).dropna(), "M1-B1": (a - b_).dropna(), "V1_gap": v1, "V2_gap": v2_, "spearman_p_nw_r": s_})

    def welch(x, y):
        x, y = x.dropna().to_numpy(), y.dropna().to_numpy()
        t, p = stats.ttest_ind(x, y, equal_var=False)
        return {"diff": float(x.mean() - y.mean()), "t": float(t), "p_two_sided": float(p)}

    def paired_split(x, y):
        d = (x - y).dropna()
        return {"diff": float(d.mean()), "t": tstat(d.to_numpy()), "n": int(len(d)), "p_two_sided": float(2 * stats.t.sf(abs(tstat(d.to_numpy())), len(d) - 1))}

    stab = {}
    b1, s1 = block(S[S.date < ARENA])
    b2, s2 = block(S[S.date >= ARENA])
    stab["before_ARENA"], stab["from_ARENA"] = b1, b2
    stab["before_minus_from_ARENA(Welch)"] = {k: welch(s1[k], s2[k]) for k in s1}
    days = sorted(S.date.unique())
    h1, hs1 = block(S[S.date.isin(days[:18])])
    h2, hs2 = block(S[S.date.isin(days[18:])])
    stab["first_18_sessions"], stab["last_18_sessions"] = h1, h2
    stab["first18_minus_last18(Welch)"] = {k: welch(hs1[k], hs2[k]) for k in hs1}
    bg, sg = block(S[S.acct == "graveyard"])
    bn, sn = block(S[S.acct != "graveyard"])
    stab["graveyard_lots"], stab["non_graveyard_lots"] = bg, bn
    stab["graveyard_minus_non(paired by session)"] = {k: paired_split(sg[k], sn[k]) for k in sg}
    bl, sl = block(S[S.side > 0])
    bsh, ssh = block(S[S.side < 0])
    stab["longs"], stab["shorts"] = bl, bsh
    stab["longs_minus_shorts(paired by session)"] = {k: paired_split(sl[k], ssh[k]) for k in sl}
    R["stability"] = stab

    # ---------------- 6. detectable effect
    pw = {}
    for k, st, bar in [("AUC M1-M2 (leg 2)", R["paired_auc"]["M1-M2"], None), ("AUC M1-B1 (leg 3)", R["paired_auc"]["M1-B1"], None),
                       ("AUC M1-M3", R["paired_auc"]["M1-M3"], None), ("bridge V1 gap (R)", val["V1_gap"], -0.10),
                       ("bridge V2 gap (R)", val["V2_gap"], -0.05), ("spearman -p_nw vs r", val["spearman"]["neg_p_nw_vs_r"], None),
                       ("spearman r_hat vs r", val["spearman"]["r_hat_vs_r"], None)]:
        se, n = st["se"], st["sessions"]
        pw[k] = {"observed": st["mean"], "se": se, "sessions": n, "ci95": st["ci95_t"],
                 "mde80_one_sided_025": mde(se, n), "mde80_one_sided_05": mde(se, n, 0.05),
                 "sessions_needed_for_half_the_mde": int(4 * n)}
        if bar is not None:
            pw[k]["power_if_true_gap_equals_bar"] = power_at(bar, se, n)
            pw[k]["bar"] = bar
            pw[k]["t_of_(observed - bar)"] = float((st["mean"] - bar) / se)
            pw[k]["p_true_gap_at_or_beyond_bar(one-sided)"] = float(stats.t.sf((st["mean"] - bar) / se, n - 1))
    d = val["flag_decomposition_pooled"]
    pw["naive_gap_if_flag_precision_reached_R"] = d["naive_gap_if_flagged_lots_were_typical"]
    pw["t_of_(V1 observed - naive gap)"] = float((val["V1_gap"]["mean"] - d["naive_gap_if_flagged_lots_were_typical"]) / val["V1_gap"]["se"])
    R["power"] = pw


    # ---------------- 4b. what the flag picks: stop geometry (ds_v2 columns are entry-time facts; outcomes from the OOS file)
    T = pd.read_parquet(ds, columns=["lot_id", "date", "stop_atr", "tgt_r", "spread_bps", "log_price"])
    T = T[T.date <= LAST]
    assert T.date.max() <= LAST
    S2 = S.merge(T.drop(columns="date"), on="lot_id", how="left", validate="one_to_one")
    geo = {"flagged_vs_rest_medians": {k: {"flagged": float(S2.loc[S2.f == 1, k].median()), "rest": float(S2.loc[S2.f == 0, k].median())}
                                       for k in ["stop_pct", "stop_atr", "tgt_r", "mins_from_open", "hold_min", "spread_bps"]},
           "within_session_spearman_p_nw_vs": {k: {"mean": float(day_spear(S2, "p_nw", k).mean()), "day_t": tstat(day_spear(S2, "p_nw", k).to_numpy())}
                                               for k in ["stop_pct", "stop_atr", "tgt_r", "mins_from_open", "spread_bps"]},
           "within_session_spearman_nw_vs": {k: {"mean": float(day_spear(S2, "nw", k).mean()), "day_t": tstat(day_spear(S2, "nw", k).to_numpy())}
                                             for k in ["stop_pct", "stop_atr", "tgt_r", "mins_from_open", "spread_bps"]}}
    for k in ["stop_pct", "stop_atr"]:
        Q = S2[S2[k].notna()].copy()
        Q["q"] = Q.groupby("date")[k].transform(lambda v: pd.qcut(v.rank(method="first"), 5, labels=False)) + 1
        rows = []
        for qv, g in Q.groupby("q"):
            gr = group_robust(g)
            rows.append({"quintile": int(qv), "lots": gr["lots"], "median": float(g[k].median()), "nw_rate": float(g.nw.mean()),
                         "avg_r": gr["avg_r"], "avg_wo_best_day": gr["avg_wo_best_day"], "avg_wo_top2_days": gr["avg_wo_top2_days"],
                         "best_day_share": gr["best_day_share"], "day_t": gr["day_t"],
                         "avg_r_if_nw": float(g.loc[g.nw == 1, "r"].mean()), "avg_r_if_not_nw": float(g.loc[g.nw == 0, "r"].mean()),
                         "stop_exit_share": float((g.exit_reason == "stop").mean()),
                         "timestop_share": float((g.exit_reason == "timestop").mean()), "sd_r": float(g.r.std()),
                         "avg_cost_r": float((g.r_gross - g.r).mean())})
        geo[f"by_{k}_quintile(per session)"] = rows
    R["what_the_flag_picks"] = geo


    # ---------------- 4c. post-hoc, not pre-registered, decides nothing (3 no-fit reads): lots whose own target sits
    # closer than 0.15R cannot reach 0.15R before they are closed at the target, so the label calls winners "never worked"
    S2["cap"] = (S2.tgt_r < 0.15)
    C, NWL = S2[S2.cap], S2[S2.nw == 1]
    cap = {"lots_target_under_0.15R": int(len(C)), "share_of_scored_lots": float(S2.cap.mean()), "tgt_r_missing_share": float(S2.tgt_r.isna().mean()),
           "nw_rate_capped": float(C.nw.mean()), "nw_rate_other": float(S2.loc[~S2.cap, "nw"].mean()),
           "capped_never_worked_lots_that_won(r>0)": float((C.loc[C.nw == 1, "r"] > 0).mean()),
           "capped_share_in_M1_flagged_decile": float(C.f.mean()), "capped_share_of_flagged": float(S2.loc[S2.f == 1, "cap"].mean()),
           "capped_group": group_robust(C),
           "never_worked_lots_that_won(r>0)": {"flagged": float((NWL.loc[NWL.f == 1, "r"] > 0).mean()), "rest": float((NWL.loc[NWL.f == 0, "r"] > 0).mean()),
                                              "all": float((NWL.r > 0).mean())},
           "never_worked_exit_at_target_share": {"flagged": float((NWL.loc[NWL.f == 1, "exit_reason"] == "target").mean()),
                                                 "rest": float((NWL.loc[NWL.f == 0, "exit_reason"] == "target").mean())},
           "never_worked_median_r": {"flagged": float(NWL.loc[NWL.f == 1, "r"].median()), "rest": float(NWL.loc[NWL.f == 0, "r"].median())},
           "by_tgt_r_band": []}
    for lo, hi in [(0, 0.15), (0.15, 0.3), (0.3, 0.6), (0.6, 1.0), (1.0, 2.0), (2.0, 1e9)]:
        g = S2[(S2.tgt_r >= lo) & (S2.tgt_r < hi)]
        cap["by_tgt_r_band"].append({"band": f"{lo}-{hi if hi < 1e8 else 'up'}", "lots": int(len(g)), "nw_rate": float(g.nw.mean()), "avg_r": float(g.r.mean()),
                                     "avg_r_if_nw": float(g.loc[g.nw == 1, "r"].mean()), "nw_lots_that_won": float((g.loc[g.nw == 1, "r"] > 0).mean()),
                                     "share_flagged": float(g.f.mean())})
    g = S2[S2.tgt_r.isna()]
    cap["by_tgt_r_band"].append({"band": "missing", "lots": int(len(g)), "nw_rate": float(g.nw.mean()), "avg_r": float(g.r.mean()),
                                 "avg_r_if_nw": float(g.loc[g.nw == 1, "r"].mean()), "nw_lots_that_won": float((g.loc[g.nw == 1, "r"] > 0).mean()),
                                 "share_flagged": float(g.f.mean())})
    U = S2[~S2.cap].copy()                                   # read 1: capped lots left out (scores re-ranked inside the session)
    ua, ug, ub = day_auc(U, "p_nw"), day_auc(U, "p_geo"), day_auc(U, "b_setup_nw")
    cap["read1_capped_lots_left_out"] = {"lots": int(len(U)), "M1_auc": series_stats(ua, fold_of, 0.5), "M2_auc": series_stats(ug, fold_of, 0.5),
                                         "M1-M2": series_stats((ua - ug).dropna(), fold_of), "M1-B1": series_stats((ua - ub).dropna(), fold_of),
                                         "V1_gap": series_stats(gaps(U, "p_nw"), fold_of), "V2_gap": series_stats(gaps(U, "p_nw", "r_dm"), fold_of),
                                         "spearman_p_nw_r": series_stats(day_spear(U, "p_nw", "r"), fold_of)}
    U2 = S2[~(S2.tgt_r < 0.30)].copy()                       # read 2: targets under 0.30R left out
    ua, ug, ub = day_auc(U2, "p_nw"), day_auc(U2, "p_geo"), day_auc(U2, "b_setup_nw")
    cap["read2_targets_under_0.30R_left_out"] = {"lots": int(len(U2)), "M1_auc": series_stats(ua, fold_of, 0.5), "M2_auc": series_stats(ug, fold_of, 0.5),
                                                 "M1-M2": series_stats((ua - ug).dropna(), fold_of), "M1-B1": series_stats((ua - ub).dropna(), fold_of),
                                                 "V1_gap": series_stats(gaps(U2, "p_nw"), fold_of), "V2_gap": series_stats(gaps(U2, "p_nw", "r_dm"), fold_of),
                                                 "spearman_p_nw_r": series_stats(day_spear(U2, "p_nw", "r"), fold_of)}
    S2["nw_lost"] = ((S2.nw == 1) & (S2.r <= 0)).astype(float)   # read 3: "never worked AND lost" as the label, same fits
    la, lg, lb = day_auc(S2, "p_nw", "nw_lost"), day_auc(S2, "p_geo", "nw_lost"), day_auc(S2, "b_setup_nw", "nw_lost")
    cap["read3_label_never_worked_and_lost"] = {"rate": float(S2.nw_lost.mean()), "M1_auc": series_stats(la, fold_of, 0.5),
                                                "M2_auc": series_stats(lg, fold_of, 0.5), "B1_auc": series_stats(lb, fold_of, 0.5),
                                                "M1-M2": series_stats((la - lg).dropna(), fold_of), "M1-B1": series_stats((la - lb).dropna(), fold_of)}
    R["posthoc_target_cap"] = cap

    # ---------------- 6b. power under the current rulebook only (sessions from ARENA)
    for nm_, sub in [("from_ARENA", S[S.date >= ARENA]), ("before_ARENA", S[S.date < ARENA])]:
        for lab_, y_, bar in [("V1", "r", -0.10), ("V2", "r_dm", -0.05)]:
            g_ = gaps(sub, "p_nw", y_)
            se_, n_ = float(g_.std(ddof=1) / np.sqrt(len(g_))), int(len(g_))
            R["power"][f"{lab_} gap {nm_}"] = {
                "observed": float(g_.mean()), "se": se_, "sessions": n_, "day_t": tstat(g_.to_numpy()),
                "ci95": [float(g_.mean() - stats.t.isf(0.025, n_ - 1) * se_), float(g_.mean() + stats.t.isf(0.025, n_ - 1) * se_)],
                "mde80_one_sided_025": mde(se_, n_), "bar": bar, "power_if_true_gap_equals_bar": power_at(bar, se_, n_),
                "p_true_gap_at_or_beyond_bar(one-sided)": float(stats.t.sf((g_.mean() - bar) / se_, n_ - 1)),
                "wo_most_negative_session": float(g_.drop(g_.idxmin()).mean()), "wo_most_positive_session": float(g_.drop(g_.idxmax()).mean())}

    # ---------------- 2. multiple testing: every t the scorer reported, Holm over the registered cells
    J = json.load(open("research/kestrel/model/v2_results.json"))
    tests = []

    def add(name, t, n, reg, cited=""):
        if t is None or not np.isfinite(t):
            return
        tests.append({"name": name, "t": float(t), "sessions": int(n), "registered": reg, "cited": cited,
                      "p_two_sided": float(2 * stats.t.sf(abs(t), n - 1))})

    a_, pa, br_, sk = J["auc_vs_primary"], J["paired_auc"], J["bridge"], J["skeptic"]
    add("P1 leg 1: M1 AUC > 0.5", a_["p_nw"]["day_t"], 36, "sec 8 (P1)", "pass")
    add("P1 leg 2: M1 - M2", pa["M1_minus_M2_geo"]["t"], 36, "sec 8 (P1)", "fail")
    add("P1 leg 3: M1 - B1", pa["M1_minus_B1_setup_rate"]["t"], 36, "sec 8 (P1)", "pass")
    add("M1 - M3", pa["M1_minus_M3_known"]["t"], 36, "sec 8 (PASS part)")
    for c, lab_ in [("p_geo", "M2"), ("p_known", "M3"), ("p_nogeo", "M4"), ("b_setup_nw", "B1")]:
        add(f"{lab_} AUC > 0.5", a_[c]["day_t"], 36, "sec 7")
    add("M5 AUC (own label)", J["secondary_own_label"]["M5_p_nw_bar_vs_nw_bar"]["day_t"], 36, "sec 7")
    add("M6 AUC (own label)", J["secondary_own_label"]["M6_p_nw_pct_vs_nw_pct"]["day_t"], 36, "sec 7")
    add("M1 Brier skill, per session", J["brier"]["p_nw"]["skill_day_t"], 36, "sec 7")
    add("M1 top-decile lift, points", J["top_decile_lift"]["p_nw"]["lift_points_t"], 36, "sec 7")
    add("threshold read 0.10R", J["threshold_read_no_refit"]["mfe_j<0.1"]["day_t"], 36, "sec 4")
    add("threshold read 0.25R", J["threshold_read_no_refit"]["mfe_j<0.25"]["day_t"], 36, "sec 4")
    for c, lab_ in [("p_nw", "M1"), ("p_geo", "M2"), ("p_known", "M3"), ("b_setup_nw", "B1")]:
        for g_ in ["V1", "V2"]:
            add(f"bridge {g_} gap, {lab_}", br_[c][g_]["gap_t"], br_[c][g_]["sessions"], "sec 7")
        add(f"bridge V2b gap, {lab_}", br_[c]["V2b"]["gap_t"], br_[c]["V2b"]["sessions"], "sec 7" if lab_ == "M1" else "NOT registered")
    add("paired V2 gap M1 - M3", br_["paired_V2_gap_M1_minus_M3"]["t"], 36, "sec 7")
    tl = br_["true_label_flag_upper_bound"]
    add("true-label flag V2 gap (uses the future)", tl["V2"]["gap_t"], 36, "sec 9.6")
    for f_, v in sk["1_missingness_audit"].items():
        add(f"missingness {f_}", v.get("diff_day_t"), v["sessions_with_both(>=5 lots each)"], "sec 9.1")
    lc = sk["2_label_check"]
    for nm_, k in [("scored on nw_bar", "primary_fit_scored_on_nw_bar_all_oos_lots"), ("no label bar", "n_label_bars=0"),
                   ("label bars >= 1", "n_label_bars>=1"), ("L-RULE fill", "L_RULE_sensitivity_missing_filled_from_nw_bar")]:
        for m_ in ["M1_t", "M1_minus_M2_t", "M1_minus_B1_t", "M1_minus_M3_t"]:
            add(f"label check {nm_}: {m_}", lc[k][m_], lc[k]["sessions"], "sec 9.2")
    for f_, v in sk["3_geometry_strata"].items():
        for th, w in v.items():
            for m_ in ["M1_t", "M1_minus_M2_t", "M1_minus_B1_t", "M1_minus_M3_t"]:
                add(f"strata {f_} {th}: {m_}", w[m_], w["sessions"], "sec 9.3")
    for nm_, w in sk["4_splits"].items():
        for m_ in ["M1_t", "M1_minus_M2_t", "M1_minus_B1_t", "M1_minus_M3_t", "V1_t", "V2_t"]:
            add(f"split {nm_}: {m_}", w[m_], w["sessions"], "sec 9.4")
    ov = sk["5_overlap"]["first_lot_per_symbol_day_side"]
    for m_ in ["M1_t", "M1_minus_M2_t", "M1_minus_B1_t", "M1_minus_M3_t"]:
        add(f"overlap first lot: {m_}", ov[m_], ov["sessions"], "sec 9.5")
    # cells reported with a t that PREREG did not list
    add("M1 - M4 (paired AUC)", pa["M1_minus_M4_nogeo"]["t"], 36, "NOT registered")
    add("M3 - M2 (paired AUC)", pa["M3_minus_M2"]["t"], 36, "NOT registered")
    add("M1 - v0 r_hat (paired AUC)", pa["M1_minus_v0_neg_r_hat"]["t"], 36, "NOT registered")
    add("M1 - v1 mhat60 (paired AUC)", pa["M1_minus_v1_neg_mhat60"]["t"], 36, "NOT registered")
    for c, lab_ in [("p_nw", "M1"), ("b_setup_nw", "B1"), ("p_nogeo", "M4")]:
        add(f"rank correlation with R, {lab_}", br_[c]["spearman_vs_r"]["day_t"], 36, "NOT registered")
    add("paired V2 gap M1 - M2", br_["paired_V2_gap_M1_minus_M2"]["t"], 36, "NOT registered")
    add("paired V2 gap M1 - B1", br_["paired_V2_gap_M1_minus_B1"]["t"], 36, "NOT registered")
    for c, lab_ in [("neg_r_hat", "v0"), ("neg_mhat60", "v1")]:
        for g_ in ["V1", "V2", "V2b"]:
            add(f"bridge {g_} gap, {lab_} worst tenth", br_[c][g_]["gap_t"], br_[c][g_]["sessions"], "NOT registered")
        add(f"{lab_} negated AUC", a_[c]["day_t"], 36, "NOT registered")
    reg = [x for x in tests if x["registered"] != "NOT registered"]
    order = sorted(range(len(reg)), key=lambda i: reg[i]["p_two_sided"])
    m_, run = len(reg), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m_ - rank) * reg[i]["p_two_sided"]))
        reg[i]["holm_p_all_registered"] = run
    R["multiple_testing"] = {
        "registered_cells_with_a_t": m_, "unregistered_cells_with_a_t": len(tests) - m_,
        "registered_abs_t_ge_2": sum(abs(x["t"]) >= 2 for x in reg),
        "registered_surviving_holm_0.05": sum(x["holm_p_all_registered"] <= 0.05 for x in reg),
        "P1_family_holm": {"leg2_one_sided_p": R["paired_auc"]["M1-M2"]["p_one_sided_gt"], "leg3_one_sided_p": R["paired_auc"]["M1-B1"]["p_one_sided_gt"],
                           "leg3_holm": min(1.0, 2 * R["paired_auc"]["M1-B1"]["p_one_sided_gt"]),
                           "leg2_holm": min(1.0, max(2 * R["paired_auc"]["M1-B1"]["p_one_sided_gt"], R["paired_auc"]["M1-M2"]["p_one_sided_gt"]))},
        "tests": tests}

    json.dump(R, open(out, "w"), indent=1, default=str)
    print("written", out)


if __name__ == "__main__":
    main()
