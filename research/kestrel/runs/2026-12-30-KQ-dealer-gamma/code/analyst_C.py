"""KQ-05 dealer gamma, analyst C: Block C of PREREG.md (range / volatility forecast lift, pinning).

Educational only - not financial advice.

Usage:
    python code/analyst_C.py dev       # DEV block only (HOLDOUT outcomes are never computed)
    python code/analyst_C.py holdout   # the single HOLDOUT scoring run (also re-prints DEV side by side)

Inputs (read-only): data/signal.csv, data/facts.csv, data/spy_1min.csv.gz.
Outputs: results/C_dev.json + results/C_dev.md, or results/C_holdout.json + results/C_holdout.md.
Everything here is a MEASUREMENT (Block C has no trade version, so no costs apply).
Deterministic: bootstrap seed 20261230, 10,000 session resamples, percentile method.

Configurations (numbered as in PREREG.md section 8): 24 C1, 25 C2, 26 C3, 27 C4, 28 C5, 29 C6, 30 C7, 31 C8.
"""
import json
import math
import os
import sys
import datetime as dt

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
DATA = os.path.join(RUN, "data")
RES = os.path.join(RUN, "results")
SEED = 20261230
NBOOT = 10000
NW_LAG = 5
FIRST = 120          # first forecast after 120 sessions
LOCK_A, LOCK_B = "2024-11-01", "2025-02-28"


# ---------------------------------------------------------------- statistics helpers
def norm_sf(x):
    return 0.5 * math.erfc(x / math.sqrt(2.0))


def nw_mean_t(f, lag=NW_LAG):
    """t of the mean of a per-session series with Newey-West (Bartlett) errors."""
    f = np.asarray(f, float)
    n = len(f)
    u = f - f.mean()
    s = (u @ u) / n
    for k in range(1, lag + 1):
        w = 1.0 - k / (lag + 1.0)
        s += 2.0 * w * (u[k:] @ u[:-k]) / n
    return f.mean() / math.sqrt(s / n)


def ols(X, y):
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return b


def ols_nw(X, y, lag=NW_LAG):
    """OLS with Newey-West (Bartlett) HAC covariance, no small-sample correction."""
    b = ols(X, y)
    e = y - X @ b
    xe = X * e[:, None]
    S = xe.T @ xe
    for k in range(1, lag + 1):
        w = 1.0 - k / (lag + 1.0)
        G = xe[k:].T @ xe[:-k]
        S += w * (G + G.T)
    XtXi = np.linalg.pinv(X.T @ X)
    V = XtXi @ S @ XtXi
    return b, np.sqrt(np.diag(V))


def drop_toward_zero(stat_fn, n, full):
    """Drop the one session (then a second) whose removal moves the statistic most toward zero
    (i.e. most in the direction opposite to its sign). Returns (stat w/o 1, stat w/o 2, idx list)."""
    sgn = 1.0 if full >= 0 else -1.0
    keep = np.ones(n, bool)
    out, dropped = [], []
    for _ in range(2):
        best_i, best_v = None, None
        for i in np.flatnonzero(keep):
            keep[i] = False
            v = stat_fn(keep)
            keep[i] = True
            if best_v is None or sgn * v < sgn * best_v:
                best_i, best_v = i, v
        keep[best_i] = False
        out.append(best_v)
        dropped.append(int(best_i))
    return out[0], out[1], dropped


def share(full, wo):
    if full == 0 or not np.isfinite(full):
        return None
    return 1.0 - wo / full


