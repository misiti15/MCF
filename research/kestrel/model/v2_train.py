"""Kestrel-M v2 "never-worked lots at entry": the registered main run (KM-02, analyst A).

    python research/kestrel/model/v2_train.py <ds_v2.parquet> <bar cache dir> <out.json> <oos.parquet>

Pre-registration: research/kestrel/runs/2026-12-30-KM-never-worked/PREREG.md. Only the registered configurations
are run: 6 fits (M1-M6) + 1 null (N1, 30 shuffled-label refits) + 3 baselines (B1-B3) = 10. The v0 `r_hat` and
v1 `mhat60` re-fits are comparison fits (their own scripts' settings), not configurations of v2.
Source: Live lots (paper fills), R after LR8 costs; sessions 2026-10-06..2026-12-24 only. Labels are excursions
over the lot's own holding period, not a simulator. v0 / v1 files are imported, never edited.
Report only. Educational only - not financial advice.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from scipy import stats
from scipy.stats import rankdata, spearmanr
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor

sys.path.insert(0, ".")
sys.path.insert(0, "research/kestrel/model")
import build_dataset as v0b  # noqa: E402
import v1_build_dataset as v1b  # noqa: E402
from build_dataset import FEATURES  # noqa: E402
from train import BLOCK, FORM, HP, MIN_TRAIN, PURGE, prep, tstat  # noqa: E402

LAST_ALLOWED = "2026-12-24"
GEO = ["stop_pct", "stop_atr", "spread_bps", "stop_cost_r", "tgt_r", "log_price", "mins_from_open", "side"]
STATE = ["gap_pct", "gap_atr", "atr_pct_prior", "log_adv", "ret5d_prior", "dist_vwap_atr", "from_open_atr", "range_pos",
         "range_so_far_atr", "or_pos", "rvol_so_far", "spy_vs_open", "spy_vs_0950", "day_lots_before",
         "setup_lots_today_before", "sym_lots_today_before"]
NWFORM = ["setup_nw_n_prior", "setup_nw_rate_prior"]
assert sorted(GEO + STATE + FORM) == sorted(FEATURES) and len(FEATURES) == 30
F_FULL = GEO + STATE + FORM + NWFORM + ["fam_code"]          # M1 (32 + family code)
F_GEO = list(GEO)                                            # M2
F_KNOWN = GEO + NWFORM + ["fam_code"]                        # M3
F_NOGEO = STATE + FORM + NWFORM + ["fam_code"]               # M4
SHRINK_NW, SHRINK_R, N_NULL, N_RAND = 50, 150, 30, 20
ARENA, EARLY_CLOSE = "2026-12-02", ["2026-11-27", "2026-12-24"]
LABS = {"j": "nw_j", "bar": "nw_bar", "pct": "nw_pct"}


# ------------------------------------------------------------------ fitting
def fit_clf(X, y, feats):
    cat = [feats.index("fam_code")] if "fam_code" in feats else None
    return HistGradientBoostingClassifier(categorical_features=cat, **HP).fit(X[feats], y.astype(int))


def fam_codes(tr_fam, te_fam):
    """top-40 families by row count in the TRAINING window only, rest 'other' (v1 correction 2)."""
    top = list(tr_fam.value_counts().index[:40])
    cats = sorted(top + ["other"])
    m = {c: i for i, c in enumerate(cats)}
    f = lambda s: s.where(s.isin(top), "other").map(m).astype(int)  # noqa: E731
    return f(tr_fam), f(te_fam)


def with_nwform(D, lab, p_train):
    D = D.copy()
    n, k = D[f"setup_nw_n_prior_{lab}"], D[f"setup_nw_k_prior_{lab}"]
    D["setup_nw_n_prior"] = n
    D["setup_nw_rate_prior"] = (k + SHRINK_NW * p_train) / (n + SHRINK_NW)
    return D


def walk_forward(T):
    days = sorted(T.date.unique())
    preds, models, folds = [], {}, []
    for s in range(MIN_TRAIN + PURGE, len(days), BLOCK):
        test_days, train_days = days[s:s + BLOCK], days[:s - PURGE]
        assert max(train_days) < min(test_days) and max(test_days) <= LAST_ALLOWED
        tr, te = T[T.date.isin(train_days)].copy(), T[T.date.isin(test_days)].copy()
        tr["fam_code"], te["fam_code"] = fam_codes(tr["family"], te["family"])
        ptr = {lab: float(tr[col].mean()) for lab, col in LABS.items()}          # training base rates (labelled lots)
        trj, tej = with_nwform(tr, "j", ptr["j"]), with_nwform(te, "j", ptr["j"])
        ok = trj["nw_j"].notna()
        X, y = trj[ok], trj.loc[ok, "nw_j"]
        fm = {}
        for name, feats in [("p_nw", F_FULL), ("p_geo", F_GEO), ("p_known", F_KNOWN), ("p_nogeo", F_NOGEO)]:
            fm[name] = fit_clf(X, y, feats)
            te[name] = fm[name].predict_proba(tej[feats])[:, 1]
        for lab, name in [("bar", "p_nw_bar"), ("pct", "p_nw_pct")]:              # M5, M6: M1's features, other label
            trl, tel = with_nwform(tr, lab, ptr[lab]), with_nwform(te, lab, ptr[lab])
            okl = trl[LABS[lab]].notna()
            fm[name] = fit_clf(trl[okl], trl.loc[okl, LABS[lab]], F_FULL)
            te[name] = fm[name].predict_proba(tel[F_FULL])[:, 1]
            te[f"setup_nw_rate_prior_{lab}"] = tel["setup_nw_rate_prior"]
        for i in range(N_NULL):                                                  # N1: labels permuted within session
            rng = np.random.default_rng(1000 + i)
            ysh = y.groupby(X["date"]).transform(lambda v: rng.permutation(v.to_numpy()))
            te[f"p_shuf_{i:02d}"] = fit_clf(X, ysh, F_FULL).predict_proba(tej[F_FULL])[:, 1]
        te["setup_nw_n_prior"], te["setup_nw_rate_prior"] = tej["setup_nw_n_prior"], tej["setup_nw_rate_prior"]
        te["b_setup_nw"] = tej["setup_nw_rate_prior"]                            # B1
        te["b_rate"] = ptr["j"]                                                  # B2
        te["b_rate_bar"], te["b_rate_pct"] = ptr["bar"], ptr["pct"]
        # r_dm: R minus the setup's shrunk training-window mean (training rows only)
        gm = float(tr["r"].mean())
        st = tr.groupby("strategy")["r"].agg(["size", "mean"])
        n = te["strategy"].map(st["size"]).fillna(0.0)
        a = te["strategy"].map(st["mean"]).fillna(gm)
        te["setup_r_train_shrunk"] = n / (n + SHRINK_R) * a + SHRINK_R / (n + SHRINK_R) * gm
        te["r_dm"] = te["r"] - te["setup_r_train_shrunk"]
        # comparison re-fits with the v0 / v1 scripts' own settings (v0 dist_vwap_atr, whole-dataset family codes)
        trc, tec = tr.assign(dist_vwap_atr=tr["dist_vwap_atr_v0"], fam_code=tr["fam_code_v0"]), \
            te.assign(dist_vwap_atr=te["dist_vwap_atr_v0"], fam_code=te["fam_code_v0"])
        fc = FEATURES + ["fam_code"]
        reg = lambda yy: HistGradientBoostingRegressor(categorical_features=[fc.index("fam_code")], **HP).fit(  # noqa: E731
            trc.loc[yy.notna(), fc], yy[yy.notna()])
        te["r_hat"] = reg(trc["r"].clip(-3, 3)).predict(tec[fc])
        te["mhat60"] = reg(trc["move60_atr"].clip(-2, 2)).predict(tec[fc])
        te["fold"] = s
        preds.append(te)
        models[s] = fm["p_nw"]
        folds.append({"fold": s, "test_first": test_days[0], "test_last": test_days[-1], "train_last": train_days[-1],
                      "train_rows": int(len(tr)), "train_labelled_j": int(ok.sum()), "test_rows": int(len(te)),
                      "p_train_j": ptr["j"], "p_train_bar": ptr["bar"], "p_train_pct": ptr["pct"]})
        print("fold", test_days[0], "..", test_days[-1], "train", len(tr), "labelled", int(ok.sum()), "test", len(te), flush=True)
    return pd.concat(preds, ignore_index=True), models, folds


# ------------------------------------------------------------------ metrics
def auc(y, s):
    y = np.asarray(y) > 0.5
    n1, n0 = int(y.sum()), int((~y).sum())
    r = rankdata(s)
    return (r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def day_auc(P, col, ycol="nw"):
    """per-session AUC; a session counts with >= 20 scored lots and >= 5 lots in each class."""
    out = {}
    for d, g in P[[col, ycol, "date"]].dropna().groupby("date"):
        k = int(g[ycol].sum())
        if len(g) >= 20 and k >= 5 and len(g) - k >= 5:
            out[d] = auc(g[ycol].to_numpy(), g[col].to_numpy())
    return pd.Series(out, dtype=float)


def auc_sum(P, col, ycol="nw"):
    a = day_auc(P, col, ycol)
    Q = P[[col, ycol]].dropna()
    o = a.sort_values(ascending=False)
    t = tstat(a - 0.5)
    n = len(a)
    return {"n_lots": int(len(Q)), "sessions": n, "auc_day_mean": float(a.mean()), "day_t": t,
            "p_one_sided": float(stats.t.sf(t, n - 1)) if n > 2 and np.isfinite(t) else float("nan"),
            "sessions_above_0.5": float((a > 0.5).mean()), "auc_mean_wo_best": float(o.iloc[1:].mean()),
            "auc_mean_wo_best2": float(o.iloc[2:].mean()), "auc_min": float(a.min()), "auc_max": float(a.max()),
            "auc_pooled": float(auc(Q[ycol].to_numpy(), Q[col].to_numpy())) if Q[ycol].nunique() > 1 else float("nan")}, a


def paired(a, b):
    d = (a - b).dropna()
    t, n = tstat(d), len(d)
    return {"mean": float(d.mean()), "t": t, "sessions": int(n), "share_pos": float((d > 0).mean()),
            "p_one_sided": float(stats.t.sf(t, n - 1)) if n > 2 and np.isfinite(t) else float("nan"),
            "t_needed_p025": float(stats.t.isf(0.025, n - 1)) if n > 2 else float("nan")}


def brier(P, col, base, ycol="nw"):
    Q = P[[col, base, ycol, "date"]].dropna()
    bs, b0 = float(((Q[col] - Q[ycol]) ** 2).mean()), float(((Q[base] - Q[ycol]) ** 2).mean())
    sk = Q.groupby("date").apply(lambda g: 1 - ((g[col] - g[ycol]) ** 2).mean() / ((g[base] - g[ycol]) ** 2).mean(),
                                 include_groups=False)
    return {"brier": bs, "brier_base": b0, "skill_pooled": 1 - bs / b0, "skill_day_mean": float(sk.mean()),
            "skill_day_t": tstat(sk), "sessions_skill_pos": float((sk > 0).mean()), "mean_pred": float(Q[col].mean()),
            "mean_real": float(Q[ycol].mean())}


def reliability(P, col, ycol="nw"):
    Q = P[[col, ycol, "r"]].dropna().copy()
    Q["dec"] = pd.qcut(Q[col].rank(method="first"), 10, labels=False)
    return Q.groupby("dec").agg(pred=(col, "mean"), real=(ycol, "mean"), avg_r=("r", "mean"), n=(col, "size")).round(4) \
        .reset_index().to_dict("records")


def flag_top(P, col):
    """flagged = score >= the session's 0.9 quantile (sessions with >= 20 scored lots); NaN elsewhere."""
    q = P.groupby("date")[col].transform(lambda v: v.quantile(0.9))
    n = P.groupby("date")[col].transform("size")
    return (P[col] >= q).astype(float).where(n >= 20)


