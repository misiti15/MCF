"""KM-02 Kestrel-M v2 - ANALYST B blind replication. Educational only - not financial advice.

Written from PREREG.md and ds_v2.parquet alone (v2_train.py / ANALYST_A.md / v2_results.json not read).
Source: Live lots (paper fills), LR8 costs in `r`, sessions 2026-10-06..2026-12-24 only. Research only.

Implements: M1 (full), M2 (GEO), M3 (GEO + NWFORM + fam_code), B1 (setup prior never-worked rate), B2 (base
rate), N1 (30 within-session label shuffles of M1), primary test P1, Brier, top-decile lift, R bridge V1/V2/V2b.
Fits counted: M1, M2, M3 = 3 model configurations (x 8 folds) + N1 30 refits; B1/B2 no fit.

usage: python replicate_b.py <ds_v2.parquet> <out.json> [n_null=30]
"""
import json
import sys

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import rankdata
from sklearn.ensemble import HistGradientBoostingClassifier

LAST = "2026-12-24"
GEO = ["stop_pct", "stop_atr", "spread_bps", "stop_cost_r", "tgt_r", "log_price", "mins_from_open", "side"]
STATE = ["gap_pct", "gap_atr", "atr_pct_prior", "log_adv", "ret5d_prior", "dist_vwap_atr", "from_open_atr",
         "range_pos", "range_so_far_atr", "or_pos", "rvol_so_far", "spy_vs_open", "spy_vs_0950",
         "day_lots_before", "setup_lots_today_before", "sym_lots_today_before"]
FORM = ["setup_n_prior", "setup_avg_prior", "setup_last10_prior", "setup_shrunk_prior", "fam_n_prior",
        "fam_avg_prior"]
NWFORM = ["setup_nw_n_prior", "setup_nw_rate_prior"]
HP = dict(learning_rate=0.05, max_iter=200, max_leaf_nodes=15, min_samples_leaf=200, l2_regularization=1.0,
          early_stopping=False, random_state=0)
SETS = {"M1": GEO + STATE + FORM + NWFORM + ["fam_code"], "M2": GEO, "M3": GEO + NWFORM + ["fam_code"]}
MIN_TRAIN, BLOCK, PURGE, SHRINK_NW, SHRINK_R = 20, 5, 1, 50.0, 150.0


def fit_predict(tr, te, cols, y):
    cat = [cols.index("fam_code")] if "fam_code" in cols else None
    m = HistGradientBoostingClassifier(categorical_features=cat, **HP).fit(tr[cols].to_numpy(float), y)
    return m.predict_proba(te[cols].to_numpy(float))[:, 1]


def auc(score, y):
    y = np.asarray(y, bool)
    n1, n0 = y.sum(), (~y).sum()
    rk = rankdata(score)  # mid-ranks for ties
    return (rk[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def day_t(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) < 2 or x.std(ddof=1) == 0:
        return float("nan")
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x))))


def tstats(x, side="greater"):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    t = day_t(x)
    p = float(stats.t.sf(t, len(x) - 1)) if side == "greater" else float(stats.t.cdf(t, len(x) - 1))
    return {"n": int(len(x)), "mean": float(x.mean()), "day_t": t, "p_one_sided": p}


def session_auc(P, col, label="nw"):
    out = {}
    for d, g in P.groupby("date"):
        g = g[g[label].notna()]
        y = g[label].to_numpy() == 1
        if len(g) >= 20 and y.sum() >= 5 and (~y).sum() >= 5:
            out[d] = auc(g[col].to_numpy(), y)
    return pd.Series(out)


def auc_block(P, col):
    a = session_auc(P, col)
    s = np.sort(a.to_numpy())
    g = P[P.nw.notna()]
    return {"sessions": int(len(a)), "mean_auc": float(a.mean()), "day_t": day_t(a - 0.5),
            "share_above_0.5": float((a > 0.5).mean()), "mean_wo_best1": float(s[:-1].mean()),
            "mean_wo_best2": float(s[:-2].mean()), "pooled_auc": float(auc(g[col].to_numpy(), g.nw == 1)),
            "min": float(a.min()), "max": float(a.max())}


