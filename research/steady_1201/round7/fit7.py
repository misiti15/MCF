"""ROUND 7 FIT research (FIT = 2024-10 + 2025-03..09 only; CHECK / T2 never read here).
A  single-feature cross-sectional Spearman IC of every stock-level feature on FIT (daily mean, t, sign per month).
B  walk-forward inside FIT (5 folds: test month 2025-05..09, train = every earlier FIT month): model zoo with feature
   selection INSIDE each fold's training rows only; out-of-fold (OOF) score IC and OOF balanced books (round-4 book,
   passive entry, LIVE-P cost, 0.05R cost gate, hold to ~15:55, 1.0 x ATR stop).
C  OOF IC by feature group (HGB trained on one group at a time: LIB / XA / MCF and MCF sub-families).
D  sparse 3-10 feature rules (fold-stable selection, logistic / small tree).
Every configuration and every feature-selection evaluation is counted in out/configs_fit.jsonl / out/fit_counts.json.
Educational only - not financial advice."""
import json
import sys
import time

import numpy as np
import pandas as pd

import common7 as K

OUT = K.HERE / "out"
LOG = None
N = {"configs": 0, "fs_trials": 0}


def log(**kw):
    N["configs"] += 1
    LOG.write(json.dumps(kw, default=float) + "\n"); LOG.flush()


def subfam(c):
    if c.startswith(("hu_", "mcf_hunch")):
        return "hunch"
    if c.startswith("tu_"):
        return "turns"
    if c.startswith("ss_"):
        return "setups"
    if c.startswith(("mcf_c20", "mcf_top30")):
        return "c20/top30"
    if c.startswith("mcf_k6"):
        return "k6"
    if c.startswith(("mcf_cmp", "mcf_gate1")):
        return "compass x beta"
    return c.split("_")[0]


def bstats(df, s, idx, K_=10, times=None):
    sub = df.iloc[idx]
    T = K.books(sub, s[idx] if len(s) == len(df) else s, K_, times=times)
    st = K.C4.dstats(T, sub.date.unique())
    return {k: st.get(k) for k in ("n", "r", "t", "gross", "cost", "green_days", "green_weeks", "pos_months", "tpd", "best_share", "r_L", "r_S", "up", "down", "flat")}


