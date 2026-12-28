#!/usr/bin/env python3
"""KQ-01 stage 5 - holdout scorer (PREREG.md sections 7, 8). ONE pass, no choices.

Educational only - not financial advice. REPORT ONLY: forecast scoring on bars. No trade, no R, no simulator,
no stop / size / config change. PROT-27 is not touched.

What it does, in one execution:
  1. runs the two FROZEN forecast scripts (code/frozen_a.py, code/frozen_b.py) unchanged: they fit on
     panel_dev.parquet only (coefficient set P = FIT + VALIDATION; set F for sensitivity S5) and write per-row
     forecasts for the panel; the re-fitted coefficients are compared with the files frozen before the holdout
     was opened (results/a_coefs_P.json, results/b_coefs_P.json);
  2. scores the finalists (at most 3, PREREG section 7 rule) and the 5 baselines on the scored rows
     (elig == 1, purge == 0): QLIKE (primary), MSE of log range, Spearman; per-session loss differences with
     day-clustered t, Newey-West(5) t, gate t, without best / top-2 sessions, best-session share; by decision
     time, liquidity tercile, price bucket, bar tier and month;
  3. applies the PASS / PROMISING / FAIL bar literally (against B0T; second line against the literal B0);
  4. the pre-registered holdout sensitivities S1 (y_env, own calibration), S2 (>= 80% of bars so far), S5 (set F),
     S6 (Spearman against other targets);
  5. a plain-terms read-out (descriptive, no gate): spread of realised next-hour range / forecast.

Finalists (PREREG section 7, validation QLIKE, set F):
  pick 1  C24 HAR+ATR   lowest validation QLIKE of all 24 candidates (0.37214)
  pick 2  C05 PK-5m-W60 best fixed formula C01-C22 (0.39208)
  pick 3  C11 GK-5m-W60 next-best from a family not yet picked (GK; 0.40597, beats B0T 0.47138)
  dropped C23 HAR       same family as pick 1 (0.37263, a statistical tie with C24): NOT scored on the holdout.
The frozen_b forecast file also carries f_C23 / h_C23; this script never reads those two columns.

Modes:
  --mode dry      rehearsal on panel_dev (coefficient set F, VALIDATION rows) to check this scorer against the two
                  analysts' validation tables. Never opens the holdout file. Output: <scratch>/dry/.
  --mode holdout  THE stage-5 run. Refuses to run when a finished run is already logged.

  python3 holdout.py --mode dry
  python3 holdout.py --mode holdout
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
RES = os.path.join(RUN, "results")
SCRATCH = "/home/user/kq01-scratch"
DEV = os.path.join(SCRATCH, "panel_dev.parquet")
HOLD = os.path.join(SCRATCH, "panel_holdout.parquet")
SESSIONS = os.path.join(SCRATCH, "sessions.csv")

sys.path.insert(0, HERE)
import frozen_a as fa  # noqa: E402
import frozen_b as fb  # noqa: E402

TAUS = ["09:50", "10:30", "11:30", "13:00", "14:30"]
FINALISTS = ["C24", "C05", "C11"]          # frozen before the holdout is opened (see docstring)
DROPPED = ["C23"]
BASES = ["B0", "B0T", "B1a", "B1b", "B2"]
SER = BASES + FINALISTS
FROM_B = ["B0", "B0T", "B1a", "B1b", "B2", "C24"]   # read from frozen_b's forecast file
FROM_A = ["C05", "C11"]                               # read from frozen_a's forecast file
A_CHECK = ["B0", "B0T", "B1a", "B1b"]                 # baselines both scripts produce (cross-check only)
PAIRS = ([(f, b) for f in FINALISTS for b in ["B0T", "B0", "B1b", "B2", "B1a"]]
         + [("B0T", "B0"), ("B2", "B0T"), ("B1b", "B0T"), ("B1a", "B0T"),
            ("C24", "C05"), ("C24", "C11"), ("C05", "C11")])
TARGETS = ["y_range", "y_env", "y_exc", "y_range120", "y_rangeclose"]
LIQ_CUTS = [37122616.0, 137327952.0]       # results/a_cuts.json == results/b_cuts.json (FIT fitting rows)
NAMES = {"B0": "ATR14, one constant (the system's shape)", "B0T": "ATR14, per-time scale (gate baseline)",
         "B1a": "same window yesterday", "B1b": "same window, 20-session mean", "B2": "ATR14 + opening range",
         "C24": "HAR + ATR14", "C05": "Parkinson 5-min, last 60 min", "C11": "Garman-Klass 5-min, last 60 min"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 22), b""):
            h.update(blk)
    return h.hexdigest()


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
    """sb, sc = per-session mean loss of baseline / candidate. d = baseline - candidate (PREREG section 8)."""
    sb, sc = sb.align(sc, join="inner")
    d = (sb - sc).to_numpy()
    b, c = sb.to_numpy(), sc.to_numpy()
    T = len(d)
    o = {"T": T, "base_mean": b.mean(), "cand_mean": c.mean(), "RI_pct": 100 * (1 - c.mean() / b.mean()),
         "mean_d": d.mean(), "share_sessions_d_pos": float((d > 0).mean())}
    sd = d.std(ddof=1) if T > 1 else 0.0
    o["t_day"] = d.mean() / (sd / np.sqrt(T)) if sd > 0 else np.nan
    o["t_nw5"] = nw_t(d)
    o["gate_t"] = np.nanmin([o["t_day"], o["t_nw5"]]) if not (np.isnan(o["t_day"]) and np.isnan(o["t_nw5"])) else np.nan
    order = np.argsort(-d)
    for k, nm in [(1, "wo_best"), (2, "wo_top2")]:
        keep = order[k:]
        if len(keep):
            o["RI_pct_" + nm] = 100 * (1 - c[keep].mean() / b[keep].mean())
            o["mean_d_" + nm] = d[keep].mean()
    o["best_session"] = sb.index[order[0]]
    o["best_session_share"] = d.max() / d.sum() if d.sum() > 0 else np.nan
    return o


def spearman_groups(g, cols, y):
    """Within-group Spearman of each column of `cols` (dict id -> array) with y. g = integer group codes.
    Returns DataFrame indexed by group code."""
    gs = pd.Series(g)

    def crank(v):
        r = pd.Series(v).groupby(gs).rank()
        return (r - r.groupby(gs).transform("mean")).to_numpy()
    ry = crank(y)
    syy = pd.Series(ry * ry).groupby(gs).sum()
    out = {}
    for k, v in cols.items():
        rx = crank(v)
        num = pd.Series(rx * ry).groupby(gs).sum()
        sxx = pd.Series(rx * rx).groupby(gs).sum()
        out[k] = num / np.sqrt(sxx * syy)
    return pd.DataFrame(out)


def run_frozen(panel, coef_set, tag, tmp, stage5):
    """Run both frozen scripts as they are (CLI). Returns paths of the two forecast files and coefficient files."""
    py = sys.executable
    fa_out = os.path.join(tmp, f"fc_a_{tag}.parquet")
    fa_co = os.path.join(tmp, f"coefs_a_{tag}.json")
    fb_out = os.path.join(tmp, f"fc_b_{tag}.parquet")
    fb_co = os.path.join(tmp, f"coefs_b_{tag}.json")
    for cmd in (
        [py, os.path.join(HERE, "frozen_a.py"), "--dev", DEV, "--panel", panel, "--coef-set", coef_set,
         "--out", fa_out, "--coefs-out", fa_co],
        [py, os.path.join(HERE, "frozen_b.py"), "fit", "--dev", DEV, "--set", coef_set, "--out", fb_co],
        [py, os.path.join(HERE, "frozen_b.py"), "predict", "--panel", panel, "--coefs", fb_co, "--out", fb_out]
        + (["--stage5"] if stage5 else []),
    ):
        r = subprocess.run(cmd, capture_output=True, text=True)
        print("  $", " ".join(os.path.basename(c) if c.endswith(".py") else c for c in cmd[1:]))
        print("   ", r.stdout.strip().replace("\n", "\n    "))
        if r.returncode != 0:
            raise RuntimeError("frozen script failed: %s\n%s" % (cmd, r.stderr))
    return fa_out, fa_co, fb_out, fb_co


def coef_diff_a(new, old):
    mx = 0.0
    for sid, per in new["series"].items():
        o = old["series"][sid]
        if sid == "B0":
            mx = max(mx, abs(per["kappa"] - o["kappa"]), abs(per["g"] - o["g"]))
        else:
            for t in TAUS:
                for k in ("a", "b", "s"):
                    mx = max(mx, abs(per[t][k] - o[t][k]))
    return mx


def coef_diff_b(new, old):
    mx = 0.0
    for sid, per in new["series"].items():
        o = old["series"][sid]
        if sid == "B0":
            mx = max(mx, abs(per["kappa"] - o["kappa"]), abs(per["c"] - o["c"]))
        else:
            for t in TAUS:
                mx = max(mx, abs(per[t]["s"] - o[t]["s"]), float(np.max(np.abs(np.array(per[t]["beta"]) - np.array(o[t]["beta"])))))
    return mx


def losses(y, f, h):
    yv = y * y
    r = yv / h
    return r - np.log(r) - 1, (np.log(y) - np.log(f)) ** 2, r


def load_forecasts(pan, fa_out, fb_out):
    """Read the frozen forecast files (never the dropped finalist's columns) and align them to the panel rows."""
    a_cols = fa.KEYS + [p + s for s in FROM_A + A_CHECK for p in ("f_", "h_")] + ["xfloor_" + s for s in FROM_A]
    b_cols = fb.KEY_COLS + [p + s for s in FROM_B for p in ("f_", "h_")]
    A = pd.read_parquet(fa_out, columns=a_cols)
    B = pd.read_parquet(fb_out, columns=b_cols)
    for X in (A, B):
        assert len(X) == len(pan)
        for k in ("symbol", "session", "tau"):
            assert (X[k].to_numpy() == pan[k].to_numpy()).all(), "forecast file rows not aligned with the panel"
    F = {}
    for s in FROM_B:
        F[s] = (B["f_" + s].to_numpy(np.float64), B["h_" + s].to_numpy(np.float64))
    for s in FROM_A:
        F[s] = (A["f_" + s].to_numpy(np.float64), A["h_" + s].to_numpy(np.float64))
    chk = {s: (A["f_" + s].to_numpy(np.float64), A["h_" + s].to_numpy(np.float64)) for s in A_CHECK}
    xfl = {s: A["xfloor_" + s].to_numpy() for s in FROM_A}
    return F, chk, xfl


def verdict_line(comp, cand, base, levels):
    """The six PREREG conditions for `cand` against `base` (QLIKE)."""
    q = comp[(comp["loss"] == "QLIKE") & (comp["cand"] == cand) & (comp["base"] == base)]
    a = q[q["split"] == "all"].iloc[0]
    bt = q[q["split"] == "tau"]
    bl = q[q["split"] == "tercile"]
    n_tau_pos = int((bt["mean_d"] > 0).sum())
    n_liq_pos = int((bl["mean_d"] > 0).sum())
    c1 = bool(a["RI_pct"] >= 5.0)
    c2 = bool(a["gate_t"] >= 3.0)
    c3 = n_tau_pos >= 4
    c4 = n_liq_pos == len(bl) == 3
    c5 = bool(a["mean_d_wo_top2"] > 0 and (a["best_session_share"] < 0.5))
    c6 = bool(levels[cand] < levels["B0"])
    if all([c1, c2, c3, c4, c5, c6]):
        v = "PASS"
    elif a["RI_pct"] >= 2.0 and a["gate_t"] >= 2.0:
        v = "PROMISING"
    else:
        v = "FAIL"
    return {"cand": cand, "base": base, "T": int(a["T"]), "RI_pct": a["RI_pct"], "mean_d": a["mean_d"],
            "t_day": a["t_day"], "t_nw5": a["t_nw5"], "gate_t": a["gate_t"],
            "share_sessions_d_pos": a["share_sessions_d_pos"], "RI_pct_wo_best": a["RI_pct_wo_best"],
            "RI_pct_wo_top2": a["RI_pct_wo_top2"], "mean_d_wo_top2": a["mean_d_wo_top2"],
            "best_session": a["best_session"], "best_session_share": a["best_session_share"],
            "n_tau_positive": n_tau_pos, "n_tercile_positive": n_liq_pos,
            "qlike_cand": levels[cand], "qlike_B0": levels["B0"],
            "c1_RI_ge_5": c1, "c2_gate_t_ge_3": c2, "c3_tau_4_of_5": c3, "c4_every_tercile": c4,
            "c5_one_big_day": c5, "c6_below_literal_B0": c6, "verdict": v}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", required=True, choices=["dry", "holdout"])
    ap.add_argument("--technical-rerun", default=None,
                    help="reason text; allows a second holdout execution ONLY after a logged technical crash")
    args = ap.parse_args()
    dry = args.mode == "dry"
    if dry:
        panel, coef_set, block, out, pre, tmp = DEV, "F", "VAL", os.path.join(SCRATCH, "dry"), "dry_", os.path.join(SCRATCH, "dry")
        assert "holdout" not in panel
    else:
        panel, coef_set, block, out, pre, tmp = HOLD, "P", "HOLD", RES, "holdout_", os.path.join(SCRATCH, "stage5")
    os.makedirs(out, exist_ok=True)
    os.makedirs(tmp, exist_ok=True)
    runlog = os.path.join(RES, "holdout_runlog.jsonl")
    if not dry:
        prev = [json.loads(x) for x in open(runlog)] if os.path.exists(runlog) else []
        if any(p.get("status") == "finished" for p in prev):
            sys.exit("a finished holdout run is already logged in %s: the holdout is scored ONCE" % runlog)
        if prev and not args.technical_rerun:
            sys.exit("an unfinished holdout attempt is logged; pass --technical-rerun '<bug fixed>' to continue")
        with open(runlog, "a") as fh:
            fh.write(json.dumps({"status": "started", "utc": dt.datetime.utcnow().isoformat(timespec="seconds"),
                                 "holdout_py_sha256": sha256(os.path.abspath(__file__)),
                                 "technical_rerun": args.technical_rerun}) + "\n")

    meta = {"mode": args.mode, "coef_set": coef_set, "finalists": FINALISTS, "dropped_not_scored": DROPPED,
            "sha256": {"frozen_a.py": sha256(os.path.join(HERE, "frozen_a.py")),
                       "frozen_b.py": sha256(os.path.join(HERE, "frozen_b.py")),
                       "holdout.py": sha256(os.path.abspath(__file__)),
                       "panel_dev.parquet": sha256(DEV)}}
    assert meta["sha256"]["frozen_a.py"] == "093e66459b2b470d95c17c833a1914a220462b729ec0a6bb547ea4b91e67f6f2"
    assert meta["sha256"]["frozen_b.py"] == "88ada7ccdb1c9ee26ed2aa03c3af31f7843554a6d567e05bc8eb34afc731f85a"
    assert meta["sha256"]["panel_dev.parquet"] == "781323a487019bb523a28b3582abc3d13aa9ff2d86cc0bc3d3f6ea63662353bd"
    if not dry:
        meta["sha256"]["panel_holdout.parquet"] = sha256(HOLD)
        meta["sha256"]["a_coefs_P.json (frozen before the run)"] = sha256(os.path.join(RES, "a_coefs_P.json"))
        meta["sha256"]["b_coefs_P.json (frozen before the run)"] = sha256(os.path.join(RES, "b_coefs_P.json"))

    # ------------------------------------------------------------------ 1. frozen scripts
    print("== frozen scripts, coefficient set", coef_set)
    fa_out, fa_co, fb_out, fb_co = run_frozen(panel, coef_set, coef_set, tmp, stage5=not dry)
    with open(fa_co) as fh:
        coA = json.load(fh)
    with open(fb_co) as fh:
        coB = json.load(fh)
    with open(os.path.join(RES, f"a_coefs_{coef_set}.json")) as fh:
        dA = coef_diff_a(coA, json.load(fh))
    with open(os.path.join(RES, f"b_coefs_{coef_set}.json")) as fh:
        dB = coef_diff_b(coB, json.load(fh))
    print(f"  re-fitted coefficients vs the frozen files: max abs difference A {dA:.2e}, B {dB:.2e}")
    assert dA < 1e-9 and dB < 1e-9, "re-fitted coefficients differ from the frozen coefficient files"
    meta["coef_refit_max_abs_diff"] = {"A": dA, "B": dB}
    meta["fit"] = {"A_rows": coA["n_fit_rows"], "A_sessions": coA["n_fit_sessions"], "A_first": coA["fit_first"],
                   "A_last": coA["fit_last"], "B_rows": coB["n_rows"], "B_sessions": coB["n_sessions"],
                   "B_first": coB["sessions"][0], "B_last": coB["sessions"][1]}
    assert coA["fit_last"] <= "2026-06-30" and coB["sessions"][1] <= "2026-06-30"
    if not dry:
        for src, nm in ((fa_co, "holdout_a_coefs_P_refit.json"), (fb_co, "holdout_b_coefs_P_refit.json")):
            with open(src) as fh, open(os.path.join(RES, nm), "w") as fo:
                fo.write(fh.read())

    # ------------------------------------------------------------------ 2. panel + forecasts
    pcols = (["symbol", "session", "tau", "m_t", "block", "purge", "tier", "elig", "dv_med20", "n_bars_sofar",
              "p0", "x_b0", "y_floor", "n_bars_60"] + TARGETS + fb.RV_COLS)
    pan = pd.read_parquet(panel, columns=pcols)
    F, chk, xfl = load_forecasts(pan, fa_out, fb_out)
    keep = ((pan["elig"] == 1) & (pan["purge"] == 0) & (pan["block"] == block)).to_numpy()
    meta["panel_rows"] = int(len(pan))
    meta["panel_sessions"] = int(pan["session"].nunique())
    meta["purge_sessions"] = sorted(pan.loc[(pan["purge"] == 1) & (pan["block"] == block), "session"].unique().tolist())
    val = pan[keep].reset_index(drop=True)
    F = {s: (f[keep], h[keep]) for s, (f, h) in F.items()}
    chk = {s: (f[keep], h[keep]) for s, (f, h) in chk.items()}
    xfl = {s: v[keep] for s, v in xfl.items()}
    del pan
    if not dry:
        assert val["session"].min() > "2026-06-30", "holdout rows must be after the fitting window"
    y = val["y_range"].to_numpy(np.float64)
    assert np.isfinite(y).all() and (y > 0).all()
    for s in SER:
        assert np.isfinite(F[s][0]).all() and np.isfinite(F[s][1]).all() and (F[s][1] > 0).all(), s
    meta["baseline_crosscheck_max_rel_diff_h (frozen_a vs frozen_b)"] = {
        s: float(np.max(np.abs(chk[s][1] / F[s][1] - 1))) for s in A_CHECK}
    print("  baselines, frozen_a vs frozen_b, max rel diff of h:", meta["baseline_crosscheck_max_rel_diff_h (frozen_a vs frozen_b)"])

    val["tercile"] = np.where(val["dv_med20"] < LIQ_CUTS[0], "T1_low", np.where(val["dv_med20"] < LIQ_CUTS[1], "T2_mid", "T3_high"))
    p0 = val["p0"].to_numpy()
    val["price"] = np.select([p0 < 10, p0 < 30, p0 < 100], ["p002_10", "p010_30", "p030_100"], "p100_up")
    val["month"] = val["session"].str.slice(0, 7)
    sess = val["session"]
    T_all = int(sess.nunique())
    meta.update({"scored_rows": int(len(val)), "scored_sessions": T_all, "scored_first": str(sess.min()),
                 "scored_last": str(sess.max()),
                 "scored_by_tier": {k: {"rows": int(v.sum()), "sessions": int(sess[v].nunique())}
                                    for k, v in ((t, (val["tier"] == t).to_numpy()) for t in sorted(val["tier"].unique()))},
                 "y_floor_share_pct": 100 * float(val["y_floor"].mean())})
    print(f"== scored rows {len(val):,} / {T_all} sessions {sess.min()}..{sess.max()}  y_floor {meta['y_floor_share_pct']:.4f}%")

    S = {}
    for s in SER:
        q, m, r = losses(y, F[s][0], F[s][1])
        S["q_" + s], S["m_" + s], S["r_" + s] = q, m, r
    S = pd.DataFrame(S)

    # Spearman per (session, tau); mean over the tau of a session
    gcode, guniq = pd.factorize(val["session"] + "|" + val["tau"])
    ginfo = pd.DataFrame({"session": [g.split("|")[0] for g in guniq], "tau": [g.split("|")[1] for g in guniq]})

    def sp_tables(ix, yy):
        """per-(session,tau) and per-session Spearman of h_<id> with yy over rows ix."""
        r = spearman_groups(gcode[ix], {s: F[s][1][ix] for s in SER}, yy[ix])
        r = r.join(ginfo, how="left")
        return r, r.groupby("session")[SER].mean()
    all_ix = np.ones(len(val), bool)
    sp_g, sp_sess = sp_tables(all_ix, y)

    # ------------------------------------------------------------------ 3. levels
    qs = S[["q_" + s for s in SER]].groupby(sess).mean()
    ms = S[["m_" + s for s in SER]].groupby(sess).mean()
    sl = pd.concat([qs, ms, sp_sess.add_prefix("sp_")], axis=1)
    sl.insert(0, "tier", val.groupby("session")["tier"].first())
    sl.insert(1, "n_rows", val.groupby("session").size())
    sl.to_csv(os.path.join(out, pre + "session_loss.csv"), float_format="%.6g")

    def level_rows(tag, value, ix):
        rows = []
        se = sess[ix]
        spv = sp_g[np.isin(sp_g["session"], se.unique())]
        if tag == "tau":
            spv = spv[spv["tau"] == value]
        for s in SER:
            rows.append({"split": tag, "value": value, "series": s, "name": NAMES[s],
                         "kind": "finalist" if s in FINALISTS else "baseline", "T_sessions": int(se.nunique()),
                         "n_rows": int(ix.sum()), "QLIKE": S.loc[ix, "q_" + s].groupby(se).mean().mean(),
                         "MSE_log": S.loc[ix, "m_" + s].groupby(se).mean().mean(),
                         "Spearman": spv.groupby("session")[s].mean().mean(),
                         "bias_mean_yv_over_h": S.loc[ix, "r_" + s].mean(),
                         "y_floor_share_pct": 100 * val.loc[ix, "y_floor"].mean(),
                         "x_on_floor_pct": 100 * xfl[s][ix].mean() if s in xfl else np.nan})
        return rows
    lev = level_rows("all", "all", all_ix)
    for t in TAUS:
        lev += level_rows("tau", t, (val["tau"] == t).to_numpy())
    for t in sorted(val["tier"].unique()):
        lev += level_rows("tier", t, (val["tier"] == t).to_numpy())
    lev = pd.DataFrame(lev)
    lev.to_csv(os.path.join(out, pre + "levels.csv"), index=False, float_format="%.6g")
    L_all = lev[lev["split"] == "all"].set_index("series")
    print(L_all[["QLIKE", "MSE_log", "Spearman", "bias_mean_yv_over_h"]].sort_values("QLIKE", ascending=False).to_string())

    # ------------------------------------------------------------------ 4. comparisons
    comp = []
    splits = [("all", None), ("tau", "tau"), ("tercile", "tercile"), ("price", "price"), ("tier", "tier"), ("month", "month")]
    spl_sp = {}
    for kind, col in splits:
        groups = [("all", all_ix)] if col is None else [(v, (val[col] == v).to_numpy()) for v in sorted(val[col].unique())]
        for v, ix in groups:
            se = sess[ix]
            for loss, p in (("QLIKE", "q_"), ("MSE_log", "m_")):
                per = S.loc[ix, [p + s for s in SER]].groupby(se).mean()
                for c, b in PAIRS:
                    comp.append({"loss": loss, "split": kind, "value": v, "cand": c, "base": b,
                                 "n_rows": int(ix.sum()), **compare(per[p + b], per[p + c])})
            # Spearman (higher = better): d = cand - base per session
            if kind in ("all", "tier", "month"):
                sps = sp_sess.loc[sorted(se.unique())]
            elif kind == "tau":
                sps = sp_g[sp_g["tau"] == v].set_index("session")[SER]
            else:
                sps = sp_tables(ix, y)[1]
            spl_sp[(kind, v)] = sps
            for c, b in PAIRS:
                d = (sps[c] - sps[b]).to_numpy()
                T = len(d)
                sd = d.std(ddof=1) if T > 1 else 0.0
                comp.append({"loss": "Spearman(higher=better)", "split": kind, "value": v, "cand": c, "base": b,
                             "n_rows": int(ix.sum()), "T": T, "base_mean": sps[b].mean(), "cand_mean": sps[c].mean(),
                             "mean_d": d.mean(), "t_day": d.mean() / (sd / np.sqrt(T)) if sd > 0 else np.nan,
                             "t_nw5": nw_t(d), "share_sessions_d_pos": float((d > 0).mean())})
    # bar tier crossed with decision time / liquidity tercile (QLIKE only; descriptive detail of the tier split)
    for col in ("tau", "tercile"):
        for tv in sorted(val["tier"].unique()):
            for v in sorted(val[col].unique()):
                ix = ((val["tier"] == tv) & (val[col] == v)).to_numpy()
                per = S.loc[ix, ["q_" + s for s in SER]].groupby(sess[ix]).mean()
                for c, b in PAIRS:
                    comp.append({"loss": "QLIKE", "split": "tier_x_" + col, "value": f"{tv}|{v}", "cand": c, "base": b,
                                 "n_rows": int(ix.sum()), **compare(per["q_" + b], per["q_" + c])})
    comp = pd.DataFrame(comp)
    comp.to_csv(os.path.join(out, pre + "compare.csv"), index=False, float_format="%.6g")
    show = comp[(comp["loss"] == "QLIKE") & (comp["split"] == "all")]
    print(show[["cand", "base", "T", "base_mean", "cand_mean", "RI_pct", "t_day", "t_nw5", "gate_t", "RI_pct_wo_best",
                "RI_pct_wo_top2", "mean_d_wo_top2", "best_session_share", "share_sessions_d_pos"]].to_string(index=False))

    # ------------------------------------------------------------------ 5. verdict (literal)
    levels = L_all["QLIKE"].to_dict()
    ver = []
    for f in FINALISTS:
        ver.append({"line": "gate (vs B0T)", **verdict_line(comp, f, "B0T", levels)})
        ver.append({"line": "includes the clock (vs literal B0; not the verdict)", **verdict_line(comp, f, "B0", levels)})
    ver = pd.DataFrame(ver)
    ver.to_csv(os.path.join(out, pre + "verdict.csv"), index=False, float_format="%.6g")
    print(ver[["line", "cand", "RI_pct", "gate_t", "n_tau_positive", "n_tercile_positive", "c5_one_big_day",
               "c6_below_literal_B0", "verdict"]].to_string(index=False))

    # INFRA conditions
    ses = pd.read_csv(SESSIONS)
    hb = ses[ses["block"] == ("HOLD" if not dry else "VAL")]
    infra = {"scored_sessions": T_all, "scored_sessions_ge_90": T_all >= 90,
             "block_sessions_with_pack": int(len(hb)), "block_sessions_not_full": int((hb["full"] == 0).sum()),
             "not_full_share_pct": 100 * float((hb["full"] == 0).mean()),
             "not_full_le_10pct": float((hb["full"] == 0).mean()) <= 0.10,
             "y_floor_share_pct": meta["y_floor_share_pct"], "y_floor_le_2pct": meta["y_floor_share_pct"] <= 2.0,
             "atr14_reproduced": "yes: ANALYST_C.md (Live t1s1 lots, 99.9% within 3%); BUILD.md item 4"}
    infra["INFRA"] = not (infra["scored_sessions_ge_90"] and infra["not_full_le_10pct"] and infra["y_floor_le_2pct"])
    meta["infra"] = infra
    print("INFRA check:", infra)

    # floors of the HAR inputs on scored rows
    fl2 = (0.01 / val["p0"].to_numpy(np.float64)) ** 2
    meta["floor_share_pct_scored_rows"] = {c: 100 * float((val[c].to_numpy(np.float64) <= fl2).mean()) for c in fb.RV_COLS}
    meta["floor_share_pct_scored_rows"].update({"x_" + s: 100 * float(xfl[s].mean()) for s in xfl})

    # ------------------------------------------------------------------ 6. sensitivities (no gate)
    sens = []

    def add(tag, Q, sessx, note, series=SER):
        per = Q.groupby(sessx).mean()
        for s in series:
            sens.append({"check": tag, "what": "level", "cand": s, "base": "", "T": len(per), "n_rows": len(Q),
                         "QLIKE": per["q_" + s].mean(), "note": note})
        for c, b in PAIRS:
            if c in series and b in series:
                sens.append({"check": tag, "what": "compare", "cand": c, "base": b, "n_rows": len(Q), "note": note,
                             **compare(per["q_" + b], per["q_" + c])})

    qcols = ["q_" + s for s in SER]
    add("S0 main", S[qcols], sess, f"set {coef_set}, y_range")

    # S1: target y_env with its own calibration (same fitting rows, frozen fit functions, target column swapped)
    dcols = list(dict.fromkeys(fa.BASE_COLS + fa.feature_columns(A_CHECK + FROM_A) + fb.KEY_COLS
                               + ["block", "purge", "elig", "y_env"] + fb.FEATURE_COLS))
    dev = pd.read_parquet(DEV, columns=dcols)
    assert dev["session"].max() <= "2026-06-30"
    hi = fa.FIT_TO if coef_set == "F" else fa.VAL_TO
    fitm = ((dev["elig"] == 1) & (dev["purge"] == 0) & (dev["session"] >= fa.FIT_FROM) & (dev["session"] <= hi)).to_numpy()
    devf = dev[fitm].reset_index(drop=True)
    del dev
    assert len(devf) == coA["n_fit_rows"] == coB["n_rows"]
    devf["y_range"] = devf["y_env"]                      # frozen_a.fit_coefs reads the column named y_range
    coEa = fa.fit_coefs(devf, A_CHECK + FROM_A, coef_set, mask=np.ones(len(devf), bool))
    coEb = fb.fit_coefs(devf, target="y_env", label=f"set {coef_set}, target y_env")
    ye = val["y_env"].to_numpy(np.float64)
    pan2 = pd.read_parquet(panel, columns=list(dict.fromkeys(
        fa.BASE_COLS + fa.feature_columns(FROM_A) + fb.KEY_COLS + fb.FEATURE_COLS)))[keep].reset_index(drop=True)
    assert (pan2["symbol"].to_numpy() == val["symbol"].to_numpy()).all()
    Pa = fa.forecast(pan2, coEa, FROM_A)
    Pb = fb.predict(pan2, coEb, FROM_B)
    del devf
    SE = {}
    for s in SER:
        f, h = (Pa[s][0], Pa[s][1]) if s in FROM_A else (Pb["f_" + s], Pb["h_" + s])
        SE["q_" + s] = losses(ye, f, h)[0]
    add("S1 y_env", pd.DataFrame(SE), sess, f"target y_env, own calibration on set {coef_set} fitting rows")

    # S2: rows with n_bars_sofar >= 0.8 m_t (scored rows only; coefficients unchanged)
    ix2 = (val["n_bars_sofar"] >= 0.8 * val["m_t"]).to_numpy()
    add("S2 bars>=80%", S.loc[ix2, qcols], sess[ix2], f"{100 * ix2.mean():.1f}% of scored rows")

    # S5 (holdout only): coefficient set F, no refit on validation
    if not dry:
        print("== S5: frozen scripts, coefficient set F")
        fa5, fa5c, fb5, fb5c = run_frozen(panel, "F", "F", tmp, stage5=True)
        with open(fa5c) as fh, open(os.path.join(RES, "a_coefs_F.json")) as fo:
            d5a = coef_diff_a(json.load(fh), json.load(fo))
        with open(fb5c) as fh, open(os.path.join(RES, "b_coefs_F.json")) as fo:
            d5b = coef_diff_b(json.load(fh), json.load(fo))
        assert d5a < 1e-9 and d5b < 1e-9
        pk = pd.read_parquet(panel, columns=["symbol", "session", "tau"])
        F5, _, _ = load_forecasts(pk, fa5, fb5)
        del pk
        S5 = {}
        for s in SER:
            S5["q_" + s] = losses(y, F5[s][0][keep], F5[s][1][keep])[0]
        S5 = pd.DataFrame(S5)
        add("S5 set F", S5, sess, "coefficient set F (FIT only), no refit on validation")
        for t in TAUS:
            ixt = (val["tau"] == t).to_numpy()
            per = S5.loc[ixt].groupby(sess[ixt]).mean()
            for f in FINALISTS:
                sens.append({"check": "S5 set F", "what": "compare tau " + t, "cand": f, "base": "B0T",
                             "n_rows": int(ixt.sum()), "note": "by decision time", **compare(per["q_B0T"], per["q_" + f])})
    sens = pd.DataFrame(sens)
    sens.to_csv(os.path.join(out, pre + "sens.csv"), index=False, float_format="%.6g")
    sh = sens[(sens["what"] == "compare") & (sens["base"] == "B0T") & (sens["cand"].isin(FINALISTS))]
    print(sh[["check", "cand", "base", "T", "n_rows", "RI_pct", "gate_t", "mean_d_wo_top2", "note"]].to_string(index=False))

    # S6: Spearman of h against the other targets (rank only, no recalibration)
    s6 = []
    for tg in TARGETS:
        yy = val[tg].to_numpy(np.float64)
        r = sp_tables(all_ix, yy)[1]
        for s in SER:
            s6.append({"target": tg, "series": s, "Spearman": r[s].mean()})
    s6 = pd.DataFrame(s6).pivot(index="series", columns="target", values="Spearman")[TARGETS].loc[SER]
    s6.to_csv(os.path.join(out, pre + "s6_spearman_targets.csv"), float_format="%.4f")
    print(s6.to_string(float_format="%.4f"))

    # ------------------------------------------------------------------ 7. plain terms (descriptive; no gate)
    # ratio = realised next-60-min range / range forecast f. "as calibrated" = f as fitted on dev (no holdout
    # information). "median-centred" = the same ratio divided by its own pooled median on the scored rows (one
    # constant per series, so only the SPREAD is compared: what a stop sized as a constant x forecast would face).
    rr = []

    def ratio_rows(tag, value, ix):
        for s in ["B0", "B0T", "B2"] + FINALISTS:
            r = y[ix] / F[s][0][ix]
            lr = np.log(r)
            qv = np.quantile(r, [0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95])
            med_all = np.median(y / F[s][0])          # one constant per series (whole scored set)
            rc = r / med_all
            rr.append({"split": tag, "value": value, "series": s, "name": NAMES[s], "n_rows": int(ix.sum()),
                       "p05": qv[0], "p10": qv[1], "p25": qv[2], "p50": qv[3], "p75": qv[4], "p90": qv[5], "p95": qv[6],
                       "iqr_ratio_p75_over_p25": qv[4] / qv[2], "p90_over_p10": qv[5] / qv[1],
                       "p95_over_p05": qv[6] / qv[0], "sd_ln_ratio": lr.std(),
                       "share_gt_2x_pct": 100 * (r > 2).mean(), "share_lt_half_pct": 100 * (r < 0.5).mean(),
                       "share_outside_half_2x_pct": 100 * ((r > 2) | (r < 0.5)).mean(),
                       "share_gt_1p5x_pct": 100 * (r > 1.5).mean(), "share_lt_0p67x_pct": 100 * (r < 1 / 1.5).mean(),
                       "centred_share_gt_2x_pct": 100 * (rc > 2).mean(),
                       "centred_share_lt_half_pct": 100 * (rc < 0.5).mean(),
                       "centred_share_outside_half_2x_pct": 100 * ((rc > 2) | (rc < 0.5)).mean(),
                       "centred_share_gt_1p5x_pct": 100 * (rc > 1.5).mean(),
                       "centred_share_lt_0p67x_pct": 100 * (rc < 1 / 1.5).mean(),
                       "centred_median": np.median(rc)})
    ratio_rows("all", "all", all_ix)
    for t in TAUS:
        ratio_rows("tau", t, (val["tau"] == t).to_numpy())
    for t in sorted(val["tier"].unique()):
        ratio_rows("tier", t, (val["tier"] == t).to_numpy())
    for t in sorted(val["tercile"].unique()):
        ratio_rows("tercile", t, (val["tercile"] == t).to_numpy())
    rr = pd.DataFrame(rr)
    rr.to_csv(os.path.join(out, pre + "ratio_spread.csv"), index=False, float_format="%.6g")
    print(rr[rr["split"] == "all"][["series", "p10", "p25", "p50", "p75", "p90", "iqr_ratio_p75_over_p25", "p90_over_p10",
                                    "sd_ln_ratio", "share_gt_2x_pct", "share_lt_half_pct", "centred_share_gt_2x_pct",
                                    "centred_share_lt_half_pct"]].to_string(index=False, float_format="%.3f"))

    with open(os.path.join(out, pre + "meta.json"), "w") as fh:
        json.dump(meta, fh, indent=1, default=str)
    if not dry:
        with open(runlog, "a") as fh:
            fh.write(json.dumps({"status": "finished", "utc": dt.datetime.utcnow().isoformat(timespec="seconds"),
                                 "holdout_py_sha256": meta["sha256"]["holdout.py"]}) + "\n")
    print("done:", args.mode)


if __name__ == "__main__":
    main()
