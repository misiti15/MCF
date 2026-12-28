"""Kestrel-M v1 "predict the move, not R": the registered main run (KM-01).

    python research/kestrel/model/v1_train.py <v1.parquet> <out.json> <oos.parquet>

Pre-registration: research/kestrel/runs/2026-12-28-KM-move-target/PREREG.md (commit 6a5593e). Only the registered
configurations are run (6 fits + 5 baselines); no tuning. Source: Live lots (paper fills) + cached 5-minute bars;
labels are returns measured on bars, not a simulator. Walk-forward and metric helpers are imported from v0 train.py
(untouched). Report only. Educational only - not financial advice.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor

sys.path.insert(0, "research/kestrel/model")
from build_dataset import FEATURES  # noqa: E402
from train import BLOCK, FORM, HP, MIN_TRAIN, PURGE, decile_gap, per_day_spearman, prep, tstat  # noqa: E402

FEATS = FEATURES + ["fam_code"]
F2 = [f for f in FEATS if f not in FORM]
CLIP = {"move30_atr": 2.0, "move60_atr": 2.0, "move60_r": 3.0, "r": 3.0}
MODELS = {"mhat30": "move30_atr", "mhat60": "move60_atr", "mhat60r": "move60_r", "r_hat": "r"}
EARLY_CLOSE = ["2026-11-27", "2026-12-24"]


def fit(tr, feats, y):
    ok = y.notna()
    return HistGradientBoostingRegressor(categorical_features=[feats.index("fam_code")], **HP).fit(tr.loc[ok, feats], y[ok])


def setup_prior_move(T, h):
    """B1: mean move_h (ATR) of the same setup's lots whose label window end min(t0+h, C) is strictly before t0."""
    t0 = T["entry_time"].dt.tz_convert("UTC").dt.tz_localize(None).astype("datetime64[ns]").astype("int64").to_numpy()
    c = T["session_close"].dt.tz_convert("UTC").dt.tz_localize(None).astype("datetime64[ns]").astype("int64").to_numpy()
    wend = np.minimum(t0 + h * 60 * 10**9, c)
    y = T[f"move{h}_atr"].to_numpy()
    out = np.full(len(T), np.nan)
    for _, idx in T.groupby("strategy").indices.items():
        d = idx[np.isfinite(y[idx])]
        o = np.argsort(wend[d], kind="stable")
        w, cs = wend[d][o], np.cumsum(y[d][o])
        k = np.searchsorted(w, t0[idx], side="left")
        has = k > 0
        out[idx[has]] = cs[k[has] - 1] / k[has]
    return out


def walk_forward(T):
    days = sorted(T.date.unique())
    preds, models = [], {}
    for s in range(MIN_TRAIN + PURGE, len(days), BLOCK):
        test_days, train_days = days[s:s + BLOCK], days[:s - PURGE]
        assert max(train_days) < min(test_days)
        tr, te = T[T.date.isin(train_days)], T[T.date.isin(test_days)].copy()
        fm = {}
        for col, tgt in MODELS.items():
            fm[col] = fit(tr, FEATS, tr[tgt].clip(-CLIP[tgt], CLIP[tgt]))
            te[col] = fm[col].predict(te[FEATS])
        y60 = tr["move60_atr"].clip(-2, 2)
        fm["mhat60_noform"] = fit(tr, F2, y60)
        te["mhat60_noform"] = fm["mhat60_noform"].predict(te[F2])
        rng = np.random.default_rng(0)
        ysh = y60.groupby(tr["date"]).transform(lambda v: rng.permutation(v.to_numpy()))
        fm["mhat60_shuf"] = fit(tr, FEATS, ysh)
        te["mhat60_shuf"] = fm["mhat60_shuf"].predict(te[FEATS])
        for h in (30, 60):
            te[f"b_setup_move{h}"] = te[f"b1_raw{h}"].fillna(float(tr[f"move{h}_atr"].mean()))
        te["b_setup_avg"] = te["setup_avg_prior"].fillna(float(tr["r"].mean()))
        te["b_shrunk"] = te["setup_shrunk_prior"]
        te["fold"] = s
        preds.append(te)
        models[s] = fm
        print("fold", test_days[0], "..", test_days[-1], "train", len(tr), "test", len(te), flush=True)
    return pd.concat(preds, ignore_index=True), models