def lift(P, col, ycol="nw"):
    Q = P[[col, ycol, "date"]].dropna().copy()
    Q["f"] = flag_top(Q, col)
    rows = []
    for d, g in Q.dropna(subset=["f"]).groupby("date"):
        k = int(g[ycol].sum())
        if k >= 5 and len(g) - k >= 5:
            rows.append((d, g.loc[g.f == 1, ycol].mean(), g[ycol].mean(), int((g.f == 1).sum())))
    G = pd.DataFrame(rows, columns=["date", "flag_rate", "base", "n_flag"])
    ratio, diff = G.flag_rate / G.base, G.flag_rate - G.base
    return {"sessions": int(len(G)), "flagged_lots": int(G.n_flag.sum()), "flag_rate_mean": float(G.flag_rate.mean()),
            "base_rate_mean": float(G.base.mean()), "lift_ratio_mean": float(ratio.mean()), "lift_ratio_t_vs_1": tstat(ratio - 1),
            "lift_points_mean": float(diff.mean()), "lift_points_t": tstat(diff), "sessions_lift_pos": float((diff > 0).mean())}


def group_robust(Q, y="r"):
    """lots, sessions, avg, w/o best day (largest day sum), best-day share, w/o top 2 days, w/o worst day, day t."""
    D = Q.groupby("date")[y].agg(["sum", "size", "mean"]).sort_values("sum", ascending=False)
    tot, n = float(D["sum"].sum()), int(D["size"].sum())
    wo = lambda X: float(X["sum"].sum() / X["size"].sum()) if len(X) and X["size"].sum() else float("nan")  # noqa: E731
    return {"lots": n, "sessions": int(len(D)), "total": tot, "avg": tot / n if n else float("nan"),
            "avg_wo_best_day": wo(D.iloc[1:]), "avg_wo_top2_days": wo(D.iloc[2:]), "avg_wo_worst_day": wo(D.iloc[:-1]),
            "best_day": str(D.index[0]) if len(D) else None, "worst_day": str(D.index[-1]) if len(D) else None,
            "best_day_share": float(D["sum"].iloc[0] / tot) if tot > 0 else float("nan"),
            "day_t": tstat(D["mean"]), "green_days": float((D["sum"] > 0).mean())}


