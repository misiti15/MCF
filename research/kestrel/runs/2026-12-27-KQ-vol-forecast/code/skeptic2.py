#!/usr/bin/env python3
"""KQ-01 SKEPTIC 2 - statistics and meaning (PREREG section 10 items 8, 9, 13; task: try to BREAK the result).

Educational only - not financial advice. REPORT ONLY: forecast scoring on bars + a re-read of analyst C's Live
tables. No trade is simulated, no stop / size / setup / config is changed or proposed. PROT-27 is not touched.

Everything here is re-computed with this file's OWN code from the panel files (panel_dev.parquet,
panel_holdout.parquet); the frozen scripts and holdout.py are not imported. The holdout was already scored once
(HOLDOUT.md); it is read here only to VERIFY that verdict. No model is picked, no finalist is changed.

Stages
  python3 skeptic2.py score      # own fit (sets P, F, W) + row-level forecasts -> scratch/sk2/rows_<name>.parquet
  python3 skeptic2.py analyze    # every table of SKEPTIC_2.md -> results/sk2_*.csv, results/sk2_summary.json
  python3 skeptic2.py analystc   # re-computation of analyst C's Live cuts from scratch/c/lots_measured.parquet

Coefficient sets (walk-forward by date only):
  P  fit 2025-04-01..2026-06-30 (elig, not purged)      -> scored on HOLDOUT 2026-07-09..2026-12-23
  F  fit 2025-04-01..2025-12-31                         -> scored on VALIDATION 2026-01-09..2026-06-30
  W  fit 2025-04-01..2025-08-29, 5 K-sessions purged    -> scored on 2025-09-09..2025-12-31 (skeptic's own split of
     the FIT block, post hoc, to get an out-of-sample 2025 reading; these dates were inside set F / P)

Series re-built here
  pre-registered: B0, B0T, B1b, B2, C05, C11, C24   (C23 is NOT scored on the holdout: it was dropped before stage 5)
  skeptic baselines (post hoc, NOT candidates, cannot be finalists; they only make the baseline harder):
    SKA  ATR14 x one factor per decision time, slope fixed at 1   (the literal "ATR14 x time-of-day factor")
    SKB  ATR14 + the stock's own usual range for that hour (wr_mean20)     per-time OLS, nothing about today
    SKC  SKB + the 09:30-09:49 opening range (or20)                         today enters only through the open
    SKD  ATR14 + ONE market-wide number for the day and time (cross-sectional mean of ln sqrt(rv_today) - ln x_b0)
    SKE  SKB + that market-wide number
  recalibrations (QLIKE only): oracle scale per decision time (uses holdout outcomes: diagnostic), rolling scale from
    the previous 20 sessions (no look-ahead), oracle scale per session x decision time (diagnostic: what is left is
    purely the sorting of stocks inside one day).
"""
import argparse
import json
import math
import os
import sys

import numpy as np
import pandas as pd

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(RUN, "results")
S = "/home/user/kq01-scratch"
SK = os.path.join(S, "sk2")
DEV = os.path.join(S, "panel_dev.parquet")
HOLD = os.path.join(S, "panel_holdout.parquet")
TAUS = ["09:50", "10:30", "11:30", "13:00", "14:30"]
K_RANGE = 1.5958
LIQ_CUTS = [37122616.0, 137327952.0]          # results/a_cuts.json (FIT fitting rows), re-checked in `analyze`
SPECS = {
    "B0T": ["x_b0"], "B1b": ["wr_mean20"], "B2": ["x_b0", "or20"], "C05": ["pk5w60"], "C11": ["gk5w60"],
    "C24": ["rv_d", "rv_w", "rv_m", "rv_today", "wr_mean20", "x_b0"],
    "SKB": ["x_b0", "wr_mean20"], "SKC": ["x_b0", "wr_mean20", "or20"], "SKD": ["x_b0", "mkt"],
    "SKE": ["x_b0", "wr_mean20", "mkt"],
}
SER = ["B0", "SKA", "B0T", "B1b", "SKD", "SKB", "SKE", "B2", "SKC", "C11", "C05", "C24"]
FINAL = ["C24", "C05", "C11"]
NAMES = {"B0": "ATR14 x one constant (system shape)", "SKA": "ATR14 x time-of-day factor, slope 1 [skeptic]",
         "B0T": "ATR14, per-time intercept + slope (gate baseline)", "B1b": "same hour, 20-session mean",
         "SKD": "ATR14 + one market-wide number for today [skeptic]", "SKB": "ATR14 + own hour profile [skeptic]",
         "SKE": "ATR14 + own hour profile + market number [skeptic]", "B2": "ATR14 + opening range",
         "SKC": "ATR14 + own hour profile + opening range [skeptic]", "C11": "Garman-Klass 5-min, 60 min",
         "C05": "Parkinson 5-min, 60 min", "C24": "HAR + ATR14"}
PCOLS = ["symbol", "session", "tau", "m_t", "k_idx", "block", "purge", "tier", "elig", "dv_med20", "n_bars_sofar",
         "p0", "x_b0", "wr_mean20", "or20", "rv_d", "rv_w", "rv_m", "rv_today", "v_pk_5m_w60", "v_gk_5m_w60",
         "y_range", "y_exc", "y_env", "y_floor"]


# ============================================================================================ score
def log_features(df):
    p0 = df["p0"].to_numpy(np.float64)
    fl = 0.01 / p0
    L = {}
    for c in ("x_b0", "wr_mean20", "or20"):
        v = df[c].to_numpy(np.float64)
        with np.errstate(divide="ignore", invalid="ignore"):
            L[c] = np.log(np.where(v > 0, v, np.nan))
    for c in ("rv_d", "rv_w", "rv_m", "rv_today"):
        L[c] = np.log(np.maximum(df[c].to_numpy(np.float64), fl * fl))
    for nm, c in (("pk5w60", "v_pk_5m_w60"), ("gk5w60", "v_gk_5m_w60")):
        v = np.clip(df[c].to_numpy(np.float64), 0.0, None)
        x = K_RANGE * np.sqrt(v * 60.0 / 5.0)
        L[nm] = np.log(np.where(x > fl, x, fl))
    # one market-wide number per (session, decision time): known at the decision instant (features only)
    z = 0.5 * L["rv_today"] - L["x_b0"]
    L["mkt"] = pd.Series(z).groupby([df["session"].to_numpy(), df["tau"].to_numpy()]).transform("mean").to_numpy()
    return L


def fit_all(L, ly, yv, tau, m):
    """Own OLS per decision time + smearing factor on the fitting rows m (boolean)."""
    co = {}
    lx = L["x_b0"]
    co["B0"] = {"kappa": float(np.mean(yv[m] / np.exp(2 * lx[m]))), "c": float(np.mean(ly[m] - lx[m]))}
    co["SKA"] = {}
    for t in TAUS:
        k = m & (tau == t)
        co["SKA"][t] = {"kappa": float(np.mean(yv[k] / np.exp(2 * lx[k]))), "c": float(np.mean(ly[k] - lx[k]))}
    for sid, cols in SPECS.items():
        co[sid] = {}
        for t in TAUS:
            k = m & (tau == t)
            X = np.column_stack([np.ones(k.sum())] + [L[c][k] for c in cols])
            assert np.isfinite(X).all(), (sid, t)
            beta, *_ = np.linalg.lstsq(X, ly[k], rcond=None)
            f = np.exp(X @ beta)
            co[sid][t] = {"beta": [float(b) for b in beta], "s": float(np.mean(yv[k] / (f * f))), "n": int(k.sum())}
    return co


def predict_all(L, tau, co, n):
    out = {}
    lx = L["x_b0"]
    out["f_B0"] = np.exp(co["B0"]["c"] + lx)
    out["h_B0"] = co["B0"]["kappa"] * np.exp(2 * lx)
    f = np.full(n, np.nan)
    h = np.full(n, np.nan)
    for t in TAUS:
        k = tau == t
        f[k] = np.exp(co["SKA"][t]["c"] + lx[k])
        h[k] = co["SKA"][t]["kappa"] * np.exp(2 * lx[k])
    out["f_SKA"], out["h_SKA"] = f, h
    for sid, cols in SPECS.items():
        f = np.full(n, np.nan)
        h = np.full(n, np.nan)
        for t in TAUS:
            k = tau == t
            X = np.column_stack([np.ones(k.sum())] + [L[c][k] for c in cols])
            ff = np.exp(X @ np.asarray(co[sid][t]["beta"]))
            f[k] = ff
            h[k] = co[sid][t]["s"] * ff * ff
        out["f_" + sid], out["h_" + sid] = f, h
    return out


