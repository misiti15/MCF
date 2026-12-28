#!/usr/bin/env python3
"""KQ-01 skeptic 1 (data and look-ahead).  Educational only - not financial advice.

REPORT ONLY: forecast scoring on bars.  No trade, no R, no simulator, no config / stop / size change.
Written AFTER the holdout was scored (HOLDOUT.md).  The holdout file is read here only to VERIFY the scored
result; no model is picked, no candidate is added, C23 (handed over, never scored on the holdout) is not scored.

Own code throughout: nothing is imported from build_panel.py / frozen_a.py / frozen_b.py / holdout.py.

  skeptic1.py panel   structure checks of the two panels, own re-fit of coefficient set P on the dev file,
                      own re-score of the holdout headline, robustness re-scores (floor / hole / stale rows
                      removed, winsorised losses, trimmed rows, symbol concentration, level re-centring).
  skeptic1.py packs   re-download the raw 1-minute / daily packs of 6 sessions (2 dev, 4 holdout) and of the
                      previous 20 FULL sessions of each, re-derive target + ingredients of B0 / C05 / C11 / C24
                      for a seeded random sample of panel rows with plain per-symbol loops, compare with the
                      panel; census check of target / p0 / ATR14 on every panel row of the 6 sessions.

Scratch: /home/user/kq01-scratch/skeptic1 (raw packs deleted after reduction).
LOCKED BLOCK 2024-11-01..2025-02-28: never downloaded, never read (assert + parquet footer check).
"""
import argparse
import datetime as dt
import json
import math
import os
import subprocess
import sys
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
RES = os.path.join(RUN, "results")
SCR = "/home/user/kq01-scratch"
SK = os.path.join(SCR, "skeptic1")
DEV = os.path.join(SCR, "panel_dev.parquet")
HOLD = os.path.join(SCR, "panel_holdout.parquet")
TAUS = {"09:50": 20, "10:30": 60, "11:30": 120, "13:00": 210, "14:30": 300}
K_RANGE = math.sqrt(8.0 / math.pi)
LOCK_A, LOCK_B = dt.date(2024, 11, 1), dt.date(2025, 2, 28)
FIRST_OK = dt.date(2025, 3, 3)
SEED = 20261228


def say(*a):
    print(*a, flush=True)


# =============================================================================================================
# shared: own forecast definitions (PREREG sections 5, 6), own losses
# =============================================================================================================
def regressors(df):
    """ln of each raw input, PREREG floors applied.  Returns dict name -> float64 array."""
    p0 = df["p0"].to_numpy(np.float64)
    tick = 0.01 / p0
    out = {"atr": np.log(df["x_b0"].to_numpy(np.float64))}
    for nm, col in (("pk", "v_pk_5m_w60"), ("gk", "v_gk_5m_w60")):
        v = np.maximum(df[col].to_numpy(np.float64), 0.0)
        out[nm] = np.log(np.maximum(K_RANGE * np.sqrt(v * 60.0 / 5.0), tick))
    for c in ("rv_d", "rv_w", "rv_m", "rv_today"):
        out[c] = np.log(np.maximum(df[c].to_numpy(np.float64), tick * tick))
    for c in ("wr_mean20", "or20"):
        out[c] = np.log(df[c].to_numpy(np.float64))
    return out


SPEC = {"B0T": ["atr"], "B2": ["atr", "or20"], "C05": ["pk"], "C11": ["gk"],
        "C24": ["rv_d", "rv_w", "rv_m", "rv_today", "wr_mean20", "atr"]}
SER = ["B0", "B0T", "B2", "C05", "C11", "C24"]
FINAL = ["C24", "C05", "C11"]


def fit(df):
    """Own fit: per-tau OLS of ln y_range on the regressors, smearing s = mean(y^2 / f^2).  B0: one kappa."""
    R = regressors(df)
    y = df["y_range"].to_numpy(np.float64)
    ly = np.log(y)
    tau = df["tau"].to_numpy()
    co = {"B0": {"kappa": float(np.mean(y * y / np.exp(2 * R["atr"]))), "g": float(np.exp(np.mean(ly - R["atr"])))}}
    for sid, cols in SPEC.items():
        co[sid] = {}
        for t in TAUS:
            k = tau == t
            X = np.column_stack([np.ones(k.sum())] + [R[c][k] for c in cols])
            beta, *_ = np.linalg.lstsq(X, ly[k], rcond=None)
            f = np.exp(X @ beta)
            co[sid][t] = {"beta": beta.tolist(), "s": float(np.mean(y[k] ** 2 / f ** 2))}
    return co


def predict(df, co):
    """dict sid -> h (variance-scale forecast)."""
    R = regressors(df)
    tau = df["tau"].to_numpy()
    H = {"B0": co["B0"]["kappa"] * np.exp(2 * R["atr"])}
    for sid, cols in SPEC.items():
        h = np.full(len(df), np.nan)
        for t in TAUS:
            k = tau == t
            X = np.column_stack([np.ones(k.sum())] + [R[c][k] for c in cols])
            f = np.exp(X @ np.asarray(co[sid][t]["beta"]))
            h[k] = co[sid][t]["s"] * f * f
        H[sid] = h
    return H


def qlike(y, h):
    r = y * y / h
    return r - np.log(r) - 1.0


def nw_t(d, lags=5):
    d = np.asarray(d, float)
    T = len(d)
    e = d - d.mean()
    lrv = (e @ e) / T
    for l in range(1, lags + 1):
        lrv += 2.0 * (1.0 - l / (lags + 1.0)) * (e[l:] @ e[:-l]) / T
    return d.mean() / math.sqrt(lrv / T) if lrv > 0 else float("nan")


def cmp_sessions(Lb, Lc, sess, agg="mean"):
    """Per-session mean (or median) losses -> RI, mean d, day t, NW t, gate t, w/o top 2, best share, days better."""
    g = pd.DataFrame({"b": Lb, "c": Lc}).groupby(np.asarray(sess)).agg(agg)
    b, c = g["b"].to_numpy(), g["c"].to_numpy()
    d = b - c
    T = len(d)
    td = d.mean() / (d.std(ddof=1) / math.sqrt(T)) if T > 2 else float("nan")
    tn = nw_t(d) if T > 8 else float("nan")
    o = np.argsort(-d)
    return {"T": T, "base_mean": b.mean(), "cand_mean": c.mean(), "RI_pct": 100 * (1 - c.mean() / b.mean()), "mean_d": d.mean(),
            "t_day": td, "t_nw5": tn, "gate_t": np.nanmin([td, tn]) if T > 8 else td,
            "mean_d_wo_top2": d[o[2:]].mean() if T > 3 else float("nan"),
            "RI_pct_wo_top2": 100 * (1 - c[o[2:]].mean() / b[o[2:]].mean()) if T > 3 else float("nan"),
            "best_share": d.max() / d.sum() if d.sum() > 0 else float("nan"), "days_better": float((d > 0).mean())}


# =============================================================================================================
# stage "panel"
# =============================================================================================================
PCOLS = ["symbol", "session", "tau", "m_t", "k_idx", "block", "purge", "tier", "n_daily", "prev_close", "dv_med20",
         "atr14", "atr_pct_prev", "m_first", "n_bars_sofar", "m_last", "p0", "adj_ok", "elig_static", "elig",
         "n_bars_60", "hi60", "lo60", "y_range", "y_floor", "x_b0", "wr_prev", "wr_mean20", "wr_n20", "or20",
         "v_pk_5m_w60", "v_gk_5m_w60", "zero1_so", "rv_d", "rv_w", "rv_w_n", "rv_m", "rv_m_n", "rv_today"]


