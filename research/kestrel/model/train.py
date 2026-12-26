"""Kestrel-M v0: walk-forward training and scoring (pre-registered in PLAN.md).

    python research/kestrel/model/train.py <dataset.parquet> <out.json>

Live source only (2-year source is v1). Report only. Educational only - not financial advice.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor

sys.path.insert(0, "research/kestrel/model")
from build_dataset import FEATURES  # noqa: E402

FORM = ["setup_n_prior", "setup_avg_prior", "setup_last10_prior", "setup_shrunk_prior", "fam_n_prior", "fam_avg_prior"]
HP = dict(learning_rate=0.05, max_iter=200, max_leaf_nodes=15, min_samples_leaf=200, l2_regularization=1.0,
          early_stopping=False, random_state=0)
MIN_TRAIN, BLOCK, PURGE = 20, 5, 1


def tstat(x):
    x = np.asarray([v for v in x if np.isfinite(v)], float)
    if len(x) < 3 or x.std(ddof=1) == 0:
        return float("nan")
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x))))


def prep(T):
    T = T.copy()
    top = T["family"].value_counts().index[:40]
    fam = T["family"].where(T["family"].isin(top), "other")
    cats = sorted(fam.unique())
    T["fam_code"] = fam.map({c: i for i, c in enumerate(cats)}).astype(int)
    return T


def walk_forward(T):
    days = sorted(T.date.unique())
    preds = []
    for s in range(MIN_TRAIN + PURGE, len(days), BLOCK):
        test_days = days[s:s + BLOCK]
        train_days = days[:s - PURGE]
        tr, te = T[T.date.isin(train_days)], T[T.date.isin(test_days)].copy()
        feats = FEATURES + ["fam_code"]
        cat = [feats.index("fam_code")]
        ytr = tr["r"].clip(-3, 3)
        reg = HistGradientBoostingRegressor(categorical_features=cat, **HP).fit(tr[feats], ytr)
        clf = HistGradientBoostingClassifier(categorical_features=cat, **HP).fit(tr[feats], (tr["r"] > 0).astype(int))
        f2 = [f for f in feats if f not in FORM]
        abl = HistGradientBoostingRegressor(categorical_features=[f2.index("fam_code")], **HP).fit(tr[f2], ytr)
        te["r_hat"] = reg.predict(te[feats])
        te["p_win"] = clf.predict_proba(te[feats])[:, 1]
        te["r_hat_noform"] = abl.predict(te[f2])
        te["base_rate"] = float((tr["r"] > 0).mean())
        gm = float(tr["r"].mean())
        te["b_setup_avg"] = te["setup_avg_prior"].fillna(gm)
        te["b_shrunk"] = te["setup_shrunk_prior"]
        te["fold"] = s
        preds.append(te)
        print("fold", test_days[0], "train", len(tr), "test", len(te), flush=True)
    return pd.concat(preds, ignore_index=True)


def per_day_spearman(P, col):
    out = {}
    for d, g in P.groupby("date"):
        if len(g) >= 20 and g[col].nunique() > 1:
            out[d] = spearmanr(g[col], g["r"]).correlation
    return pd.Series(out)


def decile_gap(P, col):
    rows = []
    for d, g in P.groupby("date"):
        if len(g) < 20:
            continue
        thr = g[col].quantile(0.9)
        top = g[g[col] >= thr]
        rest = g[g[col] < thr]
        if len(top) and len(rest):
            rows.append((d, top.r.mean(), rest.r.mean(), top.r.sum(), len(top)))
    G = pd.DataFrame(rows, columns=["date", "top", "rest", "top_sum", "top_n"])
    G["gap"] = G["top"] - G["rest"]
    best = G.loc[G["top_sum"].idxmax(), "date"] if len(G) else None
    wo = G[G.date != best]
    top_total = G.top_sum.sum()
    top_lots = G.top_n.sum()
    wo_lots = wo.top_n.sum()
    return {
        "sessions": int(len(G)), "gap_mean": float(G.gap.mean()), "gap_t": tstat(G.gap),
        "gap_wo_best": float(wo.gap.mean()), "top_avg_r": float(top_total / top_lots),
        "top_avg_r_wo_best": float(wo.top_sum.sum() / wo_lots) if wo_lots else float("nan"),
        "top_best_share": float(G.top_sum.max() / top_total) if top_total > 0 else float("nan"),
        "top_total_r": float(top_total), "rest_avg_r": float(G.rest.mean()), "best_session": best,
    }


def score(P, col):
    sp = per_day_spearman(P, col)
    pooled = spearmanr(P[col], P["r"]).correlation
    return {"pooled_spearman": float(pooled), "day_spearman_mean": float(sp.mean()), "day_spearman_t": tstat(sp),
            "days_pos": float((sp > 0).mean()), **decile_gap(P, col)}, sp


def calib(P):
    y = (P["r"] > 0).astype(float)
    brier = float(((P["p_win"] - y) ** 2).mean())
    brier0 = float(((P["base_rate"] - y) ** 2).mean())
    P = P.copy()
    P["dec"] = pd.qcut(P["p_win"].rank(method="first"), 10, labels=False)
    rel = P.groupby("dec").agg(p=("p_win", "mean"), hit=("r", lambda s: float((s > 0).mean())),
                               avg_r=("r", "mean"), n=("r", "size")).round(4)
    P["dr"] = pd.qcut(P["r_hat"].rank(method="first"), 10, labels=False)
    relr = P.groupby("dr").agg(pred=("r_hat", "mean"), real=("r", "mean"), n=("r", "size")).round(4)
    daily = P.groupby("date").apply(lambda g: float(((g.base_rate - (g.r > 0)) ** 2).mean()
                                                    - ((g.p_win - (g.r > 0)) ** 2).mean()), include_groups=False)
    return {"brier": brier, "brier_base": brier0, "brier_skill": float(1 - brier / brier0),
            "brier_gain_day_t": tstat(daily), "reliability_pwin": rel.reset_index().to_dict("records"),
            "reliability_rhat": relr.reset_index().to_dict("records")}


def main():
    T = prep(pd.read_parquet(sys.argv[1]))
    P = walk_forward(T)
    res, sps = {}, {}
    for col in ["r_hat", "p_win", "r_hat_noform", "b_setup_avg", "b_shrunk"]:
        res[col], sps[col] = score(P, col)
    rng = np.random.default_rng(0)
    rand = []
    for k in range(20):
        P["rand"] = rng.random(len(P))
        rand.append(score(P, "rand")[0])
    res["random"] = {k: [float(np.nanmin([r[k] for r in rand])), float(np.nanmax([r[k] for r in rand]))]
                     for k in ["pooled_spearman", "day_spearman_mean", "gap_mean", "top_avg_r"]}
    paired = {b: tstat((sps["r_hat"] - sps[b]).dropna()) for b in ["b_setup_avg", "b_shrunk"]}
    paired_mean = {b: float((sps["r_hat"] - sps[b]).mean()) for b in ["b_setup_avg", "b_shrunk"]}
    cal = calib(P)
    m = res["r_hat"]
    bar = {
        "1_spearman_t>=2": bool(m["day_spearman_mean"] > 0 and m["day_spearman_t"] >= 2),
        "2_gap>=0.10_t>=2_wo_best>0": bool(m["gap_mean"] >= 0.10 and m["gap_t"] >= 2 and m["gap_wo_best"] > 0),
        "3_beats_baselines_t>=1.5": bool(all(paired[b] >= 1.5 for b in paired)),
        "4_brier_skill>0": bool(cal["brier_skill"] > 0),
        "5_top_best_share<0.5": bool(m["top_total_r"] > 0 and m["top_best_share"] < 0.5),
    }
    out = {"source": "Live (10 journals incl. Graveyard, run 1, LR8 R after costs, identical signals once)",
           "rows_total": int(len(T)), "rows_oos": int(len(P)), "sessions_total": int(T.date.nunique()),
           "sessions_oos": int(P.date.nunique()), "oos_first": P.date.min(), "oos_last": P.date.max(),
           "oos_avg_r": float(P.r.mean()), "configs": 6, "metrics": res, "paired_vs_baselines_t": paired,
           "paired_vs_baselines_mean": paired_mean, "calibration": cal, "ship_bar": bar,
           "ship": bool(all(bar.values()))}
    json.dump(out, open(sys.argv[2], "w"), indent=1, default=str)
    P[["date", "strategy", "symbol", "side", "r", "r_hat", "p_win", "b_shrunk"]].to_parquet(
        sys.argv[2].replace(".json", "_oos.parquet"))
    print(json.dumps({k: out[k] for k in ["rows_oos", "sessions_oos", "ship_bar", "ship", "paired_vs_baselines_t"]},
                     indent=1))
    for k, v in res.items():
        print(k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in v.items()})
    print("brier_skill", cal["brier_skill"], "t", cal["brier_gain_day_t"])


if __name__ == "__main__":
    main()
