#!/usr/bin/env python3
"""KQ-01 analyst B — frozen forecast script (HAR-type finalists C23 / C24 + the 5 baselines).

Educational only — not financial advice.  REPORT ONLY: no trade, no R, no simulator, no config change.

What it does (PREREG.md sections 5, 6):
  fit      coefficients from panel_dev.parquet ONLY (elig == 1, purge == 0):
             set F = FIT sessions 2025-04-01..2025-12-31       (scores VALIDATION)
             set P = FIT + VALIDATION 2025-04-01..2026-06-30   (scores HOLDOUT; primary)
  predict  per-row forecasts f_<id> (range) and h_<id> (variance scale) for ANY panel file with the feature
           columns (panel_dev / panel_holdout / panel_live_x), for B0, B0T, B1a, B1b, B2, C23, C24.

Series (pre-registered ids only; nothing added):
  B0   h = kappa * x_b0^2 (one constant, all times);  f = exp(mean(ln y - ln x_b0)) * x_b0
  B0T  per-tau OLS  ln y_range ~ 1 + ln x_b0
  B1a  per-tau OLS  ln y_range ~ 1 + ln wr_prev
  B1b  per-tau OLS  ln y_range ~ 1 + ln wr_mean20
  B2   per-tau OLS  ln y_range ~ 1 + ln x_b0 + ln or20
  C23  per-tau OLS  ln y_range ~ 1 + ln rv_d + ln rv_w + ln rv_m + ln rv_today + ln wr_mean20
  C24  C23 + ln x_b0
  f = exp(X b);  h = s * f^2,  s = mean(y_v / f^2) over the fitting rows (smearing; y_v = y_range^2).
  rv_* are floored at (0.01 / p0)^2 before logs (PREREG section 5).

Holdout hygiene: `predict` refuses a file whose name contains "holdout" unless --stage5 is given, and `fit`
refuses anything but sessions <= 2026-06-30.  This script never reads a target column in `predict`.

Usage:
  python3 frozen_b.py fit     --dev /home/user/kq01-scratch/panel_dev.parquet --set P --out coefs_b_P.json
  python3 frozen_b.py predict --panel <panel.parquet> --coefs coefs_b_P.json --out <forecasts.parquet> [--stage5]
"""
import argparse
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd

TAUS = ["09:50", "10:30", "11:30", "13:00", "14:30"]
FIT_FROM, FIT_TO = "2025-04-01", "2025-12-31"
VAL_FROM, VAL_TO = "2026-01-02", "2026-06-30"
RV_COLS = ["rv_d", "rv_w", "rv_m", "rv_today"]

# regressors per series (an intercept is always added)
SPECS = {
    "B0T": ["x_b0"],
    "B1a": ["wr_prev"],
    "B1b": ["wr_mean20"],
    "B2": ["x_b0", "or20"],
    "C23": ["rv_d", "rv_w", "rv_m", "rv_today", "wr_mean20"],
    "C24": ["rv_d", "rv_w", "rv_m", "rv_today", "wr_mean20", "x_b0"],
}
SERIES = ["B0"] + list(SPECS)
FEATURE_COLS = ["p0", "x_b0", "wr_prev", "wr_mean20", "or20"] + RV_COLS
KEY_COLS = ["symbol", "session", "tau"]


def log_features(df):
    """ln of every regressor, float64. rv_* floored at (0.01/p0)^2 before the log (PREREG s5)."""
    out = {}
    p0 = df["p0"].to_numpy(np.float64)
    fl2 = (0.01 / p0) ** 2
    for c in RV_COLS:
        out[c] = np.log(np.maximum(df[c].to_numpy(np.float64), fl2))
    for c in ["x_b0", "wr_prev", "wr_mean20", "or20"]:
        v = df[c].to_numpy(np.float64)
        with np.errstate(divide="ignore", invalid="ignore"):
            out[c] = np.log(np.where(v > 0, v, np.nan))
    return out


def design(L, cols, idx):
    return np.column_stack([np.ones(idx.sum())] + [L[c][idx] for c in cols])