def gap_sum(gap):
    gap = gap.dropna()
    return {"sessions": int(len(gap)), "gap_mean": float(gap.mean()), "gap_t": tstat(gap),
            "gap_wo_most_negative": float(gap.drop(gap.idxmin()).mean()), "most_negative_session": str(gap.idxmin()),
            "gap_wo_most_extreme": float(gap.drop(gap.abs().idxmax()).mean()), "most_extreme_session": str(gap.abs().idxmax()),
            "gap_wo_most_positive": float(gap.drop(gap.idxmax()).mean()), "sessions_gap_neg": float((gap < 0).mean())}


def bridge(P, col=None, flag=None):
    """V1 pooled, V2 inside setups (r_dm), V2b setup-mates; flagged = top decile of `col` within the session,
    or a given 0/1 flag column (the true-label upper bound)."""
    Q = P.copy()
    Q["f"] = flag_top(Q, col) if flag is None else Q[flag].where(Q.groupby("date")[flag].transform("size") >= 20)
    Q = Q.dropna(subset=["f"])
    F, R = Q[Q.f == 1], Q[Q.f == 0]
    out, gaps = {}, {}
    for name, y in [("V1", "r"), ("V2", "r_dm")]:
        g = (F.groupby("date")[y].mean() - R.groupby("date")[y].mean()).dropna()
        out[name] = gap_sum(g)
        gaps[name] = g
    rows = []
    for d, g in Q.groupby("date"):
        c = g.groupby(["strategy", "f"])["r"].agg(["mean", "size"]).unstack("f").dropna()
        if len(c):
            w = c[("size", 1.0)]
            rows.append((d, float(((c[("mean", 1.0)] - c[("mean", 0.0)]) * w).sum() / w.sum()), int(w.sum()), int((g.f == 1).sum())))
    B = pd.DataFrame(rows, columns=["date", "gap", "n_cov", "n_flag"]).set_index("date")
    out["V2b"] = {**gap_sum(B["gap"]), "flagged_covered_share": float(B.n_cov.sum() / max(1, int((Q.f == 1).sum()))),
                  "flag_weighted_gap": float((B.gap * B.n_cov).sum() / B.n_cov.sum())}
    gaps["V2b"] = B["gap"]
    out["flagged"] = group_robust(F)
    out["rest"] = group_robust(R)
    out["flagged_r_dm"] = group_robust(F, "r_dm")
    out["flagged_nw_rate"] = float(F["nw"].mean()) if "nw" in F else float("nan")
    out["flagged_share_of_lots"] = float(len(F) / len(Q))
    return out, gaps


