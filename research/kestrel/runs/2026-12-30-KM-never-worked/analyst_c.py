"""KM-02 analyst C - STRUCTURE (descriptive, post-hoc, decides nothing).

    python research/kestrel/runs/2026-12-30-KM-never-worked/analyst_c.py <ds_v2.parquet> <oos_scores_v2.parquet> <out.json>

Source: Live lots (paper fills), R after LR8 costs, sessions 2026-10-06..2026-12-24 only (fence at load).
Every number this script prints is POST-HOC: nothing here was registered and nothing here changes the verdict.
The only fits are refits of the registered M1 (same features, settings, folds and seed as v2_train.py), needed
to permute feature groups on the out-of-sample blocks. No new model configuration is fitted.
Report only. Educational only - not financial advice.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
sys.path.insert(0, "research/kestrel/model")
import v2_train as v2  # noqa: E402
from train import BLOCK, MIN_TRAIN, PURGE, tstat  # noqa: E402

LAST = "2026-12-24"
ARENA = "2026-12-02"
GROUPS = {
    "geometry_cost": ["stop_pct", "stop_atr", "spread_bps", "stop_cost_r", "tgt_r", "log_price", "side"],
    "clock": ["mins_from_open"],
    "stock_state": ["gap_pct", "gap_atr", "atr_pct_prior", "log_adv", "ret5d_prior", "dist_vwap_atr", "from_open_atr",
                    "range_pos", "range_so_far_atr", "or_pos", "rvol_so_far"],
    "market_state": ["spy_vs_open", "spy_vs_0950"],
    "setup_form": ["setup_n_prior", "setup_avg_prior", "setup_last10_prior", "setup_shrunk_prior", "fam_n_prior",
                   "fam_avg_prior", "setup_nw_n_prior", "setup_nw_rate_prior", "fam_code"],
    "crowding": ["day_lots_before", "setup_lots_today_before", "sym_lots_today_before"],
}
assert sorted(sum(GROUPS.values(), [])) == sorted(v2.F_FULL)
N_PERM = 5
CELLS = []          # every post-hoc cell (one number or one row of numbers looked at) is logged here


def cell(section, name):
    CELLS.append((section, name))
    print("cell", section, name, file=sys.stderr, flush=True)


def rob(Q, y="r"):
    g = v2.group_robust(Q, y)
    return {k: g[k] for k in ["lots", "sessions", "total", "avg", "avg_wo_best_day", "best_day_share", "avg_wo_top2_days",
                              "avg_wo_worst_day", "day_t", "best_day"]}


def day_stat(s):
    s = pd.Series(s, dtype=float).dropna()
    return {"mean": float(s.mean()), "sd": float(s.std(ddof=1)) if len(s) > 1 else float("nan"), "min": float(s.min()),
            "max": float(s.max()), "t": tstat(s), "sessions": int(len(s))}


def class_size(Q):
    """never-worked class size in a set of labelled lots: pooled + per-session spread."""
    nw = Q[Q.nw == 1]
    ot = Q[Q.nw == 0]
    loss = Q.r.clip(upper=0)
    by = Q.groupby("date")
    d_share = by["nw"].mean()
    d_loss = Q[Q.nw == 1].assign(l=loss).groupby("date")["l"].sum() / Q.assign(l=loss).groupby("date")["l"].sum()
    d_gap = nw.groupby("date")["r"].mean() - ot.groupby("date")["r"].mean()
    return {"lots": int(len(Q)), "sessions": int(Q.date.nunique()), "nw_lots": int(len(nw)),
            "nw_share_of_lots": float(Q.nw.mean()), "nw_share_day": day_stat(d_share),
            "gross_loss_total": float(loss.sum()), "nw_gross_loss": float(loss[Q.nw == 1].sum()),
            "nw_share_of_gross_loss": float(loss[Q.nw == 1].sum() / loss.sum()), "nw_share_of_gross_loss_day": day_stat(d_loss),
            "net_r_total": float(Q.r.sum()), "nw_net_r": float(nw.r.sum()), "other_net_r": float(ot.r.sum()),
            "nw_net_over_total_net": float(nw.r.sum() / Q.r.sum()),
            "nw_win_share": float((nw.r > 0).mean()), "other_win_share": float((ot.r > 0).mean()),
            "nw_exit_reasons": nw.exit_reason.value_counts(normalize=True).round(4).head(5).to_dict(),
            "nw": rob(nw), "other": rob(ot), "all": rob(Q), "gap_nw_minus_other_day": day_stat(d_gap)}


def by_bucket(Q, key, keep=None):
    rows = []
    drate = Q.groupby("date")["nw"].mean()
    for k, g in Q.groupby(key, observed=True):
        if keep is not None and k not in keep:
            continue
        nw, ot = g[g.nw == 1], g[g.nw == 0]
        dr = g.groupby("date")["nw"].agg(["mean", "size"])
        dr = dr[dr["size"] >= 20]
        rel = (dr["mean"] - drate.reindex(dr.index))
        loss = g.r.clip(upper=0)
        rows.append({"bucket": str(k), "lots": int(len(g)), "sessions_20plus": int(len(dr)), "nw_rate": float(g.nw.mean()),
                     "nw_rate_day_mean": float(dr["mean"].mean()), "nw_rate_day_sd": float(dr["mean"].std(ddof=1)),
                     "rate_minus_session_mean": float(rel.mean()), "rate_minus_session_t": tstat(rel),
                     "nw_share_of_gross_loss": float(loss[g.nw == 1].sum() / loss.sum()) if loss.sum() else float("nan"),
                     "avg_r_all": float(g.r.mean()), "all_day_t": rob(g)["day_t"],
                     "avg_r_nw": float(nw.r.mean()), "avg_r_other": float(ot.r.mean()),
                     "other_wo_best_day": rob(ot)["avg_wo_best_day"], "other_wo_top2": rob(ot)["avg_wo_top2_days"],
                     "other_best_day_share": rob(ot)["best_day_share"], "other_day_t": rob(ot)["day_t"],
                     "nw_net_r": float(nw.r.sum()), "net_r": float(g.r.sum())})
        cell("1", f"{key}={k}")
    return rows


def auc_row(Q, col, ycol="nw"):
    s, a = v2.auc_sum(Q, col, ycol)
    return {"lots": s["n_lots"], "sessions": s["sessions"], "auc": s["auc_day_mean"], "day_t": s["day_t"],
            "wo_best": s["auc_mean_wo_best"] if s["sessions"] > 2 else float("nan"), "pooled": s["auc_pooled"]}, a


def strat_auc(P, col, strata, ycol="nw"):
    """per-session AUC using only pairs of lots that share a stratum (pair-weighted mean of the within-cell AUCs)."""
    out = {}
    for d, g in P.groupby("date"):
        num = den = 0.0
        for _, c in g.groupby(strata, observed=True):
            k = int(c[ycol].sum())
            n0 = len(c) - k
            if k >= 1 and n0 >= 1:
                num += v2.auc(c[ycol].to_numpy(), c[col].to_numpy()) * k * n0
                den += k * n0
        if den >= 100:
            out[d] = num / den
    return pd.Series(out, dtype=float)


def refit_m1(T):
    """the registered M1, refit fold by fold exactly as v2_train.walk_forward; returns test frames + models."""
    days = sorted(T.date.unique())
    out = []
    for s in range(MIN_TRAIN + PURGE, len(days), BLOCK):
        test_days, train_days = days[s:s + BLOCK], days[:s - PURGE]
        assert max(train_days) < min(test_days) and max(test_days) <= LAST
        tr, te = T[T.date.isin(train_days)].copy(), T[T.date.isin(test_days)].copy()
        tr["fam_code"], te["fam_code"] = v2.fam_codes(tr["family"], te["family"])
        p = float(tr["nw_j"].mean())
        trj, tej = v2.with_nwform(tr, "j", p), v2.with_nwform(te, "j", p)
        ok = trj["nw_j"].notna()
        m = v2.fit_clf(trj[ok], trj.loc[ok, "nw_j"], v2.F_FULL)
        tej["p_refit"] = m.predict_proba(tej[v2.F_FULL])[:, 1]
        out.append((tej, m))
    return out


def group_importance(folds):
    """permute one feature GROUP (rows shuffled jointly inside each session of the OOS block), re-score, per-session AUC."""
    base = pd.concat([te for te, _ in folds])
    base = base[base.nw_j.notna()]
    a0 = v2.day_auc(base.rename(columns={"nw_j": "y"}), "p_refit", "y")
    res = {}
    for gname, cols in GROUPS.items():
        drops = []
        for rep in range(N_PERM):
            rng = np.random.default_rng(7000 + rep)
            parts = []
            for te, m in folds:
                X = te[v2.F_FULL].copy()
                idx = np.arange(len(te))
                for _, ii in te.groupby("date").indices.items():
                    idx[ii] = rng.permutation(ii)
                X[cols] = te[cols].to_numpy()[idx]
                parts.append(pd.DataFrame({"date": te["date"].to_numpy(), "y": te["nw_j"].to_numpy(),
                                           "p": m.predict_proba(X)[:, 1]}))
            Q = pd.concat(parts).dropna()
            drops.append(a0 - v2.day_auc(Q, "p", "y"))
        d = pd.concat(drops, axis=1).mean(axis=1)          # per-session mean drop over the repeats
        res[gname] = {"features": len(cols), "auc_drop_mean": float(d.mean()), "day_t": tstat(d),
                      "sessions_drop_pos": float((d > 0).mean()), "auc_after": float((a0 - d).mean())}
        cell("2", f"group importance {gname}")
    return res, float(a0.mean())


def main():
    ds, oos, out_json = sys.argv[1:4]
    T = pd.read_parquet(ds)
    T = T[T.date <= LAST].reset_index(drop=True)                       # date fence at load
    P = pd.read_parquet(oos)
    P = P[P.date <= LAST].reset_index(drop=True)
    assert T.date.max() <= LAST and T.date.min() >= "2026-10-06" and P.date.max() <= LAST and len(T) == 47822
    res = {"label": "POST-HOC, descriptive; Live lots (paper fills), R after LR8 costs",
           "rule_change_context": "ARENA from session 2026-12-02; LR8 basis on every row"}
    T["nw"] = T["nw_j"]
    L = T[T.nw.notna()].copy()                                          # labelled lots, whole window
    L["tod"] = pd.cut(L.mins_from_open, [0, 30, 60, 120, 240, 400], labels=["20-30", "31-60", "61-120", "121-240", "241-360"])
    L["side_s"] = L.side.map({1: "long", -1: "short"})
    L["era"] = np.where(L.date >= ARENA, "from ARENA", "before ARENA")

    # ---------------------------------------------------------------- 1. class size
    S = P[P.nw.notna()].copy()
    res["q1"] = {"whole_window": class_size(L), "oos": class_size(S),
                 "first_labelled_session": L.date.min(), "unlabelled_lots": int(T.nw.isna().sum()),
                 "by_side": by_bucket(L, "side_s"), "by_tod": by_bucket(L, "tod"), "by_era": by_bucket(L, "era"),
                 "by_family": by_bucket(L, "family", keep=list(L.family.value_counts().index[:15]))}
    cell("1", "whole window class size"); cell("1", "oos class size")
    # threshold view of the same lots (label ingredient only): share of lots / losses under other MFE cut-offs
    res["q1"]["mfe_cuts"] = [{"cut": c, "share_lots": float((L.mfe_r_j < c).mean()),
                              "share_gross_loss": float(L.r.clip(upper=0)[L.mfe_r_j < c].sum() / L.r.clip(upper=0).sum()),
                              "avg_r": float(L.r[L.mfe_r_j < c].mean())} for c in (0.0, 0.15, 0.25, 0.5)]
    for c in (0.0, 0.25, 0.5):
        cell("1", f"mfe cut {c}")
    # setup concentration: how much of the class sits in how few setups
    st = L.groupby("strategy").agg(n=("nw", "size"), k=("nw", "sum"), r_nw=("r", lambda v: 0.0))
    st = st.sort_values("k", ascending=False)
    big = L.groupby("strategy").filter(lambda g: len(g) >= 100).groupby("strategy")["nw"].mean()
    res["q1"]["setups"] = {"setups": int(len(st)), "top10_share_of_nw_lots": float(st.k.iloc[:10].sum() / st.k.sum()),
                           "top10_share_of_all_lots": float(st.n.iloc[:10].sum() / st.n.sum()),
                           "rate_setups_100plus": {"n": int(len(big)), "p10": float(big.quantile(.1)), "median": float(big.median()),
                                                   "p90": float(big.quantile(.9))}}
    cell("1", "setup concentration")

    # ---------------------------------------------------------------- 2. where the skill sits
    q2 = {}
    S["side_s"] = S.side.map({1: "long", -1: "short"})
    S["era"] = np.where(S.date >= ARENA, "from ARENA (17 sessions)", "before ARENA (19 sessions)")
    fam_n = S.family.value_counts()
    rows = []
    for key, vals in [("family", list(fam_n[fam_n >= 500].index)), ("side_s", ["long", "short"]),
                      ("era", sorted(S.era.unique()))]:
        for v in vals:
            Q = S[S[key] == v]
            r1, a1 = auc_row(Q, "p_nw")
            r2, a2 = auc_row(Q, "p_geo")
            rb, ab = auc_row(Q, "b_setup_nw")
            d, db = v2.paired(a1, a2), v2.paired(a1, ab)
            rows.append({"split": key, "value": v, **r1, "nw_rate": float(Q.nw.mean()), "geo_auc": r2["auc"],
                         "m1_minus_geo": d["mean"], "m1_minus_geo_t": d["t"], "b1_auc": rb["auc"],
                         "m1_minus_b1": db["mean"], "m1_minus_b1_t": db["t"]})
            cell("2", f"{key}={v}")
    q2["splits"] = rows
    # between vs within setups: per-session AUC of the setup's session-mean score, and of the score minus that mean
    S["p_setup_mean"] = S.groupby(["date", "strategy"])["p_nw"].transform("mean")
    S["p_within"] = S["p_nw"] - S["p_setup_mean"]
    q2["between_setups"] = auc_row(S, "p_setup_mean")[0]
    q2["within_setups_score"] = auc_row(S, "p_within")[0]
    wa = strat_auc(S, "p_nw", ["strategy"])
    wg = strat_auc(S, "p_geo", ["strategy"])
    q2["same_setup_pairs_only"] = {"m1": day_stat(wa - 0.5) | {"auc": float(wa.mean())},
                                   "geo": day_stat(wg - 0.5) | {"auc": float(wg.mean())},
                                   "m1_minus_geo": v2.paired(wa, wg)}
    for n in ("between setups", "within-setup score", "same-setup pairs m1", "same-setup pairs geo"):
        cell("2", n)
    folds = refit_m1(T)
    chk = pd.concat([te[["lot_id", "p_refit"]] for te, _ in folds]).merge(P[["lot_id", "p_nw"]], on="lot_id")
    q2["refit_max_abs_diff_vs_registered"] = float((chk.p_refit - chk.p_nw).abs().max())
    assert len(chk) == len(P) and q2["refit_max_abs_diff_vs_registered"] < 1e-9, q2["refit_max_abs_diff_vs_registered"]
    q2["group_importance"], q2["group_importance_base_auc"] = group_importance(folds)
    res["q2"] = q2

    # ---------------------------------------------------------------- 3. mechanics or foresight
    q3 = {}
    X = S.merge(T[["lot_id", "stop_atr", "spread_bps", "stop_cost_r", "tgt_r"]], on="lot_id", how="left")
    X = X.dropna(subset=["stop_atr", "spread_bps"]).copy()
    X["q_stop"] = pd.qcut(X.stop_atr, 5, labels=False, duplicates="drop") + 1
    X["q_spread"] = pd.qcut(X.spread_bps, 5, labels=False, duplicates="drop") + 1
    q3["quintile_edges"] = {"stop_atr": [float(v) for v in X.stop_atr.quantile([.2, .4, .6, .8])],
                            "spread_bps": [float(v) for v in X.spread_bps.quantile([.2, .4, .6, .8])]}
    sa = {}
    for col in ("p_nw", "p_geo", "p_nogeo", "b_setup_nw"):
        a = strat_auc(X, col, ["q_stop", "q_spread"])
        sa[col] = a
        q3[f"strat25_{col}"] = {"auc": float(a.mean()), **day_stat(a - 0.5)}
        cell("3", f"25-cell stratified AUC {col}")
    q3["strat25_m1_minus_geo"] = v2.paired(sa["p_nw"], sa["p_geo"])
    q3["strat25_m1_minus_nogeo"] = v2.paired(sa["p_nw"], sa["p_nogeo"])
    q3["unstratified_same_lots"] = auc_row(X, "p_nw")[0]
    for key in ("q_stop", "q_spread"):                                  # one-way strata, per-session AUC inside each quintile
        rr = []
        for q, g in X.groupby(key):
            r1, a1 = auc_row(g, "p_nw")
            r2, a2 = auc_row(g, "p_geo")
            rr.append({"quintile": int(q), **r1, "nw_rate": float(g.nw.mean()), "avg_r": float(g.r.mean()),
                       "geo_auc": r2["auc"], "m1_minus_geo_t": v2.paired(a1, a2)["t"]})
            cell("3", f"{key}={q}")
        q3[f"by_{key}"] = rr
    grid = []                                                           # the 25 cells: pooled within-cell, session-demeaned
    for (a, b), g in X.groupby(["q_stop", "q_spread"]):
        da = v2.day_auc(g, "p_nw", "nw")
        grid.append({"q_stop": int(a), "q_spread": int(b), "lots": int(len(g)), "nw_rate": float(g.nw.mean()),
                     "pooled_auc": float(v2.auc(g.nw.to_numpy(), g.p_nw.to_numpy())),
                     "day_auc": float(da.mean()) if len(da) else float("nan"), "day_t": tstat(da - 0.5), "sessions": int(len(da))})
        cell("3", f"cell {a}x{b}")
    q3["grid25"] = grid
    q3["grid25_cells_day_auc_above_0.5"] = int(sum(1 for c in grid if c["day_auc"] > 0.5))
    q3["grid25_cells_t_ge_2"] = int(sum(1 for c in grid if np.isfinite(c["day_t"]) and c["day_t"] >= 2))
    # bar-rebuilt label (5-minute bars that START at or after the fill): no entry-minute prints before the fill
    B = P.copy()
    bl = {}
    for col in ("p_nw", "p_geo", "p_nogeo", "p_nw_bar", "b_setup_nw"):
        bl[col], _a = auc_row(B, col, "nw_bar")
        bl[col + "_a"] = _a
        cell("3", f"bar label AUC {col}")
    q3["bar_label"] = {k: v for k, v in bl.items() if not k.endswith("_a")}
    q3["bar_label_m1_minus_geo"] = v2.paired(bl["p_nw_a"], bl["p_geo_a"])
    q3["bar_label_rate"] = float(B.nw_bar.mean())
    XB = P.merge(T[["lot_id", "stop_atr", "spread_bps"]], on="lot_id").dropna(subset=["stop_atr", "spread_bps"]).copy()
    XB["q_stop"] = pd.qcut(XB.stop_atr, 5, labels=False, duplicates="drop")
    XB["q_spread"] = pd.qcut(XB.spread_bps, 5, labels=False, duplicates="drop")
    ab = strat_auc(XB, "p_nw", ["q_stop", "q_spread"], "nw_bar")
    q3["bar_label_strat25_m1"] = {"auc": float(ab.mean()), **day_stat(ab - 0.5)}
    cell("3", "bar label 25-cell stratified")
    # label disagreement: journal never-worked but the bars after the fill show >= 0.15R, and the reverse
    J = P[P.nw_j.notna()]
    q3["label_agreement"] = {"both": int(((J.nw_j == 1) & (J.nw_bar == 1)).sum()), "j_only": int(((J.nw_j == 1) & (J.nw_bar == 0)).sum()),
                             "bar_only": int(((J.nw_j == 0) & (J.nw_bar == 1)).sum()),
                             "neither": int(((J.nw_j == 0) & (J.nw_bar == 0)).sum())}
    cell("3", "label agreement")
    # flagged lots against their own setup-mates in the same session
    S["f"] = v2.flag_top(S, "p_nw")
    Q = S.dropna(subset=["f"]).copy()
    mate = Q[Q.f == 0].groupby(["date", "strategy"])["r"].agg(["mean", "size"]).rename(columns={"mean": "mate_r", "size": "mate_n"})
    Q = Q.join(mate, on=["date", "strategy"])
    Q["r_sm"] = Q["r"] - Q["mate_r"]                                     # flagged lot's R minus its unflagged setup-mates' mean
    ssum = Q.groupby(["date", "strategy"])["r"].transform("sum")
    scnt = Q.groupby(["date", "strategy"])["r"].transform("size")
    Q["r_sd"] = Q["r"] - ssum / scnt                                     # R minus the setup's own session mean (all lots)
    F = Q[Q.f == 1]
    Fm = F[F.mate_n.notna()]
    q3["setup_mates"] = {
        "flagged": int(len(F)), "flagged_with_mates": int(len(Fm)), "covered": float(len(Fm) / len(F)),
        "flagged_raw_r": rob(F), "flagged_with_mates_raw_r": rob(Fm), "mates_mean_r_lot_weighted": float(Fm.mate_r.mean()),
        "flagged_minus_mates": rob(Fm, "r_sm"), "flagged_minus_setup_session_mean": rob(F, "r_sd"),
        "flagged_minus_mates_day_gap": day_stat(Fm.groupby("date")["r_sm"].mean()),
        "nw_rate_flagged": float(Fm.nw.mean()),
        "nw_rate_mates_lot_weighted": float(Fm.join(Q[Q.f == 0].groupby(["date", "strategy"])["nw"].mean().rename("mate_nw"),
                                                    on=["date", "strategy"]).mate_nw.mean())}
    for e, g in Fm.groupby(np.where(Fm.date >= ARENA, "from_arena", "before_arena")):
        q3["setup_mates"][f"flagged_minus_mates_{e}"] = rob(g, "r_sm")
        cell("3", f"setup-mates {e}")
    cell("3", "setup-mates gap"); cell("3", "setup-session demeaned"); cell("3", "nw rate flagged vs mates")
    # what the flagged lots are: R split by the realised label (uses the future)
    q3["flag_anatomy"] = {n: {"lots": int(len(g)), "avg_r": float(g.r.mean()), "win": float((g.r > 0).mean())}
                          for n, g in [("flagged_nw", F[F.nw == 1]), ("flagged_worked", F[F.nw == 0]),
                                       ("rest_nw", Q[(Q.f == 0) & (Q.nw == 1)]), ("rest_worked", Q[(Q.f == 0) & (Q.nw == 0)])]}
    Fg = F.merge(T[["lot_id", "stop_atr", "stop_cost_r", "spread_bps"]], on="lot_id")
    Rg = Q[Q.f == 0].merge(T[["lot_id", "stop_atr", "stop_cost_r", "spread_bps"]], on="lot_id")
    q3["flag_geometry"] = {"flagged_median_stop_pct": float(F.stop_pct.median()), "rest_median_stop_pct": float(Q[Q.f == 0].stop_pct.median()),
                           "flagged_median_stop_atr": float(Fg.stop_atr.median()), "rest_median_stop_atr": float(Rg.stop_atr.median()),
                           "flagged_median_spread_bps": float(Fg.spread_bps.median()), "rest_median_spread_bps": float(Rg.spread_bps.median()),
                           "flagged_median_mins": float(F.mins_from_open.median()), "rest_median_mins": float(Q[Q.f == 0].mins_from_open.median())}
    cell("3", "flag anatomy"); cell("3", "flag geometry")
    res["q3"] = q3

    # ---------------------------------------------------------------- 4. the ceiling (uses the future)
    q4 = {}
    for name, D in [("whole_window", L), ("oos", S)]:
        keep = D[D.nw == 0]
        q4[name] = {"all": rob(D), "kept_if_perfect": rob(keep), "dropped_r": float(D[D.nw == 1].r.sum()),
                    "lots_dropped_share": float((D.nw == 1).mean()),
                    "kept_avg_minus_all_avg": float(keep.r.mean() - D.r.mean()),
                    "kept_green_days": v2.group_robust(keep)["green_days"]}
        cell("4", f"ceiling {name}")
    kept = Q[Q.f == 0]
    allq = Q
    perfect_gain_total = -float(allq[allq.nw == 1].r.sum())
    model_gain_total = -float(F.r.sum())
    q4["model_top_decile"] = {
        "lots_dropped": int(len(F)), "share_of_lots_dropped": float(len(F) / len(allq)),
        "nw_lots_caught": int((F.nw == 1).sum()), "share_of_nw_lots_caught": float((F.nw == 1).sum() / (allq.nw == 1).sum()),
        "precision": float(F.nw.mean()),
        "r_removed_total": float(F.r.sum()), "r_removed_nw_part": float(F[F.nw == 1].r.sum()),
        "r_removed_worked_part": float(F[F.nw == 0].r.sum()),
        "kept": rob(kept), "all": rob(allq),
        "kept_avg_minus_all_avg": float(kept.r.mean() - allq.r.mean()),
        "perfect_kept_avg_minus_all_avg": float(allq[allq.nw == 0].r.mean() - allq.r.mean()),
        "capture_of_avg_r_gain": float((kept.r.mean() - allq.r.mean()) / (allq[allq.nw == 0].r.mean() - allq.r.mean())),
        "perfect_total_r_gain": perfect_gain_total, "model_total_r_gain": model_gain_total,
        "capture_of_total_r_gain": model_gain_total / perfect_gain_total,
        "random_tenth_expected_total_r_gain": -float(allq.r.sum()) * len(F) / len(allq),
        "day_gain_per_lot": day_stat(kept.groupby("date")["r"].mean() - allq.groupby("date")["r"].mean())}
    # perfect knowledge limited to the same number of lots per session (a tenth, drawn from the never-worked lots)
    rng = np.random.default_rng(4)
    pk = []
    for d, g in allq.groupby("date"):
        k = int((g.f == 1).sum())
        nwi = g.index[g.nw == 1].to_numpy()
        drop = rng.choice(nwi, size=min(k, len(nwi)), replace=False)
        pk.append(g.drop(index=drop))
    pk = pd.concat(pk)
    q4["perfect_same_size_tenth"] = {"kept": rob(pk), "kept_avg_minus_all_avg": float(pk.r.mean() - allq.r.mean()),
                                     "total_r_gain": float(pk.r.sum() - allq.r.sum())}
    q4["model_top_decile"]["capture_of_same_size_perfect_total"] = model_gain_total / q4["perfect_same_size_tenth"]["total_r_gain"]
    # the same reading for the comparison scores already in the parquet (no fit)
    for col in ("p_geo", "p_known", "b_setup_nw"):
        f = v2.flag_top(S, col)
        k = S[f == 0]
        q4[f"top_decile_{col}"] = {"kept_avg": float(k.r.mean()), "kept_avg_minus_all_avg": float(k.r.mean() - S[f.notna()].r.mean()),
                                   "share_of_nw_lots_caught": float(S[f == 1].nw.sum() / S[f.notna()].nw.sum())}
        cell("4", f"top decile {col}")
    cell("4", "model top decile capture"); cell("4", "perfect same-size tenth")
    res["q4"] = q4

    res["posthoc_cells"] = {"total": len(CELLS), "by_section": pd.Series([c[0] for c in CELLS]).value_counts().sort_index().to_dict(),
                            "new_model_configurations": 0,
                            "refits": "registered M1 refit on its 8 folds (identical scores, checked) for the group permutation; "
                                      f"{len(GROUPS)} groups x {N_PERM} permutations"}
    json.dump(res, open(out_json, "w"), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