def stage_score():
    os.makedirs(SK, exist_ok=True)
    dev = pd.read_parquet(DEV, columns=PCOLS)
    hold = pd.read_parquet(HOLD, columns=PCOLS)
    assert dev["session"].max() <= "2026-06-30" and hold["session"].min() >= "2026-07-01"
    assert not ((dev["session"] >= "2024-11-01") & (dev["session"] <= "2025-02-28")).any()
    df = pd.concat([dev[dev["elig"] == 1], hold[hold["elig"] == 1]], ignore_index=True)
    del dev, hold
    n = len(df)
    L = log_features(df)
    y = df["y_range"].to_numpy(np.float64)
    ly, yv = np.log(y), y * y
    tau = df["tau"].to_numpy()
    ses = df["session"].to_numpy()
    pur = df["purge"].to_numpy() == 1
    kidx = df["k_idx"].to_numpy()
    meta = {}
    # K-session ordinal for the W split
    k_w_end = int(kidx[ses <= "2025-08-29"].max())
    plans = {
        "hold": {"fit": (ses >= "2025-04-01") & (ses <= "2026-06-30") & ~pur,
                 "score": (ses >= "2026-07-01") & ~pur, "set": "P"},
        "val": {"fit": (ses >= "2025-04-01") & (ses <= "2025-12-31") & ~pur,
                "score": (ses >= "2026-01-02") & (ses <= "2026-06-30") & ~pur, "set": "F"},
        "w2025": {"fit": (ses >= "2025-04-01") & (ses <= "2025-08-29") & ~pur,
                  "score": (kidx > k_w_end + 5) & (ses <= "2025-12-31") & ~pur, "set": "W"},
    }
    keep_cols = ["symbol", "session", "tau", "tier", "k_idx", "purge", "dv_med20", "p0", "m_t", "n_bars_sofar",
                 "x_b0", "or20", "wr_mean20", "rv_today", "rv_m", "y_range", "y_exc", "y_env", "y_floor"]
    for name, pl in plans.items():
        co = fit_all(L, ly, yv, tau, pl["fit"])
        pr = predict_all(L, tau, co, n)
        first_k = int(kidx[pl["score"]].min())
        last_k = int(kidx[pl["score"]].max())
        hist = (kidx >= first_k - 30) & (kidx <= last_k)          # scored rows + 30 earlier K-sessions (rolling scale)
        out = df.loc[hist, keep_cols].copy()
        out["scored"] = pl["score"][hist].astype(np.int8)
        out["mkt"] = L["mkt"][hist].astype(np.float32)
        for k, v in pr.items():
            out[k] = v[hist].astype(np.float64)
        out.to_parquet(os.path.join(SK, f"rows_{name}.parquet"), index=False)
        with open(os.path.join(SK, f"coefs_{name}.json"), "w") as fh:
            json.dump(co, fh, indent=1)
        meta[name] = {"set": pl["set"], "fit_rows": int(pl["fit"].sum()),
                      "fit_sessions": int(pd.unique(ses[pl["fit"]]).size),
                      "fit_first": str(ses[pl["fit"]].min()), "fit_last": str(ses[pl["fit"]].max()),
                      "scored_rows": int(pl["score"].sum()), "scored_sessions": int(pd.unique(ses[pl["score"]]).size),
                      "scored_first": str(ses[pl["score"]].min()), "scored_last": str(ses[pl["score"]].max())}
        print(name, meta[name], flush=True)
    with open(os.path.join(SK, "score_meta.json"), "w") as fh:
        json.dump(meta, fh, indent=1)


# ============================================================================================ statistics helpers
def nw_t(d, lags=5):
    d = np.asarray(d, float)
    T = len(d)
    if T < lags + 2:
        return np.nan
    e = d - d.mean()
    lrv = (e @ e) / T
    for l in range(1, lags + 1):
        lrv += 2 * (1 - l / (lags + 1)) * (e[l:] @ e[:-l]) / T
    return d.mean() / math.sqrt(lrv / T) if lrv > 0 else np.nan


def acf(d, kmax=10):
    e = np.asarray(d, float) - np.mean(d)
    g0 = e @ e
    return [float((e[k:] @ e[:-k]) / g0) for k in range(1, kmax + 1)]


def cmp(sb, sc):
    """sb, sc: per-session mean losses (pd.Series indexed by session, sorted). d = base - cand."""
    sb, sc = sb.align(sc, join="inner")
    d = (sb - sc).to_numpy()
    b, c = sb.to_numpy(), sc.to_numpy()
    T = len(d)
    sd = d.std(ddof=1) if T > 1 else np.nan
    o = {"T": T, "base_mean": b.mean(), "cand_mean": c.mean(), "RI_pct": 100 * (1 - c.mean() / b.mean()), "mean_d": d.mean(),
         "t_day": d.mean() / (sd / math.sqrt(T)) if sd and sd > 0 else np.nan, "t_nw5": nw_t(d, 5),
         "t_nw10": nw_t(d, 10), "t_nw20": nw_t(d, 20), "days_better_pct": 100 * float((d > 0).mean())}
    o["gate_t"] = float(np.nanmin([o["t_day"], o["t_nw5"]]))
    order = np.argsort(-d)
    if T > 3:
        o["mean_d_wo_top2"] = d[order[2:]].mean()
        o["RI_pct_wo_top2"] = 100 * (1 - c[order[2:]].mean() / b[order[2:]].mean())
        o["best_share_pct"] = 100 * d.max() / d.sum() if d.sum() > 0 else np.nan
    return o


def week_of(sessions):
    iso = pd.to_datetime(pd.Series(list(sessions))).dt.isocalendar()
    return (iso["year"].astype(str) + "-W" + iso["week"].astype(str).str.zfill(2)).to_numpy()


def block_boot(sb, sc, blocks, B=2000, seed=20261228):
    """Cluster (block) bootstrap: resample whole blocks (weeks) of sessions with replacement."""
    sb, sc = sb.align(sc, join="inner")
    g = pd.factorize(blocks)[0]
    nb = g.max() + 1
    b_sum = np.bincount(g, sb.to_numpy(), nb)
    c_sum = np.bincount(g, sc.to_numpy(), nb)
    n_s = np.bincount(g, minlength=nb).astype(float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, nb, size=(B, nb))
    bs, cs, ns = b_sum[idx].sum(1), c_sum[idx].sum(1), n_s[idx].sum(1)
    md = (bs - cs) / ns
    ri = 100 * (1 - cs / bs)
    d0 = float((sb - sc).mean())
    return {"n_blocks": int(nb), "boot_se": float(md.std(ddof=1)), "boot_t": d0 / float(md.std(ddof=1)),
            "RI_ci_lo": float(np.percentile(ri, 2.5)), "RI_ci_hi": float(np.percentile(ri, 97.5)),
            "RI_p01": float(np.percentile(ri, 1)), "RI_min": float(ri.min()),
            "share_draws_RI_lt_5": float((ri < 5).mean()), "share_draws_d_le_0": float((md <= 0).mean())}


def mbb(sb, sc, L=10, B=2000, seed=7):
    """Moving-block bootstrap of consecutive sessions (block length L), circular."""
    sb, sc = sb.align(sc, join="inner")
    b, c = sb.to_numpy(), sc.to_numpy()
    T = len(b)
    rng = np.random.default_rng(seed)
    nblk = int(math.ceil(T / L))
    st = rng.integers(0, T, size=(B, nblk))
    ix = (st[:, :, None] + np.arange(L)[None, None, :]) % T
    ix = ix.reshape(B, -1)[:, :T]
    md = (b[ix] - c[ix]).mean(1)
    ri = 100 * (1 - c[ix].mean(1) / b[ix].mean(1))
    return {"mbb_se": float(md.std(ddof=1)), "mbb_t": float((b - c).mean() / md.std(ddof=1)),
            "RI_ci_lo": float(np.percentile(ri, 2.5)), "RI_ci_hi": float(np.percentile(ri, 97.5))}


def qlike(yv, h):
    r = yv / h
    return r - np.log(r) - 1


