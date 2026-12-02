"""Round 5 meta-label gate: fit on FIT only (active setups), internal walk-forward on FIT, freeze models + thresholds.

Models (hyper-parameters fixed before any fit, never tuned):
  GBM  sklearn HistGradientBoostingRegressor on net R clipped to [-1.5, 3]; max_iter 300, learning_rate 0.04,
       max_leaf_nodes 15, min_samples_leaf 400, l2 1.0, random_state 5
  LR   median-impute + standardise + LogisticRegression(C=0.1) on net R > 0
Features: assemble.FEATS + side + tod (hours) + setup family one-hot (families seen in FIT; others -> 'other').
Walk-forward (information only): for each FIT month from 2025-04 to 2025-09, train on the earlier FIT months and score
that month; the out-of-fold scores give the FIT diagnostics in out/fit_wf.json.
Freeze: final models on all FIT; threshold = the 70th / 90th percentile of the final model's FIT scores (keep the top
30 % / 10 %). Written to out/models.pkl + out/thresholds.json.
    python model.py <r5 scratch>
Educational only - not financial advice."""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from assemble import FEATS  # noqa: E402
from mcf_feats import XFEATS  # noqa: E402
import stats5  # noqa: E402

KINDS = ("gbm", "lr", "gbmx", "lrx")   # x = with the MCF add-on features (mcf_feats.XFEATS)
WF_MONTHS = ["2025-04", "2025-05", "2025-06", "2025-07", "2025-08", "2025-09"]


class Gate:
    def __init__(self, kind, fams):
        self.kind, self.fams = kind, list(fams)
        self.feats = FEATS + (XFEATS if kind.endswith("x") else [])

    def X(self, df):
        x = df[self.feats].astype(float).copy()
        x["side"] = df.side.astype(float)
        x["tod_h"] = (df.tod // 100 + (df.tod % 100) / 60).astype(float)
        fam = df.family.where(df.family.isin(self.fams), "other")
        for f in self.fams + ["other"]:
            x["fam_" + f] = (fam == f).astype(float)
        return x.to_numpy(float)

    def fit(self, df):
        X = self.X(df)
        if self.kind.startswith("gbm"):
            self.m = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.04, max_leaf_nodes=15, min_samples_leaf=400,
                                                   l2_regularization=1.0, random_state=5)
            self.m.fit(X, np.clip(df.net.to_numpy(float), -1.5, 3))
        else:
            self.m = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(C=0.1, max_iter=2000))
            self.m.fit(X, (df.net.to_numpy(float) > 0).astype(int))
        return self

    def score(self, df):
        X = self.X(df)
        return self.m.predict(X) if self.kind.startswith("gbm") else self.m.predict_proba(X)[:, 1]


def main(S):
    A = pd.read_parquet(S / "all_x.parquet")
    F = A[(A.split == "FIT") & A.active].reset_index(drop=True)
    fams = sorted(F.family.value_counts()[lambda v: v >= 200].index)
    month = pd.to_datetime(F.date).dt.strftime("%Y-%m")
    out = {"n_fit": len(F), "days_fit": int(F.date.nunique()), "families": fams}
    base = stats5.summary(F[stats5.book(F, np.ones(len(F), bool))])
    out["fit_ungated_book"] = base
    for kind in KINDS:
        oof = np.full(len(F), np.nan)
        for m in WF_MONTHS:
            tr, te = (month < m).to_numpy(), (month == m).to_numpy()
            oof[te] = Gate(kind, fams).fit(F[tr]).score(F[te])
        ok = ~np.isnan(oof)
        Fo = F[ok].reset_index(drop=True); so = oof[ok]
        res = {"auc_oof": roc_auc_score(Fo.net > 0, so), "ungated": stats5.summary(Fo[stats5.book(Fo, np.ones(len(Fo), bool))])}
        q = pd.Series(so).groupby(pd.to_datetime(Fo.date).dt.strftime("%Y-%m").values)
        for keep in (0.30, 0.10):
            thr = np.quantile(so, 1 - keep)          # pooled OOF quantile (diagnostic only)
            k = so >= thr
            res[f"top{int(keep*100)}"] = stats5.summary(Fo[stats5.book(Fo, k)])
            res[f"top{int(keep*100)}_bal"] = stats5.summary(Fo[stats5.book(Fo, k, balanced=True)])
            res[f"top{int(keep*100)}_by_month_r"] = Fo[k].groupby(pd.to_datetime(Fo[k].date).dt.strftime("%Y-%m").values).net.mean().round(4).to_dict()
        # decile lift of oof score
        dec = pd.qcut(so, 10, labels=False, duplicates="drop")
        res["decile_net"] = Fo.net.groupby(dec).mean().round(4).tolist()
        out[kind] = res
    # freeze
    models, thr = {}, {}
    for kind in KINDS:
        g = Gate(kind, fams).fit(F)
        s = g.score(F)
        models[kind] = g
        thr[kind] = {"top30": float(np.quantile(s, 0.70)), "top10": float(np.quantile(s, 0.90))}
    pickle.dump(models, open(HERE / "out" / "models.pkl", "wb"))
    json.dump(thr, open(HERE / "out" / "thresholds.json", "w"), indent=1)
    json.dump(out, open(HERE / "out" / "fit_wf.json", "w"), indent=1, default=float)
    print(json.dumps({k: out[k] for k in ("n_fit", "days_fit")}, default=float))
    for kind in KINDS:
        o = out[kind]
        print(kind, "AUC", round(o["auc_oof"], 4), "deciles", o["decile_net"])
        for k in ("ungated", "top30", "top10", "top30_bal", "top10_bal"):
            s = o[k]
            print(f"  {k:10s} n {s['n']:6d} /day {s['per_day']:6.1f} r {s['r']:+.4f} t {s['t']:+.2f} gd {s['green_d']:.0%} gw {s['green_w']:.0%} "
                  f"pm {s['pos_m']:.0%} gross {s['gross']:+.4f} cost {s['cost']:.4f} up {s['up']:+.0f} dn {s['down']:+.0f} fl {s['flat']:+.0f} long {s['long_share']:.0%}")
        print("  top30 by month", o["top30_by_month_r"])
    print("thresholds", thr)


if __name__ == "__main__":
    import model  # so the pickled Gate class is model.Gate, loadable by score.py
    model.main(Path(sys.argv[1]))
