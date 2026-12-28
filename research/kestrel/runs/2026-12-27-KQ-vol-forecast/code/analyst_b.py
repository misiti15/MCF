#!/usr/bin/env python3
"""KQ-01 analyst B — HAR-type models (C23 HAR, C24 HAR+ATR) against the baselines, stage 2 (dev only).

Educational only — not financial advice.  REPORT ONLY.
Source of every number: 2-year history bars (panel_dev.parquet). Coefficient set F (FIT 2025-04-01..12-31),
scored on VALIDATION 2026-01-09..2026-06-30 (purge sessions excluded). The holdout file is never opened.

Series scored here (PREREG ids only): B0, B0T, B1a, B1b, B2, C23, C24  -> 2 candidates + 5 baselines.
Outputs: results/b_*.csv, results/b_coefs_F.json, results/b_cuts.json.

  python3 analyst_b.py --dev /home/user/kq01-scratch/panel_dev.parquet --out <run folder>/results
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frozen_b as fb  # noqa: E402

SER = fb.SERIES
CANDS = ["C23", "C24"]
PAIRS = [("C23", "B0T"), ("C24", "B0T"), ("C24", "C23"), ("C23", "B0"), ("C24", "B0"), ("B0T", "B0"),
         ("C23", "B1b"), ("C24", "B1b"), ("C23", "B2"), ("C24", "B2"), ("B2", "B0T"), ("B1b", "B0T"),
         ("B1a", "B0T")]
TARGETS = ["y_range", "y_env", "y_exc", "y_range120", "y_rangeclose"]


def nw_t(d, lags=5):
    d = np.asarray(d, float)
    T = len(d)
    if T < lags + 2:
        return np.nan
    e = d - d.mean()
    lrv = (e @ e) / T
    for l in range(1, lags + 1):
        lrv += 2 * (1 - l / (lags + 1)) * (e[l:] @ e[:-l]) / T
    return d.mean() / np.sqrt(lrv / T) if lrv > 0 else np.nan


def compare(sb, sc):
    """sb, sc: per-session mean loss of baseline / candidate (aligned Series). PREREG section 8."""
    sb, sc = sb.align(sc, join="inner")
    d = (sb - sc).to_numpy()
    b, c = sb.to_numpy(), sc.to_numpy()
    T = len(d)
    o = {"T": T, "base_mean": b.mean(), "cand_mean": c.mean(), "RI_pct": 100 * (1 - c.mean() / b.mean()),
         "mean_d": d.mean(), "share_sessions_d_pos": float((d > 0).mean())}
    sd = d.std(ddof=1)
    o["t_day"] = d.mean() / (sd / np.sqrt(T)) if sd > 0 else np.nan
    o["t_nw5"] = nw_t(d)
    o["gate_t"] = np.nanmin([o["t_day"], o["t_nw5"]])
    order = np.argsort(-d)
    for k, nm in [(1, "wo_best"), (2, "wo_top2")]:
        keep = order[k:]
        o["RI_pct_" + nm] = 100 * (1 - c[keep].mean() / b[keep].mean())
        o["mean_d_" + nm] = d[keep].mean()
    o["best_session"] = sb.index[order[0]]
    o["best_session_share"] = d.max() / d.sum() if d.sum() > 0 else np.nan
    return o


def spearman_by_group(g, a, b):
    """mean within-group Spearman between columns a and b (g = group codes)."""
    df = pd.DataFrame({"g": g, "a": a, "b": b})
    ra = df.groupby("g")["a"].rank()
    rb = df.groupby("g")["b"].rank()
    ra = ra - ra.groupby(df["g"]).transform("mean")
    rb = rb - rb.groupby(df["g"]).transform("mean")
    num = (ra * rb).groupby(df["g"]).sum()
    den = np.sqrt((ra * ra).groupby(df["g"]).sum() * (rb * rb).groupby(df["g"]).sum())
    return num / den


def ols_table(df, co, sid):
    """Coefficients with session-clustered SE, standardised weights and drop-one partial R2 (FIT rows only)."""
    L = fb.log_features(df)
    ly = np.log(df["y_range"].to_numpy(np.float64))
    tau = df["tau"].to_numpy()
    sess = df["session"].to_numpy()
    rows = []
    for t in fb.TAUS:
        idx = tau == t
        c = co["series"][sid][t]
        cols = c["terms"][1:]
        X = fb.design(L, cols, idx)
        beta = np.asarray(c["beta"])
        yy = ly[idx]
        e = yy - X @ beta
        n, k = X.shape
        sst = ((yy - yy.mean()) ** 2).sum()
        r2 = 1 - (e @ e) / sst
        XtXi = np.linalg.inv(X.T @ X)
        # session-clustered sandwich
        sc = pd.DataFrame(X * e[:, None]).groupby(sess[idx]).sum().to_numpy()
        G = sc.shape[0]
        V = XtXi @ (sc.T @ sc) @ XtXi * G / (G - 1)
        se_cl = np.sqrt(np.diag(V))
        # classical t -> drop-one loss of R2 (a property of this one fit; no extra model is fitted)
        s2 = (e @ e) / (n - k)
        t_cls = beta / np.sqrt(s2 * np.diag(XtXi))
        dr2 = t_cls ** 2 * (1 - r2) / (n - k)
        sdy = yy.std()
        for j, nm in enumerate(c["terms"]):
            sdx = X[:, j].std() if j else np.nan
            rows.append({"series": sid, "tau": t, "term": nm, "beta": beta[j], "se_session_cluster": se_cl[j],
                         "t_session_cluster": beta[j] / se_cl[j],
                         "elasticity_in_vol_units": (2 * beta[j] if nm.startswith("rv_") else beta[j]) if j else np.nan,
                         "sd_ln_x": sdx, "std_weight": beta[j] * sdx / sdy if j else np.nan,
                         "drop_one_R2_loss": dr2[j] if j else np.nan, "R2_fit": r2, "smear_s": c["s"],
                         "n_rows": n, "n_sessions": G})
    return rows


def score(df, co, target="y_range", series=SER):
    """row losses for `series` on df with coefficients co. Returns DataFrame q_<id>, m_<id>, h_<id>."""
    P = fb.predict(df, co, series)
    y = df[target].to_numpy(np.float64)
    yv = y * y
    out = {}
    for s in series:
        h, f = P["h_" + s], P["f_" + s]
        r = yv / h
        out["q_" + s] = r - np.log(r) - 1
        out["m_" + s] = (np.log(y) - np.log(f)) ** 2
        out["r_" + s] = r
        out["h_" + s] = h
    return pd.DataFrame(out, index=df.index)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dev", default="/home/user/kq01-scratch/panel_dev.parquet")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    assert "holdout" not in os.path.basename(a.dev).lower()
    os.makedirs(a.out, exist_ok=True)

    cols = (fb.KEY_COLS + ["block", "purge", "elig", "dv_med20", "n_bars_sofar", "m_t", "y_floor"] + TARGETS
            + fb.FEATURE_COLS)
    df = pd.read_parquet(a.dev, columns=cols)
    assert df["session"].max() <= fb.VAL_TO
    df = df[(df["elig"] == 1) & (df["purge"] == 0)].reset_index(drop=True)
    fit = df[df["block"] == "FIT"].reset_index(drop=True)
    val = df[df["block"] == "VAL"].reset_index(drop=True)
    del df
    assert fit["session"].min() >= fb.FIT_FROM and fit["session"].max() <= fb.FIT_TO
    assert val["session"].min() > fb.FIT_TO
    print(f"FIT rows {len(fit):,} / {fit['session'].nunique()} sessions; VAL rows {len(val):,} / "
          f"{val['session'].nunique()} sessions ({val['session'].min()}..{val['session'].max()})")

    # ---- coefficient set F and frozen cut points (FIT fitting rows only)
    coF = fb.fit_coefs(fit, label="set F")
    with open(os.path.join(a.out, "b_coefs_F.json"), "w") as fh:
        json.dump(coF, fh, indent=1)
    cuts = [float(x) for x in np.quantile(fit["dv_med20"].to_numpy(np.float64), [1 / 3, 2 / 3])]
    with open(os.path.join(a.out, "b_cuts.json"), "w") as fh:
        json.dump({"dv_med20_tercile_cuts": cuts, "source": "eligible non-purge FIT rows", "n": int(len(fit)),
                   "price_buckets_p0": [2, 10, 30, 100]}, fh, indent=1)

    # ---- coefficient tables (FIT rows; in-sample description of the fitted models)
    crow = []
    for sid in ["B0T", "B1b", "B2", "C23", "C24"]:
        crow += ols_table(fit, coF, sid)
    pd.DataFrame(crow).to_csv(os.path.join(a.out, "b_coefs.csv"), index=False, float_format="%.6g")
    L = fb.log_features(fit)
    cm = []
    for t in fb.TAUS:
        idx = (fit["tau"] == t).to_numpy()
        M = pd.DataFrame({c: L[c][idx] for c in fb.SPECS["C24"] + ["or20"]})
        M["ln_y_range"] = np.log(fit["y_range"].to_numpy(np.float64)[idx])
        c_ = M.corr().reset_index().rename(columns={"index": "var"})
        c_.insert(0, "tau", t)
        cm.append(c_)
    pd.concat(cm).to_csv(os.path.join(a.out, "b_regressor_corr_fit.csv"), index=False, float_format="%.4f")

    # ---- validation scoring (set F)
    S = score(val, coF)
    val["tercile"] = np.where(val["dv_med20"] < cuts[0], "T1_low", np.where(val["dv_med20"] < cuts[1], "T2_mid", "T3_high"))
    p0 = val["p0"].to_numpy()
    val["price"] = np.select([p0 < 10, p0 < 30, p0 < 100], ["p02_10", "p10_30", "p30_100"], "p100_up")
    val["month"] = val["session"].str.slice(0, 7)
    sess = val["session"]

    # Spearman per (session, tau), averaged over the tau of a session
    grp = (val["session"] + "|" + val["tau"]).to_numpy()
    sp = {}
    for s in SER:
        r = spearman_by_group(grp, S["h_" + s].to_numpy(), val["y_range"].to_numpy(np.float64))
        sp[s] = r
    spdf = pd.DataFrame(sp)
    spdf["session"] = [g.split("|")[0] for g in spdf.index]
    spdf["tau"] = [g.split("|")[1] for g in spdf.index]
    sp_sess = spdf.groupby("session")[SER].mean()

    # levels
    qs = S[["q_" + s for s in SER]].groupby(sess).mean()
    ms = S[["m_" + s for s in SER]].groupby(sess).mean()
    sl = pd.concat([qs, ms, sp_sess.add_prefix("sp_")], axis=1)
    sl.insert(0, "n_rows", val.groupby("session").size())
    sl.to_csv(os.path.join(a.out, "b_session_loss.csv"), float_format="%.6g")
    lev = []
    for s in SER:
        lev.append({"series": s, "kind": "candidate" if s in CANDS else "baseline", "T_sessions": len(qs),
                    "n_rows": len(val), "QLIKE": qs["q_" + s].mean(), "MSE_log": ms["m_" + s].mean(),
                    "Spearman": sp_sess[s].mean(), "bias_mean_yv_over_h": S["r_" + s].mean(),
                    "QLIKE_row_mean": S["q_" + s].mean(), "QLIKE_median_session": qs["q_" + s].median()})
    lev = pd.DataFrame(lev).sort_values("QLIKE", ascending=False)   # failures first
    lev.to_csv(os.path.join(a.out, "b_levels.csv"), index=False, float_format="%.6g")
    print(lev.to_string(index=False))

    # by tau: level, bias, spearman
    bt = []
    for t in fb.TAUS:
        ix = (val["tau"] == t).to_numpy()
        for s in SER:
            bt.append({"tau": t, "series": s, "QLIKE": S.loc[ix, "q_" + s].groupby(sess[ix]).mean().mean(),
                       "MSE_log": S.loc[ix, "m_" + s].groupby(sess[ix]).mean().mean(),
                       "Spearman": spdf.loc[spdf["tau"] == t, s].mean(),
                       "bias_mean_yv_over_h": S.loc[ix, "r_" + s].mean(),
                       "y_floor_share_pct": 100 * val.loc[ix, "y_floor"].mean()})
    pd.DataFrame(bt).to_csv(os.path.join(a.out, "b_by_tau_levels.csv"), index=False, float_format="%.6g")

    # comparisons, overall and by split
    comp = []
    splits = [("all", None), ("tau", "tau"), ("tercile", "tercile"), ("price", "price"), ("month", "month")]
    for loss, pre in [("QLIKE", "q_"), ("MSE_log", "m_")]:
        for kind, col in splits:
            groups = [("all", np.ones(len(val), bool))] if col is None else \
                [(v, (val[col] == v).to_numpy()) for v in sorted(val[col].unique())]
            for v, ix in groups:
                per = S.loc[ix, [pre + s for s in SER]].groupby(sess[ix]).mean()
                for c, b in PAIRS:
                    if loss == "MSE_log" and kind in ("month",):
                        continue
                    o = compare(per[pre + b], per[pre + c])
                    comp.append({"loss": loss, "split": kind, "value": v, "cand": c, "base": b,
                                 "n_rows": int(ix.sum()), **o})
    # Spearman difference (session level)
    for c, b in PAIRS:
        d = sp_sess[c] - sp_sess[b]
        T = len(d)
        comp.append({"loss": "Spearman(higher=better)", "split": "all", "value": "all", "cand": c, "base": b,
                     "n_rows": len(val), "T": T, "base_mean": sp_sess[b].mean(), "cand_mean": sp_sess[c].mean(),
                     "mean_d": d.mean(), "t_day": d.mean() / (d.std(ddof=1) / np.sqrt(T)) if d.std() > 0 else np.nan,
                     "t_nw5": nw_t(d.to_numpy()), "share_sessions_d_pos": float((d > 0).mean())})
    comp = pd.DataFrame(comp)
    comp.to_csv(os.path.join(a.out, "b_compare.csv"), index=False, float_format="%.6g")
    show = comp[(comp["loss"] == "QLIKE") & (comp["split"] == "all")]
    print(show[["cand", "base", "T", "base_mean", "cand_mean", "RI_pct", "t_day", "t_nw5", "gate_t", "RI_pct_wo_best",
                "RI_pct_wo_top2", "mean_d_wo_top2", "best_session_share", "share_sessions_d_pos"]].to_string(index=False))

    # ---- sensitivity checks S1-S4, S6 (validation; no gate)
    sens = []

    def add(tag, Sx, sessx, note):
        per = Sx.groupby(sessx).mean()
        for s in SER:
            sens.append({"check": tag, "what": "level", "cand": s, "base": "", "T": len(per),
                         "n_rows": len(Sx), "QLIKE": per["q_" + s].mean(), "note": note})
        for c, b in [("C23", "B0T"), ("C24", "B0T"), ("C24", "C23"), ("C23", "B0"), ("C24", "B0"), ("C23", "B2"),
                     ("C24", "B2"), ("B0T", "B0")]:
            o = compare(per["q_" + b], per["q_" + c])
            sens.append({"check": tag, "what": "compare", "cand": c, "base": b, "n_rows": len(Sx), "note": note, **o})

    add("S0 main", S[["q_" + s for s in SER]], sess, "set F, y_range")
    # S1: y_env with its own calibration
    coE = fb.fit_coefs(fit, target="y_env", label="set F, target y_env")
    SE = score(val, coE, target="y_env")
    add("S1 y_env", SE[["q_" + s for s in SER]], sess, "target y_env, own calibration on FIT")
    # S2: rows with n_bars_sofar >= 0.8 m_t (scored rows only; coefficients unchanged)
    ix = (val["n_bars_sofar"] >= 0.8 * val["m_t"]).to_numpy()
    add("S2 bars>=80%", S.loc[ix, ["q_" + s for s in SER]], sess[ix], f"{100 * ix.mean():.1f}% of validation rows")
    # S3: F refitted without the shock week
    k3 = ~((fit["session"] >= "2025-04-03") & (fit["session"] <= "2025-04-11"))
    co3 = fb.fit_coefs(fit[k3].reset_index(drop=True), label="set F w/o 2025-04-03..04-11")
    add("S3 no shock week", score(val, co3)[["q_" + s for s in SER]], sess,
        f"F refit on {int(fit[k3]['session'].nunique())} sessions")
    # S4: F refitted without the 34 donor sessions
    k4 = fit["session"] > "2025-05-19"
    co4 = fb.fit_coefs(fit[k4].reset_index(drop=True), label="set F w/o donor sessions")
    add("S4 no donor sessions", score(val, co4)[["q_" + s for s in SER]], sess,
        f"F refit on {int(fit[k4]['session'].nunique())} sessions")
    sens = pd.DataFrame(sens)
    sens.to_csv(os.path.join(a.out, "b_sens.csv"), index=False, float_format="%.6g")
    with open(os.path.join(a.out, "b_coefs_F_sens.json"), "w") as fh:
        json.dump({"S1_y_env": coE, "S3_no_shock_week": co3, "S4_no_donor": co4}, fh, indent=1)
    # S6: Spearman of h against other targets (rank only)
    s6 = []
    for tg in TARGETS:
        yy = val[tg].to_numpy(np.float64)
        for s in SER:
            r = spearman_by_group(grp, S["h_" + s].to_numpy(), yy)
            rr = pd.DataFrame({"r": r.to_numpy(), "session": [g.split("|")[0] for g in r.index]}).groupby("session")["r"].mean()
            s6.append({"target": tg, "series": s, "Spearman": rr.mean()})
    s6 = pd.DataFrame(s6).pivot(index="series", columns="target", values="Spearman")[TARGETS]
    s6.to_csv(os.path.join(a.out, "b_s6_spearman_targets.csv"), float_format="%.4f")

    # floors
    fl2 = (0.01 / val["p0"].to_numpy(np.float64)) ** 2
    fr = {c: 100 * float((val[c].to_numpy(np.float64) <= fl2).mean()) for c in fb.RV_COLS}
    fr["y_floor"] = 100 * float(val["y_floor"].mean())
    fr["what"] = "share (%) of scored validation rows on the floor"
    with open(os.path.join(a.out, "b_floor_shares.json"), "w") as fh:
        json.dump(fr, fh, indent=1)
    print("floors %:", fr)
    print("done")


if __name__ == "__main__":
    main()