def spearman_groups(g, x, y):
    gs = pd.Series(g)

    def crank(v):
        r = pd.Series(v).groupby(gs).rank()
        return (r - r.groupby(gs).transform("mean")).to_numpy()
    rx, ry = crank(x), crank(y)
    num = pd.Series(rx * ry).groupby(gs).sum()
    return num / np.sqrt(pd.Series(rx * rx).groupby(gs).sum() * pd.Series(ry * ry).groupby(gs).sum())


def load_rows(name):
    r = pd.read_parquet(os.path.join(SK, f"rows_{name}.parquet"))
    return r


def add_losses(r, series=SER):
    y = r["y_range"].to_numpy(np.float64)
    yv = y * y
    for s in series:
        r["q_" + s] = qlike(yv, r["h_" + s].to_numpy())
        r["m_" + s] = (np.log(y) - np.log(r["f_" + s].to_numpy())) ** 2
    return r


def rolling_scale(r, s, win=20):
    """Scale for h from the previous `win` K-sessions (per decision time): mean(y_v / h) over their elig rows."""
    yv = r["y_range"].to_numpy(np.float64) ** 2
    t = pd.DataFrame({"k": r["k_idx"].to_numpy(), "tau": r["tau"].to_numpy(), "r": yv / r["h_" + s].to_numpy()})
    a = t.groupby(["tau", "k"])["r"].agg(["sum", "size"]).reset_index().sort_values(["tau", "k"])
    out = []
    for tau, g in a.groupby("tau"):
        g = g.sort_values("k")
        sm = g["sum"].shift(1).rolling(win, min_periods=win).sum()
        nn = g["size"].shift(1).rolling(win, min_periods=win).sum()
        out.append(pd.DataFrame({"tau": tau, "k": g["k"], "scale": (sm / nn).to_numpy()}))
    sc = pd.concat(out)
    m = t[["tau", "k"]].merge(sc, on=["tau", "k"], how="left")
    return m["scale"].to_numpy()


