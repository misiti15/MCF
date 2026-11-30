"""TURNS_1130 stage 1: FIT only (PREREG.md). Fixes each indicator's orientation and quintile cuts, reports FIT
statistics, selects and freezes the combination models (logistic + depth-3 tree). CHECK / T2 rows are dropped before
anything is computed. Usage (repo root): python research/turns_1130/score_fit.py BUILD_DIR
Educational only - not financial advice."""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text

sys.path.insert(0, "research/turns_1130")
import common as C  # noqa: E402

W = Path(sys.argv[1]); HERE = Path("research/turns_1130")


def load_fit():
    I = pd.read_parquet(W / "intraday.parquet"); D = pd.read_parquet(W / "daily.parquet")
    C.no_locked(I.date.unique()); C.no_locked(D.date.unique())
    I["per"] = I.date.map(C.period); D["per"] = D.date.map(C.period)
    I = I[I.per == "FIT"].copy(); D = D[D.per == "FIT"].copy()
    return I, D


def lt_net(E, clock):
    m = 0.5 * E.atr if clock == "I" else 1.0 * E.atr
    return E.ltR - C.livel(E.ent, m, E.y3)


def fit_models(E, feats, clock, dirn, frozen, lines):
    X = E[feats].astype(float).replace([np.inf, -np.inf], np.nan); y = E.y.to_numpy(); grp = E.date.to_numpy()
    gkf = GroupKFold(n_splits=5)

    def cv_auc(cols):
        s = np.zeros(len(y))
        for tr, te in gkf.split(X, y, grp):
            mdl = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(C=1.0, max_iter=500))
            mdl.fit(X.iloc[tr][cols], y[tr]); s[te] = mdl.predict_proba(X.iloc[te][cols])[:, 1]
        return C.auc(y, s)
    sel, best = [], 0.5
    while len(sel) < 6:
        sc = {f: cv_auc(sel + [f]) for f in feats if f not in sel}
        f, a = max(sc.items(), key=lambda kv: kv[1])
        if a - best < 0.001:
            break
        sel.append(f); best = a
    lr = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(C=1.0, max_iter=500))
    lr.fit(X[sel], y)
    tr = make_pipeline(SimpleImputer(strategy="median"),
                       DecisionTreeClassifier(max_depth=3, min_samples_leaf=max(50, int(0.02 * len(y))), random_state=0))
    tr.fit(X[sel], y)
    p_lr = lr.predict_proba(X[sel])[:, 1]; p_tr = tr.predict_proba(X[sel])[:, 1]
    key = f"{clock}_{dirn}"
    frozen["models"][key] = dict(features=sel, cv_auc_fit=best, thr_lr=float(np.quantile(p_lr, 0.8)),
                                 thr_tr=float(np.quantile(p_tr, 0.8)),
                                 coef=dict(zip(sel, lr[-1].coef_[0].round(4).tolist())))
    pickle.dump({"lr": lr, "tree": tr}, open(HERE / f"model_{key}.pkl", "wb"))
    lines.append(f"\nMODEL {key}: forward-selected {sel}  CV AUC (FIT, by day) {best:.4f}")
    lines.append(f"  logistic coef (standardised): {frozen['models'][key]['coef']}")
    lines.append("  tree:\n" + export_text(tr[-1], feature_names=sel, decimals=3))


def main():
    I, D = load_fit()
    I0 = I[I.k == 0].copy()
    frozen = {"orient": {}, "cuts": {}, "models": {}}
    lines = ["TURNS_1130 stage 1 (FIT only). Educational only - not financial advice.", ""]
    for clock, E0, feats in (("I", I0, C.FEAT_I), ("D", D, C.FEAT_D)):
        E0 = E0.copy(); E0["lt_net"] = lt_net(E0, clock)
        for dirn in ("DOWN", "UP"):
            E = E0[E0.dirn == dirn]
            base = E.y.mean()
            cst = (E.ltR - E.lt_net).mean()
            lines.append(f"== clock {clock} {dirn}: FIT events {len(E)}, days {E.date.nunique()}, turn rate {base:.3f}, "
                         f"3-way stop/target/neither {(E.y3 == 1).mean():.3f}/{(E.y3 == 2).mean():.3f}/{(E.y3 == 0).mean():.3f}, "
                         f"LT gross {E.ltR.mean():+.3f} net {E.lt_net.mean():+.3f} (cost {cst:.3f}R, break-even hit about {(1 + cst) / 2:.3f})")
            lines.append(f"{'feature':13s} {'orient':>6s} {'AUC':>6s} {'t':>7s} {'top-q rate':>10s} {'lift':>7s} {'top-q LT net':>12s} {'mono':>5s}")
            for f in feats:
                x = E[f].astype(float).replace([np.inf, -np.inf], np.nan); ok = x.notna()
                xs, ys, ds = x[ok].to_numpy(), E.y[ok].to_numpy(), E.date[ok].to_numpy()
                rho = pd.Series(xs).rank().corr(pd.Series(ys).astype(float))
                sg = 1.0 if rho >= 0 else -1.0
                key = f"{clock}|{dirn}|{f}"
                frozen["orient"][key] = sg
                t, _ = C.clustered_rank_t(sg * xs, ys, ds)
                if f in C.BINARY:
                    cuts = [0.5]
                else:
                    cuts = np.unique(np.quantile(sg * xs, [0.2, 0.4, 0.6, 0.8])).tolist()
                frozen["cuts"][key] = cuts
                b = np.searchsorted(cuts, sg * xs, side="right")
                rates = pd.Series(ys).groupby(b).mean()
                top = b == len(cuts)
                mono = pd.Series(rates.index).corr(pd.Series(rates.values), method="spearman") if len(rates) > 2 else np.nan
                lines.append(f"{f:13s} {int(sg):+6d} {C.auc(ys, sg * xs):6.3f} {t:7.2f} {ys[top].mean():10.3f} "
                             f"{ys[top].mean() - base:+7.3f} {E.lt_net[ok][top].mean():+12.3f} {mono:5.2f}")
            fit_models(E, feats, clock, dirn, frozen, lines)
            lines.append("")
    json.dump(frozen, open(HERE / "fit_frozen.json", "w"), indent=1)
    open(HERE / "fit_out.txt", "w").write("\n".join(lines) + "\n\nEducational only - not financial advice.\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