def structure_checks(df, name):
    """Checks that need only the stored columns.  Returns dict."""
    o = {"file": name, "rows": int(len(df)), "sessions": int(df["session"].nunique()),
         "first": str(df["session"].min()), "last": str(df["session"].max())}
    o["dup_keys"] = int(df.duplicated(["symbol", "session", "tau"]).sum())
    o["blocks"] = {k: int(v) for k, v in df.groupby("block")["session"].nunique().items()}
    o["purge_sessions"] = sorted(df.loc[df["purge"] == 1, "session"].unique().tolist())
    d = pd.to_datetime(df["session"]).dt.date
    o["rows_in_locked_block"] = int(((d >= LOCK_A) & (d <= LOCK_B)).sum())
    # eligibility recomputed from the stored columns (E2-E7); E1 is implied by presence in the file
    e2 = (df["n_daily"] >= 21) & (df["prev_close"] >= 2.0) & (df["p0"] >= 2.0)
    e3 = df["dv_med20"] >= 5e6
    e4 = (df["atr14"] / df["prev_close"]) >= 0.01
    e5 = (df["m_first"] <= 4) & (df["n_bars_sofar"] >= 0.5 * df["m_t"]) & np.isfinite(df["p0"])
    e6 = (np.isfinite(df["wr_prev"]) & (df["wr_n20"] >= 15) & np.isfinite(df["rv_d"]) & (df["rv_w_n"] >= 4)
          & (df["rv_m_n"] >= 15))
    e7 = np.abs(np.log(df["p0"] / df["prev_close"])) <= math.log(3.0)
    mine = (e2 & e3 & e4 & e5 & e6 & e7).astype(np.int8)
    o["elig_flag_mismatch_rows"] = int((mine != df["elig"]).sum())
    o["elig_rows"] = int(df["elig"].sum())
    o["elig_static_not_1"] = int((df["elig_static"] != 1).sum())
    # identities
    rng = np.where(df["n_bars_60"] > 0, df["hi60"] - df["lo60"], 0.0)
    y2 = np.maximum(rng, 0.01) / df["p0"]
    o["y_range_identity_max_rel"] = float(np.nanmax(np.abs(y2 / df["y_range"] - 1)))
    o["y_floor_flag_mismatch"] = int(((rng < 0.01).astype(int) != df["y_floor"]).sum())
    o["x_b0_identity_max_rel"] = float(np.nanmax(np.abs((df["atr14"] / df["p0"]) / df["x_b0"] - 1)))
    o["m_last_ge_m_t_rows"] = int((df["m_last"] >= df["m_t"]).sum())          # decision bar must be < m_t
    o["m_last_lt_m_t_minus5_rows"] = int((df["m_last"] < df["m_t"] - 5).sum())
    o["n_bars_sofar_gt_m_t_rows"] = int((df["n_bars_sofar"] > df["m_t"]).sum())
    o["n_bars_60_gt_60_rows"] = int((df["n_bars_60"] > 60).sum())
    e = df[df["elig"] == 1]
    o["elig_nan_in_inputs"] = {c: int(e[c].isna().sum()) for c in
                               ["y_range", "x_b0", "or20", "v_pk_5m_w60", "v_gk_5m_w60", "rv_d", "rv_w", "rv_m",
                                "rv_today", "wr_mean20", "wr_prev"]}
    o["elig_nonpos_inputs"] = {c: int((e[c] <= 0).sum()) for c in
                               ["y_range", "x_b0", "or20", "v_pk_5m_w60", "v_gk_5m_w60", "rv_d", "rv_w", "rv_m",
                                "rv_today", "wr_mean20"]}
    o["elig_y_floor_pct"] = 100 * float(e["y_floor"].mean())
    o["elig_nbars60_lt30_pct"] = 100 * float((e["n_bars_60"] < 30).mean())
    o["elig_nbars60_eq0_rows"] = int((e["n_bars_60"] == 0).sum())
    o["elig_y_gt_50pct_rows"] = int((e["y_range"] > 0.5).sum())
    o["elig_bars_sofar_ratio_q"] = [float(x) for x in np.quantile(e["n_bars_sofar"] / e["m_t"], [.01, .05, .25, .5])]
    o["elig_nbars60_q"] = [float(x) for x in np.quantile(e["n_bars_60"], [.01, .05, .25, .5])]
    o["elig_zero1_so_q"] = [float(x) for x in np.quantile(e["zero1_so"], [.5, .9, .99])]
    return o