# ---------------------------------------------------------------- data
def load(mode):
    sig = pd.read_csv(os.path.join(DATA, "signal.csv"), dtype={"session": str})
    facts = pd.read_csv(os.path.join(DATA, "facts.csv"), dtype={"session": str})
    sig = sig[sig["valid"] == 1].copy()
    assert not ((sig.session >= LOCK_A) & (sig.session <= LOCK_B)).any()
    assert (sig["is_half_day"] == 0).all()
    if mode == "dev":
        sig = sig[sig["block"] == "DEV"].copy()      # filter BEFORE any outcome is computed
    sig = sig.merge(facts[["session", "high_0930_0950", "low_0930_0950", "open_0950_bar"]],
                    on="session", how="left", validate="1:1")
    sig = sig.sort_values("session").reset_index(drop=True)

    bars = pd.read_csv(os.path.join(DATA, "spy_1min.csv.gz"), dtype={"session": str, "minute": str})
    bars = bars[bars["session"].isin(set(sig.session))]          # HOLDOUT bars dropped in dev mode
    assert not ((bars.session >= LOCK_A) & (bars.session <= LOCK_B)).any()
    win = bars[(bars.minute >= "09:50") & (bars.minute <= "15:59")]
    g = win.groupby("session")
    out = pd.DataFrame({"hi": g["h"].max(), "lo": g["l"].min(), "nb": g["h"].size()})
    o0950 = bars[bars.minute == "09:50"].set_index("session")["o"].rename("o0950")
    pcl = bars[bars.minute == "15:59"].set_index("session")["c"].rename("pcl")
    out = out.join(o0950).join(pcl)
    sig = sig.merge(out, left_on="session", right_index=True, how="left", validate="1:1")
    assert sig[["hi", "lo", "o0950", "pcl"]].notna().all().all()
    assert (sig["nb"] == 370).all()
    assert np.allclose(sig["o0950"], sig["open_0950_bar"])

    # targets (outcomes)
    sig["y_range"] = np.log((sig.hi - sig.lo) / sig.o0950)
    sig["absmove_bp"] = np.abs(np.log(sig.pcl / sig.o0950)) * 1e4
    sig["y_abs"] = np.log(sig.absmove_bp + 1.0)                 # ln(|move| + 1 bp), in bp units
    # baseline inputs (decision-time)
    sig["x_r20"] = np.log((sig.high_0930_0950 - sig.low_0930_0950) / sig.px_0950)
    sig["x_lsig"] = np.log(sig.sigma_used)
    sig["g_s"] = np.log(sig.px_0950 / sig.prior_close) / (sig.sigma_used / math.sqrt(252.0))
    sig["abs_g"] = sig.g_s.abs()
    sig["fri"] = (sig.weekday == "Fri").astype(float)
    sig["mopex"] = sig.is_monthly_opex.astype(float)
    sig["const"] = 1.0
    return sig


BASE = ["const", "x_r20", "x_lsig", "g_s", "abs_g"]
CAL = ["fri", "mopex"]


# ---------------------------------------------------------------- forecast lift
def walk_forward(df, ycol, base_cols, sig_col, first=FIRST):
    """Expanding refit: before every session both models are fitted on all earlier sessions of df."""
    y = df[ycol].to_numpy(float)
    X0 = df[base_cols].to_numpy(float)
    X1 = np.column_stack([X0, df[sig_col].to_numpy(float)])
    n = len(df)
    f0 = np.full(n, np.nan)
    f1 = np.full(n, np.nan)
    fm = np.full(n, np.nan)
    bsig = np.full(n, np.nan)
    for t in range(first, n):
        b0 = ols(X0[:t], y[:t])
        b1 = ols(X1[:t], y[:t])
        f0[t] = X0[t] @ b0
        f1[t] = X1[t] @ b1
        fm[t] = y[:t].mean()
        bsig[t] = b1[-1]
    return y, f0, f1, fm, bsig


def frozen(df_fit, df_score, ycol, base_cols, sig_col):
    yf = df_fit[ycol].to_numpy(float)
    X0f = df_fit[base_cols].to_numpy(float)
    X1f = np.column_stack([X0f, df_fit[sig_col].to_numpy(float)])
    b0, b1 = ols(X0f, yf), ols(X1f, yf)
    X0s = df_score[base_cols].to_numpy(float)
    X1s = np.column_stack([X0s, df_score[sig_col].to_numpy(float)])
    return df_score[ycol].to_numpy(float), X0s @ b0, X1s @ b1, np.full(len(df_score), yf.mean())