def group_stats(g):
    """lots, sessions, avg R, avg R w/o best day, best-day share, w/o top 2 days, w/o worst day, day t."""
    by = g.groupby("date").r.agg(["sum", "count", "mean"]).sort_values("sum", ascending=False)
    tot, n = by["sum"].sum(), by["count"].sum()

    def wo(idx):
        k = by.drop(index=idx)
        return float(k["sum"].sum() / k["count"].sum())
    return {"lots": int(n), "sessions": int(len(by)), "avg_r": float(tot / n), "total_r": float(tot),
            "avg_r_wo_best_day": wo(by.index[:1]), "best_day": by.index[0],
            "best_day_share_of_total_r": float(by["sum"].iloc[0] / tot),
            "avg_r_wo_top2_days": wo(by.index[:2]), "avg_r_wo_worst_day": wo(by.index[-1:]),
            "day_t": day_t(by["mean"])}


def gap_block(v):
    v = pd.Series(v).dropna()
    out = tstats(v, "less")
    out["gap_wo_most_negative_session"] = float(v.drop(v.idxmin()).mean())
    out["gap_wo_most_extreme_session"] = float(v.drop((v - 0).abs().idxmax()).mean())
    out["share_sessions_negative"] = float((v < 0).mean())
    return out


def bridge(P, col):
    """flag = score >= the session's 0.9 quantile; sessions with >= 20 scored lots."""
    v1, v2, v2b, cov_f, cov_n = {}, {}, {}, 0, 0
    flags = pd.Series(False, index=P.index)
    for d, g in P.groupby("date"):
        g = g[g[col].notna()]
        if len(g) < 20:
            continue
        f = g[col] >= g[col].quantile(0.9)
        flags.loc[g.index] = f
        if f.sum() == 0 or (~f).sum() == 0:
            continue
        v1[d] = g.r[f].mean() - g.r[~f].mean()
        v2[d] = g.r_dm[f].mean() - g.r_dm[~f].mean()
        num = w = 0.0
        for _, c in g.assign(f=f).groupby("strategy"):
            nf = int(c.f.sum())
            if 0 < nf < len(c):
                num += nf * (c.r[c.f].mean() - c.r[~c.f].mean())
                w += nf
        cov_f += w
        cov_n += int(f.sum())
        if w > 0:
            v2b[d] = num / w
    sc = P[P[col].notna() & P.date.isin(list(v1))]
    fl = flags.loc[sc.index]
    return {"V1_pooled_gap": gap_block(v1), "V2_inside_setup_gap": gap_block(v2), "V2b_setup_mates_gap": gap_block(v2b),
            "V2b_flagged_covered_share": float(cov_f / cov_n), "flagged": group_stats(sc[fl]),
            "rest": group_stats(sc[~fl]), "flagged_nw_rate": float(sc.nw[fl].mean()),
            "rest_nw_rate": float(sc.nw[~fl].mean())}, pd.Series(v2)