def sc(P, col, y):
    """v0 metrics with the target column as a parameter (v0 helpers read column 'r')."""
    Q = P[[col, y, "date"]].dropna().rename(columns={y: "__y"}).rename(columns={col: "__s"})
    Q = Q.rename(columns={"__y": "r"})
    sp = per_day_spearman(Q, "__s")
    n = int(sp.notna().sum())
    t = tstat(sp)
    g = decile_gap(Q, "__s")
    g = {("top_avg_y" if k == "top_avg_r" else "top_avg_y_wo_best" if k == "top_avg_r_wo_best" else
          "top_total_y" if k == "top_total_r" else "rest_avg_y" if k == "rest_avg_r" else k): v for k, v in g.items()}
    return {"n_lots": int(len(Q)), "pooled_spearman": float(spearmanr(Q["__s"], Q["r"]).correlation),
            "day_spearman_mean": float(sp.mean()), "day_spearman_t": t, "spearman_sessions": n,
            "p_one_sided": float(stats.t.sf(t, n - 1)) if np.isfinite(t) else float("nan"),
            "days_pos": float((sp > 0).mean()), **g}, sp


def top_decile_days(P, col, y="r"):
    rows = []
    for d, g in P.dropna(subset=[col, y]).groupby("date"):
        if len(g) < 20:
            continue
        top = g[g[col] >= g[col].quantile(0.9)]
        rest = g[g[col] < g[col].quantile(0.9)]
        if len(top) and len(rest):
            rows.append((d, len(top), top[y].sum(), top[y].mean(), rest[y].mean()))
    return pd.DataFrame(rows, columns=["date", "n", "sum", "mean", "rest"])


def top_robust(G):
    """Top-decile record: avg, w/o best day, best-day share, day-clustered t, w/o top 2 days (best = largest day sum)."""
    o = G.sort_values("sum", ascending=False)
    tot, n = G["sum"].sum(), G["n"].sum()
    return {"lots": int(n), "sessions": int(len(G)), "total": float(tot), "avg": float(tot / n),
            "avg_wo_best_day": float(o["sum"].iloc[1:].sum() / o["n"].iloc[1:].sum()),
            "avg_wo_top2_days": float(o["sum"].iloc[2:].sum() / o["n"].iloc[2:].sum()),
            "best_day": o["date"].iloc[0], "best_day_share": float(o["sum"].iloc[0] / tot) if tot > 0 else float("nan"),
            "day_t": tstat(G["mean"]), "green_days": float((G["sum"] > 0).mean())}


def pooled_desc(P, y):
    Q = P.dropna(subset=[y])
    D = Q.groupby("date")[y].agg(["sum", "size", "mean"]).sort_values("sum", ascending=False)
    tot, n = D["sum"].sum(), D["size"].sum()
    return {"lots": int(n), "active_days": int(len(D)), "mean": float(tot / n), "day_t": tstat(D["mean"]),
            "mean_wo_best_day": float(D["sum"].iloc[1:].sum() / D["size"].iloc[1:].sum()) if len(D) > 1 else float("nan"),
            "mean_wo_top2_days": float(D["sum"].iloc[2:].sum() / D["size"].iloc[2:].sum()) if len(D) > 2 else float("nan"),
            "best_day_share": float(D["sum"].iloc[0] / tot) if tot > 0 else float("nan")}