def fit_coefs(df, target="y_range", label=""):
    """df = fitting rows only (elig == 1, purge == 0, sessions of the set). Returns a JSON-able dict."""
    assert len(df) > 0
    assert (df["elig"] == 1).all() and (df["purge"] == 0).all()
    assert df["session"].max() <= VAL_TO, "fit must never see a session after 2026-06-30"
    L = log_features(df)
    y = df[target].to_numpy(np.float64)
    assert np.isfinite(y).all() and (y > 0).all()
    ly = np.log(y)
    yv = y * y
    tau = df["tau"].to_numpy()
    co = {"label": label, "target": target, "n_rows": int(len(df)),
          "sessions": [str(df["session"].min()), str(df["session"].max())],
          "n_sessions": int(df["session"].nunique()), "series": {}}
    # B0: one constant for all times
    lx = L["x_b0"]
    assert np.isfinite(lx).all()
    co["series"]["B0"] = {"kappa": float(np.mean(yv / np.exp(2 * lx))), "c": float(np.mean(ly - lx))}
    for sid, cols in SPECS.items():
        per = {}
        for t in TAUS:
            idx = tau == t
            X = design(L, cols, idx)
            assert np.isfinite(X).all(), (sid, t)
            yy = ly[idx]
            beta = np.linalg.solve(X.T @ X, X.T @ yy)
            f = np.exp(X @ beta)
            s = float(np.mean(yv[idx] / (f * f)))
            per[t] = {"terms": ["const"] + cols, "beta": [float(b) for b in beta], "s": s, "n": int(idx.sum())}
        co["series"][sid] = per
    return co


def predict(df, co, series=None):
    """Adds nothing to df; returns dict of arrays f_<id>, h_<id> (NaN where an input is missing)."""
    series = series or SERIES
    L = log_features(df)
    tau = df["tau"].to_numpy()
    n = len(df)
    out = {}
    for sid in series:
        f = np.full(n, np.nan)
        h = np.full(n, np.nan)
        if sid == "B0":
            x = np.exp(L["x_b0"])
            f = np.exp(co["series"]["B0"]["c"]) * x
            h = co["series"]["B0"]["kappa"] * x * x
        else:
            for t in TAUS:
                idx = tau == t
                if not idx.any():
                    continue
                c = co["series"][sid][t]
                cols = c["terms"][1:]
                X = design(L, cols, idx)
                ff = np.exp(X @ np.asarray(c["beta"]))
                f[idx] = ff
                h[idx] = c["s"] * ff * ff
        out["f_" + sid] = f
        out["h_" + sid] = h
    return out


def sha256(path):
    hh = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            hh.update(blk)
    return hh.hexdigest()


def load_fit_rows(dev_path, which):
    assert "holdout" not in os.path.basename(dev_path).lower(), "fit reads the dev file only"
    cols = KEY_COLS + ["block", "purge", "elig", "y_range"] + FEATURE_COLS
    df = pd.read_parquet(dev_path, columns=cols)
    hi = FIT_TO if which == "F" else VAL_TO
    keep = (df["elig"] == 1) & (df["purge"] == 0) & (df["session"] >= FIT_FROM) & (df["session"] <= hi)
    return df[keep].reset_index(drop=True)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("fit")
    a.add_argument("--dev", required=True)
    a.add_argument("--set", choices=["F", "P"], default="P")
    a.add_argument("--out", required=True)
    b = sub.add_parser("predict")
    b.add_argument("--panel", required=True)
    b.add_argument("--coefs", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--stage5", action="store_true", help="required to read a holdout file (ONE run, stage 5)")
    args = ap.parse_args()

    if args.cmd == "fit":
        df = load_fit_rows(args.dev, args.set)
        co = fit_coefs(df, label="set " + args.set)
        co["dev_sha256"] = sha256(args.dev)
        co["script_sha256"] = sha256(os.path.abspath(__file__))
        with open(args.out, "w") as fh:
            json.dump(co, fh, indent=1)
        print(f"set {args.set}: {co['n_rows']:,} fitting rows, {co['n_sessions']} sessions "
              f"{co['sessions'][0]}..{co['sessions'][1]} -> {args.out}")
    else:
        if "holdout" in os.path.basename(args.panel).lower() and not args.stage5:
            sys.exit("refusing to open a holdout file without --stage5 (PREREG section 7: ONE run at stage 5)")
        with open(args.coefs) as fh:
            co = json.load(fh)
        import pyarrow.parquet as pq
        have = set(pq.ParquetFile(args.panel).schema_arrow.names)
        extra = [c for c in ["block", "purge", "tier", "elig", "k_idx"] if c in have]
        df = pd.read_parquet(args.panel, columns=KEY_COLS + extra + FEATURE_COLS)   # no target column is read
        out = df[KEY_COLS + extra].copy()
        for k, v in predict(df, co).items():
            out[k] = v
        out.to_parquet(args.out, index=False)
        print(f"{len(out):,} rows, coefs '{co['label']}' -> {args.out}; script sha256 "
              f"{sha256(os.path.abspath(__file__))}")


if __name__ == "__main__":
    main()