# ============================================================================================ analyze
def stage_analyze():
    from scipy import stats as st
    out = {}
    pd.set_option("display.width", 250, "display.max_columns", 60, "display.float_format", lambda v: f"{v:.4f}")
    R = {nm: load_rows(nm) for nm in ("hold", "val", "w2025")}
    spy = pd.read_csv(os.path.join(SK, "spy_qqq_daily.csv"))
    spy = spy[spy["symbol"] == "SPY"].sort_values("date").reset_index(drop=True)
    spy["rng_tr14"] = spy["day_range_pct"].shift(1).rolling(14).mean()       # known before the session
    spy = spy.set_index("date")

    # ---------------------------------------------------------------- A. reproduction of HOLDOUT.md levels
    print("\n== A. reproduction (own fit, own losses) ==")
    rows_roll = {}
    for nm in R:
        r = R[nm]
        for s in SER:                                  # rolling scale needs the history rows: compute before the cut
            r["rs_" + s] = rolling_scale(r, s)
        r = r[r["scored"] == 1].reset_index(drop=True)
        R[nm] = add_losses(r)
    H = R["hold"]
    sess = H["session"]
    meta = json.load(open(os.path.join(SK, "score_meta.json")))
    out["score_meta"] = meta
    ref = pd.read_csv(os.path.join(RES, "holdout_levels.csv"))
    ref = ref[ref["split"] == "all"].set_index("series")
    lev = []
    gcode = pd.factorize(H["session"] + "|" + H["tau"])[0]
    gsess = pd.Series(H["session"].to_numpy()).groupby(gcode).first()
    sp = {}
    for s in SER:
        rr = spearman_groups(gcode, H["h_" + s].to_numpy(), H["y_range"].to_numpy())
        sp[s] = rr.groupby(gsess).mean()
    SP = pd.DataFrame(sp)
    for s in SER:
        lev.append({"series": s, "name": NAMES[s], "QLIKE": H.groupby(sess)["q_" + s].mean().mean(),
                    "MSE_log": H.groupby(sess)["m_" + s].mean().mean(), "Spearman": SP[s].mean(),
                    "bias": float((H["y_range"] ** 2 / H["h_" + s]).mean()),
                    "QLIKE_HOLDOUT_md": ref["QLIKE"].get(s, np.nan), "MSE_HOLDOUT_md": ref["MSE_log"].get(s, np.nan),
                    "Spearman_HOLDOUT_md": ref["Spearman"].get(s, np.nan)})
    lev = pd.DataFrame(lev)
    lev["abs_diff_QLIKE"] = (lev["QLIKE"] - lev["QLIKE_HOLDOUT_md"]).abs()
    lev.to_csv(os.path.join(RES, "sk2_levels.csv"), index=False, float_format="%.6g")
    print(lev.to_string(index=False))
    out["max_abs_diff_QLIKE_vs_HOLDOUT_md"] = float(lev["abs_diff_QLIKE"].max())
    cuts = [float(q) for q in np.quantile(pd.read_parquet(DEV, columns=["dv_med20", "elig", "purge", "block"]).query(
        "elig == 1 and purge == 0 and block == 'FIT'")["dv_med20"].to_numpy(np.float64), [1 / 3, 2 / 3])]
    out["liq_cuts_recomputed"] = cuts
    print("liquidity cuts recomputed from FIT rows:", cuts, "| HOLDOUT.md:", LIQ_CUTS)

    PS = {nm: R[nm].groupby("session")[["q_" + s for s in SER] + ["m_" + s for s in SER]].mean() for nm in R}
    ps = PS["hold"]
    weeks = week_of(ps.index)
    out["n_weeks"] = int(pd.unique(weeks).size)

    # ---------------------------------------------------------------- B. inference
    print("\n== B. inference on the per-session series (holdout) ==")
    pairs = [(c, b) for c in FINAL for b in ("B0T", "B0")] + [("B0T", "B0"), ("C24", "C05"), ("C24", "B2"), ("C05", "B2"),
                                                             ("C11", "B2"), ("C24", "B1b")]
    inf = []
    for c, b in pairs:
        o = {"cand": c, "base": b, **cmp(ps["q_" + b], ps["q_" + c])}
        d = (ps["q_" + b] - ps["q_" + c]).to_numpy()
        a = acf(d, 10)
        o["acf1"], o["acf2"], o["acf5"] = a[0], a[1], a[4]
        o["n_eff_bartlett10"] = len(d) / max(1e-9, 1 + 2 * sum((1 - k / 11) * a[k - 1] for k in range(1, 11)))
        bw = block_boot(ps["q_" + b], ps["q_" + c], weeks)
        o.update({"wk_" + k: v for k, v in bw.items()})
        b2 = block_boot(ps["q_" + b], ps["q_" + c], np.array([w[:5] + str(int(w[6:]) // 2) for w in weeks]), seed=11)
        o["wk2_boot_t"], o["wk2_n_blocks"] = b2["boot_t"], b2["n_blocks"]
        bm = block_boot(ps["q_" + b], ps["q_" + c], np.array([x[:7] for x in ps.index]), seed=13)
        o["month_boot_t"], o["month_n_blocks"] = bm["boot_t"], bm["n_blocks"]
        mb = mbb(ps["q_" + b], ps["q_" + c], 10)
        o["mbb10_t"] = mb["mbb_t"]
        wd = pd.Series(d).groupby(weeks).mean()
        o["t_weekly_means"] = float(wd.mean() / (wd.std(ddof=1) / math.sqrt(len(wd))))
        o["weeks_positive"] = int((wd > 0).sum())
        o["n_weeks"] = int(len(wd))
        inf.append(o)
    inf = pd.DataFrame(inf)
    inf.to_csv(os.path.join(RES, "sk2_inference.csv"), index=False, float_format="%.6g")
    print(inf[["cand", "base", "T", "RI_pct", "mean_d", "t_day", "t_nw5", "t_nw10", "t_nw20", "acf1", "acf2",
               "n_eff_bartlett10", "wk_boot_t", "wk2_boot_t", "month_boot_t", "mbb10_t", "t_weekly_means",
               "weeks_positive", "wk_RI_ci_lo", "wk_RI_ci_hi", "wk_RI_min", "wk_share_draws_RI_lt_5"]].to_string(index=False))
    nW = out["n_weeks"]
    crit = {f"bonferroni_m{m}_two_sided_5pct_df{nW - 1}": float(st.t.ppf(1 - 0.025 / m, nW - 1)) for m in (1, 3, 24, 29, 100)}
    crit.update({f"bonferroni_m{m}_two_sided_5pct_normal": float(st.norm.ppf(1 - 0.025 / m)) for m in (1, 3, 24, 29, 100)})
    out["critical_values"] = crit
    print("critical values:", {k: round(v, 2) for k, v in crit.items()})

    # overlap of the 09:50 and 10:30 windows; what pooling the 5 times as independent would have done
    pt = H.groupby(["session", "tau"])[["q_" + s for s in SER]].mean()
    ov = []
    for c in FINAL:
        dd = (pt["q_B0T"] - pt["q_" + c]).unstack("tau")[TAUS]
        cm = dd.corr()
        naive = dd.to_numpy().ravel()
        ov.append({"cand": c, "corr_0950_1030": cm.loc["09:50", "10:30"], "corr_mean_offdiag": (cm.to_numpy().sum() - 5) / 20,
                   "t_session_means_equal_tau": float(dd.mean(axis=1).mean() / (dd.mean(axis=1).std(ddof=1) / math.sqrt(len(dd)))),
                   "t_naive_575_obs": float(naive.mean() / (naive.std(ddof=1) / math.sqrt(len(naive)))),
                   "var_inflation_vs_independent": float(dd.mean(axis=1).var(ddof=1) / (dd.var(ddof=1).mean() / 5))})
        for drop in ("09:50", "10:30"):
            ix = (H["tau"] != drop).to_numpy()
            p4 = H[ix].groupby("session")[["q_B0T", "q_" + c]].mean()
            o4 = cmp(p4["q_B0T"], p4["q_" + c])
            ov[-1][f"RI_wo_{drop}"] = o4["RI_pct"]
            ov[-1][f"gate_t_wo_{drop}"] = o4["gate_t"]
            ov[-1][f"wk_boot_t_wo_{drop}"] = block_boot(p4["q_B0T"], p4["q_" + c], week_of(p4.index))["boot_t"]
    ov = pd.DataFrame(ov)
    ov.to_csv(os.path.join(RES, "sk2_overlap.csv"), index=False, float_format="%.6g")
    print("\n-- overlap / pooling --\n", ov.to_string(index=False))

    # by decision time with the week bootstrap
    bt = []
    for t in TAUS:
        ix = (H["tau"] == t).to_numpy()
        p = H[ix].groupby("session")[["q_" + s for s in SER]].mean()
        for c, b in [(c, "B0T") for c in FINAL] + [(c, "B2") for c in FINAL] + [("C24", "C05"), ("C24", "SKC"), ("C05", "SKC")]:
            o = cmp(p["q_" + b], p["q_" + c])
            bw = block_boot(p["q_" + b], p["q_" + c], week_of(p.index))
            bt.append({"tau": t, "cand": c, "base": b, "RI_pct": o["RI_pct"], "t_day": o["t_day"], "t_nw5": o["t_nw5"],
                       "wk_boot_t": bw["boot_t"], "RI_ci_lo": bw["RI_ci_lo"], "RI_ci_hi": bw["RI_ci_hi"]})
    bt = pd.DataFrame(bt)
    bt.to_csv(os.path.join(RES, "sk2_by_tau.csv"), index=False, float_format="%.6g")
    print("\n-- by decision time --\n", bt.to_string(index=False))

    # symbol clustering: resample symbols; and symbols x weeks together
    sym_code, sym_u = pd.factorize(H["symbol"])
    ses_code, ses_u = pd.factorize(H["session"])
    nS, nY = len(ses_u), len(sym_u)
    wk_of_ses = pd.factorize(week_of(ses_u))[0]
    N = np.zeros((nS, nY))
    np.add.at(N, (ses_code, sym_code), 1.0)
    sb = []
    rng = np.random.default_rng(5)
    for c in FINAL:
        A = np.zeros((nS, nY))
        Bm = np.zeros((nS, nY))
        np.add.at(Bm, (ses_code, sym_code), H["q_B0T"].to_numpy())
        np.add.at(A, (ses_code, sym_code), H["q_" + c].to_numpy())
        psym = (Bm.sum(0) - A.sum(0)) / N.sum(0)
        res1, res2 = [], []
        for _ in range(2000):
            w = np.bincount(rng.integers(0, nY, nY), minlength=nY).astype(float)
            nn = N @ w
            lb, lc = (Bm @ w) / nn, (A @ w) / nn
            res1.append(lb.mean() - lc.mean())
            wi = rng.integers(0, wk_of_ses.max() + 1, wk_of_ses.max() + 1)
            sw = np.bincount(wi, minlength=wk_of_ses.max() + 1)[wk_of_ses].astype(float)
            res2.append(((lb - lc) * sw).sum() / sw.sum())
        d0 = float((ps["q_B0T"] - ps["q_" + c]).mean())
        sb.append({"cand": c, "n_symbols": nY, "share_symbols_d_pos_pct": 100 * float((psym > 0).mean()),
                   "share_symbols_d_pos_ge200rows_pct": 100 * float((psym[N.sum(0) >= 200] > 0).mean()),
                   "n_symbols_ge200rows": int((N.sum(0) >= 200).sum()),
                   "symbol_boot_t": d0 / float(np.std(res1, ddof=1)),
                   "symbol_x_week_boot_t": d0 / float(np.std(res2, ddof=1)),
                   "top10_symbols_share_of_gain_pct": 100 * float(np.sort((Bm.sum(0) - A.sum(0)))[-10:].sum() / (Bm.sum() - A.sum()))})
    sb = pd.DataFrame(sb)
    sb.to_csv(os.path.join(RES, "sk2_symbol_cluster.csv"), index=False, float_format="%.6g")
    print("\n-- symbol clustering --\n", sb.to_string(index=False))

    # ---------------------------------------------------------------- C. calibration: what is left of the gain
    print("\n== C. calibration: how much is level, how much is information ==")
    cal = []
    for nm in ("hold", "val", "w2025"):
        r = R[nm]
        yv = r["y_range"].to_numpy(np.float64) ** 2
        se = r["session"]
        Q = {}
        for s in SER:
            h = r["h_" + s].to_numpy()
            ratio = pd.Series(yv / h)
            Q[("as_fitted", s)] = r["q_" + s].to_numpy()
            c_tau = ratio.groupby(r["tau"].to_numpy()).transform("mean").to_numpy()
            Q[("oracle_scale_per_time", s)] = qlike(yv, h * c_tau)
            c_st = ratio.groupby([se.to_numpy(), r["tau"].to_numpy()]).transform("mean").to_numpy()
            Q[("oracle_scale_per_session_time", s)] = qlike(yv, h * c_st)
            rs = r["rs_" + s].to_numpy()
            Q[("rolling20_scale", s)] = qlike(yv, h * rs)
        for mode in ("as_fitted", "rolling20_scale", "oracle_scale_per_time", "oracle_scale_per_session_time"):
            per = pd.DataFrame({s: Q[(mode, s)] for s in SER}).groupby(se.to_numpy()).mean()
            for s in SER:
                o = {"block": nm, "mode": mode, "series": s, "name": NAMES[s], "QLIKE": per[s].mean()}
                for b in ("B0", "SKA", "B0T", "SKB", "SKC", "SKD", "SKE", "B2", "C05"):
                    if b == s:
                        continue
                    k = cmp(per[b], per[s])
                    o["RI_vs_" + b], o["t_vs_" + b] = k["RI_pct"], k["gate_t"]
                    if nm == "hold" and s in FINAL and b in ("B0T", "SKB", "SKC", "SKE", "B2"):
                        o["wk_boot_t_vs_" + b] = block_boot(per[b], per[s], week_of(per.index))["boot_t"]
                cal.append(o)
    cal = pd.DataFrame(cal)
    cal.to_csv(os.path.join(RES, "sk2_calibration.csv"), index=False, float_format="%.6g")
    show = cal[(cal["block"] == "hold")]
    for mode in ("as_fitted", "rolling20_scale", "oracle_scale_per_time", "oracle_scale_per_session_time"):
        print(f"\n-- holdout, {mode} --")
        print(show[show["mode"] == mode][["series", "QLIKE", "RI_vs_B0", "RI_vs_SKA", "RI_vs_B0T", "t_vs_B0T", "RI_vs_SKB",
                                         "t_vs_SKB", "RI_vs_SKD", "RI_vs_SKE", "t_vs_SKE", "RI_vs_B2", "RI_vs_SKC", "t_vs_SKC"]].to_string(index=False))
    print("\n-- validation (set F) and 2025 walk-forward (set W), as fitted + oracle per time --")
    print(cal[(cal["block"] != "hold") & cal["mode"].isin(["as_fitted", "oracle_scale_per_time"]) & cal["series"].isin(
        ["B0", "SKA", "B0T", "SKB", "SKC", "SKE", "B2", "C11", "C05", "C24"])][
        ["block", "mode", "series", "QLIKE", "RI_vs_B0", "RI_vs_B0T", "t_vs_B0T", "RI_vs_SKB", "RI_vs_SKC", "t_vs_SKC", "RI_vs_SKE"]].to_string(index=False))
    # bias by time, pooled rows
    bias = H.assign(**{"r_" + s: H["y_range"] ** 2 / H["h_" + s] for s in SER}).groupby("tau")[["r_" + s for s in SER]].mean()
    bias.to_csv(os.path.join(RES, "sk2_bias_by_tau.csv"), float_format="%.4f")
    print("\n-- bias mean(y_v/h) by time (holdout) --\n", bias.to_string())

    # ---------------------------------------------------------------- D. regimes
    print("\n== D. regimes ==")
    reg = []

    def reg_rows(block, label, value, per):
        for c, b in [(c, "B0T") for c in FINAL] + [(c, "SKC") for c in FINAL] + [("B0T", "B0")]:
            if len(per) < 4:
                continue
            o = cmp(per["q_" + b], per["q_" + c])
            reg.append({"block": block, "split": label, "value": value, "cand": c, "base": b, "T": o["T"],
                        "QLIKE_base": o["base_mean"], "RI_pct": o["RI_pct"], "t_day": o["t_day"], "gate_t": o["gate_t"],
                        "days_better_pct": o["days_better_pct"]})

    for nm in ("w2025", "val", "hold"):
        p = PS[nm]
        reg_rows(nm, "all", "all", p)
        mo = pd.Series([x[:7] for x in p.index], index=p.index)
        for v in sorted(mo.unique()):
            reg_rows(nm, "month", v, p[mo == v])
        yr = pd.Series([x[:4] + ("H1" if x[5:7] <= "06" else "H2") for x in p.index], index=p.index)
        for v in sorted(yr.unique()):
            reg_rows(nm, "half_year", v, p[yr == v])
        sx = spy.reindex(p.index)
        assert sx["day_range_pct"].notna().all(), "SPY daily bar missing for a scored session"
        for col, lab in (("day_range_pct", "SPY day range, same day (known only after the close)"),
                         ("rng_tr14", "SPY mean day range, previous 14 sessions (known before the open)")):
            v = sx[col]
            ok = v.notna()
            q = pd.qcut(v[ok], 3, labels=["calm third", "middle third", "wide third"])
            for lv in ["calm third", "middle third", "wide third"]:
                ids = q.index[q == lv]
                reg_rows(nm, lab, f"{lv} ({v[ids].min() * 100:.2f}-{v[ids].max() * 100:.2f}%)", p.loc[ids])
        top = sx["day_range_pct"].sort_values(ascending=False).index[:10]
        reg_rows(nm, "SPY day range, same day", "10 widest sessions", p.loc[sorted(top)])
        reg_rows(nm, "SPY day range, same day", "all but the 10 widest", p.drop(index=top))
        dn = sx["cc_ret"]
        reg_rows(nm, "SPY close-to-close (after the close)", "down days", p[dn < 0])
        reg_rows(nm, "SPY close-to-close (after the close)", "up days", p[dn >= 0])
    reg = pd.DataFrame(reg)
    reg.to_csv(os.path.join(RES, "sk2_regimes.csv"), index=False, float_format="%.6g")
    print(reg[(reg["base"] == "B0T") & (reg["cand"].isin(FINAL))].pivot_table(
        index=["block", "split", "value", "T"], columns="cand", values=["RI_pct", "gate_t"], sort=False).to_string())
    print(reg[(reg["base"] == "SKC") & (reg["cand"] == "C24") & (reg["split"] != "month")][
        ["block", "split", "value", "T", "RI_pct", "gate_t"]].to_string(index=False))
    # correlation of the daily gain with the SPY range
    sx = spy.reindex(ps.index)
    out["corr_daily_gain_vs_spy_range"] = {c: float(np.corrcoef((ps["q_B0T"] - ps["q_" + c]).to_numpy(), sx["day_range_pct"].to_numpy())[0, 1]) for c in FINAL}
    out["corr_daily_B0T_loss_vs_spy_range"] = float(np.corrcoef(ps["q_B0T"].to_numpy(), sx["day_range_pct"].to_numpy())[0, 1])

    # ---------------------------------------------------------------- E. do the three losses agree
    print("\n== E. QLIKE vs MSE-log vs rank ==")
    agr = []
    y = H["y_range"].to_numpy(np.float64)
    for c in FINAL:
        for b in ("B0T", "B2", "SKC"):
            oq = cmp(ps["q_" + b], ps["q_" + c])
            om = cmp(ps["m_" + b], ps["m_" + c])
            dsp = (SP[c] - SP[b])
            a_c, a_b = np.abs(np.log(y / H["f_" + c].to_numpy())), np.abs(np.log(y / H["f_" + b].to_numpy()))
            # tail concentration of the QLIKE gain
            qb, qc = H["q_" + b].to_numpy(), H["q_" + c].to_numpy()
            cap = np.quantile(qb, 0.99)
            w_b, w_c = np.minimum(qb, cap), np.minimum(qc, cap)
            avg = 0.5 * (qb + qc)
            top1 = avg >= np.quantile(avg, 0.99)              # the 1% of rows that are worst for BOTH on average
            agr.append({"cand": c, "base": b, "QLIKE_RI": oq["RI_pct"], "QLIKE_gate_t": oq["gate_t"],
                        "MSElog_RI": om["RI_pct"], "MSElog_gate_t": om["gate_t"],
                        "Spearman_diff": float(dsp.mean()), "Spearman_t_day": float(dsp.mean() / (dsp.std(ddof=1) / math.sqrt(len(dsp)))),
                        "Spearman_t_nw5": nw_t(dsp.to_numpy(), 5), "Spearman_days_better_pct": 100 * float((dsp > 0).mean()),
                        "MAElog_base": float(a_b.mean()), "MAElog_cand": float(a_c.mean()),
                        "MAElog_RI": 100 * (1 - a_c.mean() / a_b.mean()),
                        "median_abs_log_err_base": float(np.median(a_b)), "median_abs_log_err_cand": float(np.median(a_c)),
                        "rows_cand_closer_pct": 100 * float((a_c < a_b).mean()),
                        "QLIKE_RI_winsor99": 100 * (1 - w_c.mean() / w_b.mean()),
                        "share_of_QLIKE_gain_from_worst_1pct_rows(avg of both)": 100 * float((qb[top1] - qc[top1]).sum() / (qb - qc).sum()),
                        "QLIKE_RI_median_row": 100 * (1 - np.median(qc) / np.median(qb))})
    agr = pd.DataFrame(agr)
    agr.to_csv(os.path.join(RES, "sk2_loss_agreement.csv"), index=False, float_format="%.6g")
    print(agr.T.to_string())
    # sign agreement by time and month
    sg = []
    for kind, key in (("tau", H["tau"]), ("month", H["session"].str.slice(0, 7))):
        for v in sorted(key.unique()):
            ix = (key == v).to_numpy()
            p = H[ix].groupby("session")[["q_" + s for s in SER] + ["m_" + s for s in SER]].mean()
            g2 = pd.factorize(H.loc[ix, "session"] + "|" + H.loc[ix, "tau"])[0]
            gs2 = pd.Series(H.loc[ix, "session"].to_numpy()).groupby(g2).first()
            for c in FINAL:
                spd = (spearman_groups(g2, H.loc[ix, "h_" + c].to_numpy(), y[ix]) - spearman_groups(g2, H.loc[ix, "h_B0T"].to_numpy(), y[ix])).groupby(gs2).mean()
                sg.append({"split": kind, "value": v, "cand": c, "QLIKE_RI": cmp(p["q_B0T"], p["q_" + c])["RI_pct"],
                           "MSElog_RI": cmp(p["m_B0T"], p["m_" + c])["RI_pct"], "Spearman_diff": float(spd.mean()),
                           "Spearman_t": float(spd.mean() / (spd.std(ddof=1) / math.sqrt(len(spd))))})
    sg = pd.DataFrame(sg)
    sg.to_csv(os.path.join(RES, "sk2_loss_agreement_splits.csv"), index=False, float_format="%.6g")
    print(sg.to_string(index=False))

    # ---------------------------------------------------------------- F. economic size in stop terms
    print("\n== F. economic size: the error of a distance set as constant x forecast ==")
    eco = []

    def eco_rows(tag, value, ix):
        for s in ["B0", "SKA", "B0T", "SKB", "B2", "SKC", "C11", "C05", "C24"]:
            lr = np.log(y[ix] / H["f_" + s].to_numpy()[ix])
            for centre, lab in ((np.median(lr), "centred on the holdout median (spread only)"), (0.0, "as calibrated")):
                e = lr - centre
                a = np.abs(e)
                eco.append({"split": tag, "value": value, "series": s, "centring": lab, "n": int(ix.sum()),
                            "sd_ln": float(e.std()), "mean_abs_ln": float(a.mean()), "median_abs_ln": float(np.median(a)),
                            "typical_miss_pct(exp(median|ln|)-1)": 100 * (math.exp(float(np.median(a))) - 1),
                            "within_20pct": 100 * float((a <= math.log(1.2)).mean()), "within_33pct": 100 * float((a <= math.log(4 / 3)).mean()),
                            "within_50pct": 100 * float((a <= math.log(1.5)).mean()),
                            "outside_2x": 100 * float((a > math.log(2)).mean()),
                            "range_gt_1p5x": 100 * float((e > math.log(1.5)).mean()), "range_gt_2x": 100 * float((e > math.log(2)).mean())})
    allix = np.ones(len(H), bool)
    eco_rows("all", "all", allix)
    for t in TAUS:
        eco_rows("tau", t, (H["tau"] == t).to_numpy())
    eco = pd.DataFrame(eco)
    eco.to_csv(os.path.join(RES, "sk2_economic.csv"), index=False, float_format="%.6g")
    print(eco[(eco["split"] == "all")].drop(columns=["split", "value", "n"]).to_string(index=False))
    # per-time centring (a stop user re-centres per time): spread only, pooled
    e2 = {}
    for s in ["B0", "SKA", "B0T", "SKB", "B2", "SKC", "C11", "C05", "C24"]:
        lr = pd.Series(np.log(y / H["f_" + s].to_numpy()))
        e = (lr - lr.groupby(H["tau"].to_numpy()).transform("median")).to_numpy()
        ex = pd.Series(np.log(H["y_exc"].to_numpy(np.float64) / H["f_" + s].to_numpy()))
        ee = (ex - ex.groupby(H["tau"].to_numpy()).transform("median")).to_numpy()
        e2[s] = {"sd_ln": float(e.std()), "median_abs_ln": float(np.median(np.abs(e))),
                 "typical_miss_pct": 100 * (math.exp(float(np.median(np.abs(e)))) - 1),
                 "outside_2x_pct": 100 * float((np.abs(e) > math.log(2)).mean()),
                 "within_25pct": 100 * float((np.abs(e) <= math.log(1.25)).mean()),
                 "one_sided_move_sd_ln": float(ee.std()), "one_sided_move_median_abs_ln": float(np.median(np.abs(ee))),
                 "one_sided_move_outside_2x_pct": 100 * float((np.abs(ee) > math.log(2)).mean())}
    e2 = pd.DataFrame(e2).T
    e2.to_csv(os.path.join(RES, "sk2_economic_centred_per_time.csv"), float_format="%.6g")
    print("\n-- centred per decision time (spread only; range and one-sided move) --\n", e2.to_string())
    # how different are the two distances from each other
    lr = np.log(H["f_C24"].to_numpy() / H["f_B0T"].to_numpy())
    lr0 = np.log(H["f_C24"].to_numpy() / H["f_B0"].to_numpy())
    lrs = np.log(H["f_C24"].to_numpy() / H["f_SKC"].to_numpy())
    out["distance_change"] = {
        "C24_vs_B0T": {"p10": float(np.exp(np.percentile(lr, 10))), "p25": float(np.exp(np.percentile(lr, 25))), "p50": float(np.exp(np.percentile(lr, 50))),
                       "p75": float(np.exp(np.percentile(lr, 75))), "p90": float(np.exp(np.percentile(lr, 90))),
                       "share_differs_gt_10pct": 100 * float((np.abs(lr) > math.log(1.1)).mean()),
                       "share_differs_gt_25pct": 100 * float((np.abs(lr) > math.log(1.25)).mean()),
                       "share_differs_gt_50pct": 100 * float((np.abs(lr) > math.log(1.5)).mean())},
        "C24_vs_B0_literal": {"p10": float(np.exp(np.percentile(lr0, 10))), "p50": float(np.exp(np.percentile(lr0, 50))), "p90": float(np.exp(np.percentile(lr0, 90))),
                              "share_differs_gt_25pct": 100 * float((np.abs(lr0) > math.log(1.25)).mean())},
        "C24_vs_SKC": {"p10": float(np.exp(np.percentile(lrs, 10))), "p50": float(np.exp(np.percentile(lrs, 50))), "p90": float(np.exp(np.percentile(lrs, 90))),
                       "share_differs_gt_25pct": 100 * float((np.abs(lrs) > math.log(1.25)).mean())}}
    print("distance change:", json.dumps(out["distance_change"], indent=1))
    # the system's 1R (0.25 x ATR14) against the coming hour, by time
    rr = pd.Series(y / (0.25 * H["x_b0"].to_numpy(np.float64)))
    q = rr.groupby(H["tau"].to_numpy()).quantile([0.1, 0.25, 0.5, 0.75, 0.9]).unstack()
    q.loc["all"] = rr.quantile([0.1, 0.25, 0.5, 0.75, 0.9])
    q.to_csv(os.path.join(RES, "sk2_hour_range_in_R.csv"), float_format="%.4f")
    print("\n-- next-hour range in units of 0.25 x ATR14 (holdout rows) --\n", q.to_string())
    # "movers" (rows that look like what the system trades): opening range large vs ATR, known at 09:50
    act = np.log(H["or20"].to_numpy(np.float64) / H["x_b0"].to_numpy(np.float64))
    actq = pd.Series(act).groupby(pd.factorize(H["session"] + "|" + H["tau"])[0]).rank(pct=True).to_numpy()
    mv = []
    for lab, ix in (("opening range / ATR14: bottom 80% of the day's names", actq <= 0.8), ("top 20%", actq > 0.8), ("top 5%", actq > 0.95)):
        p = H[ix].groupby("session")[["q_" + s for s in SER]].mean()
        for c in FINAL:
            for b in ("B0T", "B2", "SKC"):
                o = cmp(p["q_" + b], p["q_" + c])
                mv.append({"subset": lab, "rows": int(ix.sum()), "cand": c, "base": b, "QLIKE_base": o["base_mean"],
                           "RI_pct": o["RI_pct"], "gate_t": o["gate_t"]})
    # rows where a Live lot was actually opened (Live session bars tier; arena lots, not Graveyard)
    #   "at": the last decision time at or before the signal (the target window then CONTAINS the signal: the row is
    #         picked by something that happens after the forecast instant, so it is selected on the future)
    #   "next": the first decision time strictly AFTER the signal (picked by the past only: the clean version)
    lots = pd.read_parquet(os.path.join(S, "c", "lots.parquet"), columns=["symbol", "date", "signal_time", "pool"])
    lots = lots[lots["pool"] == "arena"]
    tt = np.array(TAUS)
    st_et = pd.to_datetime(lots["signal_time"], utc=True).dt.tz_convert("America/New_York")   # journal times are UTC
    assert (st_et.dt.strftime("%Y-%m-%d") == lots["date"]).all()
    sig = st_et.dt.strftime("%H:%M").to_numpy()
    out["live_lot_signal_time_et_quantiles"] = pd.Series(sig).sort_values().iloc[[0, len(sig) // 4, len(sig) // 2, 3 * len(sig) // 4, -1]].tolist()
    live_tier = (H["tier"] == "live").to_numpy()
    out["live_lot_rows"] = {}
    masks = {}
    for kind, pos in (("at", np.searchsorted(tt, sig, side="right") - 1), ("next", np.searchsorted(tt, sig, side="right"))):
        ok = (pos >= 0) & (pos < len(tt))
        lk = lots[ok].assign(tau=tt[pos[ok]])
        keys = lk.groupby(["symbol", "date", "tau"]).size().rename("n_lots").reset_index().rename(columns={"date": "session"})
        Hm = H[["symbol", "session", "tau"]].merge(keys, on=["symbol", "session", "tau"], how="left")
        ixl = Hm["n_lots"].notna().to_numpy()
        masks[kind] = ixl
        out["live_lot_rows"][kind] = {"distinct_symbol_session_time_keys_of_arena_lots": int(len(keys)),
                                      "matched_to_scored_holdout_rows": int(ixl.sum()),
                                      "sessions": int(H.loc[ixl, "session"].nunique()),
                                      "rows_by_time": H.loc[ixl, "tau"].value_counts().sort_index().to_dict()}
        lab = {"at": "Live-lot rows, decision time AT/BEFORE the signal (selected on the future)",
               "next": "Live-lot rows, first decision time AFTER the signal (clean)"}[kind]
        p = H[ixl].groupby("session")[["q_" + s for s in SER]].mean()
        for c, b in [(c, b) for c in FINAL for b in ("B0", "B0T", "B2", "SKC")] + [("B0T", "B0"), ("C05", "C24")]:
            o = cmp(p["q_" + b], p["q_" + c])
            mv.append({"subset": lab, "rows": int(ixl.sum()), "cand": c, "base": b, "QLIKE_base": o["base_mean"], "RI_pct": o["RI_pct"],
                       "gate_t": o["gate_t"], "T": o["T"], "wk_boot_t": block_boot(p["q_" + b], p["q_" + c], week_of(p.index))["boot_t"]})
        for t in TAUS:
            ixt = ixl & (H["tau"] == t).to_numpy()
            if ixt.sum() < 500:
                continue
            pt_ = H[ixt].groupby("session")[["q_" + s for s in SER]].mean()
            for c, b in [("C24", "B0T"), ("C05", "B0T"), ("C05", "C24"), ("C24", "SKC"), ("C05", "SKC")]:
                o = cmp(pt_["q_" + b], pt_["q_" + c])
                mv.append({"subset": lab + " | " + t, "rows": int(ixt.sum()), "cand": c, "base": b, "QLIKE_base": o["base_mean"],
                           "RI_pct": o["RI_pct"], "gate_t": o["gate_t"], "T": o["T"]})
        el = {}
        for s in ["B0", "B0T", "SKC", "C05", "C24"]:
            l2 = np.log(y[ixl] / H["f_" + s].to_numpy()[ixl])
            e = l2 - np.median(l2)
            el[s] = {"median_ratio": float(np.exp(np.median(l2))), "sd_ln": float(e.std()),
                     "outside_2x_pct": 100 * float((np.abs(e) > math.log(2)).mean()),
                     "typical_miss_pct": 100 * (math.exp(float(np.median(np.abs(e)))) - 1)}
        out["live_lot_rows"][kind]["spread"] = el
        print(lab, "\n", pd.DataFrame(el).T.to_string())
    pl = H[live_tier & ~masks["at"] & ~masks["next"]].groupby("session")[["q_" + s for s in SER]].mean()
    for c, b in [(c, b) for c in FINAL for b in ("B0", "B0T", "B2", "SKC")] + [("B0T", "B0"), ("C05", "C24")]:
        o = cmp(pl["q_" + b], pl["q_" + c])
        mv.append({"subset": "all other Live-session-bar rows", "rows": int((live_tier & ~masks["at"] & ~masks["next"]).sum()), "cand": c,
                   "base": b, "QLIKE_base": o["base_mean"], "RI_pct": o["RI_pct"], "gate_t": o["gate_t"], "T": o["T"]})
    mv = pd.DataFrame(mv)
    mv.to_csv(os.path.join(RES, "sk2_movers_and_live_rows.csv"), index=False, float_format="%.6g")
    print("\n-- movers / Live-lot rows --\n", mv.to_string(index=False))
    # QLIKE -> spread of the miss: under a log-normal miss with the scale re-centred, QLIKE = 2 sigma^2
    out["qlike_implied_log_sd"] = {s: float(math.sqrt(ps["q_" + s].mean() / 2)) for s in SER}
    out["wk_boot_t_finalists_vs_harder_baselines"] = cal[(cal["block"] == "hold") & cal["series"].isin(FINAL)][
        ["mode", "series"] + [c for c in cal.columns if c.startswith("wk_boot_t_vs_")]].to_dict("records")
    print(pd.DataFrame(out["wk_boot_t_finalists_vs_harder_baselines"]).to_string(index=False))

    with open(os.path.join(RES, "sk2_summary.json"), "w") as fh:
        json.dump(out, fh, indent=1, default=float)
    print("\nsummary:", json.dumps({k: v for k, v in out.items() if k != "score_meta"}, indent=1, default=float))


# ============================================================================================ analyst C re-check
def stage_analystc():
    pd.set_option("display.width", 250, "display.max_columns", 60, "display.float_format", lambda v: f"{v:.4f}")
    d = pd.read_parquet(os.path.join(S, "c", "lots_measured.parquet"))
    A = d[d["pool"] == "arena"].copy()
    out = {"arena_lots": int(len(A)), "sessions": int(A["date"].nunique())}
    # costs in: R after LR8 costs must not exceed raw R on average; cost per lot
    out["cost_check"] = {"mean_raw_R": float(A["r_raw"].mean()), "mean_R_after_costs": float(A["r_multiple"].mean()),
                         "mean_cost_R": float((A["r_raw"] - A["r_multiple"]).mean()),
                         "share_lots_cost_ge_0": float(((A["r_raw"] - A["r_multiple"]) >= -1e-9).mean())}

    def rob(g):
        day = g.groupby("date")["r_multiple"].agg(["size", "sum"]).sort_values("sum", ascending=False)
        means = (day["sum"] / day["size"]).to_numpy()
        nd = len(day)
        return {"lots": len(g), "sessions": nd, "avg_R": g["r_multiple"].mean(), "raw_R": g["r_raw"].mean(),
                "avg_R_wo_best_day": day["sum"].iloc[1:].sum() / day["size"].iloc[1:].sum(),
                "avg_R_wo_top2": day["sum"].iloc[2:].sum() / day["size"].iloc[2:].sum(),
                "best_day_share": day["sum"].iloc[0] / day["sum"].sum() if day["sum"].sum() > 0 else np.nan,
                "day_t": means.mean() / (means.std(ddof=1) / math.sqrt(nd)), "stop_rate": (g["exit_reason"].astype(str) == "stop").mean()}

    def diff(dd, col, hi, lo):
        a = dd[dd[col] == hi].groupby("date")["r_multiple"].mean()
        b = dd[dd[col] == lo].groupby("date")["r_multiple"].mean()
        x = (a - b).dropna().sort_index()
        v = x.to_numpy()
        o = {"days": len(v), "mean_diff": v.mean(), "day_t": v.mean() / (v.std(ddof=1) / math.sqrt(len(v))), "nw5_t": nw_t(v, 5)}
        srt = np.sort(v)                      # the effect is negative: drop the most negative sessions
        o["mean_diff_wo_most_extreme_day"] = srt[1:].mean()
        o["mean_diff_wo_2_most_extreme_days"] = srt[2:].mean()
        o["most_extreme_day_share"] = srt[0] / v.sum() if v.sum() < 0 else np.nan
        w = week_of(x.index)
        g = pd.factorize(w)[0]
        nb = g.max() + 1
        sm, nn = np.bincount(g, v, nb), np.bincount(g, minlength=nb).astype(float)
        rng = np.random.default_rng(3)
        idx = rng.integers(0, nb, size=(2000, nb))
        bm = sm[idx].sum(1) / nn[idx].sum(1)
        o["wk_boot_t"] = v.mean() / bm.std(ddof=1)
        o["wk_boot_ci"] = [float(np.percentile(bm, 2.5)), float(np.percentile(bm, 97.5))]
        o["weeks"] = int(nb)
        return o

    P = A[A["pk_rr"].notna()].copy()
    lab = ["T1 quiet", "T2", "T3 active"]
    P["t_pk"] = pd.qcut(P["pk_rr"], 3, labels=lab)
    tb = pd.DataFrame([{"bucket": k, **rob(g)} for k, g in P.groupby("t_pk", observed=True)])
    print("-- pre-entry Parkinson / 1R terciles (Live, R after LR8 costs), recomputed --\n", tb.to_string(index=False))
    res = {"pk_all": diff(P, "t_pk", "T3 active", "T1 quiet")}
    for per, g in P.groupby("period"):
        res["pk " + per] = diff(g, "t_pk", "T3 active", "T1 quiet")
    # the split is on range / 1R, so a tight-stop setup lands in "active" by construction: terciles INSIDE each setup
    cnt = P.groupby("strategy")["id"].transform("size")
    W = P[cnt >= 30].copy()
    W["t_in"] = W.groupby("strategy")["pk_rr"].transform(lambda s: pd.qcut(s.rank(method="first"), 3, labels=lab).astype(str))
    res["pk_within_setup (setups >= 30 lots)"] = {**diff(W, "t_in", "T3 active", "T1 quiet"), "lots": int(len(W)), "setups": int(W["strategy"].nunique())}
    for per, g in W.groupby("period"):
        res["pk_within_setup " + per] = diff(g, "t_in", "T3 active", "T1 quiet")
    # ... and inside setup x time-of-day bucket
    W["cell"] = W["strategy"].astype(str) + "|" + W["tod"].astype(str)
    c2 = W.groupby("cell")["id"].transform("size")
    W2 = W[c2 >= 15].copy()
    W2["t_in2"] = W2.groupby("cell")["pk_rr"].transform(lambda s: pd.qcut(s.rank(method="first"), 3, labels=lab).astype(str))
    res["pk_within_setup_x_time (cells >= 15 lots)"] = {**diff(W2, "t_in2", "T3 active", "T1 quiet"), "lots": int(len(W2))}
    # how much of the tercile is the stop width (the denominator) rather than the pre-entry range (the numerator)
    P["stop_pct"] = P["risk"] / P["entry"]
    P["pk_pct"] = P["pk_x"]
    res["median_stop_pct_by_tercile"] = (P.groupby("t_pk", observed=True)["stop_pct"].median() * 100).round(3).to_dict()
    res["median_pre_range_pct_by_tercile"] = (P.groupby("t_pk", observed=True)["pk_pct"].median() * 100).round(3).to_dict()
    res["spearman_pk_rr_vs_stop_pct"] = float(P["pk_rr"].rank().corr(P["stop_pct"].rank()))
    res["spearman_pk_rr_vs_pre_range_pct"] = float(P["pk_rr"].rank().corr(P["pk_pct"].rank()))
    res["share_T3_lots_before_1202"] = float((P.loc[P["t_pk"] == "T3 active", "date"] < "2026-12-02").mean())
    # oracle
    M = A[A["rr60"].notna()].copy()
    M["q"] = pd.qcut(M["rr60"], 5, labels=["Q1", "Q2", "Q3", "Q4", "Q5"])
    to = pd.DataFrame([{"bucket": k, **rob(g)} for k, g in M.groupby("q", observed=True)])
    print("\n-- ORACLE (not tradable) quintiles of realised range / 1R, recomputed --\n", to.to_string(index=False))
    res["oracle_all"] = diff(M, "q", "Q5", "Q1")
    for per, g in M.groupby("period"):
        res["oracle " + per] = diff(g, "q", "Q5", "Q1")
    cm = M.groupby("strategy")["id"].transform("size")
    MW = M[cm >= 50].copy()
    MW["q_in"] = MW.groupby("strategy")["rr60"].transform(lambda s: pd.qcut(s.rank(method="first"), 5, labels=["Q1", "Q2", "Q3", "Q4", "Q5"]).astype(str))
    res["oracle_within_setup (setups >= 50 lots)"] = {**diff(MW, "q_in", "Q5", "Q1"), "lots": int(len(MW)), "setups": int(MW["strategy"].nunique())}
    for per, g in MW.groupby("period"):
        res["oracle_within_setup " + per] = diff(g, "q_in", "Q5", "Q1")
    # ---- the PRE-REGISTERED Live read-out (PREREG section 9), which analyst C could not run before stage 5:
    #      rho = sqrt(h_C24) / (|entry - stop| / entry) at the last decision time at or before the signal, quintiles.
    #      Descriptive only: no gate, no filter, no setup verdict. Forecast rows = scored holdout rows (elig) only.
    Hh = pd.read_parquet(os.path.join(SK, "rows_hold.parquet"), columns=["symbol", "session", "tau", "scored", "h_C24", "h_B0T"])
    Hh = Hh[Hh["scored"] == 1].rename(columns={"session": "date"})
    tt = np.array(TAUS)
    st_et = pd.to_datetime(A["signal_time"], utc=True).dt.tz_convert("America/New_York").dt.strftime("%H:%M").to_numpy()
    pos = np.searchsorted(tt, st_et, side="right") - 1
    Lr = A[pos >= 0].copy()
    Lr["tau"] = tt[pos[pos >= 0]]
    Lr = Lr.merge(Hh, on=["symbol", "date", "tau"], how="inner")
    Lr["rho"] = np.sqrt(Lr["h_C24"]) / (Lr["risk"] / Lr["entry"])
    Lr["rho0"] = np.sqrt(Lr["h_B0T"]) / (Lr["risk"] / Lr["entry"])
    Lr["rho_rel"] = Lr["rho"] / Lr["rho0"]
    q5 = ["Q1 low", "Q2", "Q3", "Q4", "Q5 high"]
    rho_out = {"arena_lots": int(len(A)), "lots_with_a_forecast_row": int(len(Lr)), "sessions": int(Lr["date"].nunique())}
    for col in ("rho", "rho_rel"):
        Lr["q_" + col] = pd.qcut(Lr[col], 5, labels=q5)
        t5 = pd.DataFrame([{"bucket": k, "lo": g[col].min(), "hi": g[col].max(), **rob(g)} for k, g in Lr.groupby("q_" + col, observed=True)])
        t5.to_csv(os.path.join(RES, f"sk2_c_prereg_{col}_quintiles.csv"), index=False, float_format="%.4f")
        print(f"\n-- PREREG section 9: quintiles of {col} (Live lots, R after LR8 costs; descriptive) --\n", t5.to_string(index=False))
        sr = t5["stop_rate"].to_numpy()
        rho_out[col] = {"stop_rate_monotone": bool((np.diff(sr) > 0).all() or (np.diff(sr) < 0).all()), "all": diff(Lr, "q_" + col, "Q5 high", "Q1 low")}
        for per, g in Lr.groupby("period"):
            rho_out[col][per] = diff(g, "q_" + col, "Q5 high", "Q1 low")
        cs = Lr.groupby("strategy")["id"].transform("size")
        Lw = Lr[cs >= 50].copy()
        Lw["q_in"] = Lw.groupby("strategy")[col].transform(lambda x: pd.qcut(x.rank(method="first"), 5, labels=q5).astype(str))
        rho_out[col]["within_setup (setups >= 50 lots)"] = {**diff(Lw, "q_in", "Q5 high", "Q1 low"), "lots": int(len(Lw)), "setups": int(Lw["strategy"].nunique())}
        for per, g in Lw.groupby("period"):
            rho_out[col]["within_setup " + per] = diff(g, "q_in", "Q5 high", "Q1 low")
        Lw["cell"] = Lw["strategy"].astype(str) + "|" + Lw["tau"].astype(str)
        c2 = Lw.groupby("cell")["id"].transform("size")
        L2 = Lw[c2 >= 25].copy()
        L2["q_in2"] = L2.groupby("cell")[col].transform(lambda x: pd.qcut(x.rank(method="first"), 5, labels=q5).astype(str))
        rho_out[col]["within_setup_x_time (cells >= 25 lots)"] = {**diff(L2, "q_in2", "Q5 high", "Q1 low"), "lots": int(len(L2))}
        for per, g in L2.groupby("period"):
            rho_out[col]["within_setup_x_time " + per] = diff(g, "q_in2", "Q5 high", "Q1 low")
    out["prereg_section9_rho"] = rho_out
    out["top_minus_bottom"] = res
    tb.to_csv(os.path.join(RES, "sk2_c_pk_terciles.csv"), index=False, float_format="%.4f")
    to.to_csv(os.path.join(RES, "sk2_c_oracle_quintiles.csv"), index=False, float_format="%.4f")
    with open(os.path.join(RES, "sk2_c_summary.json"), "w") as fh:
        json.dump(out, fh, indent=1, default=float)
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["score", "analyze", "analystc"])
    a = ap.parse_args()
    {"score": stage_score, "analyze": stage_analyze, "analystc": stage_analystc}[a.stage]()