def panel_stage():
    os.makedirs(SK, exist_ok=True)
    out = {}
    say("== loading dev panel")
    dev = pd.read_parquet(DEV, columns=PCOLS)
    out["dev"] = structure_checks(dev, "panel_dev")
    say(json.dumps(out["dev"], indent=1))
    # ---- tercile cut points from FIT fitting rows
    fitF = (dev["block"] == "FIT") & (dev["elig"] == 1) & (dev["purge"] == 0)
    cuts = np.quantile(dev.loc[fitF, "dv_med20"].to_numpy(np.float64), [1 / 3, 2 / 3])
    out["cuts_mine"] = cuts.tolist()
    out["cuts_frozen"] = json.load(open(os.path.join(RES, "a_cuts.json")))["dv_med20_tercile_cuts"]
    # ---- own fit of set P (FIT + VALIDATION, elig, not purged), dev file only
    m = ((dev["elig"] == 1) & (dev["purge"] == 0) & (dev["session"] >= "2025-04-01")
         & (dev["session"] <= "2026-06-30")).to_numpy()
    fitrows = dev[m]
    out["fit_P"] = {"rows": int(m.sum()), "sessions": int(fitrows["session"].nunique()),
                    "first": str(fitrows["session"].min()), "last": str(fitrows["session"].max()),
                    "purge_rows_in_fit": int((fitrows["purge"] == 1).sum())}
    co = fit(fitrows)
    # compare with the frozen coefficient files
    A = json.load(open(os.path.join(RES, "a_coefs_P.json")))["series"]
    B = json.load(open(os.path.join(RES, "b_coefs_P.json")))["series"]
    diffs = {"B0_kappa": abs(co["B0"]["kappa"] / B["B0"]["kappa"] - 1)}
    for sid in ("B0T", "B2", "C24"):
        diffs[sid] = max(float(np.max(np.abs(np.array(co[sid][t]["beta"]) - np.array(B[sid][t]["beta"]))))
                         for t in TAUS)
        diffs[sid + "_s"] = max(abs(co[sid][t]["s"] / B[sid][t]["s"] - 1) for t in TAUS)
    for sid in ("C05", "C11"):
        diffs[sid] = max(max(abs(co[sid][t]["beta"][0] - A[sid][t]["a"]), abs(co[sid][t]["beta"][1] - A[sid][t]["b"]))
                         for t in TAUS)
        diffs[sid + "_s"] = max(abs(co[sid][t]["s"] / A[sid][t]["s"] - 1) for t in TAUS)
    out["coef_max_abs_diff_vs_frozen"] = diffs
    say("coef diffs vs frozen:", diffs)
    json.dump(co, open(os.path.join(SK, "coefs_P_skeptic1.json"), "w"), indent=1)
    # diagnostic refit: set P without the shock week 2025-04-03..2025-04-11 (PREREG S3 did this on validation only)
    shock = ((fitrows["session"] >= "2025-04-03") & (fitrows["session"] <= "2025-04-11")).to_numpy()
    co_ns = fit(fitrows[~shock])
    out["shock_week_fit_rows_dropped"] = int(shock.sum())
    out["smearing_s_by_tau"] = {sid: {t: [round(co[sid][t]["s"], 4), round(co_ns[sid][t]["s"], 4)] for t in TAUS}
                                for sid in SPEC}
    say("smearing s per tau [set P, set P w/o shock week]:", json.dumps(out["smearing_s_by_tau"]))
    # which fit sessions carry the 13:00 smearing factor of B0T
    f13 = fitrows[fitrows["tau"] == "13:00"]
    r13 = pd.Series(f13["y_range"].to_numpy(np.float64) ** 2 / predict(f13, co)["B0T"] * co["B0T"]["13:00"]["s"]).groupby(
        f13["session"].to_numpy()).sum()
    out["B0T_13:00_smearing_top5_sessions_share"] = {k: round(float(x), 4) for k, x in (r13 / r13.sum()).nlargest(5).items()}
    say("share of the 13:00 smearing sum by session (top 5 of %d):" % len(r13), out["B0T_13:00_smearing_top5_sessions_share"])
    # in-sample (fitting rows) QLIKE level, for reference
    Hd = predict(fitrows, co)
    yd = fitrows["y_range"].to_numpy(np.float64)
    out["fit_rows_qlike"] = {s: float(pd.Series(qlike(yd, Hd[s])).groupby(fitrows["session"].to_numpy()).mean().mean())
                             for s in SER}
    # per-tau y winsor caps from FIT rows (PREREG item 10: 99.9th FIT percentile)
    fr = dev[fitF]
    ycap = {t: float(np.quantile(fr.loc[fr["tau"] == t, "y_range"], 0.999)) for t in TAUS}
    out["y_cap_999_FIT"] = ycap
    del dev, fitrows, fr, Hd

    say("== loading holdout panel (verification only; the holdout was already scored once)")
    ho = pd.read_parquet(HOLD, columns=PCOLS)
    out["holdout"] = structure_checks(ho, "panel_holdout")
    say(json.dumps(out["holdout"], indent=1))
    assert ho["session"].min() > "2026-06-30"
    H_all = predict(ho, co)
    # my forecasts vs the stage-5 forecast files (C23 columns never read)
    fa = pd.read_parquet(os.path.join(SCR, "stage5", "fc_a_P.parquet"),
                         columns=["symbol", "session", "tau", "h_B0", "h_B0T", "h_C05", "h_C11"])
    fb = pd.read_parquet(os.path.join(SCR, "stage5", "fc_b_P.parquet"),
                         columns=["symbol", "session", "tau", "h_B2", "h_C24"])
    assert (fa["symbol"].to_numpy() == ho["symbol"].to_numpy()).all() and (fa["tau"].to_numpy() == ho["tau"].to_numpy()).all()
    assert (fb["symbol"].to_numpy() == ho["symbol"].to_numpy()).all() and (fb["session"].to_numpy() == ho["session"].to_numpy()).all()
    el = (ho["elig"] == 1).to_numpy()
    out["forecast_max_rel_diff_vs_stage5 (elig rows)"] = {
        s: float(np.nanmax(np.abs(H_all[s][el] / (fa if ("h_" + s) in fa.columns else fb)["h_" + s].to_numpy()[el] - 1))) for s in SER}
    say("forecast diffs vs stage5:", out["forecast_max_rel_diff_vs_stage5 (elig rows)"])
    del fa, fb

    keep = ((ho["elig"] == 1) & (ho["purge"] == 0)).to_numpy()
    v = ho[keep].reset_index(drop=True)
    H = {s: H_all[s][keep] for s in SER}
    y = v["y_range"].to_numpy(np.float64)
    sess = v["session"].to_numpy()
    Q = {s: qlike(y, H[s]) for s in SER}
    # smearing factor per row (to get the range forecast f back from h); B0: f = g * x_b0 with g from the fit rows
    SM = {s: v["tau"].map({t: co[s][t]["s"] for t in TAUS}).to_numpy(np.float64) for s in SPEC}
    SM["B0"] = np.full(len(v), co["B0"]["kappa"] / co["B0"]["g"] ** 2)
    out["scored"] = {"rows": int(len(v)), "sessions": int(v["session"].nunique()), "first": str(v["session"].min()),
                     "last": str(v["session"].max()),
                     "by_tier": {t: [int((v["tier"] == t).sum()), int(v.loc[v["tier"] == t, "session"].nunique())]
                                 for t in ("2y", "live")}}
    # ------------------------------------------------------------------ headline + robustness table
    rows = []

    def add(tag, ix, Qx=None, note="", agg="mean"):
        Qx = Qx or Q
        ix = np.asarray(ix)
        for c in FINAL + ["B0T"]:
            for b in (["B0T", "B0", "B2"] if c != "B0T" else ["B0"]):
                r = cmp_sessions(Qx[b][ix], Qx[c][ix], sess[ix], agg)
                rows.append({"check": tag, "cand": c, "base": b, "n_rows": int(ix.sum()),
                             "rows_pct": 100 * float(ix.mean()), **r, "note": note})

    allx = np.ones(len(v), bool)
    add("00 headline (own code)", allx)
    for t in TAUS:
        add("01 tau " + t, (v["tau"] == t).to_numpy())
    for t in ("2y", "live"):
        add("02 tier " + t, (v["tier"] == t).to_numpy())
    terc = np.where(v["dv_med20"] < cuts[0], "low", np.where(v["dv_med20"] < cuts[1], "mid", "high"))
    for t in ("low", "mid", "high"):
        add("03 liquidity " + t, terc == t)
    # --- data-quality removals (conditioning on the target window = diagnostic only)
    yfl = (v["y_floor"] == 1).to_numpy()
    nb = v["n_bars_60"].to_numpy()
    add("10 w/o y_floor rows", ~yfl, note="conditions on the future: diagnostic")
    add("11 w/o n_bars_60 < 30", nb >= 30, note="conditions on the future: diagnostic")
    add("12 w/o n_bars_60 < 55 (target window with holes)", nb >= 55, note="conditions on the future: diagnostic")
    add("13 only n_bars_60 == 60", nb == 60, note="conditions on the future: diagnostic")
    # --- data-quality removals known at decision time
    ratio = (v["n_bars_sofar"] / v["m_t"]).to_numpy()
    add("14 bars so far >= 95% of minutes", ratio >= 0.95, note="known at decision time")
    add("15 bars so far < 80% of minutes (thin names only)", ratio < 0.80, note="known at decision time")
    z = v["zero1_so"].to_numpy()
    add("16 zero-range bar share <= 20%", z <= 0.20, note="known at decision time")
    add("17 zero-range bar share > 40% (stale names only)", z > 0.40, note="known at decision time")
    ap = v["atr_pct_prev"].to_numpy()
    qs = np.quantile(ap, [.2, .4, .6, .8])
    lab = np.searchsorted(qs, ap)
    for i in range(5):
        add(f"18 ATR% quintile {i + 1}", lab == i, note="ATR14/prev close; cuts %s" % np.round(qs, 4).tolist())
    add("19 dv_med20 >= $20M and p0 >= $5 (near the live core)", ((v["dv_med20"] >= 2e7) & (v["p0"] >= 5)).to_numpy())
    # --- purge / calendar
    order = sorted(v["session"].unique())
    add("20 w/o the first 20 scored sessions (trailing windows clear of dev targets)", ~np.isin(sess, order[:20]))
    adj = ["2026-11-25", "2026-11-30", "2026-12-01", "2026-12-03", "2026-12-14", "2026-12-16"]
    add("21 only sessions next to a non-FULL session", np.isin(sess, adj), note=",".join(adj))
    add("22 w/o sessions next to a non-FULL session", ~np.isin(sess, adj))
    # --- winsorised y (PREREG item 10) and winsorised / trimmed losses
    cap = v["tau"].map(ycap).to_numpy(np.float64)
    yw = np.minimum(y, cap)
    add("30 y winsorised at the 99.9th FIT percentile per tau", allx, {s: qlike(yw, H[s]) for s in SER},
        note="%d rows capped" % int((y > cap).sum()))
    pool = np.concatenate([Q[s] for s in ("B0T", "C24", "C05", "C11")])
    for p in (99.9, 99.0, 95.0):
        c_ = float(np.percentile(pool, p))
        add(f"31 row losses capped at the pooled {p}th percentile ({c_:.2f})", allx,
            {s: np.minimum(Q[s], c_) for s in SER})
    for p in (99.0, 95.0):
        bad = np.zeros(len(v), bool)
        for s in ("B0T", "C24", "C05", "C11"):
            bad |= Q[s] > np.percentile(Q[s], p)
        add(f"32 rows dropped when ANY of B0T/C24/C05/C11 is above its own {p}th pct loss", ~bad)
    for p in (99.0, 95.0, 90.0):
        add(f"33 rows dropped when B0T loss is above its {p}th pct (removes the baseline's worst rows)",
            Q["B0T"] <= np.percentile(Q["B0T"], p))
    add("34 per-session MEDIAN row loss instead of the mean", allx, agg="median", note="robust location: diagnostic")
    add("35 MSE of log range instead of QLIKE (own code; needs f = sqrt(h / s))", allx,
        {s: (np.log(y) - 0.5 * np.log(H[s] / SM[s])) ** 2 for s in SER}, note="secondary loss of the PREREG")
    # --- level re-centring (uses holdout targets: diagnostic only, NOT a forecast anyone could have made)
    key = pd.Series(v["session"] + "|" + v["tau"])
    Hc, Ht = {}, {}
    for s in SER:
        r = pd.Series(y * y / H[s])
        Hc[s] = H[s] * r.groupby(key.to_numpy()).transform("mean").to_numpy()        # per (session, tau)
        Ht[s] = H[s] * r.groupby(v["tau"].to_numpy()).transform("mean").to_numpy()   # per tau, whole holdout
    add("40 ORACLE level per tau (every series re-centred on the holdout)", allx, {s: qlike(y, Ht[s]) for s in SER},
        note="diagnostic: removes level drift of the period")
    add("41 ORACLE level per (session, tau) (pure cross-section)", allx, {s: qlike(y, Hc[s]) for s in SER},
        note="diagnostic: removes every market-wide level effect")
    # --- walk-forward level: scale per tau = mean(y^2/h) over the previous <= 20 K-sessions of the holdout file
    #     (purge sessions used as history, never scored).  A forecast a user COULD have made.  Post-hoc diagnostic.
    e_all = ho[ho["elig"] == 1]
    Hall = {s: H_all[s][(ho["elig"] == 1).to_numpy()] for s in SER}
    ya = e_all["y_range"].to_numpy(np.float64)
    Hr = {}
    sess_all = sorted(e_all["session"].unique())
    pos = {s_: i for i, s_ in enumerate(sess_all)}
    si = e_all["session"].map(pos).to_numpy()
    ti = e_all["tau"].map({t: i for i, t in enumerate(TAUS)}).to_numpy()
    for s in SER:
        r = pd.DataFrame({"s": si, "t": ti, "r": ya * ya / Hall[s]}).groupby(["s", "t"])["r"].agg(["sum", "count"])
        su = r["sum"].unstack().to_numpy()
        cn = r["count"].unstack().to_numpy()
        sc = np.ones_like(su)
        for i in range(len(sess_all)):
            lo = max(0, i - 20)
            if i - lo >= 5:
                sc[i] = su[lo:i].sum(axis=0) / cn[lo:i].sum(axis=0)
        Hr[s] = (Hall[s] * sc[si, ti])[(e_all["purge"] == 0).to_numpy()]
    assert len(Hr["B0T"]) == len(v)
    add("42 WALK-FORWARD level (trailing 20 sessions, per tau) for every series", allx, {s: qlike(y, Hr[s]) for s in SER},
        note="post-hoc diagnostic: a fresher-level ATR baseline")
    add("43 walk-forward-level B0T/B0/B2 against FROZEN finalists", allx,
        {**{s: Q[s] for s in FINAL}, **{s: qlike(y, Hr[s]) for s in ("B0", "B0T", "B2")}},
        note="post-hoc diagnostic: hardest version of the ATR baseline")
    Q43 = {**{s: Q[s] for s in FINAL}, **{s: qlike(y, Hr[s]) for s in ("B0", "B0T", "B2")}}
    Q41 = {s: qlike(y, Hc[s]) for s in SER}
    for t in TAUS:
        ix = (v["tau"] == t).to_numpy()
        add("44 check 43 at tau " + t, ix, Q43, note="post-hoc diagnostic")
        add("45 check 41 (pure cross-section) at tau " + t, ix, Q41, note="diagnostic")
    for t in ("2y", "live"):
        add("46 check 43 in tier " + t, (v["tier"] == t).to_numpy(), Q43, note="post-hoc diagnostic")
    for t in ("low", "mid", "high"):
        add("47 check 43 in liquidity " + t, terc == t, Q43, note="post-hoc diagnostic")
    Hns = predict(v, co_ns)
    Q48 = {s: qlike(y, Hns[s]) for s in SER}
    add("48 set P refitted WITHOUT the shock week 2025-04-03..04-11 (all series)", allx, Q48, note="post-hoc diagnostic")
    for t in TAUS:
        add("49 check 48 at tau " + t, (v["tau"] == t).to_numpy(), Q48, note="post-hoc diagnostic")
    out["bias_by_tau"] = {s: {t: [round(float(np.mean((y * y / H[s])[(v["tau"] == t).to_numpy()])), 3),
                                  round(float(np.mean((y * y / Hns[s])[(v["tau"] == t).to_numpy()])), 3)] for t in TAUS}
                          for s in SER}
    say("bias mean(y^2/h) by tau [set P, set P w/o shock week]:", json.dumps(out["bias_by_tau"]))
    out["qlike_levels_no_shock_fit"] = {s: float(pd.Series(Q48[s]).groupby(sess).mean().mean()) for s in SER}
    tab = pd.DataFrame(rows)
    tab.to_csv(os.path.join(RES, "skeptic1_rescore.csv"), index=False, float_format="%.6g")
    # ---- inference stress on the headline: longer Newey-West windows, weekly blocks, month means
    inf = {}
    for c in FINAL:
        for nm, QQ in (("frozen B0T", Q), ("walk-forward-level B0T", Q43)):
            g = pd.DataFrame({"b": QQ["B0T"], "c": QQ[c]}).groupby(sess).mean()
            d = (g["b"] - g["c"])
            wk = d.groupby(pd.to_datetime(d.index).strftime("%G-%V")).mean()
            mo = d.groupby(pd.Series(d.index, index=d.index).str.slice(0, 7)).mean()
            inf[c + " vs " + nm] = {"t_day": float(d.mean() / (d.std(ddof=1) / math.sqrt(len(d)))),
                                    "t_nw5": float(nw_t(d.to_numpy(), 5)), "t_nw10": float(nw_t(d.to_numpy(), 10)),
                                    "t_nw20": float(nw_t(d.to_numpy(), 20)),
                                    "weeks": int(len(wk)), "t_week_means": float(wk.mean() / (wk.std(ddof=1) / math.sqrt(len(wk)))),
                                    "weeks_positive": int((wk > 0).sum()),
                                    "months": int(len(mo)), "t_month_means": float(mo.mean() / (mo.std(ddof=1) / math.sqrt(len(mo)))),
                                    "lag1_autocorr_d": float(d.autocorr(1)), "worst_day": [str(d.idxmin()), float(d.min())],
                                    "days_negative": int((d <= 0).sum())}
    out["inference_stress"] = inf
    say(json.dumps(inf, indent=1))
    pd.set_option("display.width", 250)
    say(tab[tab["base"] == "B0T"].pivot(index="check", columns="cand", values="RI_pct").round(2).to_string())
    say(tab[tab["base"] == "B0T"].pivot(index="check", columns="cand", values="gate_t").round(2).to_string())
    say(tab[(tab["check"].str.startswith("00"))].round(4).to_string())

    # ------------------------------------------------------------------ levels + bias
    lev = []
    for s in SER:
        lev.append({"series": s, "QLIKE": float(pd.Series(Q[s]).groupby(sess).mean().mean()),
                    "bias": float(np.mean(y * y / H[s])), "median_row_loss": float(np.median(Q[s])),
                    "p99_row_loss": float(np.percentile(Q[s], 99)), "max_row_loss": float(Q[s].max()),
                    "share_of_total_loss_top1pct_rows": float(np.sort(Q[s])[-len(y) // 100:].sum() / Q[s].sum())})
    lev = pd.DataFrame(lev)
    lev.to_csv(os.path.join(RES, "skeptic1_levels.csv"), index=False, float_format="%.6g")
    say(lev.round(4).to_string())

    # ------------------------------------------------------------------ concentration of the gain
    con = {}
    for c in FINAL:
        d = Q["B0T"] - Q[c]
        tot = d.sum()
        o = np.sort(d)[::-1]
        n = len(d)
        con[c] = {"share_rows_cand_better": float((d > 0).mean()), "median_row_d": float(np.median(d)),
                  "gain_share_top_0.1pct_rows": float(o[:n // 1000].sum() / tot),
                  "gain_share_top_1pct_rows": float(o[:n // 100].sum() / tot),
                  "gain_share_top_5pct_rows": float(o[:n // 20].sum() / tot),
                  "loss_share_bottom_1pct_rows": float(o[-n // 100:].sum() / tot)}
        ps = pd.Series(d).groupby(v["symbol"].to_numpy()).agg(["sum", "mean", "count"])
        con[c]["symbols"] = int(len(ps))
        con[c]["share_symbols_mean_d_pos"] = float((ps["mean"] > 0).mean())
        top = ps.sort_values("sum", ascending=False)
        con[c]["gain_share_top10_symbols"] = float(top["sum"].head(10).sum() / tot)
        con[c]["gain_share_top50_symbols"] = float(top["sum"].head(50).sum() / tot)
        con[c]["top10_symbols"] = [(k, round(float(r["sum"] / tot), 4), int(r["count"])) for k, r in top.head(10).iterrows()]
        drop = np.isin(v["symbol"].to_numpy(), top.head(50).index.to_numpy())
        r = cmp_sessions(Q["B0T"][~drop], Q[c][~drop], sess[~drop])
        con[c]["RI_pct_wo_top50_symbols"] = r["RI_pct"]
        con[c]["gate_t_wo_top50_symbols"] = r["gate_t"]
        # symbol-clustered t: per-symbol mean d, equal weight per symbol
        sm = ps.loc[ps["count"] >= 50, "mean"]
        con[c]["symbol_level_t (symbols >= 50 rows)"] = float(sm.mean() / (sm.std(ddof=1) / math.sqrt(len(sm))))
        con[c]["symbols_ge_50_rows"] = int(len(sm))
    out["concentration_vs_B0T"] = con
    say(json.dumps(con, indent=1))

    # worst rows of the baseline: what are they
    w = v[["symbol", "session", "tau", "p0", "atr_pct_prev", "y_range", "n_bars_60", "y_floor", "zero1_so"]].copy()
    w["q_B0T"], w["q_C24"], w["q_C05"] = Q["B0T"], Q["C24"], Q["C05"]
    w["ratio_B0T"] = y * y / H["B0T"]
    w.sort_values("q_B0T", ascending=False).head(40).to_csv(os.path.join(RES, "skeptic1_worst_rows_B0T.csv"),
                                                              index=False, float_format="%.6g")
    hi = Q["B0T"] > np.percentile(Q["B0T"], 99)
    out["B0T_worst_1pct_rows"] = {"n": int(hi.sum()), "share_under_forecast (y^2/h > 1)": float((w.loc[hi, "ratio_B0T"] > 1).mean()),
                                  "share_y_floor": float(w.loc[hi, "y_floor"].mean()),
                                  "share_nbars60_lt30": float((w.loc[hi, "n_bars_60"] < 30).mean()),
                                  "median_zero1_so": float(w.loc[hi, "zero1_so"].median()),
                                  "distinct_symbols": int(w.loc[hi, "symbol"].nunique()),
                                  "distinct_sessions": int(w.loc[hi, "session"].nunique())}
    say("B0T worst 1% rows:", out["B0T_worst_1pct_rows"])
    # bad prints: y > 50%
    big = v[v["y_range"] > 0.5][["symbol", "session", "tau", "p0", "prev_close", "hi60", "lo60", "y_range", "n_bars_60"]]
    out["holdout_scored_rows_y_gt_50pct"] = int(len(big))
    big.sort_values("y_range", ascending=False).head(20).to_csv(os.path.join(RES, "skeptic1_y_gt_50pct.csv"), index=False)
    # holdout session list by month / non-FULL neighbours
    out["scored_sessions_per_month"] = {k: int(x) for k, x in
                                        pd.Series(order).str.slice(0, 7).value_counts().sort_index().items()}
    # ------------------------------------------------------------------ survivorship: do scored names later vanish?
    ses = pd.read_csv(os.path.join(SCR, "sessions.csv"))
    out["pack_symbols_by_tier"] = {t: {"sessions": int(len(g)), "min": int(g["n_symbols"].min()),
                                       "median": float(g["n_symbols"].median()), "max": int(g["n_symbols"].max())}
                                   for t, g in ses.groupby("tier")}
    last_live = set(ho.loc[ho["session"] >= "2026-12-01", "symbol"].unique())
    sc2y = v[v["tier"] == "2y"]
    gone = ~sc2y["symbol"].isin(last_live)
    out["survivorship"] = {
        "scored_2y_symbols": int(sc2y["symbol"].nunique()),
        "scored_2y_symbols_absent_from_every_panel_row_in_Dec_2026": int(sc2y.loc[gone, "symbol"].nunique()),
        "scored_2y_rows_of_those_pct": 100 * float(gone.mean())}
    gx = np.isin(v["symbol"].to_numpy(), sc2y.loc[gone, "symbol"].unique()) & (v["tier"] == "2y").to_numpy()
    if gx.sum() > 1000:
        r = cmp_sessions(Q["B0T"][gx], Q["C24"][gx], sess[gx])
        out["survivorship"]["C24_vs_B0T_on_vanished_names"] = {k: r[k] for k in ("T", "RI_pct", "gate_t")}
        out["survivorship"]["vanished_rows"] = int(gx.sum())
    say("survivorship:", out["survivorship"], out["pack_symbols_by_tier"])
    json.dump(out, open(os.path.join(RES, "skeptic1_panel.json"), "w"), indent=1, default=str)
    say("panel stage done")


# =============================================================================================================
# stage "packs": independent re-derivation from re-downloaded raw packs
# =============================================================================================================
SESSIONS6 = [("2025-05-12", "dev FIT, daily bars from the donor pack 1day-2025-05-20"),
             ("2026-03-09", "dev VAL, first session after the spring clock change (2026-03-08)"),
             ("2026-07-09", "holdout, 2-year history bars, first scored session after the purge"),
             ("2026-09-16", "holdout, 2-year history bars, HAR's worst / Parkinson's best day"),
             ("2026-11-30", "holdout, Live session bars, the session after the 2026-11-27 half-day"),
             ("2026-12-16", "holdout, Live session bars, the session after the short pack 2026-12-15")]
N_ELIG, N_NONELIG = 100, 20


def tag_of(day):
    return ("bars-%s" if day >= dt.date(2026, 10, 6) else "bars2y-%s") % day.strftime("%Y-%m")


def guard(day):
    assert not (LOCK_A <= day <= LOCK_B), "locked block: refused"
    assert day >= FIRST_OK, "before 2025-03-03: refused"


def fetch(kind, day, dest):
    guard(day)
    if os.path.exists(dest):
        return dest
    url = "https://github.com/misiti15/mcf/releases/download/%s/%s-%s.parquet" % (tag_of(day), kind, day)
    tmp = dest + ".tmp%d" % os.getpid()
    for k in range(5):
        r = subprocess.run(["curl", "-sSL", "--fail", "--retry", "5", "--retry-delay", "3", "-o", tmp, url],
                           capture_output=True, text=True)
        if r.returncode == 0 and os.path.getsize(tmp) > 1000:
            os.replace(tmp, dest)
            return dest
        time.sleep(4 * (k + 1))
    raise RuntimeError("download failed %s: %s" % (url, r.stderr[:200]))


def load_min(path, day):
    """Raw pack -> DataFrame with ET minute index m (0 = 09:30).  Returns (df, facts)."""
    f = pq.ParquetFile(path)
    md = f.schema_arrow.metadata or {}
    packmeta = {}
    for k, val in md.items():
        if k in (b"mcf_pack",):
            try:
                packmeta = json.loads(val.decode())
            except Exception:
                packmeta = {"raw": val.decode()[:200]}
    m = f.read().to_pandas()
    et = m["ts"].dt.tz_convert("America/New_York")
    facts = {"rows": int(len(m)), "symbols": int(m["symbol"].nunique()),
             "wrong_date_rows": int((et.dt.date != day).sum()),
             "dup_symbol_ts": int(m.duplicated(["symbol", "ts"]).sum()),
             "utc_first": str(m["ts"].min()), "utc_last": str(m["ts"].max()),
             "et_first": str(et.min().time()), "et_last": str(et.max().time()),
             "seconds_nonzero": int((m["ts"].dt.second != 0).sum()),
             "nonpos_price_rows": int((m[["open", "high", "low", "close"]] <= 0).any(axis=1).sum()),
             "h_lt_l_rows": int((m["high"] < m["low"]).sum()),
             "ohlc_outside_hl_rows": int(((m["open"] > m["high"]) | (m["open"] < m["low"]) | (m["close"] > m["high"])
                                          | (m["close"] < m["low"])).sum()),
             "pack_universe_source": str(packmeta.get("universe_source", ""))[:200],
             "pack_universe_n": len(packmeta["universe"]) if isinstance(packmeta.get("universe"), list) else None,
             "pack_inactive_now": len(packmeta["inactive_now"]) if isinstance(packmeta.get("inactive_now"), list) else None,
             "pack_candidates": packmeta.get("candidates"),
             "pack_feed": packmeta.get("feed"), "pack_adjustment": packmeta.get("adjustment"),
             "pack_fetched_at": str(packmeta.get("fetched_at", ""))[:25], "pack_tier": packmeta.get("tier"),
             "pack_asked": packmeta.get("asked") if not isinstance(packmeta.get("asked"), list) else len(packmeta["asked"]),
             "pack_meta_keys": sorted(packmeta.keys())}
    m["m"] = (et.dt.hour * 60 + et.dt.minute - 570).astype(int)
    facts["outside_rth_rows"] = int(((m["m"] < 0) | (m["m"] > 389)).sum())
    m = m[(m["m"] >= 0) & (m["m"] <= 389)].drop_duplicates(["symbol", "ts"], keep="last")
    m["symbol"] = m["symbol"].astype(str)
    # FULL test (PREREG section 4), own code
    spy = m.loc[m["symbol"] == "SPY", "m"]
    late = m.loc[m["m"] >= 330, "symbol"].nunique()
    facts.update({"spy_bars": int(len(spy)), "spy_first": int(spy.min()) if len(spy) else -1,
                  "spy_last": int(spy.max()) if len(spy) else -1, "n_late330": int(late)})
    facts["full"] = bool(len(spy) >= 385 and spy.min() == 0 and spy.max() >= 388 and late >= 2000)
    facts["median_bars_per_symbol"] = float(m.groupby("symbol").size().median())
    return m, facts


def filled(bars, upto):
    """bars: dict minute -> (o, h, l, c) of ONE symbol.  Plain loop.  Returns list of (o,h,l,c) for minutes
    0..upto (inclusive) or None if no bar at all.  Missing minute after the first bar = flat at the previous
    minute's close; minutes before the first bar = flat at the first bar's open."""
    ms = sorted(k for k in bars if k <= upto)
    if not ms:
        return None, None
    first = ms[0]
    g = []
    prev_c = None
    for mm in range(0, upto + 1):
        if mm in bars:
            g.append(bars[mm])
            prev_c = bars[mm][3]
        elif mm < first:
            x = bars[first][0]
            g.append((x, x, x, x))
        else:
            g.append((prev_c, prev_c, prev_c, prev_c))
    return g, first


def five(g):
    """1-min filled list -> complete 5-min bars."""
    out = []
    for k in range(len(g) // 5):
        seg = g[5 * k:5 * k + 5]
        out.append((seg[0][0], max(x[1] for x in seg), min(x[2] for x in seg), seg[4][3]))
    return out


def rv_cc(b5):
    """5-min close-to-close realised variance, r_1 = ln(C1/O1)."""
    tot, prev = 0.0, None
    for i, (o, h, l, c) in enumerate(b5):
        r = math.log(c / o) if i == 0 else math.log(c / prev)
        tot += r * r
        prev = c
    return tot


def same_day(bars, mt):
    """Everything of one (symbol, session, tau) from that session's bars.  FEATURES read only minutes <= mt-1
    (the dict is cut first); TARGET reads only minutes mt..mt+59."""
    past = {k: x for k, x in bars.items() if k <= mt - 1}             # <- the only thing features may see
    fut = {k: x for k, x in bars.items() if mt <= k <= mt + 59}        # <- the only thing the target may see
    o = {"m_first": min(bars) if bars else 390, "n_bars_sofar": len(past)}
    last = max(past) if past else -1
    o["m_last"] = last
    o["p0"] = past[last][3] if last >= mt - 5 else float("nan")
    if fut:
        hi, lo = max(x[1] for x in fut.values()), min(x[2] for x in fut.values())
        o["hi60"], o["lo60"], rng = hi, lo, hi - lo
    else:
        o["hi60"], o["lo60"], rng = float("nan"), float("nan"), 0.0
    o["n_bars_60"] = len(fut)
    o["y_floor"] = int(rng < 0.01)
    o["y_range"] = max(rng, 0.01) / o["p0"] if o["p0"] == o["p0"] else float("nan")
    orb = {k: x for k, x in past.items() if k <= 19}
    o["or20"] = max(max(x[1] for x in orb.values()) - min(x[2] for x in orb.values()), 0.01) / o["p0"] if orb else float("nan")
    g, first = filled(past, mt - 1)
    if g is None or first > 4:
        for c in ("v_pk_5m_w60", "v_gk_5m_w60", "rv_today", "zero1_so"):
            o[c] = float("nan")
        return o
    b5 = five(g)
    w = b5[max(0, mt - 60) // 5:]
    pk = [math.log(h / l) ** 2 / (4 * math.log(2)) for (_, h, l, _) in w]
    gk = [0.5 * math.log(h / l) ** 2 - (2 * math.log(2) - 1) * math.log(c / op) ** 2 for (op, h, l, c) in w]
    o["v_pk_5m_w60"], o["v_gk_5m_w60"] = sum(pk) / len(pk), sum(gk) / len(gk)
    o["rv_today"] = rv_cc(b5)
    o["zero1_so"] = sum(1 for x in g if x[1] == x[2]) / len(g)
    return o


def past_session_summary(bars):
    """Per symbol of a PAST session: valid flag V, rv5_day, wr per tau (that session's own y_range)."""
    n = len(bars)
    first = min(bars) if bars else 390
    valid = (first <= 4) and (n >= 195)
    g, _ = filled(bars, 389)
    o = {"valid": valid, "rv5_day": rv_cc(five(g)) if g is not None else float("nan")}
    for t, mt in TAUS.items():
        sd = same_day(bars, mt)
        o["wr_" + t] = sd["y_range"]
    return o


def daily_feats(dl, sym, day):
    """ATR14 the way the live code does it (mcf/data/priors.py _daily_part + mcf/features.py atr):
    bars with ET date < day, last 30, TR = max(H-L, |H-prevC|, |L-prevC|), simple mean of the last 14."""
    g = dl[(dl["symbol"] == sym) & (dl["date"] < day)].sort_values("date").tail(30)
    n = len(g)
    if n == 0:
        return {"n_daily": 0}
    h, l, c, vol = (g[k].tolist() for k in ("high", "low", "close", "volume"))
    tr = []
    for i in range(n):
        if i == 0:
            tr.append(h[i] - l[i])
        else:
            tr.append(max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1])))
    atr = sum(tr[-14:]) / 14 if n >= 14 else float("nan")
    dv = sorted(c[i] * vol[i] for i in range(max(0, n - 20), n))
    k = len(dv)
    med = dv[k // 2] if k % 2 else 0.5 * (dv[k // 2 - 1] + dv[k // 2])
    # the same ATR if the session's OWN daily bar were (wrongly) included: shows the check has power
    g2 = dl[(dl["symbol"] == sym) & (dl["date"] <= day)].sort_values("date").tail(30)
    h2, l2, c2 = (g2[k].tolist() for k in ("high", "low", "close"))
    tr2 = [h2[0] - l2[0]] + [max(h2[i] - l2[i], abs(h2[i] - c2[i - 1]), abs(l2[i] - c2[i - 1])) for i in range(1, len(g2))]
    atr_leak = sum(tr2[-14:]) / 14 if len(g2) >= 14 else float("nan")
    return {"n_daily": n, "prev_close": c[-1], "atr14": atr, "dv_med20": med, "atr14_if_own_bar_included": atr_leak,
            "last_daily_date": str(g["date"].iloc[-1])}


def load_daily(path):
    f = pq.ParquetFile(path)
    i = f.schema_arrow.names.index("ts")
    mn = min(f.metadata.row_group(r).column(i).statistics.min for r in range(f.metadata.num_row_groups))
    mn = pd.Timestamp(mn)
    mn = (mn.tz_localize("UTC") if mn.tzinfo is None else mn).tz_convert("America/New_York").date()
    assert mn >= dt.date(2025, 3, 1), "1day pack reaches into the locked block: refused (footer only was read)"
    d = f.read().to_pandas()
    d["date"] = d["ts"].dt.tz_convert("America/New_York").dt.date
    assert d["date"].min() > LOCK_B
    d["symbol"] = d["symbol"].astype(str)
    return d, mn


def bars_by_symbol(m, syms):
    out = {s: {} for s in syms}
    sub = m[m["symbol"].isin(syms)]
    for s, mm, o, h, l, c in zip(sub["symbol"], sub["m"], sub["open"], sub["high"], sub["low"], sub["close"]):
        out[s][int(mm)] = (float(o), float(h), float(l), float(c))
    return out


def calendar_days():
    """All days with a 1min pack in their own tier's release (own gh listing, cached)."""
    p = os.path.join(SK, "assets_skeptic1.json")
    if os.path.exists(p):
        return [dt.date.fromisoformat(x) for x in json.load(open(p))]
    days = set()
    tags = []
    d = dt.date(2025, 3, 1)
    while d <= dt.date(2026, 12, 1):
        if d <= dt.date(2026, 10, 1):
            tags.append("bars2y-%s" % d.strftime("%Y-%m"))
        if d >= dt.date(2026, 10, 1):
            tags.append("bars-%s" % d.strftime("%Y-%m"))
        d = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    for tg in tags:
        r = subprocess.run(["gh", "api", "repos/misiti15/mcf/releases/tags/" + tg, "--jq", ".assets[].name"],
                           capture_output=True, text=True)
        for nm in r.stdout.split():
            if nm.startswith("1min-"):
                day = dt.date.fromisoformat(nm[5:15])
                if tag_of(day) == tg and day >= FIRST_OK:
                    days.add(day)
    days = sorted(days)
    json.dump([str(x) for x in days], open(p, "w"))
    return days


def one_session(sess_str, why, days):
    day = dt.date.fromisoformat(sess_str)
    guard(day)
    outp = os.path.join(SK, "rederive_%s.parquet" % sess_str)
    factp = os.path.join(SK, "facts_%s.json" % sess_str)
    if os.path.exists(outp) and os.path.exists(factp):
        return
    rng = np.random.default_rng(SEED + int(day.strftime("%Y%m%d")))
    panel_path = HOLD if sess_str > "2026-06-30" else DEV
    pan = pq.read_table(panel_path, filters=[("session", "=", sess_str)]).to_pandas()
    assert len(pan), sess_str
    el = pan.index[pan["elig"] == 1].to_numpy()
    ne = pan.index[pan["elig"] == 0].to_numpy()
    pick = np.concatenate([rng.choice(el, N_ELIG, replace=False), rng.choice(ne, min(N_NONELIG, len(ne)), replace=False)])
    samp = pan.loc[pick].reset_index(drop=True)
    syms = sorted(samp["symbol"].unique())
    raw = os.path.join(SK, "raw_" + sess_str)      # one folder per worker: no shared files
    os.makedirs(raw, exist_ok=True)
    facts = {"session": sess_str, "why": why, "sample_rows": int(len(samp)), "sample_symbols": len(syms), "packs": {}}
    # ---- the session's own 1-minute pack
    p = fetch("1min", day, os.path.join(raw, "1min-%s.parquet" % day))
    m, f0 = load_min(p, day)
    os.remove(p)
    facts["packs"][sess_str] = f0
    assert f0["full"], "target session not FULL by my own test"
    today = bars_by_symbol(m, syms)
    # ---- census on every panel row of the session: p0 / target / bars counts with groupby code (not the loops)
    cen = []
    for t, mt in TAUS.items():
        a = m[(m["m"] >= mt) & (m["m"] <= mt + 59)].groupby("symbol").agg(hi=("high", "max"), lo=("low", "min"), nb=("m", "size"))
        b = m[(m["m"] >= mt - 5) & (m["m"] <= mt - 1)].sort_values("m").groupby("symbol").agg(p0=("close", "last"))
        c = m[m["m"] < mt].groupby("symbol").agg(nsf=("m", "size"), mfirst=("m", "min"))
        x = pan[pan["tau"] == t][["symbol", "tau", "p0", "hi60", "lo60", "y_range", "n_bars_60", "n_bars_sofar", "m_first", "elig"]]
        x = x.join(a, on="symbol").join(b, on="symbol", rsuffix="_my").join(c, on="symbol")
        cen.append(x)
    cen = pd.concat(cen)
    cen["nb"] = cen["nb"].fillna(0)
    ymy = np.maximum(np.where(cen["nb"] > 0, cen["hi"] - cen["lo"], 0.0), 0.01) / cen["p0_my"]
    facts["census"] = {"panel_rows": int(len(cen)),
                       "p0_mismatch": int((np.abs(cen["p0_my"] / cen["p0"] - 1) > 1e-9).sum() + cen["p0_my"].isna().sum()),
                       "y_range_mismatch_rel_gt_1e-5": int((np.abs(ymy / cen["y_range"] - 1) > 1e-5).sum()),
                       "n_bars_60_mismatch": int((cen["nb"] != cen["n_bars_60"]).sum()),
                       "n_bars_sofar_mismatch": int((cen["nsf"].fillna(0) != cen["n_bars_sofar"]).sum()),
                       "m_first_mismatch": int((cen["mfirst"] != cen["m_first"]).sum())}
    # symbols in the pack with p0 defined at 11:30 but NOT in the panel (static filter): count only
    facts["pack_symbols_not_in_panel"] = int(len(set(m["symbol"].unique()) - set(pan["symbol"].unique())))
    all_syms_today = set(m["symbol"].unique())
    del m
    # ---- daily pack (own pack; donor 1day-2025-05-20 for sessions before 2025-05-20, whose own pack is never opened)
    dday = day if day >= dt.date(2025, 5, 20) else dt.date(2025, 5, 20)
    p = fetch("1day", dday, os.path.join(raw, "1day-%s.parquet" % dday))
    dl, mn = load_daily(p)
    os.remove(p)
    facts["daily_pack"] = {"pack": "1day-%s" % dday, "footer_min_date": str(mn), "max_date": str(dl["date"].max()),
                           "has_session_own_bar": bool((dl["date"] == day).any()),
                           "rows_dated_after_session": int((dl["date"] > day).sum()),
                           "symbols": int(dl["symbol"].nunique()),
                           "ts_et_times": sorted(set(str(x) for x in dl["ts"].dt.tz_convert("America/New_York").dt.time.unique()))[:3]}
    dfe = {s: daily_feats(dl, s, day) for s in syms}
    # census of ATR14 on every panel symbol of the session (pandas, not the loop)
    g = dl[dl["date"] < day].sort_values(["symbol", "date"]).groupby("symbol").tail(30).copy()
    pc = g.groupby("symbol")["close"].shift()
    g["tr"] = pd.concat([g["high"] - g["low"], (g["high"] - pc).abs(), (g["low"] - pc).abs()], axis=1).max(axis=1)
    atr_all = g.groupby("symbol")["tr"].apply(lambda s: s.tail(14).mean() if len(s) >= 14 else np.nan)
    px = pan.drop_duplicates("symbol").set_index("symbol")["atr14"]
    cmpa = pd.concat([px, atr_all.rename("mine")], axis=1, join="inner")
    facts["census"]["atr14_symbols"] = int(len(cmpa))
    facts["census"]["atr14_mismatch_rel_gt_1e-9"] = int((np.abs(cmpa["mine"] / cmpa["atr14"] - 1) > 1e-9).sum())
    facts["census"]["panel_symbols_missing_in_daily_pack"] = int(len(set(px.index) - set(atr_all.index)))
    del dl, g
    # ---- the previous 20 FULL sessions (my own FULL test on each pack), walking back through the pack calendar
    i = days.index(day)
    prev, skipped = [], []
    j = i - 1
    summ = {}
    while len(prev) < 20 and j >= 0:
        dj = days[j]
        j -= 1
        guard(dj)
        cache = os.path.join(SK, "past_%s_for_%s.json" % (dj, sess_str))
        if os.path.exists(cache):
            c = json.load(open(cache))
        else:
            p = fetch("1min", dj, os.path.join(raw, "1min-%s.parquet" % dj))
            mj, fj = load_min(p, dj)
            try:
                os.remove(p)
            except FileNotFoundError:
                pass
            c = {"facts": fj, "summ": {}}
            if fj["full"]:
                bb = bars_by_symbol(mj, syms)
                c["summ"] = {s: past_session_summary(bb[s]) for s in syms if bb[s]}
            del mj
            json.dump(c, open(cache, "w"))
        facts["packs"][str(dj)] = c["facts"]
        if c["facts"]["full"]:
            prev.append(str(dj))
            summ[str(dj)] = c["summ"]
        else:
            skipped.append(str(dj))
    facts["prev20_full_sessions"] = prev
    facts["non_full_sessions_skipped"] = skipped
    facts["calendar_gap_days_in_window"] = (day - dt.date.fromisoformat(prev[-1])).days
    # ---- per sampled row
    rows = []
    for r in samp.itertuples(index=False):
        mt = TAUS[r.tau]
        o = {"symbol": r.symbol, "session": sess_str, "tau": r.tau}
        o.update(same_day(today[r.symbol], mt))
        d = dfe[r.symbol]
        for k in ("n_daily", "prev_close", "atr14", "dv_med20", "atr14_if_own_bar_included"):
            o[k] = d.get(k, float("nan"))
        o["x_b0"] = o["atr14"] / o["p0"]
        rv = [summ[s].get(r.symbol, {}).get("rv5_day") if summ[s].get(r.symbol, {}).get("valid") else None for s in prev]
        wr = [summ[s].get(r.symbol, {}).get("wr_" + r.tau) if summ[s].get(r.symbol, {}).get("valid") else None for s in prev]
        wr = [x if (x is not None and x == x) else None for x in wr]
        ok = lambda xs: [x for x in xs if x is not None]
        o["rv_d"] = rv[0] if rv[0] is not None else float("nan")
        o["rv_w_n"], o["rv_m_n"] = len(ok(rv[:5])), len(ok(rv))
        o["rv_w"] = sum(ok(rv[:5])) / len(ok(rv[:5])) if ok(rv[:5]) else float("nan")
        o["rv_m"] = sum(ok(rv)) / len(ok(rv)) if ok(rv) else float("nan")
        o["wr_prev"] = wr[0] if wr[0] is not None else float("nan")
        o["wr_n20"] = len(ok(wr))
        o["wr_mean20"] = sum(ok(wr)) / len(ok(wr)) if ok(wr) else float("nan")
        e = (o["n_daily"] >= 21 and o["prev_close"] >= 2 and o["p0"] >= 2 and o["dv_med20"] >= 5e6
             and o["atr14"] / o["prev_close"] >= 0.01 and o["m_first"] <= 4 and o["n_bars_sofar"] >= 0.5 * mt
             and o["wr_prev"] == o["wr_prev"] and o["wr_n20"] >= 15 and o["rv_d"] == o["rv_d"] and o["rv_w_n"] >= 4
             and o["rv_m_n"] >= 15 and abs(math.log(o["p0"] / o["prev_close"])) <= math.log(3))
        o["elig"] = int(e)
        rows.append(o)
    mine = pd.DataFrame(rows)
    both = samp.merge(mine, on=["symbol", "session", "tau"], suffixes=("", "_my"))
    both.to_parquet(outp, index=False)
    facts["symbols_today_in_pack"] = len(all_syms_today)
    json.dump(facts, open(factp, "w"), indent=1)
    say("session %s done: %d rows, prev20 %s..%s, skipped %s" % (sess_str, len(both), prev[-1], prev[0], skipped))


CMP_COLS = ["p0", "hi60", "lo60", "y_range", "y_floor", "n_bars_60", "m_first", "n_bars_sofar", "m_last", "n_daily",
            "prev_close", "atr14", "dv_med20", "x_b0", "or20", "v_pk_5m_w60", "v_gk_5m_w60", "rv_today", "zero1_so",
            "rv_d", "rv_w", "rv_w_n", "rv_m", "rv_m_n", "wr_prev", "wr_mean20", "wr_n20", "elig"]
TOL = 1e-4      # relative; the panel stores features as float32 (about 6e-8 relative), prices as float64


def packs_stage(only=None, workers=3):
    os.makedirs(SK, exist_ok=True)
    days = calendar_days()
    todo = [(s, w) for s, w in SESSIONS6 if (only is None or s in only)]
    if workers > 1 and len(todo) > 1:
        procs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "packs", "--only", s, "--workers", "1"])
                 for s, _ in todo]
        # run at most `workers` at a time is not needed for 6 light jobs; wait for all
        rc = [p.wait() for p in procs]
        assert not any(rc), rc
    else:
        for s, w in todo:
            one_session(s, w, days)
    if only is not None:
        return
    # ---- compare
    allb = pd.concat([pd.read_parquet(os.path.join(SK, "rederive_%s.parquet" % s)) for s, _ in SESSIONS6], ignore_index=True)
    rep = []
    for c in CMP_COLS:
        a, b = allb[c].to_numpy(np.float64), allb[c + "_my"].to_numpy(np.float64)
        both_nan = np.isnan(a) & np.isnan(b)
        one_nan = np.isnan(a) ^ np.isnan(b)
        with np.errstate(divide="ignore", invalid="ignore"):
            rel = np.where(both_nan, 0.0, np.abs(a - b) / np.maximum(np.abs(a), 1e-300))
        rel = np.where((a == 0) & (b == 0), 0.0, rel)
        bad = one_nan | (rel > TOL)
        rep.append({"column": c, "rows": len(a), "mismatch_rows": int(bad.sum()), "mismatch_pct": 100 * float(bad.mean()),
                    "one_side_nan": int(one_nan.sum()), "max_rel_diff": float(np.nanmax(np.where(one_nan, np.nan, rel))),
                    "median_rel_diff": float(np.nanmedian(np.where(one_nan, np.nan, rel)))})
    rep = pd.DataFrame(rep)
    rep.to_csv(os.path.join(RES, "skeptic1_rederive_columns.csv"), index=False, float_format="%.4g")
    say(rep.to_string())
    # ---- forecasts + row losses from MY raw-derived inputs against the panel's, with the frozen-equal coefficients
    co = json.load(open(os.path.join(SK, "coefs_P_skeptic1.json")))
    e = allb[(allb["elig"] == 1) & (allb["elig_my"] == 1)].reset_index(drop=True)
    mycols = {c: e[c + "_my"] for c in ["p0", "x_b0", "v_pk_5m_w60", "v_gk_5m_w60", "rv_d", "rv_w", "rv_m", "rv_today",
                                          "wr_mean20", "or20"]}
    mydf = pd.DataFrame({**mycols, "tau": e["tau"]})
    Hm, Hp = predict(mydf, co), predict(e, co)
    fr = []
    for s in SER:
        rel = np.abs(Hm[s] / Hp[s] - 1)
        qm, qp = qlike(e["y_range_my"].to_numpy(np.float64), Hm[s]), qlike(e["y_range"].to_numpy(np.float64), Hp[s])
        fr.append({"series": s, "rows": len(e), "h_mismatch_rows_rel_gt_1e-4": int((rel > TOL).sum()),
                   "h_max_rel_diff": float(rel.max()), "qlike_mean_from_raw": float(qm.mean()),
                   "qlike_mean_from_panel": float(qp.mean()), "qlike_max_abs_row_diff": float(np.abs(qm - qp).max())})
    fr = pd.DataFrame(fr)
    fr.to_csv(os.path.join(RES, "skeptic1_rederive_forecasts.csv"), index=False, float_format="%.6g")
    say(fr.to_string())
    # ---- look-ahead power check: ATR14 with the session's own daily bar included differs on how many rows?
    a, b = allb["atr14_my"].to_numpy(float), allb["atr14_if_own_bar_included"].to_numpy(float)
    facts = {s: json.load(open(os.path.join(SK, "facts_%s.json" % s))) for s, _ in SESSIONS6}
    summ = {"sessions": [{"session": s, "why": w, "sample_rows": facts[s]["sample_rows"],
                          "sample_symbols": facts[s]["sample_symbols"],
                          "own_pack": {k: facts[s]["packs"][s][k] for k in
                                       ("rows", "symbols", "dup_symbol_ts", "wrong_date_rows", "outside_rth_rows",
                                        "utc_first", "utc_last", "et_first", "et_last", "seconds_nonzero",
                                        "nonpos_price_rows", "h_lt_l_rows", "ohlc_outside_hl_rows", "spy_bars",
                                        "n_late330", "median_bars_per_symbol", "pack_universe_source",
                                        "pack_universe_n", "pack_inactive_now", "pack_candidates", "pack_feed",
                                        "pack_adjustment", "pack_fetched_at", "pack_tier", "pack_asked")},
                          "daily_pack": facts[s]["daily_pack"], "census": facts[s]["census"],
                          "pack_symbols_not_in_panel": facts[s]["pack_symbols_not_in_panel"],
                          "prev20_first": facts[s]["prev20_full_sessions"][-1],
                          "prev20_last": facts[s]["prev20_full_sessions"][0],
                          "non_full_skipped": facts[s]["non_full_sessions_skipped"],
                          "non_full_facts": {d: {k: facts[s]["packs"][d][k] for k in ("spy_bars", "spy_last", "n_late330", "et_last")}
                                             for d in facts[s]["non_full_sessions_skipped"]}}
                         for s, w in SESSIONS6],
            "rows_total": int(len(allb)), "rows_elig_panel": int((allb["elig"] == 1).sum()),
            "atr_own_bar_would_change_rows_pct": 100 * float(np.mean(np.abs(b / a - 1) > 1e-9)),
            "packs_downloaded": int(sum(len(f["packs"]) for f in facts.values())),
            "dup_symbol_ts_all_packs": int(sum(p["dup_symbol_ts"] for f in facts.values() for p in f["packs"].values())),
            "outside_rth_rows_all_packs": int(sum(p["outside_rth_rows"] for f in facts.values() for p in f["packs"].values())),
            "wrong_date_rows_all_packs": int(sum(p["wrong_date_rows"] for f in facts.values() for p in f["packs"].values())),
            "seconds_nonzero_all_packs": int(sum(p["seconds_nonzero"] for f in facts.values() for p in f["packs"].values())),
            "tolerance_rel": TOL}
    json.dump(summ, open(os.path.join(RES, "skeptic1_rederive.json"), "w"), indent=1)
    say(json.dumps({k: v for k, v in summ.items() if k != "sessions"}, indent=1))
    for s in summ["sessions"]:
        say(s["session"], s["census"], "skipped", s["non_full_skipped"], s["daily_pack"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["panel", "packs"])
    ap.add_argument("--only", default=None)
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    if a.stage == "panel":
        panel_stage()
    else:
        packs_stage([a.only] if a.only else None, a.workers)
