"""ROUND 7 single scoring run on CHECK (2025-10-01..2026-11-27) and T2 (2023-01-03..2024-09-13) of the configurations
frozen in out/models.pkl (PREREG.md). Verifies the PREREG hashes first; writes out/results.json, out/tables.md,
out/trades_<split>.csv.gz and out/score_log.txt. Educational only - not financial advice."""
import hashlib
import json
import math
import pickle
import sys

import numpy as np
import pandas as pd

import common7 as K
from fit7_configs import CONFIGS, CUM_BEFORE

OUT = K.HERE / "out"


def check_hashes():
    ok = True
    for line in open(K.HERE / "PREREG.sha256"):
        h, p = line.split()
        got = hashlib.sha256(open(K.HERE / p, "rb").read()).hexdigest()
        ok &= got == h
        print("hash", p, "OK" if got == h else "MISMATCH")
    assert ok, "PREREG hash mismatch"


def score(m, df, X, XC):
    j = [K.STOCK.index(f) for f in m["features"]]
    Xt = X[:, j]
    if m.get("ctx"):
        Xt = np.c_[Xt, XC]
    mu = m["mu"]
    Xf = np.where(np.isnan(Xt), mu, Xt)
    if m["kind"] == "hgb":
        return m["model"].predict(Xt)
    if m["kind"] == "logit":
        return m["model"].decision_function(Xf)
    if m["kind"] in ("ridge", "tree"):
        return m["model"].predict(Xf)
    return np.nansum(np.nan_to_num(Xt) * np.array(m["signs"]), 1)


def main():
    check_hashes()
    M = pickle.load(open(OUT / "models.pkl", "rb"))
    n_trials = CUM_BEFORE + json.load(open(OUT / "fit_counts.json"))["configs"] + len(CONFIGS)
    from mcf.research.gates import deflated_sharpe
    res = {"n_trials_cumulative": n_trials, "splits": {}}
    log = open(OUT / "score_log.txt", "w")
    for split in ("CHECK", "T2"):
        df = K.load(split)
        yc, yr, g = K.target(df)
        day = df.date.to_numpy(); days = sorted(df.date.unique())
        X = K.featmat(df, K.STOCK); XC = K.featmat(df, K.CTX)
        R = {}
        # group diagnostics: IC of frozen group models and of single features (no pass / fail)
        gic = {}
        for name, m in M.items():
            s = score(m, df, X, XC)
            ic = K.daily_ic(s, yr, g, day)
            gic[name] = dict(ic=float(ic.mean()), t=K.tstat(ic))
        R["model_ic"] = gic
        fic = {}
        for jj, c in enumerate(K.STOCK):
            ic = K.daily_ic(X[:, jj], yr, g, day)
            fic[c] = (float(ic.mean()), K.tstat(ic))
        R["feature_ic"] = fic
        trades = []
        CTRL = {}
        for name, cf in CONFIGS.items():
            s = score(M[name], df, X, XC)
            T = K.books(df, s, cf["K"], cf.get("mode", "P"), cf.get("stop", "10"), 0.05, cf.get("times"))
            st = K.C4.dstats(T, days); stS = K.C4.dstats(T, days, col="nS")
            ck = (cf["K"], cf.get("mode", "P"), cf.get("stop", "10"), str(cf.get("times")))
            if ck not in CTRL:
                CTRL[ck] = K.C4.control(df, cf["K"], cf.get("mode", "P"), cf.get("stop", "10"), 0.05, cf.get("times"), reps=100, seed=1)
            ctrl = CTRL[ck]
            c95 = float(np.quantile(ctrl, 0.95))
            sb, spass = K.C4.strict(st, c95); ob, opass = K.C4.solid(st)
            ds = T.groupby("date").n.sum().reindex(days).fillna(0)
            dsr = deflated_sharpe(ds.to_numpy(), n_trials)
            R[name] = dict(stats=st, lr8=stS, ctrl_mean=float(ctrl.mean()), ctrl_p95=c95, strict=sb, strict_pass=spass,
                           solid=ob, solid_pass=opass, dsr=dsr, oos_ic=gic[name])
            T["config"] = name
            trades.append(T)
            msg = f"{split} {name} n={st.get('n')} R={st.get('r', float('nan')):+.4f} t={st.get('t', float('nan')):+.2f} " \
                  f"gross={st.get('gross', float('nan')):+.4f} gd={st.get('green_days', 0):.2f} gw={st.get('green_weeks', 0):.2f} " \
                  f"pm={st.get('pos_months', 0):.2f} strict={spass} solid={opass}"
            print(msg, flush=True); log.write(msg + "\n")
        pd.concat(trades).to_csv(OUT / f"trades_{split}.csv.gz", index=False)
        res["splits"][split] = R
        del df, X, XC
    json.dump(res, open(OUT / "results.json", "w"), indent=1, default=lambda x: None if x is None or (isinstance(x, float) and not math.isfinite(x)) else float(x) if isinstance(x, (np.floating, float)) else bool(x) if isinstance(x, np.bool_) else str(x))


if __name__ == "__main__":
    main()