def day_spearman(P, col, y="r"):
    out = {}
    for d, g in P[[col, y, "date"]].dropna().groupby("date"):
        if len(g) >= 20 and g[col].nunique() > 1:
            out[d] = spearmanr(g[col], g[y]).correlation
    s = pd.Series(out, dtype=float)
    return {"day_spearman_mean": float(s.mean()), "day_t": tstat(s), "sessions": int(len(s)), "share_pos": float((s > 0).mean())}, s


def cluster_ts(P, col, ycol="nw"):
    """Within-session slope of the label on the within-session percentile rank of the score: t with lots
    independent, clustered by symbol-day and clustered by session (sandwich)."""
    Q = P[[col, ycol, "date", "symbol"]].dropna().copy()
    Q["x"] = Q.groupby("date")[col].rank(pct=True)
    Q["x"] -= Q.groupby("date")["x"].transform("mean")
    Q["y"] = Q[ycol] - Q.groupby("date")[ycol].transform("mean")
    sxx = float((Q.x ** 2).sum())
    b = float((Q.x * Q.y).sum() / sxx)
    Q["u"] = Q.x * (Q.y - b * Q.x)
    se = lambda keys: float(np.sqrt((Q.groupby(keys)["u"].sum() ** 2).sum()) / sxx)  # noqa: E731
    return {"slope": b, "t_by_lot": b / (float(np.sqrt((Q.u ** 2).sum())) / sxx), "t_by_symbol_day": b / se(["date", "symbol"]),
            "t_by_session": b / se(["date"]), "lots": int(len(Q)), "symbol_days": int(Q.groupby(["date", "symbol"]).ngroups)}


def p1_block(P, ycol="nw", m1="p_nw", m2="p_geo", b1="b_setup_nw", m3="p_known"):
    s1, a1 = auc_sum(P, m1, ycol)
    out = {"lots": s1["n_lots"], "sessions": s1["sessions"], "M1_auc": s1["auc_day_mean"], "M1_t": s1["day_t"],
           "M1_pooled_auc": s1["auc_pooled"]}
    for k, c in [("M2", m2), ("B1", b1), ("M3", m3)]:
        s, a = auc_sum(P, c, ycol)
        d = paired(a1, a)
        out.update({f"{k}_auc": s["auc_day_mean"], f"M1_minus_{k}": d["mean"], f"M1_minus_{k}_t": d["t"]})
    return out


