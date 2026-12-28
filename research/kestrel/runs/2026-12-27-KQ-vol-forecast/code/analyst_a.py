#!/usr/bin/env python3
"""KQ-01 analyst A - estimator horse race on DEV dates (PREREG.md stage 2, non-regression series).

Educational only - not financial advice. Research only; reads panel_dev.parquet ONLY.
Source of every number: 2-year history bars. Fit = FIT sessions (coefficient set F), scored on VALIDATION.

  python3 analyst_a.py --dev /home/user/kq01-scratch/panel_dev.parquet --out <run folder>/results
"""
import argparse
import json
import os

import numpy as np
import pandas as pd

import frozen_a as fz

SPLIT_COLS = {"tau": "tau", "liq": "liq", "price": "price", "month": "month"}


def nw_t(d, lags=5):
    d = np.asarray(d, float)
    T = len(d)
    e = d - d.mean()
    lrv = (e * e).sum() / T
    for l in range(1, lags + 1):
        lrv += 2.0 * (1.0 - l / (lags + 1.0)) * (e[l:] * e[:-l]).sum() / T
    return d.mean() / np.sqrt(lrv / T) if lrv > 0 else np.nan


def compare(lb, lk):
    """lb, lk: per-session mean loss of baseline and candidate (aligned). d = lb - lk (> 0: candidate better)."""
    lb, lk = np.asarray(lb, float), np.asarray(lk, float)
    d = lb - lk
    T = len(d)
    t_plain = d.mean() / (d.std(ddof=1) / np.sqrt(T))
    t_nw = nw_t(d)
    o = np.argsort(-d)
    k1, k2 = o[1:], o[2:]
    return {
        "T": T, "ri_pct": 100 * (1 - lk.mean() / lb.mean()), "mean_d": d.mean(), "t_day": t_plain, "t_nw5": t_nw,
        "t_gate": min(t_plain, t_nw), "share_sessions_better": float((d > 0).mean()),
        "ri_wo_best_pct": 100 * (1 - lk[k1].mean() / lb[k1].mean()), "mean_d_wo_best": d[k1].mean(),
        "ri_wo_top2_pct": 100 * (1 - lk[k2].mean() / lb[k2].mean()), "mean_d_wo_top2": d[k2].mean(),
        "best_session_share": (d.max() / d.sum()) if d.sum() > 0 else np.nan,
    }


