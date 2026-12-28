#!/usr/bin/env python3
"""KQ-01 analyst A - frozen forecast script (PREREG.md sections 5, 6).

Educational only - not financial advice. Research only: forecast scoring on bars, no trades, no simulator.

Given a panel file (same schema as panel_dev.parquet) this script
  1. fits the per-decision-time log-linear calibration on panel_dev ONLY
     (coefficient set F = FIT sessions, or P = FIT + VALIDATION sessions; elig == 1 & purge == 0),
  2. writes per-row forecasts (range forecast f_<id>, variance-scale forecast h_<id>) for the baselines
     B0, B0T, B1a, B1b and analyst A's finalists.
No choice is left open: the series list, the floors, the calibration and the finalists are fixed below.

  python3 frozen_a.py --dev /home/user/kq01-scratch/panel_dev.parquet --panel <panel.parquet> \
      --coef-set P --out <forecasts.parquet> [--coefs-out coefs.json]

Stage 5 (holdout, scored once): --panel panel_holdout.parquet --coef-set P  (S5: --coef-set F).
The module is also imported by analyst_a.py, so validation numbers and frozen forecasts share one code path.
"""
import argparse
import hashlib
import json
import sys

import numpy as np
import pandas as pd

TAUS = ["09:50", "10:30", "11:30", "13:00", "14:30"]
FIT_FROM, FIT_TO = "2025-04-01", "2025-12-31"
VAL_FROM, VAL_TO = "2026-01-02", "2026-06-30"
K_RANGE = 1.5958  # sqrt(8 / pi), PREREG section 5

# id -> (name, kind, column, bar minutes)
#   kind "intra": x = max(K * sqrt(v * 60 / b), 0.01 / p0)
#   kind "daily": x = max(K * sqrt(v * 60 / 390), 0.01 / p0)
#   kind "raw":   x = column as stored (already a range as a fraction of price)
SERIES = {
    "B0T": ("ATR14 per-time calibration", "raw", "x_b0", None),
    "B1a": ("same window yesterday", "raw", "wr_prev", None),
    "B1b": ("same window, trailing 20 sessions", "raw", "wr_mean20", None),
}
_n = 0
for _est in ("pk", "gk", "rs"):
    for _bar in (1, 5):
        for _win in ("w30", "w60", "so"):
            _n += 1
            SERIES["C%02d" % _n] = ("%s-%dm-%s" % (_est.upper(), _bar, _win.upper() if _win != "so" else "SO"),
                                    "intra", "v_%s_%dm_%s" % (_est, _bar, _win), _bar)
SERIES["C19"] = ("YZ-D10", "daily", "v_yz_d10", None)
SERIES["C20"] = ("YZ-D20", "daily", "v_yz_d20", None)
SERIES["C21"] = ("YZrth-D10", "daily", "v_yzrth_d10", None)
SERIES["C22"] = ("YZrth-D20", "daily", "v_yzrth_d20", None)

BASELINES = ["B0", "B0T", "B1a", "B1b"]
CANDIDATES = ["C%02d" % i for i in range(1, 23)]
ALL_IDS = BASELINES + CANDIDATES  # 26 series scored by analyst A (B2, C23, C24 are regressions: analyst B)

# ---- FROZEN after stage 2 (validation QLIKE, coefficient set F). Do not edit after the holdout is opened. ----
FINALISTS = ["C05", "C11"]  # C05 PK-5m-W60 (lowest validation QLIKE of C01-C22); C11 GK-5m-W60 (best other family, beats B0T)
# --------------------------------------------------------------------------------------------------------------

KEYS = ["symbol", "session", "tau"]
BASE_COLS = KEYS + ["m_t", "block", "purge", "elig", "p0", "x_b0"]


def feature_columns(ids):
    cols = []
    for i in ids:
        if i in SERIES and SERIES[i][2] not in cols and SERIES[i][2] not in BASE_COLS:
            cols.append(SERIES[i][2])
    return cols


def raw_x(df, sid):
    """Raw 60-minute range input x of a series and the flag 'x sits on its floor'."""
    _, kind, col, bar = SERIES[sid]
    floor = 0.01 / df["p0"].to_numpy(np.float64)
    v = df[col].to_numpy(np.float64)
    if kind == "intra":
        x0 = K_RANGE * np.sqrt(np.clip(v, 0.0, None) * 60.0 / bar)
    elif kind == "daily":
        x0 = K_RANGE * np.sqrt(np.clip(v, 0.0, None) * 60.0 / 390.0)
    else:
        x0 = v
    on_floor = ~(x0 > floor)
    return np.where(on_floor, floor, x0), on_floor


def fit_mask(df, coef_set):
    s = df["session"]
    if coef_set == "F":
        d = (s >= FIT_FROM) & (s <= FIT_TO)
    elif coef_set == "P":
        d = (s >= FIT_FROM) & (s <= VAL_TO)
    else:
        raise ValueError(coef_set)
    return (d & (df["elig"] == 1) & (df["purge"] == 0)).to_numpy()