# ------------------------------------------------------------------ main
def main():
    src, cache, out_json, out_pq = sys.argv[1], Path(sys.argv[2]), sys.argv[3], sys.argv[4]
    T = pd.read_parquet(src)
    T = T[T.date <= LAST_ALLOWED].reset_index(drop=True)                       # date fence at load
    assert T.date.max() <= LAST_ALLOWED and T.date.min() >= "2026-10-06" and len(T) == 47822
    assert T.entry_time.dt.strftime("%Y-%m-%d").max() <= LAST_ALLOWED
    assert not ((T.date >= v0b.LOCK_START) & (T.date <= v0b.LOCK_END)).any()
    assert (T.primary_label == "nw_j").all() and (T.nw.fillna(-1) == T.nw_j.fillna(-1)).all()
    assert (T.feat_bar_end.isna() | (T.feat_bar_end <= T.entry_time)).all()
    assert (T.first_label_bar_start.isna() | (T.first_label_bar_start >= T.entry_time)).all()
    banned = {"mfe_r_j", "mae_r_j", "mfe_bar_r", "mfe_bar_wide_r", "n_label_bars", "mfe_pct", "exit", "exit_time",
              "exit_reason", "hold_min", "r", "r_gross", "nw", "nw_j", "nw_bar", "nw_pct"}
    assert not banned & set(F_FULL + FEATURES)
    # v1 move label for the v1 comparison re-fit: v1's own add_labels on the cached bars (cache only, no request)
    assert (cache / "m5.parquet").exists()
    B = v0b.fetch_intraday(cache, T[["symbol", "date"]].drop_duplicates())
    assert B.date.max() <= LAST_ALLOWED
    V = v1b.add_labels(T[["symbol", "date", "entry_time", "exit_time", "entry", "stop", "exit", "side", "prev_close",
                          "atr_pct_prior"]], B)
    assert (V["entry_time"].values == T["entry_time"].values).all() and np.allclose(V.px_factor, T.px_factor)
    T["move60_atr"] = V["move60_atr"].values
    T["fam_code_v0"] = prep(T)["fam_code"].values                              # v0 / v1 setting: whole-dataset top 40

    P, models, folds = walk_forward(T)
    S = P[P.nw.notna()].copy()                                                 # scored lots for the primary label
    rng = np.random.default_rng(0)
    RAND = np.column_stack([rng.random(len(P)) for _ in range(N_RAND)])
    P["rand"] = RAND[:, 0]
    res = {"source": "Live lots (paper fills; 10 journals incl. Graveyard as data, run 1, identical signals once); r = LR8 R "
                     "after costs; labels = excursions over the lot's own holding period (journal mfe_r / cached 5-min bars), "
                     "not a simulator",
           "prereg": "research/kestrel/runs/2026-12-30-KM-never-worked/PREREG.md", "primary_label": "nw_j",
           "sklearn": sklearn.__version__, "hp": HP,
           "rows_total": int(len(T)), "sessions_total": int(T.date.nunique()), "rows_oos": int(len(P)),
           "rows_oos_scored_primary": int(len(S)), "rows_oos_missing_mfe": int(P.nw.isna().sum()),
           "sessions_oos": int(P.date.nunique()), "oos_first": P.date.min(), "oos_last": P.date.max(), "folds": folds,
           "oos_avg_r_all": float(P.r.mean()), "oos_avg_r_scored": float(S.r.mean()),
           "oos_nw_rate": {c: float(P[c].mean()) for c in LABS.values()},
           "configs": {"registered": 10, "run": 10,
                       "detail": "6 fits M1-M6 + N1 (30 shuffled-label refits) + B1, B2, B3 (20 random seeds as a range)",
                       "model_fits_total": 8 * (6 + N_NULL), "comparison_fits": "v0 r_hat and v1 mhat60 re-fits (2 x 8 folds), "
                       "not v2 configurations", "post_hoc": 0},
           "rule_change_context": "ARENA from session 2026-12-02 inside the OOS window; LR8 costs effective 2026-11-12 "
                                  "(LR8 basis on every row)",
           "all_scored_group": group_robust(S), "never_worked_group_oos": group_robust(S[S.nw == 1]),
           "other_group_oos": group_robust(S[S.nw == 0])}

    # ---- per-session AUC of every score against the primary label
    S["rand"] = P.loc[S.index, "rand"]
    S["neg_r_hat"], S["neg_mhat60"] = -S["r_hat"], -S["mhat60"]
    aucs, A = {}, {}
    for c in ["p_nw", "p_geo", "p_known", "p_nogeo", "b_setup_nw", "p_nw_bar", "p_nw_pct", "neg_r_hat", "neg_mhat60"]:
        aucs[c], A[c] = auc_sum(S, c)
    rr = []
    for k in range(N_RAND):
        S["_r"] = RAND[S.index, k]
        rr.append(auc_sum(S, "_r")[0])
    aucs["rand_range"] = {k: [float(min(r[k] for r in rr)), float(max(r[k] for r in rr))] for k in ["auc_day_mean", "day_t", "auc_pooled"]}
    res["auc_vs_primary"] = aucs
    res["auc_by_session"] = {c: A[c].round(5).to_dict() for c in ["p_nw", "p_geo", "p_known", "p_nogeo", "b_setup_nw"]}
    res["secondary_own_label"] = {
        "M5_p_nw_bar_vs_nw_bar": {**auc_sum(P, "p_nw_bar", "nw_bar")[0], "brier": brier(P, "p_nw_bar", "b_rate_bar", "nw_bar")},
        "M6_p_nw_pct_vs_nw_pct": {**auc_sum(P, "p_nw_pct", "nw_pct")[0], "brier": brier(P, "p_nw_pct", "b_rate_pct", "nw_pct")}}

    # ---- paired comparisons (legs 2, 3; M3 for PASS; M4 diagnostic; comparison re-fits)
    pc = {k: paired(A["p_nw"], A[c]) for k, c in [("M1_minus_M2_geo", "p_geo"), ("M1_minus_B1_setup_rate", "b_setup_nw"),
                                                  ("M1_minus_M3_known", "p_known"), ("M1_minus_M4_nogeo", "p_nogeo"),
                                                  ("M1_minus_v0_neg_r_hat", "neg_r_hat"), ("M1_minus_v1_neg_mhat60", "neg_mhat60")]}
    pc["M3_minus_M2"] = paired(A["p_known"], A["p_geo"])
    pc["M3_minus_B1"] = paired(A["p_known"], A["b_setup_nw"])
    res["paired_auc"] = pc
    p2, p3 = pc["M1_minus_M2_geo"]["p_one_sided"], pc["M1_minus_B1_setup_rate"]["p_one_sided"]
    lo, hi = sorted([p2, p3])
    holm = {"min": min(1.0, 2 * lo), "max": min(1.0, max(2 * lo, hi))}
    res["holm_adjusted_p"] = {"leg2_M1_vs_M2": holm["min"] if p2 <= p3 else holm["max"],
                              "leg3_M1_vs_B1": holm["min"] if p3 < p2 else holm["max"]}

    # ---- null N1
    nm = np.array([auc_sum(S, f"p_shuf_{i:02d}")[0]["auc_day_mean"] for i in range(N_NULL)])
    nt = np.array([auc_sum(S, f"p_shuf_{i:02d}")[0]["day_t"] for i in range(N_NULL)])
    m1 = aucs["p_nw"]["auc_day_mean"]
    res["null_N1"] = {"refits": N_NULL, "mean": float(nm.mean()), "sd": float(nm.std(ddof=1)), "min": float(nm.min()),
                      "max": float(nm.max()), "values": [float(x) for x in nm], "day_t_range": [float(nt.min()), float(nt.max())],
                      "M1": m1, "M1_rank_from_top_of_31": int((nm >= m1).sum()) + 1, "M1_above_all": bool(m1 > nm.max()),
                      "empirical_p": float((1 + (nm >= m1).sum()) / (N_NULL + 1)),
                      "M1_z_vs_null": float((m1 - nm.mean()) / nm.std(ddof=1))}

    # ---- Brier, reliability, lift
    res["brier"] = {c: brier(S, c, "b_rate") for c in ["p_nw", "p_geo", "p_known", "p_nogeo", "b_setup_nw"]}
    res["reliability_p_nw"] = reliability(S, "p_nw")
    res["reliability_p_geo"] = reliability(S, "p_geo")
    res["reliability_p_known"] = reliability(S, "p_known")
    res["top_decile_lift"] = {c: lift(S, c) for c in ["p_nw", "p_geo", "p_known", "p_nogeo", "b_setup_nw", "neg_r_hat", "neg_mhat60"]}
    res["threshold_read_no_refit"] = {f"mfe_j<{th}": auc_sum(S.assign(_y=(S.mfe_r_j < th).astype(float)), "p_nw", "_y")[0]
                                      for th in (0.10, 0.15, 0.25)}

    # ---- value bridge to R
    br, G = {}, {}
    for c in ["p_nw", "p_geo", "p_known", "b_setup_nw", "p_nogeo", "neg_r_hat", "neg_mhat60"]:
        br[c], G[c] = bridge(S, c)
        sp, _ = day_spearman(S, c)
        br[c]["spearman_vs_r"] = sp
    br["paired_V2_gap_M1_minus_M3"] = paired(G["p_nw"]["V2"], G["p_known"]["V2"])
    br["paired_V1_gap_M1_minus_M3"] = paired(G["p_nw"]["V1"], G["p_known"]["V1"])
    br["paired_V2_gap_M1_minus_M2"] = paired(G["p_nw"]["V2"], G["p_geo"]["V2"])
    br["paired_V2_gap_M1_minus_B1"] = paired(G["p_nw"]["V2"], G["b_setup_nw"]["V2"])
    rb = []
    for k in range(N_RAND):
        S["_r"] = RAND[S.index, k]
        rb.append(bridge(S, "_r")[0])
    br["rand_range"] = {"V1_gap": [min(r["V1"]["gap_mean"] for r in rb), max(r["V1"]["gap_mean"] for r in rb)],
                        "V2_gap": [min(r["V2"]["gap_mean"] for r in rb), max(r["V2"]["gap_mean"] for r in rb)],
                        "V2b_gap": [min(r["V2b"]["gap_mean"] for r in rb), max(r["V2b"]["gap_mean"] for r in rb)],
                        "flagged_avg_r": [min(r["flagged"]["avg"] for r in rb), max(r["flagged"]["avg"] for r in rb)]}
    br["true_label_flag_upper_bound"] = bridge(S, flag="nw")[0]                # skeptic 6: uses the future
    res["bridge"] = br
    res["bridge_gap_by_session_p_nw"] = {k: G["p_nw"][k].round(5).to_dict() for k in ["V1", "V2", "V2b"]}

    # ---- comparison rows: v0 r_hat and v1 mhat60 re-fits (their own scripts' settings), same scored OOS lots
    cmp_ = {}
    for c in ["r_hat", "mhat60"]:
        full, _ = day_spearman(P, c)
        own, _ = day_spearman(P, c, "move60_atr") if c == "mhat60" else ({}, None)
        cmp_[c] = {"spearman_vs_r_all_oos_lots": full, "spearman_vs_move60_all_oos_lots": own,
                   "spearman_vs_r_scored_lots": day_spearman(S, c)[0], "auc_neg_score_vs_nw": aucs[f"neg_{c}"]}
    cmp_["p_nw_spearman_vs_r_scored_lots"] = day_spearman(S, "p_nw")[0]
    cmp_["reproduction"] = {"v0_r_hat_day_spearman_published": 0.0153, "v1_mhat60_vs_move60_published": 0.027,
                            "note": "bars re-pulled 2026-12-30; dataset rebuilt by v2_build_dataset.py"}
    res["comparison_refits"] = cmp_

    # ---- pass bar and verdict (PREREG section 8)
    a1, V1, V2, V2b, bs = aucs["p_nw"], br["p_nw"]["V1"], br["p_nw"]["V2"], br["p_nw"]["V2b"], res["brier"]["p_nw"]
    need = pc["M1_minus_M2_geo"]["t_needed_p025"]
    leg1 = bool(a1["auc_day_mean"] > 0.5 and a1["day_t"] >= 2.0)
    leg2 = bool(pc["M1_minus_M2_geo"]["mean"] > 0 and pc["M1_minus_M2_geo"]["t"] >= need)
    leg3 = bool(pc["M1_minus_B1_setup_rate"]["mean"] > 0 and pc["M1_minus_B1_setup_rate"]["t"] >= need)
    bar = {"leg1_auc>0.5_t>=2.0": leg1, f"leg2_M1>M2_paired_t>={need:.2f}": leg2, f"leg3_M1>B1_paired_t>={need:.2f}": leg3,
           "P1_all_three": bool(leg1 and leg2 and leg3),
           "M1>M3_paired_t>=2.0": bool(pc["M1_minus_M3_known"]["mean"] > 0 and pc["M1_minus_M3_known"]["t"] >= 2.0),
           "M1_above_all_30_null": res["null_N1"]["M1_above_all"],
           "V1_gap<=-0.10_t<=-2_wo_most_neg<0": bool(V1["gap_mean"] <= -0.10 and V1["gap_t"] <= -2.0 and V1["gap_wo_most_negative"] < 0),
           "V2_gap<=-0.05_t<=-2_wo_most_neg<0": bool(V2["gap_mean"] <= -0.05 and V2["gap_t"] <= -2.0 and V2["gap_wo_most_negative"] < 0),
           "V2b_same_sign": bool(V2b["gap_mean"] < 0 and V2["gap_mean"] < 0),
           "brier_skill>0": bool(bs["skill_pooled"] > 0)}
    res["pass_bar"] = bar
    p1 = bar["P1_all_three"]
    rest = all(v for k, v in bar.items() if not k.startswith("leg") and k != "P1_all_three")
    res["verdict"] = ("PASS (report signal)" if p1 and rest else "PROMISING" if p1 else "FAIL (mechanical)" if leg1 else "FAIL")
    res["verdict_failed_parts"] = [k for k, v in bar.items() if not v]

    # ---- skeptic checks pre-listed in PREREG section 9 (reported; none can upgrade a verdict)
    sk = {}
    rngp = np.random.default_rng(0)
    perm = {}
    for f in F_FULL:
        Q = P.copy()
        Q[f] = Q.groupby("date")[f].transform(lambda v: rngp.permutation(v.to_numpy()))
        for s, m in models.items():
            mk = Q.fold == s
            Q.loc[mk, "p_nw"] = m.predict_proba(Q.loc[mk, F_FULL])[:, 1]
        v = auc_sum(Q[Q.nw.notna()], "p_nw")[0]["auc_day_mean"]
        perm[f] = {"auc": v, "drop": m1 - v}
    sk["1_permutation_audit"] = {"base": m1, "features_moving_auc_by>0.02": [k for k, v in perm.items() if abs(v["drop"]) > 0.02],
                                 "by_feature_sorted": dict(sorted(perm.items(), key=lambda kv: -kv[1]["drop"]))}
    miss = {}
    for f in ["tgt_r", "stop_cost_r", "spread_bps", "setup_avg_prior"]:
        Q = S.assign(mis=S[f].isna())
        D = Q.groupby(["date", "mis"])["nw"].agg(["mean", "size"]).unstack("mis")
        D = D[(D["size"].fillna(0) >= 5).all(axis=1)] if D["size"].shape[1] == 2 else D.iloc[0:0]
        miss[f] = {"missing_share_oos": float(Q.mis.mean()), "sessions_with_both(>=5 lots each)": int(len(D))}
        if len(D) > 2:
            d = D[("mean", True)] - D[("mean", False)]
            miss[f].update({"nw_rate_missing": float(D[("mean", True)].mean()), "nw_rate_present": float(D[("mean", False)].mean()),
                            "diff_mean": float(d.mean()), "diff_day_t": tstat(d)})
    sk["1_missingness_audit"] = miss
    sk["1_point_in_time"] = "asserted on every row: feat_bar_end <= entry_time; first_label_bar_start >= entry_time"
    L = P.assign(nw_fill=P.nw.fillna(P.nw_bar))
    sk["2_label_check"] = {"primary_fit_scored_on_nw_bar_all_oos_lots": p1_block(P, "nw_bar"),
                           "M5_own_fit_on_nw_bar": res["secondary_own_label"]["M5_p_nw_bar_vs_nw_bar"],
                           "n_label_bars=0": p1_block(S[S.n_label_bars == 0]), "n_label_bars>=1": p1_block(S[S.n_label_bars >= 1]),
                           "L_RULE_sensitivity_missing_filled_from_nw_bar": p1_block(L, "nw_fill"),
                           "L_RULE_sensitivity_lots_added": int(P.nw.isna().sum())}
    strata = {}
    for f in ["stop_pct", "mins_from_open"]:
        t3 = pd.qcut(S[f].rank(method="first"), 3, labels=["low", "mid", "high"])
        strata[f] = {str(k): {**p1_block(S[t3 == k]), "range": [float(S.loc[t3 == k, f].min()), float(S.loc[t3 == k, f].max())]}
                     for k in ["low", "mid", "high"]}
    sk["3_geometry_strata"] = strata
    hr = S.entry_time.dt.hour
    subs = {"before_ARENA(<2026-12-02)": S[S.date < ARENA], "from_ARENA(>=2026-12-02)": S[S.date >= ARENA],
            "longs": S[S.side > 0], "shorts": S[S.side < 0], "graveyard_dropped": S[S.acct != "graveyard"],
            "entries_from_15:00_dropped": S[hr < 15], "early_close_sessions_dropped": S[~S.date.isin(EARLY_CLOSE)],
            "split_repaired_dropped": S[S.split_fix != 1]}
    sk["4_splits"] = {}
    for k, v in subs.items():
        b, _ = bridge(v, "p_nw")
        sk["4_splits"][k] = {**p1_block(v), "V1_gap": b["V1"]["gap_mean"], "V1_t": b["V1"]["gap_t"],
                             "V2_gap": b["V2"]["gap_mean"], "V2_t": b["V2"]["gap_t"]}
    Fz = S.sort_values("entry_time").groupby(["date", "symbol", "side"], as_index=False).first()
    sk["5_overlap"] = {"first_lot_per_symbol_day_side": p1_block(Fz),
                       "slope_t_p_nw": cluster_ts(S, "p_nw"), "slope_t_p_geo": cluster_ts(S, "p_geo"),
                       "slope_t_p_known": cluster_ts(S, "p_known"), "slope_t_b_setup_nw": cluster_ts(S, "b_setup_nw")}
    tl = br["true_label_flag_upper_bound"]
    sk["6_bridge_honesty"] = {"true_label_flag": {"V1_gap": tl["V1"]["gap_mean"], "V2_gap": tl["V2"]["gap_mean"], "V2_t": tl["V2"]["gap_t"],
                                                  "V2b_gap": tl["V2b"]["gap_mean"], "flagged_share": tl["flagged_share_of_lots"]},
                              "M1_top_decile": {"V1_gap": V1["gap_mean"], "V2_gap": V2["gap_mean"], "V2b_gap": V2b["gap_mean"],
                                                "flagged_nw_rate": br["p_nw"]["flagged_nw_rate"]}}
    res["skeptic"] = sk

    json.dump(res, open(out_json, "w"), indent=1, default=str)
    keep = (["lot_id", "date", "fold", "strategy", "family", "symbol", "acct", "side", "entry_time", "exit_reason", "hold_min",
             "mins_from_open", "stop_pct", "split_fix", "n_label_bars", "mfe_missing", "mfe_r_j", "mfe_bar_r", "mfe_pct",
             "nw", "nw_j", "nw_bar", "nw_pct", "r", "r_gross", "r_dm", "setup_r_train_shrunk", "setup_nw_n_prior",
             "setup_nw_rate_prior", "setup_nw_rate_prior_bar", "setup_nw_rate_prior_pct", "fam_code",
             "p_nw", "p_geo", "p_known", "p_nogeo", "p_nw_bar", "p_nw_pct", "b_setup_nw", "b_rate", "b_rate_bar", "b_rate_pct",
             "rand", "r_hat", "mhat60", "move60_atr"] + [f"p_shuf_{i:02d}" for i in range(N_NULL)])
    P[keep].to_parquet(out_pq)
    print(json.dumps({k: res[k] for k in ["rows_oos", "rows_oos_scored_primary", "sessions_oos", "pass_bar", "verdict", "null_N1"]},
                     indent=1, default=str))


if __name__ == "__main__":
    main()
