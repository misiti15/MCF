"""ROUND 7 freeze: fit the registered configurations on the WHOLE of FIT (feature selection on FIT rows only, the
same rule as in the walk-forward folds) and the diagnostic group models; save out/models.pkl and out/configs.json.
Run before PREREG.md is committed; CHECK / T2 are not read. Educational only - not financial advice."""
import json
import pickle

import numpy as np

import common7 as K
from fit7_configs import CONFIGS, GROUP_MODELS


def fit_one(z, X, XC, yc, yr, g, day, cols_all, grp, sub, mon):
    from sklearn.linear_model import LogisticRegression, Ridge
    from sklearn.tree import DecisionTreeRegressor
    cols = np.arange(X.shape[1])
    if z.get("grp"):
        cols = np.flatnonzero(grp == z["grp"])
    if z.get("sub"):
        cols = np.flatnonzero(sub == z["sub"])
    sg = None
    if z.get("fixed"):
        cols = np.array([cols_all.index(f) for f in z["fixed"]])
    if z.get("fs"):
        TS = np.zeros(X.shape[1]); ST = np.zeros(X.shape[1], bool)
        for j in cols:
            si = K.daily_ic(X[:, j], yr, g, day); TS[j] = np.nan_to_num(K.tstat(si))
            pm = si.groupby(si.index.str[:7]).mean(); ST[j] = (np.sign(pm) == np.sign(TS[j])).mean() >= 0.75
        key = np.where(ST[cols], np.abs(TS[cols]), -1) if z.get("stable") else np.abs(TS[cols])
        cols = cols[np.argsort(-key)[:z["fs"]]]
        sg = np.sign(TS[cols])
    Xt = X[:, cols]
    if z.get("ctx"):
        Xt = np.c_[Xt, XC]
    y = yr if z.get("tgt") == "rank" else yc
    mu = np.nanmean(Xt, 0)
    if z["kind"] == "hgb":
        m = K.hgb().fit(Xt, y)
    elif z["kind"] == "ridge":
        m = Ridge(alpha=100.0).fit(np.where(np.isnan(Xt), mu, Xt), y)
    elif z["kind"] == "logit":
        m = LogisticRegression(C=0.1, max_iter=300).fit(np.where(np.isnan(Xt), mu, Xt), (yc > 0).astype(int))
    elif z["kind"] == "tree":
        m = DecisionTreeRegressor(max_depth=3, min_samples_leaf=5000, random_state=0).fit(np.where(np.isnan(Xt), mu, Xt), y)
    else:
        m = None
    return dict(z, features=[cols_all[j] for j in cols], signs=None if sg is None else sg.tolist(), mu=mu, model=m)


def sparse_oof(df, X, yc, yr, g, day):
    """walk-forward OOF of the fixed-feature sparse logistic (features fixed from the fold selections - a mild
    selection leak, disclosed), logged as one more FIT configuration."""
    from sklearn.linear_model import LogisticRegression
    from fit7_configs import SPARSE5
    j = [K.STOCK.index(f) for f in SPARSE5]
    s = np.full(len(df), np.nan)
    for tm, tr, te in K.folds(df):
        Xtr = X[tr][:, j]; mu = np.nanmean(Xtr, 0)
        m = LogisticRegression(C=0.1, max_iter=300).fit(np.where(np.isnan(Xtr), mu, Xtr), (yc[tr] > 0).astype(int))
        s[te] = m.decision_function(np.where(np.isnan(X[te][:, j]), mu, X[te][:, j]))
    te = np.flatnonzero(np.isfinite(s)); sub = df.iloc[te]
    ic = K.daily_ic(s[te], yr[te], g[te], day[te])
    T = K.books(sub, s[te], 10, "M", "05", 0.05, None); st = K.C4.dstats(T, sub.date.unique())
    r = dict(stage="sparse_oof", model="R7E_SPARSE5_logit", oof_ic=float(ic.mean()), oof_ic_t=K.tstat(ic),
             **{k: st.get(k) for k in ("n", "r", "t", "gross", "cost", "green_days", "green_weeks", "pos_months", "tpd")})
    print(r, flush=True)
    open(K.HERE / "out/configs_fit.jsonl", "a").write(json.dumps(r, default=float) + "\n")
    c = json.load(open(K.HERE / "out/fit_counts.json")); c["configs"] += 1; json.dump(c, open(K.HERE / "out/fit_counts.json", "w"))
    json.dump(r, open(K.HERE / "out/sparse_oof_fit.json", "w"), default=float)


def main():
    df = K.load("FIT")
    yc, yr, g = K.target(df)
    day = df.date.to_numpy(); mon = df.date.str[:7].to_numpy()
    X = K.featmat(df, K.STOCK); XC = K.featmat(df, K.CTX)
    grp = np.array([K.META[c] for c in K.STOCK])
    from fit7 import subfam
    sub = np.array([subfam(c) for c in K.STOCK])
    sparse_oof(df, X, yc, yr, g, day)
    M = {}
    for name, z in list(CONFIGS.items()) + list(GROUP_MODELS.items()):
        M[name] = fit_one(z, X, XC, yc, yr, g, day, K.STOCK, grp, sub, mon)
        print(name, M[name]["features"][:12], flush=True)
    pickle.dump(M, open(K.HERE / "out/models.pkl", "wb"))
    json.dump({k: {kk: vv for kk, vv in v.items() if kk not in ("model", "mu")} for k, v in M.items()},
              open(K.HERE / "out/configs.json", "w"), indent=1, default=float)
    for name in CONFIGS:
        m = M[name]["model"]
        if M[name]["kind"] in ("logit",):
            print(name, dict(zip(M[name]["features"], np.round(m.coef_[0], 3))), "intercept", round(float(m.intercept_[0]), 3))
        if M[name]["kind"] == "tree":
            from sklearn.tree import export_text
            print(export_text(m, feature_names=M[name]["features"] + (K.CTX if M[name].get("ctx") else [])))


if __name__ == "__main__":
    main()