def fit_coefs(dev, ids, coef_set="F", mask=None):
    """Calibration on the fitting rows of the dev panel. Returns a JSON-able dict."""
    m = fit_mask(dev, coef_set) if mask is None else mask
    d = dev.loc[m]
    y = d["y_range"].to_numpy(np.float64)
    ly, yv = np.log(y), y * y
    tau = d["tau"].to_numpy()
    out = {"coef_set": coef_set, "n_fit_rows": int(m.sum()), "n_fit_sessions": int(d["session"].nunique()),
           "fit_first": str(d["session"].min()), "fit_last": str(d["session"].max()), "series": {}}
    for sid in ids:
        if sid == "B0":
            xb = d["x_b0"].to_numpy(np.float64)
            out["series"]["B0"] = {"kappa": float(np.mean(yv / (xb * xb))),
                                   "g": float(np.exp(np.mean(ly - np.log(xb)))), "n": int(len(d))}
            continue
        x, _ = raw_x(d, sid)
        lx = np.log(x)
        per = {}
        for t in TAUS:
            k = tau == t
            a_lx, a_ly = lx[k], ly[k]
            mx, my = a_lx.mean(), a_ly.mean()
            b = float(((a_lx - mx) * (a_ly - my)).sum() / ((a_lx - mx) ** 2).sum())
            a = float(my - b * mx)
            f = np.exp(a + b * a_lx)
            s = float(np.mean(yv[k] / (f * f)))
            r2 = float(1.0 - ((a_ly - np.log(f)) ** 2).sum() / ((a_ly - my) ** 2).sum())
            per[t] = {"a": a, "b": b, "s": s, "n": int(k.sum()), "r2_log": r2}
        out["series"][sid] = per
    return out


def forecast(df, coefs, ids):
    """Per-row range forecast f and variance-scale forecast h for each id. Returns {id: (f, h, x_on_floor)}."""
    res = {}
    tau = df["tau"].to_numpy()
    for sid in ids:
        c = coefs["series"][sid]
        if sid == "B0":
            xb = df["x_b0"].to_numpy(np.float64)
            res[sid] = (c["g"] * xb, c["kappa"] * xb * xb, np.zeros(len(df), bool))
            continue
        x, on_floor = raw_x(df, sid)
        lx = np.log(x)
        f = np.full(len(df), np.nan)
        h = np.full(len(df), np.nan)
        for t in TAUS:
            k = tau == t
            ft = np.exp(c[t]["a"] + c[t]["b"] * lx[k])
            f[k] = ft
            h[k] = c[t]["s"] * ft * ft
        res[sid] = (f, h, on_floor)
    return res


def sha256_file(path):
    hsh = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 22), b""):
            hsh.update(blk)
    return hsh.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dev", required=True, help="panel_dev.parquet (the ONLY file calibrations are fitted on)")
    ap.add_argument("--panel", required=True, help="panel to forecast (dev or, at stage 5 only, holdout)")
    ap.add_argument("--coef-set", default="P", choices=["F", "P"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--coefs-out", default=None)
    a = ap.parse_args()
    ids = BASELINES + [f for f in FINALISTS if f in SERIES]
    if len(ids) != len(BASELINES) + len(FINALISTS):
        sys.exit("finalists not frozen: %r" % FINALISTS)
    feats = feature_columns(ids)
    dev = pd.read_parquet(a.dev, columns=BASE_COLS + ["y_range"] + feats)
    assert dev["session"].max() <= VAL_TO and dev["session"].min() >= FIT_FROM, "dev panel has out-of-range dates"
    coefs = fit_coefs(dev, ids, a.coef_set)
    coefs["finalists"] = FINALISTS
    coefs["dev_sha256"] = sha256_file(a.dev)
    coefs["script_sha256"] = sha256_file(__file__)
    del dev
    if a.coefs_out:
        with open(a.coefs_out, "w") as fh:
            json.dump(coefs, fh, indent=1)
    pan = pd.read_parquet(a.panel, columns=BASE_COLS + feats)  # no target column is read here
    fc = forecast(pan, coefs, ids)
    out = pan[KEYS + ["block", "purge", "elig"]].copy()
    for sid in ids:
        f, h, fl = fc[sid]
        out["f_" + sid] = f
        out["h_" + sid] = h
        if sid != "B0":
            out["xfloor_" + sid] = fl.astype(np.int8)
    out.to_parquet(a.out, index=False)
    print("coef set %s fitted on %d rows / %d sessions (%s..%s); wrote %d rows x %d cols -> %s" % (
        a.coef_set, coefs["n_fit_rows"], coefs["n_fit_sessions"], coefs["fit_first"], coefs["fit_last"],
        len(out), out.shape[1], a.out))


if __name__ == "__main__":
    main()