def calib(P, col, ys):
    Q = P.dropna(subset=[col] + ys).copy()
    Q["dec"] = pd.qcut(Q[col].rank(method="first"), 10, labels=False)
    agg = {"pred": (col, "mean"), "n": (col, "size"), **{f"real_{y}": (y, "mean") for y in ys}}
    out = Q.groupby("dec").agg(**agg).reset_index()
    # within-session deciles (rank inside the session, then pooled) - removes the day effect
    Q["dec_s"] = (Q.groupby("date")[col].rank(pct=True, method="first") * 10).clip(upper=9.999).astype(int)
    out2 = Q.groupby("dec_s").agg(**agg).reset_index()
    return {"pooled_deciles": out.round(5).to_dict("records"), "within_session_deciles": out2.round(5).to_dict("records")}


def paired(a, b):
    d = (a - b).dropna()
    return {"mean": float(d.mean()), "t": tstat(d), "sessions": int(len(d))}


def p1_on(P):
    m, _ = sc(P, "mhat60", "move60_atr")
    return {k: m[k] for k in ["n_lots", "spearman_sessions", "day_spearman_mean", "day_spearman_t", "days_pos", "pooled_spearman"]}


def bridge1_on(P):
    m, _ = sc(P, "mhat60", "r")
    return {k: m[k] for k in ["n_lots", "spearman_sessions", "day_spearman_mean", "day_spearman_t", "gap_mean", "gap_t",
                              "gap_wo_best", "top_avg_y"]}