def lift_stats(y, f0, f1, fm, rng):
    e0, e1 = y - f0, y - f1
    a, b = e0 ** 2, e1 ** 2
    n = len(y)
    lift = 1.0 - b.sum() / a.sum()
    cw = a - (b - (f0 - f1) ** 2)                 # Clark-West adjusted loss difference
    t_cw = nw_mean_t(cw)
    idx = rng.integers(0, n, size=(NBOOT, n))
    boot = 1.0 - b[idx].sum(1) / a[idx].sum(1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    fn = lambda keep: 1.0 - b[keep].sum() / a[keep].sum()
    wo1, wo2, dropped = drop_toward_zero(fn, n, lift)
    d = a - b
    return {
        "n": int(n), "lift": float(lift), "lift_pct": float(100 * lift),
        "cw_t": float(t_cw), "cw_p_one_sided": float(norm_sf(t_cw)),
        "ci95": [float(lo), float(hi)],
        "lift_wo_best_day": float(wo1), "best_day_share": share(lift, wo1),
        "lift_wo_top2_days": float(wo2), "dropped_idx": dropped,
        "rmse_base": float(math.sqrt(a.mean())), "rmse_signal": float(math.sqrt(b.mean())),
        "base_r2_vs_expanding_mean": float(1.0 - a.sum() / ((y - fm) ** 2).sum()),
        "share_days_signal_model_better": float((d > 0).mean()),
        "plain_dm_t": float(nw_mean_t(d)),
    }


def coef_stats(df, ycol, base_cols, sig_col, rng):
    """Coefficient of the signal in one fit on the given sessions (used for the sign check)."""
    y = df[ycol].to_numpy(float)
    X = np.column_stack([df[base_cols].to_numpy(float), df[sig_col].to_numpy(float)])
    n = len(y)
    b, se = ols_nw(X, y)
    coef = float(b[-1])
    idx = rng.integers(0, n, size=(NBOOT, n))
    boot = np.empty(NBOOT)
    for i in range(NBOOT):
        boot[i] = ols(X[idx[i]], y[idx[i]])[-1]
    lo, hi = np.percentile(boot, [2.5, 97.5])
    fn = lambda keep: ols(X[keep], y[keep])[-1]
    wo1, wo2, dropped = drop_toward_zero(fn, n, coef)
    t = coef / se[-1]
    return {"n": int(n), "coef": coef, "nw_t": float(t), "p_two_sided": float(2 * norm_sf(abs(t))),
            "ci95": [float(lo), float(hi)], "coef_wo_best_day": float(wo1),
            "best_day_share": share(coef, wo1), "coef_wo_top2_days": float(wo2),
            "dropped_sessions": [df.session.iloc[i] for i in dropped]}


LIFT_CFGS = [
    # id, prereg #, target, baseline, signal column, kind, needs gross_pct60
    ("C1", 24, "y_range", BASE, "ngr_z", "PRIMARY", False),
    ("C2", 25, "y_abs", BASE, "ngr_z", "secondary", False),
    ("C3", 26, "y_range", BASE + CAL, "gross_pct60", "secondary", True),
    ("C4", 27, "y_range", BASE + CAL, "ngr_z", "secondary", False),
    ("C5", 28, "y_range", BASE, "alt1_z", "secondary", False),
]


def run_lift(df, mode):
    res = {}
    for cid, num, ycol, base, scol, kind, need in LIFT_CFGS:
        d = df[df[scol].notna()].reset_index(drop=True) if need else df
        y, f0, f1, fm, bsig = walk_forward(d, ycol, base, scol)
        scored = ~np.isnan(f0)
        r = {"num": num, "kind": kind, "target": ycol, "signal": scol, "baseline": base}
        for blk in (["DEV"] if mode == "dev" else ["DEV", "HOLDOUT"]):
            m = scored & (d.block.to_numpy() == blk)
            rng = np.random.default_rng(SEED)
            s = lift_stats(y[m], f0[m], f1[m], fm[m], rng)
            s["dropped_sessions"] = [d.session[m].iloc[i] for i in s.pop("dropped_idx")]
            s["first_forecast"], s["last_forecast"] = d.session[m].iloc[0], d.session[m].iloc[-1]
            s["walk_coef_first_last"] = [float(bsig[m][0]), float(bsig[m][-1])]
            s["walk_coef_share_negative"] = float((bsig[m] < 0).mean())
            rng = np.random.default_rng(SEED)
            s["coef_block_fit"] = coef_stats(d[d.block == blk], ycol, base, scol, rng)
            r[blk] = s
        res[cid] = r
    return res


def run_c8(df):
    dev, ho = df[df.block == "DEV"], df[df.block == "HOLDOUT"]
    y, f0, f1, fm = frozen(dev, ho, "y_range", BASE, "ngr_z")
    s = lift_stats(y, f0, f1, fm, np.random.default_rng(SEED))
    s["dropped_sessions"] = [ho.session.iloc[i] for i in s.pop("dropped_idx")]
    s["mean_ngr_z_holdout"] = float(ho.ngr_z.mean())
    s["mean_forecast_gap"] = float((f1 - f0).mean())
    return {"num": 31, "kind": "reference", "HOLDOUT": s}


# ---------------------------------------------------------------- pinning
def pin_frame(df):
    p = df[df.pin_dist_bp >= 5.0].copy()                # drop K* within 5 bp of the 09:50 price
    p["dk"] = (p.pcl - p.pin_strike).abs()
    p["dm"] = (p.pcl - p.pin_mirror).abs()
    p["near"] = (p.dk < p.dm).astype(float)
    p["tie"] = (p.dk == p.dm).astype(float)
    p["edge_bp"] = (p.dm - p.dk) / p.px_0950 * 1e4      # + = closed nearer the pin strike than the mirror
    return p


def series_six(x):
    """n, avg, w/o best day, best-day share, day t, w/o top 2 for a per-session series."""
    x = np.asarray(x, float)
    n = len(x)
    srt = np.sort(x)[::-1]
    tot = x.sum()
    return {"n": int(n), "avg": float(x.mean()),
            "avg_wo_best_day": float(srt[1:].mean()),
            "best_day_share": (float(srt[0] / tot) if tot > 0 else None),
            "day_t": float(x.mean() / (x.std(ddof=1) / math.sqrt(n))),
            "avg_wo_top2_days": float(srt[2:].mean()), "median": float(np.median(x))}


def c6(p, rng):
    n = len(p)
    sh = float(p.near.mean())
    z = (sh - 0.5) / math.sqrt(0.25 / n)
    x = p.near.to_numpy()
    boot = x[rng.integers(0, n, size=(NBOOT, n))].mean(1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    e = p.edge_bp.to_numpy()
    bm = np.median(e[rng.integers(0, n, size=(NBOOT, n))], axis=1)
    mlo, mhi = np.percentile(bm, [2.5, 97.5])
    return {"n": int(n), "n_dropped_within_5bp": None, "share_nearer_pin": sh, "z_vs_half": float(z),
            "p_two_sided": float(2 * norm_sf(abs(z))), "ci95_share": [float(lo), float(hi)],
            "ties": int(p.tie.sum()),
            "median_dk_minus_dm_bp": float(-np.median(e)), "ci95_median_dk_minus_dm_bp": [float(-mhi), float(-mlo)],
            "edge_bp_six": series_six(e),
            "share_pin_multiple_of_5": float((p.pin_strike % 5 == 0).mean()),
            "median_abs_close_move_bp": float(p.absmove_bp.median()),
            "median_pin_dist_bp": float(p.pin_dist_bp.median())}


def c7(p, rng):
    q = p[p.gross_pct60.notna()]
    hi_g, lo_g = q[q.gross_pct60 >= 2.0 / 3.0], q[q.gross_pct60 <= 1.0 / 3.0]
    n1, n2 = len(hi_g), len(lo_g)
    p1, p2 = float(hi_g.near.mean()), float(lo_g.near.mean())
    pp = (hi_g.near.sum() + lo_g.near.sum()) / (n1 + n2)
    z = (p1 - p2) / math.sqrt(pp * (1 - pp) * (1.0 / n1 + 1.0 / n2))
    a, b = hi_g.near.to_numpy(), lo_g.near.to_numpy()
    boot = a[rng.integers(0, n1, size=(NBOOT, n1))].mean(1) - b[rng.integers(0, n2, size=(NBOOT, n2))].mean(1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {"n_high": int(n1), "n_low": int(n2), "n_mid_unused": int(len(q) - n1 - n2),
            "share_high": p1, "share_low": p2, "diff_high_minus_low": float(p1 - p2),
            "z": float(z), "p_two_sided": float(2 * norm_sf(abs(z))), "ci95_diff": [float(lo), float(hi)],
            "friday_share_high": float(hi_g.fri.mean()), "friday_share_low": float(lo_g.fri.mean()),
            "mopex_share_high": float(hi_g.mopex.mean()), "mopex_share_low": float(lo_g.mopex.mean()),
            "median_dk_minus_dm_bp_high": float(-hi_g.edge_bp.median()),
            "median_dk_minus_dm_bp_low": float(-lo_g.edge_bp.median()),
            "edge_bp_six_high": series_six(hi_g.edge_bp), "edge_bp_six_low": series_six(lo_g.edge_bp)}


def run_pin(df, mode):
    out = {"C6": {"num": 29, "kind": "reference"}, "C7": {"num": 30, "kind": "secondary"}}
    for blk in (["DEV"] if mode == "dev" else ["DEV", "HOLDOUT"]):
        d = df[df.block == blk]
        p = pin_frame(d)
        r6 = c6(p, np.random.default_rng(SEED))
        r6["n_dropped_within_5bp"] = int(len(d) - len(p))
        out["C6"][blk] = r6
        out["C7"][blk] = c7(p, np.random.default_rng(SEED))
    return out


# ---------------------------------------------------------------- markdown
def f(x, d=2, plus=True):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "n/a"
    s = f"{x:+.{d}f}" if plus else f"{x:.{d}f}"
    return s.replace("-", "\u2212")


def pct(x, d=2):
    return "n/a" if x is None else f(100 * x, d) + "%"


def lift_row(cid, r, blk):
    s = r[blk]
    c = s["coef_block_fit"]
    return (f"| {r['num']} | {cid} | {r['kind']} | {blk} | {s['n']} | {pct(s['lift'])} | {f(s['cw_t'])} | "
            f"{s['cw_p_one_sided']:.3f} | {pct(s['ci95'][0])} .. {pct(s['ci95'][1])} | {pct(s['lift_wo_best_day'])} | "
            f"{pct(s['best_day_share'], 0)} | {pct(s['lift_wo_top2_days'])} | {f(c['coef'], 4)} | {f(c['nw_t'])} |")


LIFT_HEAD = ("| # | id | kind | block | n forecasts | lift (1 \u2212 SSE ratio) | Clark-West t (day-clustered, NW 5) | "
             "one-sided p | bootstrap 95% CI of lift | lift w/o best day | best-day share | lift w/o top 2 days | "
             "signal coefficient (one fit on the block) | its NW t |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
COEF_HEAD = ("| id | block | n | coefficient | NW t | two-sided p | bootstrap 95% CI | w/o best day | best-day share | "
             "w/o top 2 days | sessions dropped |\n|---|---|---|---|---|---|---|---|---|---|---|")


def coef_row(cid, r, blk):
    c = r[blk]["coef_block_fit"]
    return (f"| {cid} | {blk} | {c['n']} | {f(c['coef'], 4)} | {f(c['nw_t'])} | {c['p_two_sided']:.3f} | "
            f"{f(c['ci95'][0], 4)} .. {f(c['ci95'][1], 4)} | {f(c['coef_wo_best_day'], 4)} | "
            f"{pct(c['best_day_share'], 0)} | {f(c['coef_wo_top2_days'], 4)} | {', '.join(c['dropped_sessions'])} |")


def write_md(res, mode, path):
    blks = ["DEV"] if mode == "dev" else ["DEV", "HOLDOUT"]
    L = ["Educational only \u2014 not financial advice", ""]
    title = "DEV block" if mode == "dev" else "HOLDOUT, scored once (DEV repeated beside it)"
    L += [f"# KQ-05 dealer gamma \u2014 Block C results, {title}", "",
          f"Written by `code/analyst_C.py {mode}` at {res['meta']['written_utc']} UTC. "
          "Every number is a **measurement** on SPY 1-minute bars (SIP, raw prices); Block C has no trade version, "
          "so no costs apply and nothing here is a trade result.", "",
          "Sessions: " + ", ".join(f"{k} {v}" for k, v in res['meta']['n_sessions'].items()) + ". Configurations run: "
          f"{res['meta']['configs_run']} (prereg numbers {res['meta']['config_numbers']}).", ""]
    L += ["## Forecast lift (configurations 24-28)", "",
          "Target: log of the 09:50 -> 15:59 high-low range over the 09:50 open (C2: log of the absolute 09:50 -> close "
          "move + 1 bp). Baseline: constant, log 09:30-09:50 range, log trailing vol, morning move g_s, |g_s| "
          "(C3 and C4 add Friday and monthly-expiry dummies). Both models are refitted before every session on all "
          "earlier valid sessions; first forecast after 120 sessions. Lift above zero = the gamma signal made the "
          "forecast better. Pass needs Clark-West t >= 2.39 on the HOLDOUT.", "", LIFT_HEAD]
    for cid, *_ in LIFT_CFGS:
        for b in blks:
            L.append(lift_row(cid, res["lift"][cid], b))
    L += ["", "\"w/o best day\" = lift after removing the one session (then two) whose removal moves the lift most "
          "toward zero; best-day share = 1 \u2212 (lift w/o best day / lift), so a share above 100% means the sign flips "
          "without that one session.", "",
          "### Context for the lift rows (measurement)", "",
          "| id | block | baseline RMSE (log units) | RMSE with signal | baseline lift over a running-mean forecast | "
          "share of days the signal model was closer | walk-forward signal coefficient, first -> last | share of refits with a negative coefficient | forecasts from .. to |",
          "|---|---|---|---|---|---|---|---|---|"]
    for cid, *_ in LIFT_CFGS:
        for b in blks:
            s = res["lift"][cid][b]
            L.append(f"| {cid} | {b} | {s['rmse_base']:.4f} | {s['rmse_signal']:.4f} | {pct(s['base_r2_vs_expanding_mean'], 1)} | "
                     f"{100 * s['share_days_signal_model_better']:.0f}% | {f(s['walk_coef_first_last'][0], 4)} -> "
                     f"{f(s['walk_coef_first_last'][1], 4)} | {100 * s['walk_coef_share_negative']:.0f}% | "
                     f"{s['first_forecast']} .. {s['last_forecast']} |")
    L += ["", "### Signal coefficient, one fit per block (sign check of the pass bar; regression-row figures)", "",
          "Naive prediction: negative (high NGR -> smaller range). C3's signal is the unsigned gross-gamma percentile "
          "(0..1), the others are z-scores.", "", COEF_HEAD]
    for cid, *_ in LIFT_CFGS:
        for b in blks:
            L.append(coef_row(cid, res["lift"][cid], b))
    if mode != "dev":
        s = res["C8"]["HOLDOUT"]
        L += ["", "## C8 (configuration 31, reference: frozen DEV fit, cannot lift a verdict)", "",
              "| block | n | lift | Clark-West t | one-sided p | bootstrap 95% CI | lift w/o best day | best-day share | lift w/o top 2 days | mean ngr_z | mean forecast gap (signal \u2212 baseline, log units) |",
              "|---|---|---|---|---|---|---|---|---|---|---|",
              f"| HOLDOUT | {s['n']} | {pct(s['lift'])} | {f(s['cw_t'])} | {s['cw_p_one_sided']:.3f} | {pct(s['ci95'][0])} .. {pct(s['ci95'][1])} | "
              f"{pct(s['lift_wo_best_day'])} | {pct(s['best_day_share'], 0)} | {pct(s['lift_wo_top2_days'])} | {f(s['mean_ngr_z_holdout'])} | {f(s['mean_forecast_gap'], 4)} |"]
    else:
        L += ["", "C8 (configuration 31, frozen DEV fit) can only be scored on the HOLDOUT; it runs in the HOLDOUT script run."]
    L += ["", "## Pinning (configurations 29-30)", "",
          "K* = strike with the largest call + put OI inside one expected daily move of the 09:50 price; mirror = same "
          "distance on the other side. Sessions with K* within 5 bp of the 09:50 price are dropped. "
          "C6 cannot separate an OI pin from a round-number pull (reference only).", "",
          "| # | id | block | n | dropped (K* within 5 bp) | share closing nearer K* | z vs 50% (day-level) | two-sided p | bootstrap 95% CI | median D_K \u2212 D_M (bp; negative = nearer K*) | its 95% CI | ties |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for b in blks:
        s = res["pin"]["C6"][b]
        L.append(f"| 29 | C6 | {b} | {s['n']} | {s['n_dropped_within_5bp']} | {100 * s['share_nearer_pin']:.1f}% | {f(s['z_vs_half'])} | "
                 f"{s['p_two_sided']:.3f} | {100 * s['ci95_share'][0]:.1f}% .. {100 * s['ci95_share'][1]:.1f}% | "
                 f"{f(s['median_dk_minus_dm_bp'], 1)} | {f(s['ci95_median_dk_minus_dm_bp'][0], 1)} .. {f(s['ci95_median_dk_minus_dm_bp'][1], 1)} | {s['ties']} |")
    L += ["", "Per-session \"pin edge\" = D_M \u2212 D_K in bp of the 09:50 price (positive = closed nearer K*):", "",
          "| id | block | group | n | avg bp | avg w/o best day | best-day share | day-clustered t | avg w/o top 2 days | median bp |",
          "|---|---|---|---|---|---|---|---|---|---|"]

    def six_row(cid, b, grp, s):
        return (f"| {cid} | {b} | {grp} | {s['n']} | {f(s['avg'], 1)} | {f(s['avg_wo_best_day'], 1)} | {pct(s['best_day_share'], 0)} | "
                f"{f(s['day_t'])} | {f(s['avg_wo_top2_days'], 1)} | {f(s['median'], 1)} |")
    for b in blks:
        L.append(six_row("C6", b, "all", res["pin"]["C6"][b]["edge_bp_six"]))
        L.append(six_row("C7", b, "high gross gamma", res["pin"]["C7"][b]["edge_bp_six_high"]))
        L.append(six_row("C7", b, "low gross gamma", res["pin"]["C7"][b]["edge_bp_six_low"]))
    L += ["", "| # | id | block | n high / low (mid unused) | share nearer K*: high gross gamma | low gross gamma | difference (high \u2212 low) | z (two-proportion) | two-sided p | bootstrap 95% CI of difference | Friday share high / low | monthly-expiry share high / low |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for b in blks:
        s = res["pin"]["C7"][b]
        L.append(f"| 30 | C7 | {b} | {s['n_high']} / {s['n_low']} ({s['n_mid_unused']}) | {100 * s['share_high']:.1f}% | {100 * s['share_low']:.1f}% | "
                 f"{f(100 * s['diff_high_minus_low'], 1)} pts | {f(s['z'])} | {s['p_two_sided']:.3f} | "
                 f"{f(100 * s['ci95_diff'][0], 1)} .. {f(100 * s['ci95_diff'][1], 1)} pts | "
                 f"{100 * s['friday_share_high']:.0f}% / {100 * s['friday_share_low']:.0f}% | "
                 f"{100 * s['mopex_share_high']:.0f}% / {100 * s['mopex_share_low']:.0f}% |")
    s = res["pin"]["C6"]["DEV"]
    L += ["", f"Context (measurement, DEV): the pin strike is a $5 multiple on {100 * s['share_pin_multiple_of_5']:.0f}% of the "
          f"tested sessions; median distance of K* from the 09:50 price {s['median_pin_dist_bp']:.0f} bp; median absolute "
          f"09:50 -> close move {s['median_abs_close_move_bp']:.0f} bp.", ""]
    with open(path, "w") as fh:
        fh.write("\n".join(L) + "\n")


# ---------------------------------------------------------------- main
def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    assert mode in ("dev", "holdout"), "usage: analyst_C.py dev|holdout"
    os.makedirs(RES, exist_ok=True)
    if mode == "holdout":
        assert os.path.exists(os.path.join(RES, "C_dev.md")), "DEV results must be written first"
    df = load(mode)
    res = {"meta": {"mode": mode, "written_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"),
                    "n_sessions": {b: int((df.block == b).sum()) for b in sorted(df.block.unique())},
                    "seed": SEED, "nboot": NBOOT, "nw_lag": NW_LAG,
                    "configs_run": 7 if mode == "dev" else 8,
                    "config_numbers": "24-30" if mode == "dev" else "24-31"}}
    res["lift"] = run_lift(df, mode)
    res["pin"] = run_pin(df, mode)
    if mode == "holdout":
        res["C8"] = run_c8(df)
    name = "C_dev" if mode == "dev" else "C_holdout"
    with open(os.path.join(RES, name + ".json"), "w") as fh:
        json.dump(res, fh, indent=1)
    write_md(res, mode, os.path.join(RES, name + ".md"))
    if mode == "holdout":
        with open(os.path.join(RES, "C_holdout_runlog.txt"), "a") as fh:
            fh.write(res["meta"]["written_utc"] + " UTC holdout scoring run\n")
    print("wrote", name)


if __name__ == "__main__":
    main()