def main():
    global LOG
    LOG = open(OUT / "configs_fit.jsonl", "w")
    t0 = time.time()
    df = K.load("FIT")
    yc, yr, g = K.target(df)
    day = df.date.to_numpy()
    X = K.featmat(df, K.STOCK); XC = K.featmat(df, K.CTX)
    print("loaded", X.shape, XC.shape, time.time() - t0, flush=True)
    grp = np.array([K.META[c] for c in K.STOCK])
    sub = np.array([subfam(c) for c in K.STOCK])
    # ---------------- A: single-feature IC
    mon = df.date.str[:7].to_numpy()
    rows = []
    for j, c in enumerate(K.STOCK):
        s = K.daily_ic(X[:, j], yr, g, day)
        pm = s.groupby(s.index.str[:7]).mean()
        rows.append(dict(feature=c, group=grp[j], sub=sub[j], ic=s.mean(), t=K.tstat(s), pos_month_share=float((np.sign(pm) == np.sign(s.mean())).mean()),
                         n_days=len(s)))
        N["fs_trials"] += 1
    A = pd.DataFrame(rows).sort_values("t", key=np.abs, ascending=False)
    A.to_csv(OUT / "ic_fit_features.csv", index=False)
    gs = A.groupby("group").agg(n=("feature", "size"), mean_abs_ic=("ic", lambda x: x.abs().mean()), max_abs_ic=("ic", lambda x: x.abs().max()),
                                n_abs_t3=("t", lambda x: int((x.abs() >= 3).sum())), n_stable=("pos_month_share", lambda x: int((x >= 0.875).sum())))
    print(gs.round(4).to_string(), flush=True)
    print(A.head(25).round(4).to_string(), flush=True)
    gs.to_csv(OUT / "ic_fit_groups.csv")
    # ---------------- B: walk-forward model zoo
    from sklearn.linear_model import LogisticRegression, Ridge
    from sklearn.tree import DecisionTreeRegressor
    FD = list(K.folds(df))
    test_all = np.concatenate([te for _, _, te in FD])
    zoo = {
        "HGB_all_ctx": dict(kind="hgb", fs=None, ctx=True),
        "HGB_fs40_ctx": dict(kind="hgb", fs=40, ctx=True),
        "HGB_fs100_ctx": dict(kind="hgb", fs=100, ctx=True),
        "HGB_fs80_noctx": dict(kind="hgb", fs=80, ctx=False),
        "HGB_all_ctx_rank": dict(kind="hgb", fs=None, ctx=True, tgt="rank"),
        "RIDGE_fs40": dict(kind="ridge", fs=40, ctx=False),
        "SIGNSUM_fs20": dict(kind="signsum", fs=20, ctx=False),
        "GRP_LIB": dict(kind="hgb", fs=None, ctx=False, grp="LIB"),
        "GRP_XA": dict(kind="hgb", fs=None, ctx=False, grp="XA"),
        "GRP_MCF": dict(kind="hgb", fs=None, ctx=False, grp="MCF"),
        "GRP_MCF_ctx": dict(kind="hgb", fs=None, ctx=True, grp="MCF"),
    }
    for sname in ("hunch", "turns", "setups", "c20/top30", "k6", "compass x beta"):
        zoo[f"SUB_{sname}"] = dict(kind="hgb" if (sub == sname).sum() > 3 else "ridge", fs=None, ctx=False, sub=sname)
    for k in (3, 5, 7, 10):
        for mk in ("logit", "tree"):
            zoo[f"SPARSE{k}_{mk}"] = dict(kind=mk, fs=k, ctx=False, stable=True)
    OOF = {}
    sel_hist = {}
    FSC = {}
    N["fs_selections"] = 0
    for tm, tr, te in FD:            # in-fold feature statistics (training rows only), cached per fold
        TS = np.zeros(X.shape[1]); ST = np.zeros(X.shape[1], bool)
        for j in range(X.shape[1]):
            si = K.daily_ic(X[tr, j], yr[tr], g[tr], day[tr]); TS[j] = np.nan_to_num(K.tstat(si))
            pm = si.groupby(si.index.str[:7]).mean(); ST[j] = (np.sign(pm) == np.sign(TS[j])).mean() >= 0.75
        N["fs_trials"] += 2 * X.shape[1]
        FSC[tm] = (TS, ST)
        print("fold stats", tm, time.time() - t0, flush=True)
    (K.DATA / "oof").mkdir(exist_ok=True)
    for name, z in zoo.items():
        cache = K.DATA / "oof" / (name.replace("/", "_") + ".npy")
        s = np.full(len(df), np.nan)
        cols = np.arange(X.shape[1])
        if z.get("grp"):
            cols = np.flatnonzero(grp == z["grp"])
        if z.get("sub"):
            cols = np.flatnonzero(sub == z["sub"])
        for tm, tr, te in FD:
            c_ = cols
            if cache.exists():
                if z["fs"]:
                    TS, ST = FSC[tm]
                    key = np.where(ST[cols], np.abs(TS[cols]), -1) if z.get("stable") else np.abs(TS[cols])
                    sel_hist.setdefault(name, []).append([K.STOCK[j] for j in cols[np.argsort(-key)[:z["fs"]]]])
                    N["fs_selections"] += 1
                continue
            if z["fs"]:
                TS, ST = FSC[tm]
                key = np.where(ST[cols], np.abs(TS[cols]), -1) if z.get("stable") else np.abs(TS[cols])
                o = np.argsort(-key)[:z["fs"]]
                c_ = cols[o]
                N["fs_selections"] += 1
                sel_hist.setdefault(name, []).append([K.STOCK[j] for j in c_])
            Xtr = X[tr][:, c_]; Xte = X[te][:, c_]
            if z["ctx"]:
                Xtr = np.c_[Xtr, XC[tr]]; Xte = np.c_[Xte, XC[te]]
            ytr = yr[tr] if z.get("tgt") == "rank" else yc[tr]
            if z["kind"] == "hgb":
                m = K.hgb().fit(Xtr, ytr); p = m.predict(Xte)
            elif z["kind"] == "ridge":
                mu = np.nanmean(Xtr, 0)
                m = Ridge(alpha=100.0).fit(np.where(np.isnan(Xtr), mu, Xtr), ytr); p = m.predict(np.where(np.isnan(Xte), mu, Xte))
            elif z["kind"] == "signsum":
                sg = np.sign(FSC[tm][0][c_])
                p = np.nansum(np.nan_to_num(Xte) * sg, 1)
            elif z["kind"] == "logit":
                mu = np.nanmean(Xtr, 0)
                m = LogisticRegression(C=0.1, max_iter=300).fit(np.where(np.isnan(Xtr), mu, Xtr), (yc[tr] > 0).astype(int))
                p = m.decision_function(np.where(np.isnan(Xte), mu, Xte))
            elif z["kind"] == "tree":
                mu = np.nanmean(Xtr, 0)
                m = DecisionTreeRegressor(max_depth=3, min_samples_leaf=5000, random_state=0).fit(np.where(np.isnan(Xtr), mu, Xtr), ytr)
                p = m.predict(np.where(np.isnan(Xte), mu, Xte))
            s[te] = p
        if cache.exists():
            s = np.load(cache)
        np.save(cache, s)
        OOF[name] = s
        ic = K.daily_ic(s[test_all], yr[test_all], g[test_all], day[test_all])
        res = dict(model=name, oof_ic=float(ic.mean()), oof_ic_t=K.tstat(ic), ic_pos_days=float((ic > 0).mean()))
        for Kk in (10, 20):
            b = bstats(df, s, test_all, Kk)
            res.update({f"K{Kk}_{k}": v for k, v in b.items()})
            log(stage="B", model=name, K=Kk, times="all5", mode="P", stop="10", **{k: v for k, v in b.items()}, oof_ic=res["oof_ic"])
        print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in res.items() if not k.endswith(("_up", "_down", "_flat"))}), time.time() - t0, flush=True)
        pd.DataFrame([res]).to_csv(OUT / "wf_fit.csv", mode="a", header=not (OUT / "wf_fit.csv").exists(), index=False)
    json.dump(sel_hist, open(OUT / "fold_selections.json", "w"), indent=0)
    np.save(K.DATA / "oof_fit.npy", np.array([OOF[k] for k in zoo]))
    json.dump(list(zoo), open(K.DATA / "oof_names.json", "w"))
    json.dump(N, open(OUT / "fit_counts.json", "w"))
    print("counts", N, time.time() - t0)


if __name__ == "__main__":
    if (OUT / "wf_fit.csv").exists():
        (OUT / "wf_fit.csv").unlink()
    main()