def main():
    src, out = sys.argv[1], sys.argv[2]
    n_null = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    D = pd.read_parquet(src)
    D = D[D.date <= LAST].copy()  # date fence at load
    assert D.date.max() <= LAST and not ((D.date >= "2024-11-01") & (D.date <= "2025-02-28")).any()
    assert (D.primary_label == "nw_j").all()
    D = D.sort_values("entry_time").reset_index(drop=True)
    D["setup_nw_n_prior"] = D.setup_nw_n_prior_j.astype(float)
    days = sorted(D.date.unique())
    parts, folds, nullp = [], [], []
    for fi, s in enumerate(range(MIN_TRAIN + PURGE, len(days), BLOCK)):
        trd, ted = days[:s - PURGE], days[s:s + BLOCK]
        tr_all, te = D[D.date.isin(trd)].copy(), D[D.date.isin(ted)].copy()
        tr = tr_all[tr_all.nw.notna()].copy()
        p_train = float(tr.nw.mean())
        top = list(tr_all.family.value_counts().index[:40])  # top-40 families by training row count
        cmap = {f: i for i, f in enumerate(top)}
        for X in (tr, te):
            X["fam_code"] = X.family.map(cmap).fillna(len(top)).astype(float)
            X["setup_nw_rate_prior"] = (X.setup_nw_k_prior_j + SHRINK_NW * p_train) / (X.setup_nw_n_prior_j + SHRINK_NW)
        y = tr.nw.to_numpy().astype(int)
        for k, cols in SETS.items():
            te["p_" + k] = fit_predict(tr, te, cols, y)
        te["b_setup_nw"], te["b_rate"], te["fold"] = te.setup_nw_rate_prior, p_train, fi
        # setup-demeaned R from training rows only (all training lots: r exists for every lot)
        for tag, base in (("r_dm", tr_all), ("r_dm_lab", tr)):
            mu = float(base.r.mean())
            a = base.groupby("strategy").r.agg(["mean", "count"])
            sh = (a["count"] / (a["count"] + SHRINK_R)) * a["mean"] + (SHRINK_R / (a["count"] + SHRINK_R)) * mu
            te[tag] = te.r - te.strategy.map(sh).fillna(mu)
        # N1: label permuted within each training session
        npred = {}
        for i in range(n_null):
            rng = np.random.default_rng(1000 + i)
            ys = tr.groupby("date").nw.transform(lambda v: rng.permutation(v.to_numpy())).to_numpy().astype(int)
            npred[f"p_shuf_{i:02d}"] = fit_predict(tr, te, SETS["M1"], ys)
        nullp.append(pd.DataFrame(npred, index=te.index))
        parts.append(te)
        folds.append({"fold": fi, "train": [trd[0], trd[-1], len(trd)], "test": [ted[0], ted[-1], len(ted)],
                      "train_rows_labelled": int(len(tr)), "test_rows": int(len(te)),
                      "test_rows_labelled": int(te.nw.notna().sum()), "p_train": p_train})
        print("fold", folds[-1], flush=True)
    P = pd.concat(parts)
    NP = pd.concat(nullp) if n_null else None
    S = P[P.nw.notna()].copy()  # scored lots: primary label present
    res = {"label": "Live (paper fills), LR8 costs, 2026-10-06..2026-12-24; Educational only - not financial advice",
           "folds": folds, "oos": {"sessions": int(P.date.nunique()), "first": P.date.min(), "last": P.date.max(),
                                   "lots": int(len(P)), "scored_lots": int(len(S)), "nw_rate": float(S.nw.mean())},
           "configs": {"fits": 3, "null_refits": n_null, "baselines_no_fit": 2}}
    res["auc"] = {k: auc_block(S, c) for k, c in
                  (("M1", "p_M1"), ("M2", "p_M2"), ("M3", "p_M3"), ("B1", "b_setup_nw"))}
    A = {c: session_auc(S, c) for c in ("p_M1", "p_M2", "p_M3", "b_setup_nw")}
    res["paired"] = {n: tstats(A["p_M1"] - A[c]) for n, c in
                     (("M1-M2", "p_M2"), ("M1-B1", "b_setup_nw"), ("M1-M3", "p_M3"))}
    n = len(A["p_M1"])
    crit = float(stats.t.isf(0.025, n - 1))
    p2, p3 = res["paired"]["M1-M2"]["p_one_sided"], res["paired"]["M1-B1"]["p_one_sided"]
    lo, hi = sorted([p2, p3])
    holm = {"smaller": min(1.0, 2 * lo), "larger": min(1.0, max(2 * lo, hi))}
    leg1 = res["auc"]["M1"]["mean_auc"] > 0.5 and res["auc"]["M1"]["day_t"] >= 2.0
    leg2 = res["paired"]["M1-M2"]["mean"] > 0 and res["paired"]["M1-M2"]["day_t"] >= crit
    leg3 = res["paired"]["M1-B1"]["mean"] > 0 and res["paired"]["M1-B1"]["day_t"] >= crit
    res["P1"] = {"crit_t_legs_2_3": crit, "leg1": bool(leg1), "leg2": bool(leg2), "leg3": bool(leg3),
                 "holds": bool(leg1 and leg2 and leg3), "holm_p": holm}
    # Brier skill vs B2
    bs = lambda g, c: float(((g[c] - g.nw) ** 2).mean())
    per = S.groupby("date").apply(lambda g: 1 - bs(g, "p_M1") / bs(g, "b_rate"))
    res["brier"] = {"pooled_skill": 1 - bs(S, "p_M1") / bs(S, "b_rate"), "per_session": tstats(per)}
    # reliability deciles
    dec = pd.qcut(S.p_M1, 10, labels=False, duplicates="drop")
    res["reliability"] = [{"decile": int(k), "n": int(len(g)), "pred": float(g.p_M1.mean()), "real": float(g.nw.mean())}
                          for k, g in S.groupby(dec)]
    # top-decile lift
    ratio, diff = {}, {}
    for d, g in S.groupby("date"):
        if len(g) < 20:
            continue
        f = g.p_M1 >= g.p_M1.quantile(0.9)
        ratio[d], diff[d] = g.nw[f].mean() / g.nw.mean(), g.nw[f].mean() - g.nw.mean()
    res["top_decile_lift"] = {"ratio": tstats(pd.Series(ratio) - 1), "diff_points": tstats(pd.Series(diff))}
    res["top_decile_lift"]["ratio"]["mean_ratio"] = float(pd.Series(ratio).mean())
    # null
    if n_null:
        nm = np.array([session_auc(S.assign(_s=NP.loc[S.index, c]), "_s").mean() for c in NP.columns])
        m1 = res["auc"]["M1"]["mean_auc"]
        res["null_N1"] = {"refits": n_null, "mean": float(nm.mean()), "sd": float(nm.std(ddof=1)), "min": float(nm.min()),
                          "max": float(nm.max()), "M1_above_all": bool(m1 > nm.max()),
                          "M1_rank_from_top": int((nm >= m1).sum() + 1)}
    # bridge (scored lots = lots with the primary label, as "left out of training and scoring")
    res["bridge"], v2s = {}, {}
    for k, c in (("M1", "p_M1"), ("M2", "p_M2"), ("M3", "p_M3"), ("B1", "b_setup_nw")):
        res["bridge"][k], v2s[k] = bridge(S, c)
    res["bridge"]["V2_gap_M1_minus_M3"] = tstats(v2s["M1"] - v2s["M3"], "less")
    # sensitivities for ambiguous prereg points (decide nothing)
    alt, _ = bridge(S.assign(r_dm=S.r_dm_lab), "p_M1")
    allp, _ = bridge(P, "p_M1")
    res["bridge_sens"] = {"r_dm_from_labelled_training_rows_V2": alt["V2_inside_setup_gap"],
                          "all_OOS_lots_incl_missing_mfe": {k: allp[k] for k in ("V1_pooled_gap", "V2_inside_setup_gap",
                                                                                 "V2b_setup_mates_gap")}}
    b = res["bridge"]["M1"]
    v1, v2, v2b = b["V1_pooled_gap"], b["V2_inside_setup_gap"], b["V2b_setup_mates_gap"]
    bridge_ok = (v1["mean"] <= -0.10 and v1["day_t"] <= -2 and v1["gap_wo_most_negative_session"] < 0 and
                 v2["mean"] <= -0.05 and v2["day_t"] <= -2 and v2["gap_wo_most_negative_session"] < 0 and v2b["mean"] < 0)
    m3_ok = res["paired"]["M1-M3"]["day_t"] >= 2.0
    null_ok = res.get("null_N1", {}).get("M1_above_all")
    brier_ok = res["brier"]["pooled_skill"] > 0
    if res["P1"]["holds"]:
        verdict = "PASS" if (m3_ok and null_ok and bridge_ok and brier_ok) else "PROMISING"
    else:
        verdict = "FAIL (mechanical)" if leg1 else "FAIL"
    res["verdict"] = {"verdict": verdict, "beats_M3": bool(m3_ok), "above_all_null": null_ok,
                      "bridge_ok": bool(bridge_ok), "brier_ok": bool(brier_ok)}
    json.dump(res, open(out, "w"), indent=1, default=str)
    print(json.dumps({k: res[k] for k in ("oos", "auc", "paired", "P1", "brier", "top_decile_lift", "verdict")}, indent=1))
    print(json.dumps(res.get("null_N1"), indent=1))
    print(json.dumps(res["bridge"], indent=1))
    print(json.dumps(res["bridge_sens"], indent=1))


if __name__ == "__main__":
    main()
