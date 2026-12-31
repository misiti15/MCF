#!/usr/bin/env python3
"""KQ-08 build, final stage.  Educational only - not financial advice.

NOTHING IS SCORED.  This script (a) builds the 9 planted positive controls on DEV rows (noise tied to the real
`side` by construction; PREREG section 3) and checks their size with a row-level 10 x 2 table (plant vs side
only: no real feature is involved), (b) counts rows / sessions / missing values / ties, (c) records the spread of
the 60-minute move per clock on DEV (PREREG section 8 asks the Builder for it; no feature is involved),
(d) compares rebuilt feature quantiles with research/primitives/primitives/metric_map.json (features only),
(e) writes sha256 of every file and of the code.  Holdout outcomes: NaN counts and the file hash only.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kq08_load as L  # noqa: E402

OUT = L.SCRATCH
BUILD = os.path.join(os.path.dirname(HERE), "build")
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
TARGETS = {"0002": 0.0002, "0005": 0.0005, "0020": 0.002}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def mi_table(xbin, side):
    """Plug-in MI (nats) of a 10 x 2 table with the Miller-Madow correction."""
    t = np.zeros((10, 2))
    np.add.at(t, (xbin, (side > 0).astype(int)), 1)
    n = t.sum()
    p = t / n
    px, py = p.sum(1, keepdims=True), p.sum(0, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        mi = np.nansum(np.where(p > 0, p * np.log(p / (px * py)), 0.0))
    return float(mi - 9 * 1 / (2 * n)), int(n)


def plant(shape, z, s, at_clock, k):
    if shape == "mono":
        return z + k * s
    if shape == "ushape":
        return z * np.exp(k * s)
    return z + k * s * at_clock


def calibrate(share_clock: float) -> dict:
    """Synthetic only: effect sizes so that the decile x side table holds the target nats.  MI is proportional
    to k^2 for small k, so one large simulation per shape fixes the constant."""
    rng = np.random.default_rng(808)
    n = 8_000_000
    z = rng.standard_normal(n)
    s = np.where(rng.random(n) < 0.5, 1.0, -1.0)
    res = {}
    for shape, k0 in (("mono", 0.08), ("ushape", 0.06)):
        x = plant(shape, z, s, 1.0, k0)
        b = np.minimum((pd.Series(x).rank().to_numpy() - 1) * 10 // n, 9).astype(int)
        mi0, _ = mi_table(b, s)
        res[shape] = {k: float(k0 * np.sqrt(t / mi0)) for k, t in TARGETS.items()}
        res[shape]["_mi_at_k0"] = [k0, mi0]
    res["clock"] = {k: float(res["mono"][k] / np.sqrt(share_clock)) for k in TARGETS}
    return res


def main():
    os.makedirs(BUILD, exist_ok=True)
    rep = {}
    ses = pd.read_csv(os.path.join(OUT, "sessions.csv"))
    dev = L.load_dev(plants=False, check=False)
    hx = L.load_hold_x(check=False)
    dev["session"], hx["session"] = pd.to_datetime(dev["session"]), pd.to_datetime(hx["session"])
    # ------------------------------------------------------------------ planted controls (DEV only)
    side = dev["side"].to_numpy().astype(float)
    at = (dev["ti"].to_numpy() == 4).astype(float)
    cal = calibrate(float(at[side != 0].mean()))
    pl = {"rid": dev["rid"].to_numpy()}
    seed = 11
    chk = {}
    cell = dev["cell"].to_numpy()
    for shape in ("mono", "ushape", "clock"):
        for k in TARGETS:
            z = np.random.default_rng(seed).standard_normal(len(dev))
            x = plant(shape, z, side, at, cal[shape][k]).astype(np.float32)
            name = f"plant_{shape}_{k}"
            pl[name] = x
            pct = pd.Series(x).groupby(cell).rank(pct=True, method="first").to_numpy()
            b = np.minimum((pct * 10 - 1e-9).astype(int), 9)
            ok = side != 0
            mi, n = mi_table(b[ok], side[ok])
            f1 = 0.0                                           # form F1: one table per clock, weighted by rows
            ti_ = dev["ti"].to_numpy()
            for t in range(5):
                k_ = ok & (ti_ == t)
                m_, n_ = mi_table(b[k_], side[k_])
                f1 += m_ * n_ / n
            chk[name] = {"seed": seed, "k": cal[shape][k], "target_nats": TARGETS[k], "row_level_mi_nats": mi,
                         "row_level_mi_by_clock_nats": float(f1), "n": n}
            seed += 1
    pd.DataFrame(pl).to_parquet(os.path.join(OUT, L.FILES["plants"]), compression="zstd", index=False)
    rep["plants"] = {"calibration": cal, "check": chk}
    # ------------------------------------------------------------------ sessions, rows
    K = ses[ses.full == 1]
    rep["sessions"] = {
        "pack_days": int(len(ses)), "full_K": int(len(K)),
        "not_full": ses[ses.full == 0][["session", "spy_bars", "n_late330", "n5v"]].to_dict("records"),
        "K_per_block": K.groupby("block").size().to_dict(),
        "K_per_block_tier": {f"{a}|{b}": int(v) for (a, b), v in K.groupby(["block", "tier"]).size().items()},
        "block_dates": {b: [g.session.min(), g.session.max()] for b, g in K.groupby("block")},
        "dblocks": {b: {"n": int(len(g)), "from": g.session.min(), "to": g.session.max(),
                        "purged_first5": int(g.dpurge.sum())} for b, g in K[K.dblock.notna() & (K.dblock != "")].groupby("dblock")},
        "daily_source": ses.groupby("daily_source").size().to_dict()}
    infos = json.load(open(os.path.join(OUT, "meta", "build_infos.json")))
    rep["dropped_cells"] = [(i["session"], i["dropped_cells"]) for i in infos if i.get("dropped_cells")]
    rep["basis_break_symbol_days"] = int(sum(i["n_basis_break"] for i in infos))

    def rowstats(df, name):
        per = df.groupby("session").size()
        pc = df.groupby("cell").size()
        return {"rows": int(len(df)), "sessions": int(per.size), "symbols": int(df["symbol"].nunique()),
                "rows_per_session": [int(per.min()), float(per.median()), int(per.max())],
                "rows_per_cell": [int(pc.min()), float(pc.median()), int(pc.max())], "cells": int(pc.size),
                "rows_per_clock": {int(k): int(v) for k, v in df.groupby("m_t").size().items()},
                "rows_per_block": {str(k): int(v) for k, v in df.groupby("block", observed=True).size().items()},
                "sessions_per_block": {str(k): int(v) for k, v in df.groupby("block", observed=True)["session"].nunique().items()},
                "sessions_per_tier": {str(k): int(v) for k, v in df.groupby("tier", observed=True)["session"].nunique().items()},
                "rows_per_dblock": {str(k): int(v) for k, v in df.groupby("dblock", observed=True).size().items()},
                "sessions_per_dblock": {str(k): int(v) for k, v in df.groupby("dblock", observed=True)["session"].nunique().items()},
                "flags": {c: int(df[c].sum()) for c in ("ssr", "prev_short", "basis_break")},
                "beta_fit_share": float(df["beta_fit"].mean()), "rid_unique": bool(df["rid"].is_unique)}

    rep["dev"], rep["hold_x"] = rowstats(dev, "dev"), rowstats(hx, "hold_x")
    exp = set(K[K.block.isin(["DEVFIT", "DEVVAL"])].session) - set(dev["session"].dt.strftime("%Y-%m-%d").unique())
    exph = set(K[K.block == "HOLD"].session) - set(hx["session"].dt.strftime("%Y-%m-%d").unique())
    rep["sessions_without_rows"] = {"dev": sorted(exp), "hold": sorted(exph)}
    # ------------------------------------------------------------------ missing values and ties (features only)
    feats = L.FEATS + L.NEG
    miss, ties = {}, {}
    for f in feats:
        miss[f] = {"dev": float(dev[f].isna().mean()), "hold": float(hx[f].isna().mean())}
        m = {}
        for nm, df in (("dev", dev), ("hold", hx)):
            v = df[["cell", f]].dropna()
            m[nm] = float(v.duplicated(["cell", f], keep=False).mean())
            if nm == "dev":
                vc = v[f].value_counts(normalize=True)
                m["top_value"], m["top_share_dev"] = float(vc.index[0]), float(vc.iloc[0])
        ties[f] = m
    rep["missing_share"], rep["tie_share_in_cell"] = miss, ties
    allf = dev[L.FEATS].notna().all(axis=1)
    rep["rows_all_49_present"] = {"dev": float(allf.mean()), "hold": float(hx[L.FEATS].notna().all(axis=1).mean())}
    # ------------------------------------------------------------------ outcomes: counts only (+ DEV spread per clock)
    rep["dev_outcome_missing_share"] = float(dev["y"].isna().mean())
    rep["dev_side_counts"] = {int(k): int(v) for k, v in dev["side"].value_counts().items()}
    rep["dev_size3_counts"] = {int(k): int(v) for k, v in dev["size3"].value_counts().items()}
    rep["dev_y_capped_share"] = float((dev["y"].abs() >= 20).mean())
    sd = {}
    for mt, g in dev.groupby("m_t"):
        sd[int(mt)] = {"sd_r_raw_R": float(g["r_raw_R"].std()), "sd_r_adj_R": float(g["r_adj_R"].std()),
                       "sd_y_R": float(g["y"].std()), "sd_r_raw_bp": float(g["r_raw_bp"].std()),
                       "median_one_r_bp": float(g["one_r_bp"].median()),
                       "median_cost_lr8_r": float(g["cost_lr8_r"].median()),
                       "median_cost_strict_r": float(g["cost_strict_r"].median()),
                       "median_cost_quote_r": float(g["cost_quote_r"].median()),
                       "mean_cost_lr8_r": float(g["cost_lr8_r"].mean()),
                       "mean_cost_strict_r": float(g["cost_strict_r"].mean()),
                       "mean_cost_quote_r": float(g["cost_quote_r"].mean())}
    rep["dev_move_spread_per_clock"] = sd
    hy = pq.read_table(os.path.join(OUT, L.FILES["hold_y"]), columns=["rid", "y"]).to_pandas()   # NaN count only
    assert (hy["rid"].to_numpy() == hx["rid"].to_numpy()).all()
    rep["hold_y"] = {"rows": int(len(hy)), "outcome_missing_share": float(hy["y"].isna().mean())}
    del hy
    # ------------------------------------------------------------------ parity with metric_map.json (features only)
    mm = json.load(open(os.path.join(REPO, "research", "primitives", "primitives", "metric_map.json")))["bands"]
    both = pd.concat([dev[["session", "ti"] + L.A_CONT], hx[["session", "ti"] + L.A_CONT]])
    w = both[(both["session"] >= pd.Timestamp("2026-06-30")) & (both["session"] <= pd.Timestamp("2026-08-25"))]
    par = {}
    for f in L.A_CONT:
        if f not in mm:
            par[f] = None
            continue
        q = mm[f]["quantiles"]
        v = np.sort(w[f].dropna().to_numpy())
        v2 = np.sort(w.loc[w["ti"] > 0, f].dropna().to_numpy())
        cdf = {k: float(np.searchsorted(v, q[k]) / len(v)) for k in ("q10", "q30", "q50", "q70", "q90")}
        cdf2 = {k: float(np.searchsorted(v2, q[k]) / len(v2)) for k in ("q10", "q30", "q50", "q70", "q90")}
        par[f] = {"my_cdf_at_their_cut": cdf,
                  "max_abs_dev": float(max(abs(cdf[k] - int(k[1:]) / 100) for k in cdf)),
                  "max_abs_dev_without_0950": float(max(abs(cdf2[k] - int(k[1:]) / 100) for k in cdf2)),
                  "their_q10_q50_q90": [q["q10"], q["q50"], q["q90"]],
                  "my_q10_q50_q90": [float(np.quantile(v, x)) for x in (0.1, 0.5, 0.9)]}
    rep["metric_map_parity"] = {"sessions": int(w["session"].nunique()), "rows": int(len(w)), "per_metric": par}
    # ------------------------------------------------------------------ hashes
    files = {}
    for k, rel in L.FILES.items():
        p = os.path.join(OUT, rel)
        files[rel] = {"sha256": sha(p), "bytes": os.path.getsize(p), "rows": pq.ParquetFile(p).metadata.num_rows,
                      "columns": pq.ParquetFile(p).metadata.num_columns}
    files["sessions.csv"] = {"sha256": sha(os.path.join(OUT, "sessions.csv")),
                             "bytes": os.path.getsize(os.path.join(OUT, "sessions.csv"))}
    code = {os.path.basename(p): sha(p) for p in sorted(glob.glob(os.path.join(HERE, "*.py")))}
    kq04 = os.path.join(os.path.dirname(os.path.dirname(HERE)), "2026-12-30-KQ-tod-vol-norm", "code", "build_panel.py")
    code["(imported) 2026-12-30-KQ-tod-vol-norm/code/build_panel.py"] = sha(kq04)
    json.dump({"files": files, "code": code}, open(os.path.join(BUILD, "hashes.json"), "w"), indent=1)
    json.dump(rep, open(os.path.join(BUILD, "build_report.json"), "w"), indent=1, default=str)
    ses.to_csv(os.path.join(BUILD, "sessions.csv"), index=False)
    print(json.dumps({k: rep[k] for k in ("sessions", "dev", "hold_x", "hold_y", "rows_all_49_present",
                                          "dev_outcome_missing_share", "dropped_cells")}, indent=1, default=str))


if __name__ == "__main__":
    main()