def spearman_by_group(gid, ngrp, hmat, y):
    """Cross-sectional Spearman of each column of hmat against y within each group. Returns (ngrp, ncol)."""
    df = pd.DataFrame(hmat)
    df["__y"] = y
    r = df.groupby(gid).rank(method="average").to_numpy(np.float64)
    n = np.bincount(gid, minlength=ngrp).astype(float)
    ry = r[:, -1]
    sy, syy = np.bincount(gid, ry, ngrp), np.bincount(gid, ry * ry, ngrp)
    out = np.empty((ngrp, hmat.shape[1]))
    for j in range(hmat.shape[1]):
        rx = r[:, j]
        sx, sxx, sxy = np.bincount(gid, rx, ngrp), np.bincount(gid, rx * rx, ngrp), np.bincount(gid, rx * ry, ngrp)
        cov = sxy - sx * sy / n
        out[:, j] = cov / np.sqrt((sxx - sx * sx / n) * (syy - sy * sy / n))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dev", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    assert os.path.basename(a.dev) == "panel_dev.parquet", "analyst A reads the dev panel only"
    os.makedirs(a.out, exist_ok=True)
    ids = fz.ALL_IDS
    cols = fz.BASE_COLS + ["y_range", "y_floor", "dv_med20"] + fz.feature_columns(ids)
    dev = pd.read_parquet(a.dev, columns=cols)
    assert dev["session"].max() <= fz.VAL_TO
    assert not dev.duplicated(fz.KEYS).any()

    # ---- coefficient set F (FIT sessions only) ----
    mF = fz.fit_mask(dev, "F")
    assert dev.loc[mF, "block"].eq("FIT").all() and dev.loc[mF, "session"].max() <= fz.FIT_TO
    coefs = fz.fit_coefs(dev, ids, "F")
    rows = []
    for sid in ids:
        c = coefs["series"][sid]
        if sid == "B0":
            rows.append({"id": "B0", "name": "ATR14 one constant", "tau": "all", "a": np.log(c["g"]), "b": 1.0,
                         "s": c["kappa"] / c["g"] ** 2, "kappa": c["kappa"], "n_fit": c["n"]})
        else:
            for t in fz.TAUS:
                rows.append({"id": sid, "name": fz.SERIES[sid][0], "tau": t, "a": c[t]["a"], "b": c[t]["b"],
                             "s": c[t]["s"], "r2_log_fit": c[t]["r2_log"], "n_fit": c[t]["n"]})
    pd.DataFrame(rows).to_csv(os.path.join(a.out, "a_coefs_F.csv"), index=False, float_format="%.6g")
    with open(os.path.join(a.out, "a_coefs_F.json"), "w") as fh:
        json.dump(coefs, fh, indent=1)

    # liquidity cuts: FIT fitting rows only
    cuts = [float(q) for q in np.quantile(dev.loc[mF, "dv_med20"].to_numpy(np.float64), [1 / 3, 2 / 3])]
    with open(os.path.join(a.out, "a_cuts.json"), "w") as fh:
        json.dump({"dv_med20_tercile_cuts": cuts, "from": "elig & not purged FIT rows", "n": int(mF.sum()),
                   "price_buckets": [2, 10, 30, 100]}, fh, indent=1)

    # ---- VALIDATION rows ----
    mV = ((dev["block"] == "VAL") & (dev["elig"] == 1) & (dev["purge"] == 0)).to_numpy()
    val = dev.loc[mV].reset_index(drop=True)
    assert val["session"].min() >= fz.VAL_FROM
    del dev
    y = val["y_range"].to_numpy(np.float64)
    yv, ly = y * y, np.log(y)
    fc = fz.forecast(val, coefs, ids)
    ql = np.empty((len(val), len(ids)))
    ms = np.empty_like(ql)
    hm = np.empty_like(ql)
    xfl = {}
    for j, sid in enumerate(ids):
        f, h, fl = fc[sid]
        r = yv / h
        ql[:, j] = r - np.log(r) - 1.0
        ms[:, j] = (ly - np.log(f)) ** 2
        hm[:, j] = h
        xfl[sid] = fl
    assert np.isfinite(ql).all() and np.isfinite(ms).all()

    val["liq"] = np.select([val["dv_med20"] < cuts[0], val["dv_med20"] < cuts[1]], ["1 low", "2 mid"], "3 high")
    p0 = val["p0"].to_numpy()
    val["price"] = np.select([p0 < 10, p0 < 30, p0 < 100], ["[2,10)", "[10,30)", "[30,100)"], "[100,inf)")
    val["month"] = val["session"].str[:7]
    sess = val["session"].to_numpy()
    Q = pd.DataFrame(ql, columns=ids)
    M = pd.DataFrame(ms, columns=ids)

    # per-session means
    sq = Q.groupby(sess).mean()
    sm = M.groupby(sess).mean()
    sq.round(6).to_csv(os.path.join(a.out, "a_session_qlike.csv"), index_label="session")
    T = len(sq)

    # Spearman per (session, tau) -> mean over tau per session -> mean over sessions
    g = val["session"] + "|" + val["tau"]
    gcodes, guniq = pd.factorize(g)
    sp = spearman_by_group(gcodes, len(guniq), hm, y)
    spdf = pd.DataFrame(sp, columns=ids)
    spdf["session"] = [u.split("|")[0] for u in guniq]
    spdf["tau"] = [u.split("|")[1] for u in guniq]
    ssp = spdf.groupby("session")[ids].mean()
    sp_tau = spdf.groupby("tau")[ids].mean()

    # ---- overall table ----
    tau = val["tau"].to_numpy()
    rows = []
    for j, sid in enumerate(ids):
        r = {"id": sid, "name": "ATR14 one constant (system shape)" if sid == "B0" else fz.SERIES[sid][0],
             "family": "base" if sid.startswith("B") else fz.SERIES[sid][0][:2],
             "n_rows": len(val), "sessions": T, "qlike": sq[sid].mean(), "mse_log": sm[sid].mean(),
             "spearman": ssp[sid].mean(), "bias_yv_over_h": float(np.mean(yv / hm[:, j])),
             "x_on_floor_pct": 100 * float(xfl[sid].mean())}
        for bname in ("B0", "B0T"):
            c = compare(sq[bname].to_numpy(), sq[sid].to_numpy()) if sid != bname else None
            for k in ("ri_pct", "mean_d", "t_day", "t_nw5", "t_gate", "share_sessions_better", "ri_wo_best_pct",
                      "mean_d_wo_best", "ri_wo_top2_pct", "mean_d_wo_top2", "best_session_share"):
                r["%s_vs_%s" % (k, bname)] = c[k] if c else np.nan
            cm = compare(sm[bname].to_numpy(), sm[sid].to_numpy()) if sid != bname else None
            r["mse_ri_pct_vs_%s" % bname] = cm["ri_pct"] if cm else np.nan
            r["mse_t_gate_vs_%s" % bname] = cm["t_gate"] if cm else np.nan
            ds = (ssp[sid] - ssp[bname]).to_numpy()
            r["spearman_diff_vs_%s" % bname] = ds.mean() if sid != bname else np.nan
            r["spearman_t_day_vs_%s" % bname] = (ds.mean() / (ds.std(ddof=1) / np.sqrt(T))) if sid not in (
                bname,) and ds.std() > 0 else np.nan
        rows.append(r)
    ov = pd.DataFrame(rows).sort_values("qlike", ascending=False)  # failures (worst) first
    ov.insert(0, "rank_qlike", ov["qlike"].rank().astype(int))
    ov.to_csv(os.path.join(a.out, "a_overall.csv"), index=False, float_format="%.6g")

    # ---- splits ----
    for sname, col in SPLIT_COLS.items():
        rows = []
        keyv = val[col].to_numpy()
        gq = Q.groupby([keyv, sess]).mean()
        gm = M.groupby([keyv, sess]).mean()
        nrow = pd.Series(keyv).value_counts()
        for lev in sorted(pd.unique(keyv)):
            q, m_ = gq.loc[lev], gm.loc[lev]
            k = keyv == lev
            for j, sid in enumerate(ids):
                r = {sname: lev, "id": sid, "n_rows": int(nrow[lev]), "sessions": len(q), "qlike": q[sid].mean(),
                     "mse_log": m_[sid].mean(), "bias_yv_over_h": float(np.mean(yv[k] / hm[k, j])),
                     "x_on_floor_pct": 100 * float(xfl[sid][k].mean()),
                     "y_floor_pct": 100 * float(val["y_floor"].to_numpy()[k].mean())}
                if sname == "tau":
                    r["spearman"] = sp_tau.loc[lev, sid]
                for bname in ("B0", "B0T"):
                    if sid == bname or len(q) < 8:
                        continue
                    c = compare(q[bname].to_numpy(), q[sid].to_numpy())
                    for kk in ("ri_pct", "mean_d", "t_day", "t_nw5", "t_gate", "share_sessions_better",
                               "mean_d_wo_top2", "best_session_share"):
                        r["%s_vs_%s" % (kk, bname)] = c[kk]
                rows.append(r)
        pd.DataFrame(rows).to_csv(os.path.join(a.out, "a_by_%s.csv" % sname), index=False, float_format="%.6g")

    meta = {"source": "2-year history bars", "fit": [coefs["fit_first"], coefs["fit_last"]],
            "n_fit_rows": coefs["n_fit_rows"], "n_fit_sessions": coefs["n_fit_sessions"],
            "val": [str(val["session"].min()), str(val["session"].max())], "n_val_rows": int(len(val)),
            "n_val_sessions": T, "series_scored": len(ids), "ids": ids,
            "y_floor_pct_val": 100 * float(val["y_floor"].mean()), "liq_cuts": cuts,
            "dev_sha256": fz.sha256_file(a.dev)}
    with open(os.path.join(a.out, "a_meta.json"), "w") as fh:
        json.dump(meta, fh, indent=1)
    print(json.dumps(meta, indent=1))
    pd.set_option("display.width", 250)
    print(ov[["rank_qlike", "id", "name", "qlike", "mse_log", "spearman", "ri_pct_vs_B0", "ri_pct_vs_B0T",
              "t_gate_vs_B0T", "share_sessions_better_vs_B0T", "bias_yv_over_h", "x_on_floor_pct"]].to_string(index=False))


if __name__ == "__main__":
    main()