def main():
    src, out_json, out_pq = sys.argv[1:4]
    T = prep(pd.read_parquet(src))
    assert T.date.max() <= "2026-12-24" and len(T) == 47822
    assert (T.feat_bar_end <= T.entry_time).all() and (T.entry_time < T.first_label_bar_end).all()
    assert (T.label_bar_end60 <= T.session_close).all()
    for h in (30, 60):
        T[f"b1_raw{h}"] = setup_prior_move(T, h)
    P, models = walk_forward(T)
    res = {"source": "Live lots (10 journals incl. Graveyard as data, run 1, paper fills, identical signals once) + cached "
                     "Alpaca SIP 5-minute bars; r = LR8 R after costs; move labels = returns measured on bars, not a simulator",
           "prereg": "research/kestrel/runs/2026-12-28-KM-move-target/PREREG.md @ 6a5593e",
           "rows_total": int(len(T)), "rows_oos": int(len(P)), "sessions_total": int(T.date.nunique()),
           "sessions_oos": int(P.date.nunique()), "oos_first": P.date.min(), "oos_last": P.date.max(),
           "folds": int(P.fold.nunique()), "oos_avg_r": float(P.r.mean()), "configs": 11,
           "configs_note": "6 model fits (M1-M6) + 5 baselines (B1-B5; B2 = 20 random seeds as a range)",
           "target_nan_oos": {y: int(P[y].isna().sum()) for y in ["move30_atr", "move60_atr", "move60_r", "move60_atr_adj"]},
           "split_fix_oos": int(P.split_fix.sum()),
           "b1_no_prior_lot_oos": {h: int(P[f"b1_raw{h}"].isna().sum()) for h in (30, 60)}}

    # ---- move tests: every config / baseline vs each move target ----
    rng = np.random.default_rng(0)
    R = np.column_stack([rng.random(len(P)) for _ in range(20)])
    move, sps = {}, {}
    targets = {"move60_atr": ["mhat60", "mhat60_noform", "mhat60_shuf", "b_setup_move60", "r_hat", "b_setup_avg", "b_shrunk",
                              "mhat30", "mhat60r"],
               "move30_atr": ["mhat30", "b_setup_move30", "r_hat", "mhat60"],
               "move60_r": ["mhat60r", "b_setup_move60", "r_hat", "mhat60"],
               "move60_atr_adj": ["mhat60", "mhat60_shuf", "b_setup_move60", "r_hat"],
               "r": ["mhat60", "mhat30", "mhat60r", "r_hat", "mhat60_noform", "mhat60_shuf", "b_setup_move60",
                     "b_setup_avg", "b_shrunk"]}
    for y, cols in targets.items():
        move[y] = {}
        for c in cols:
            move[y][c], sps[(c, y)] = sc(P, c, y)
        rr = []
        for k in range(20):
            P["rand"] = R[:, k]
            rr.append(sc(P, "rand", y)[0])
        move[y]["rand_range"] = {k: [float(np.nanmin([r[k] for r in rr])), float(np.nanmax([r[k] for r in rr]))]
                                 for k in ["pooled_spearman", "day_spearman_mean", "day_spearman_t", "gap_mean", "top_avg_y"]}
    P["rand"] = R[:, 0]
    res["scores_vs_target"] = move

    # ---- M4 reproduction of v0 ----
    m4 = move["r"]["r_hat"]
    res["m4_reproduces_v0"] = {"day_spearman_mean": m4["day_spearman_mean"], "v0": 0.015310395890108226,
                               "ok": bool(abs(m4["day_spearman_mean"] - 0.0153) <= 0.005)}

    # ---- confirmatory family, Bonferroni for P1 + Holm ----
    fam = {"P1": move["move60_atr"]["mhat60"], "P2": move["move30_atr"]["mhat30"], "P3": move["move60_r"]["mhat60r"]}
    n1 = fam["P1"]["spearman_sessions"]
    order = sorted(fam, key=lambda k: fam[k]["p_one_sided"])
    holm, alive = {}, True
    for i, k in enumerate(order):
        a = 0.05 / (3 - i)
        ok = alive and fam[k]["p_one_sided"] <= a
        alive = ok
        holm[k] = {"rank": i + 1, "p_one_sided": fam[k]["p_one_sided"], "alpha": a,
                   "t": fam[k]["day_spearman_t"], "t_needed": float(stats.t.isf(a, fam[k]["spearman_sessions"] - 1)),
                   "mean_spearman": fam[k]["day_spearman_mean"], "reject": bool(ok)}
    p1_t_needed = float(stats.t.isf(0.05 / 3, n1 - 1))
    p1 = bool(fam["P1"]["day_spearman_mean"] > 0 and fam["P1"]["p_one_sided"] <= 0.05 / 3)
    res["confirmatory"] = {"P1_bonferroni": {"mean_spearman": fam["P1"]["day_spearman_mean"], "t": fam["P1"]["day_spearman_t"],
                                             "sessions": n1, "p_one_sided": fam["P1"]["p_one_sided"], "alpha": 0.05 / 3,
                                             "t_needed": p1_t_needed, "pass": p1}, "holm": holm}
    r1m = move["move60_atr_adj"]["mhat60"]
    r1 = bool(r1m["day_spearman_mean"] > 0 and r1m["day_spearman_t"] >= 2.0)
    res["R1"] = {"mean_spearman": r1m["day_spearman_mean"], "t": r1m["day_spearman_t"], "hold": r1}

    # ---- bridge to realised LR8 R ----
    bridge = {}
    for c in ["mhat60", "mhat30", "mhat60r", "r_hat", "mhat60_noform", "mhat60_shuf", "b_setup_move60", "b_setup_avg", "b_shrunk"]:
        m = move["r"][c]
        bridge[c] = {"day_spearman_mean": m["day_spearman_mean"], "day_spearman_t": m["day_spearman_t"], "days_pos": m["days_pos"],
                     "pooled_spearman": m["pooled_spearman"], "gap_mean": m["gap_mean"], "gap_t": m["gap_t"],
                     "gap_wo_best": m["gap_wo_best"], "rest_avg_r": m["rest_avg_y"],
                     "top_decile": top_robust(top_decile_days(P, c)),
                     "paired_vs_r_hat": paired(sps[(c, "r")], sps[("r_hat", "r")]),
                     "paired_vs_b_setup_avg": paired(sps[(c, "r")], sps[("b_setup_avg", "r")]),
                     "paired_vs_b_shrunk": paired(sps[(c, "r")], sps[("b_shrunk", "r")])}
    rr = []
    for k in range(20):
        P["rand"] = R[:, k]
        rr.append(top_robust(top_decile_days(P, "rand")))
    bridge["rand_range"] = {k: [float(min(r[k] for r in rr)), float(max(r[k] for r in rr))] for k in ["avg", "avg_wo_best_day", "day_t"]}
    res["bridge"] = bridge
    b = bridge["mhat60"]
    bar = {"1_spearman_vs_r>0_t>=2": bool(b["day_spearman_mean"] > 0 and b["day_spearman_t"] >= 2.0),
           "2_gap>=0.10R_t>=2_wo_best>0": bool(b["gap_mean"] >= 0.10 and b["gap_t"] >= 2.0 and b["gap_wo_best"] > 0),
           "3_beats_B4_and_B5_paired_t>=1.5": bool(b["paired_vs_b_setup_avg"]["mean"] > 0 and b["paired_vs_b_setup_avg"]["t"] >= 1.5
                                                    and b["paired_vs_b_shrunk"]["mean"] > 0 and b["paired_vs_b_shrunk"]["t"] >= 1.5),
           "5_top_total_R>0_best_share<50%": bool(b["top_decile"]["total"] > 0 and b["top_decile"]["best_day_share"] < 0.5),
           "6_paired_vs_r_hat>0_t>=1.5": bool(b["paired_vs_r_hat"]["mean"] > 0 and b["paired_vs_r_hat"]["t"] >= 1.5)}
    res["bridge_bar"] = bar
    res["verdict"] = ("PASS (report signal)" if p1 and r1 and all(bar.values()) else "PROMISING" if p1 and r1
                      else "FAIL (market drift only)" if p1 else "FAIL")

    # ---- calibration (predicted -> realised) ----
    res["calibration"] = {"mhat60": calib(P, "mhat60", ["move60_atr", "move60_r", "r", "r_gross"]),
                          "mhat30": calib(P, "mhat30", ["move30_atr", "r"]),
                          "mhat60r": calib(P, "mhat60r", ["move60_r", "r"]),
                          "r_hat": calib(P, "r_hat", ["r", "move60_atr"])}
    res["prediction_spread"] = {c: {"sd_pred": float(P[c].std()), "sd_real": float(P[t].std()),
                                    "pooled_pearson": float(P[[c, t]].dropna().corr().iloc[0, 1])}
                                for c, t in MODELS.items()}

    # ---- gap decomposition (registered: only if P1 passes) ----
    if p1:
        Q = P.dropna(subset=["mhat60", "move60_r"])
        dec = {}
        for y in ["move60_r", "r_gross", "r"]:
            G = top_decile_days(Q, "mhat60", y)
            gap = G["mean"] - G["rest"]
            dec[y] = {"top": float(G["mean"].mean()), "rest": float(G["rest"].mean()), "gap": float(gap.mean()), "gap_t": tstat(gap)}
        dec["geometry_(a)-(b)"] = dec["move60_r"]["gap"] - dec["r_gross"]["gap"]
        dec["costs_(b)-(c)"] = dec["r_gross"]["gap"] - dec["r"]["gap"]
        Q = Q.assign(top=Q.groupby("date")["mhat60"].transform(lambda v: v >= v.quantile(0.9)))
        dec["exit_mix"] = {str(k): v.round(4).to_dict() for k, v in Q.groupby("top")["exit_reason"].value_counts(normalize=True).groupby(level=0)}
        dec["median_hold_min"] = {str(k): float(v) for k, v in Q.groupby("top")["hold_min"].median().items()}
        res["gap_decomposition"] = dec
    else:
        res["gap_decomposition"] = "not run: registered only if P1 passes"

    # ---- descriptive (no config, no verdict) ----
    desc = {y: pooled_desc(P, y) for y in ["move30_atr", "move60_atr", "move60_r", "move60_atr_adj", "r", "r_gross"]}
    famd = {}
    for f, g in sorted(P.groupby("family"), key=lambda kv: kv[0]):
        if g.date.nunique() >= 15 and len(g) >= 30:
            famd[f] = {y: pooled_desc(g, y) for y in ["move30_atr", "move60_atr", "move60_r", "r"]}
    res["descriptive"] = {"pooled_oos": desc, "by_family_alphabetical": famd}

    # ---- skeptic checks pre-listed in PREREG section 9 (reported; none can upgrade a verdict) ----
    sk = {}
    base = fam["P1"]["day_spearman_mean"]
    rngp = np.random.default_rng(0)
    perm = {}
    for f in FEATS:
        Q = P.copy()
        Q[f] = Q.groupby("date")[f].transform(lambda v: rngp.permutation(v.to_numpy()))
        for s, fm in models.items():
            m = Q.fold == s
            Q.loc[m, "mhat60"] = fm["mhat60"].predict(Q.loc[m, FEATS])
        v = p1_on(Q)["day_spearman_mean"]
        perm[f] = {"p1_mean": v, "drop": base - v}
    sk["1_permutation_audit"] = {"base": base, "max_drop_feature": max(perm, key=lambda k: perm[k]["drop"]),
                                 "features_drop>0.03": [k for k, v in perm.items() if v["drop"] > 0.03], "by_feature": perm}
    miss = {}
    for f in ["tgt_r", "stop_cost_r", "setup_avg_prior", "setup_last10_prior", "fam_avg_prior"]:
        Q = P.dropna(subset=["move60_atr"]).assign(mis=P[f].isna())
        D = Q.groupby(["date", "mis"])[["move60_atr", "r"]].mean().unstack("mis").dropna()
        miss[f] = {"missing_share_oos": float(Q.mis.mean()), "sessions_with_both": int(len(D)),
                   **{f"{y}_{'missing' if k else 'present'}": float(D[(y, k)].mean()) for y in ["move60_atr", "r"] for k in (True, False)
                      if (y, k) in D},
                   **{f"{y}_diff_t": tstat(D[(y, True)] - D[(y, False)]) for y in ["move60_atr", "r"] if (y, True) in D and len(D) > 2}}
    sk["1_missingness_audit"] = miss
    rr60 = move["move60_atr"]["rand_range"]["day_spearman_mean"]
    v = move["move60_atr"]["mhat60_shuf"]["day_spearman_mean"]
    sk["1_null_fit_M6"] = {"mean_spearman": v, "rand_range": rr60, "inside": bool(rr60[0] <= v <= rr60[1])}
    sk["2_overlap_asserts"] = "feature bar end <= t0 < first label bar end; label bar end <= session close; max train day < min test day (purge 1): asserted"
    Q = P.dropna(subset=["mhat60", "move60_atr"])
    C = Q.groupby(["date", "symbol", "side"], as_index=False)[["mhat60", "move60_atr"]].mean()
    Fz = Q.sort_values("entry_time").groupby(["date", "symbol", "side"], as_index=False).first()
    sk["3_overlapping_lots"] = {"a_collapsed_symbol_day_side": p1_on(C), "b_first_lot_per_symbol_day_side": p1_on(Fz)}
    G = top_decile_days(P, "mhat60", "move60_atr")[["date"]]
    Q = P.assign(top=P.groupby("date")["mhat60"].transform(lambda v: v >= v.quantile(0.9)))
    ls = Q[Q.top].groupby("date")["side"].apply(lambda v: float((v > 0).mean()))
    al = Q.groupby("date")["side"].apply(lambda v: float((v > 0).mean()))
    sk["4_confound"] = {"R1": res["R1"], "longs_only": p1_on(P[P.side > 0]), "shorts_only": p1_on(P[P.side < 0]),
                        "top_decile_long_share_mean": float(ls.mean()), "all_lots_long_share_mean": float(al.mean()),
                        "top_decile_long_share_by_session": ls.round(3).to_dict(),
                        "note": "SPY open-to-close per session is not in the dataset; see spy_ret60 correlation below",
                        "corr_session_long_share_top_vs_mean_spy_ret60": float(np.corrcoef(
                            ls.reindex(al.index), P.groupby("date")["spy_ret60"].mean().reindex(al.index))[0, 1])}
    Q = P.assign(abs_move=P.move60_atr.abs(), abs_mhat=P.mhat60.abs())
    a1, _ = sc(Q, "mhat60", "abs_move")
    a2, _ = sc(Q, "abs_mhat", "abs_move")
    sk["5_size_only"] = {"mhat60_vs_abs_move": {k: a1[k] for k in ["day_spearman_mean", "day_spearman_t"]},
                         "abs_mhat60_vs_abs_move": {k: a2[k] for k in ["day_spearman_mean", "day_spearman_t"]}}
    et = P.entry_time.dt.hour
    subs = {"a_drop_entries_from_15:00": P[et < 15], "b_drop_trunc_60": P[P.trunc_60 != 1],
            "c_drop_early_close_sessions": P[~P.date.isin(EARLY_CLOSE)], "d_drop_stale_60": P[P.stale_60 != 1],
            "x_drop_split_fix_lots (post-registration sensitivity)": P[P.split_fix != 1]}
    sk["6_late_truncation"] = {k: {"P1": p1_on(v), "bridge": bridge1_on(v)} for k, v in subs.items()}
    Q = P.assign(move60_atr=P.move60_atr_raw)
    sk["6x_literal_prereg_target_no_basis_repair (scoring only; training target also literal is NOT run)"] = p1_on(Q)
    sk["7_rule_change_split"] = {k: {"P1": p1_on(v), "bridge_item1": bridge1_on(v)} for k, v in
                                 {"before_2026-12-02": P[P.date < "2026-12-02"], "from_2026-12-02_ARENA": P[P.date >= "2026-12-02"]}.items()}
    sk["8_graveyard_dropped_from_scoring"] = {"P1": p1_on(P[P.acct != "graveyard"]), "bridge": bridge1_on(P[P.acct != "graveyard"])}
    sk["9_horizon_agreement"] = {"M1_mhat30_vs_move30": {k: fam["P2"][k] for k in ["day_spearman_mean", "day_spearman_t"]},
                                 "M2_mhat60_vs_move60": {k: fam["P1"][k] for k in ["day_spearman_mean", "day_spearman_t"]},
                                 "mhat30_vs_move60": {k: move["move60_atr"]["mhat30"][k] for k in ["day_spearman_mean", "day_spearman_t"]},
                                 "mhat60_vs_move30": {k: move["move30_atr"]["mhat60"][k] for k in ["day_spearman_mean", "day_spearman_t"]},
                                 "pooled_corr_mhat30_mhat60": float(P[["mhat30", "mhat60"]].corr(method="spearman").iloc[0, 1])}
    res["skeptic"] = sk

    json.dump(res, open(out_json, "w"), indent=1, default=str)
    keep = ["date", "fold", "strategy", "family", "symbol", "acct", "side", "entry_time", "exit_reason", "hold_min", "r", "r_gross",
            "move30_atr", "move60_atr", "move30_r", "move60_r", "move30_atr_adj", "move60_atr_adj", "move30_atr_raw",
            "move60_atr_raw", "move60_r_raw", "trunc_30", "trunc_60", "stale_30", "stale_60", "split_fix", "spy_ret30", "spy_ret60",
            "mhat30", "mhat60", "mhat60r", "r_hat", "mhat60_noform", "mhat60_shuf", "b_setup_move30", "b_setup_move60",
            "b_setup_avg", "b_shrunk", "rand"]
    P[keep].to_parquet(out_pq)
    print(json.dumps({k: res[k] for k in ["rows_oos", "sessions_oos", "m4_reproduces_v0", "confirmatory", "R1", "bridge_bar", "verdict"]},
                     indent=1, default=str))


if __name__ == "__main__":
    main()
