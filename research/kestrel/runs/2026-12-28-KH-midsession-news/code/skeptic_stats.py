"""KH-02 SKEPTIC (statistics lens) - independent recomputation. Educational only - not financial advice.

Bar study (DEV = 2-year history bars, HOLDOUT = Live session bars); not Live trades. No simulator: only the
builder's outcome columns are aggregated (engine label for costed numbers: "KH-02 bar-return event study with costs").

  python3 skeptic_stats.py dev      --scratch /home/user/kh02-scratch --out <run>/skeptic_stats
  python3 skeptic_stats.py holdout  --scratch ... --out ...     # frozen P0 only, exactly as FROZEN.md; no new cut
Shares no code with analyst_a/b/c.py or holdout.py.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

import numpy as np
import pandas as pd

CONFIGS: list[str] = []          # every outcome statistic this script scores


def cfg(name: str) -> None:
    CONFIGS.append(name)


# ----------------------------------------------------------------------------------------------- statistics
def tstat(x) -> float:
    x = np.asarray(x, float)
    n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return float(x.mean() / (sd / math.sqrt(n))) if sd > 0 else 0.0


def cell(df: pd.DataFrame, col: str, day: str = "session") -> dict:
    """n, sessions, mean of day means, day-clustered t, pooled avg, avg w/o best day / top 2 days, best-day share."""
    d = df[[day, col]].dropna()
    if d.empty:
        return {"n": 0}
    g = d.groupby(day)[col].agg(["sum", "count", "mean"])
    tot, n = g["sum"].sum(), int(g["count"].sum())
    o = g.sort_values("sum", ascending=False)
    wo1 = (tot - o["sum"].iloc[:1].sum()) / max(n - o["count"].iloc[:1].sum(), 1)
    wo2 = (tot - o["sum"].iloc[:2].sum()) / max(n - o["count"].iloc[:2].sum(), 1)
    dm = g["mean"].values
    return {"n": n, "sessions": int(len(g)), "day_mean": float(dm.mean()), "day_t": tstat(dm),
            "avg": float(tot / n), "wo_best": float(wo1), "wo_top2": float(wo2),
            "best_share": float(o["sum"].iloc[0] / tot) if tot > 0 else None, "best_day": str(o.index[0]),
            "sd_day": float(dm.std(ddof=1)) if len(dm) > 1 else None, "pos_days": float((dm > 0).mean())}


def cluster_se(e: np.ndarray, g: np.ndarray) -> float:
    """Cluster-robust SE of the pooled mean."""
    e = np.asarray(e, float)
    r = e - e.mean()
    s = pd.Series(r).groupby(np.asarray(g)).sum().values
    G = len(s)
    return float(math.sqrt((s ** 2).sum() * G / (G - 1)) / len(e))


def clusters(df: pd.DataFrame, col: str) -> dict:
    e = df[col].values.astype(float)
    m = e.mean()
    se_d = cluster_se(e, df["session"].values)
    se_s = cluster_se(e, df["symbol"].values)
    se_w = float(e.std(ddof=1) / math.sqrt(len(e)))
    v2 = se_d ** 2 + se_s ** 2 - se_w ** 2
    se_2 = math.sqrt(v2) if v2 > 0 else float("nan")
    return {"pooled_mean": float(m), "t_iid": m / se_w, "t_cluster_session": m / se_d, "t_cluster_symbol": m / se_s,
            "t_twoway": m / se_2, "se_iid": se_w, "se_session": se_d, "se_symbol": se_s, "se_twoway": se_2,
            "n_symbols": int(df["symbol"].nunique())}


def boot_ci(day_means: np.ndarray, B: int = 20000, seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    x = np.asarray(day_means, float)
    bs = x[rng.integers(0, len(x), size=(B, len(x)))].mean(axis=1)
    return {"lo90": float(np.quantile(bs, 0.05)), "hi90": float(np.quantile(bs, 0.95)),
            "lo95": float(np.quantile(bs, 0.025)), "hi95": float(np.quantile(bs, 0.975))}


def ci_t(day_means) -> dict:
    x = np.asarray(day_means, float)
    n = len(x)
    se = x.std(ddof=1) / math.sqrt(n)
    # t quantiles (normal approx is fine at n >= 50 but use Cornish-Fisher-free lookup via scipy if present)
    try:
        from scipy import stats as st
        q95, q975 = st.t.ppf(0.95, n - 1), st.t.ppf(0.975, n - 1)
    except Exception:
        q95, q975 = 1.662, 1.986
    return {"mean": float(x.mean()), "se": float(se), "lo90": float(x.mean() - q95 * se),
            "hi90": float(x.mean() + q95 * se), "lo95": float(x.mean() - q975 * se), "hi95": float(x.mean() + q975 * se),
            "mde80": float(2.49 * se), "ac1": float(np.corrcoef(x[:-1], x[1:])[0, 1]) if n > 3 else None}


# ----------------------------------------------------------------------------------------------- loading
OUTC = ["adj_atr_5", "adj_atr_15", "adj_atr_30", "adj_atr_60", "adj_atr_close", "adj_60", "raw_60", "raw_atr_60",
        "t1_R_60", "t1_gross_R_60", "t1_stopped_60"]
COV = ["absX", "X", "D", "R", "side", "atr_pct", "dv_med20", "p_dec", "turnover", "fresh_share", "spread_proxy_bp",
       "beta", "m_ent", "ln_from_prev_close", "px_atr", "cost_strict_bp", "cost_strict_R", "cost_strict_atr",
       "cost_lr8_bp", "cost_lr8_R", "atr14", "dv_terc", "atr_terc"]


def load(scratch: str, tag: str):
    ev = pd.read_parquet(os.path.join(scratch, f"events_{tag}.parquet"))
    ct = pd.read_parquet(os.path.join(scratch, f"controls_{tag}.parquet"))
    return ev, ct


def excess_table(ev: pd.DataFrame, ct: pd.DataFrame, variant: str = "P", delay: int = 0, earn: bool = False,
                 lo: float = 0.10, hi: float = 9e9) -> pd.DataFrame:
    """One row per event with a control: own outcomes, control means, e_<h>."""
    e = ev[(ev["delay"] == delay) & (ev["is_earn"] == earn) & (ev["absX"] >= lo) & (ev["absX"] < hi)].copy()
    c = ct[(ct["variant"] == variant) & (ct["delay"] == delay)]
    cols = OUTC + ["absX", "atr_pct", "dv_med20", "p_dec", "turnover", "fresh_share", "spread_proxy_bp", "beta",
                   "ln_from_prev_close", "D", "X", "cost_strict_bp"]
    cm = c.groupby("event_id")[cols].mean().add_prefix("c_")
    cm["n_ctrl"] = c.groupby("event_id").size()
    e = e.merge(cm, left_on="event_id", right_index=True, how="inner")
    for h in ("5", "15", "30", "60", "close"):
        e[f"e_{h}"] = e[f"adj_atr_{h}"] - e[f"c_adj_atr_{h}"]
    e["e_bp"] = (e["adj_60"] - e["c_adj_60"]) * 1e4
    e["e_t1"] = e["t1_R_60"] - e["c_t1_R_60"]
    e["net_strict_bp"] = e["raw_60"] * 1e4 - e["cost_strict_bp"]
    e["net_lr8_bp"] = e["raw_60"] * 1e4 - e["cost_lr8_bp"]
    e["raw_bp"] = e["raw_60"] * 1e4
    e["month"] = e["session"].str[:7]
    return e


HARD = {"EARN", "MNA", "OFFER", "FDA", "LEGAL", "DEAL"}


def cls_mask(df, cls):
    if cls == "ALL":
        return np.ones(len(df), bool)
    if cls == "HARD":
        return df["hclass"].isin(HARD).values
    return (df["hclass"] == "ANALYST").values


# ----------------------------------------------------------------------------------------------- matcher (mine)
def match_window(absx, sgn, dvt, att, sym, is_ev, elig, k=5, lo=0.8, hi=1.25, extra=None):
    """PREREG section 5 on one window. Returns list of (event index, array of control indices).
    extra(i, cand_idx) -> bool mask for stricter rules."""
    out = []
    cand_all = np.flatnonzero(elig & ~is_ev)
    for i in np.flatnonzero(is_ev):
        c = cand_all[(sgn[cand_all] == sgn[i]) & (dvt[cand_all] == dvt[i]) & (att[cand_all] == att[i])]
        if len(c):
            r = absx[c] / absx[i]
            c = c[(r >= lo) & (r <= hi)]
        if len(c) and extra is not None:
            c = c[extra(i, c)]
        if len(c) == 0:
            out.append((i, c))
            continue
        d = np.abs(absx[c] - absx[i])
        o = np.lexsort((sym[c], d))[:k]
        out.append((i, c[o]))
    return out


# ----------------------------------------------------------------------------------------------- DEV
def run_dev(a) -> None:
    os.makedirs(a.out, exist_ok=True)
    res: dict = {}
    ev, ct = load(a.scratch, "dev")
    P = excess_table(ev, ct)
    res["dev_sessions"] = [ev["session"].min(), ev["session"].max(), int(ev["session"].nunique())]

    # ---- 1. P0 and the 24-cell grid, recomputed
    p0 = {"excess_atr": cell(P, "e_60"), "excess_bp": cell(P, "e_bp"), "event_adj": cell(P, "adj_atr_60"),
          "ctrl_adj": cell(P, "c_adj_atr_60"), "raw_bp": cell(P, "raw_bp"), "net_lr8_bp": cell(P, "net_lr8_bp"),
          "net_strict_bp": cell(P, "net_strict_bp"), "t1_net": cell(P, "t1_R_60"), "t1_gross": cell(P, "t1_gross_R_60"),
          "t1_ctrl_net": cell(P, "c_t1_R_60"), "t1_excess": cell(P, "e_t1"),
          "cost_strict_bp_mean": float(P["cost_strict_bp"].mean()), "cost_strict_R_mean": float(P["cost_strict_R"].mean()),
          "cost_strict_atr_mean": float(P["cost_strict_atr"].mean()), "cost_lr8_bp_mean": float(P["cost_lr8_bp"].mean()),
          "cost_lr8_R_mean": float(P["cost_lr8_R"].mean()), "symbols": int(P["symbol"].nunique()),
          "stop_rate": float(P["t1_stopped_60"].mean()), "mean_ctrl": float(P["n_ctrl"].mean())}
    allp0 = ev[(ev["delay"] == 0) & (~ev["is_earn"]) & (ev["absX"] >= 0.10)]
    p0["unmatched_share"] = 1 - len(P) / len(allp0)
    res["p0"] = p0
    cfg("P0 recompute (+ T1, raw carry after cost: same configuration)")
    grid = []
    for cls in ("ALL", "HARD", "ANALYST"):
        for lo in (0.10, 0.20):
            for h in ("15", "30", "60", "close"):
                s = P[cls_mask(P, cls) & (P["absX"].values >= lo)]
                r = cell(s, f"e_{h}")
                r.update(name=f"{cls}|>={lo:.2f}|{h}")
                r.update({k: v for k, v in clusters(s, f"e_{h}").items() if k.startswith("t_")})
                grid.append(r)
                cfg("grid " + r["name"])
    res["grid"] = grid

    # ---- 2. clustering alternatives on P0
    dm = P.groupby("session")["e_60"].mean()
    res["p0_cluster"] = clusters(P, "e_60")
    res["p0_ci_t"] = ci_t(dm.values)
    res["p0_boot"] = boot_ci(dm.values)
    # event-weighted day statistic: sum per day / mean n
    res["p0_weighted"] = {"pooled_avg": float(P["e_60"].mean()), "t_cluster_session": res["p0_cluster"]["t_cluster_session"]}
    # heavy tails: median, winsorised, rank
    w = P["e_60"].clip(P["e_60"].quantile(0.01), P["e_60"].quantile(0.99))
    Pw = P.assign(e_w=w.values)
    cfg("P0 winsorised 1/99")
    c0 = ct[(ct["variant"] == "P") & (ct["delay"] == 0)][["event_id", "adj_atr_60"]].merge(
        P[["event_id", "adj_atr_60", "session"]], on="event_id", suffixes=("_c", "_e"))
    c0["beat"] = (c0["adj_atr_60_e"] > c0["adj_atr_60_c"]).astype(float) + 0.5 * (c0["adj_atr_60_e"] == c0["adj_atr_60_c"])
    rk = c0.groupby(["session", "event_id"])["beat"].mean().reset_index()
    rk["beat0"] = rk["beat"] - 0.5
    cfg("P0 rank statistic (share of own controls beaten - 0.5)")
    med_day = P.groupby("session")["e_60"].median()
    cfg("P0 per-session median excess")
    res["p0_tails"] = {"winsor": cell(Pw, "e_w"), "rank_beat_minus_half": cell(rk, "beat0"),
                       "median_of_day_medians": float(med_day.median()), "day_median_t": tstat(med_day.values),
                       "event_median": float(P["e_60"].median()), "kurtosis": float(P["e_60"].kurtosis()),
                       "sign_test_days_pos": int((dm > 0).sum()), "days": int(len(dm))}
    # dispersion: does a headline change the size of what follows (not the direction)?
    cab = ct[(ct["variant"] == "P") & (ct["delay"] == 0)].assign(a=lambda d: d["adj_atr_60"].abs()).groupby("event_id")["a"].mean()
    Pd = P.assign(abs_diff=P["adj_atr_60"].abs().values - cab.reindex(P["event_id"]).values)
    res["p0_dispersion"] = cell(Pd, "abs_diff")
    res["p0_dispersion"]["event_abs"] = float(P["adj_atr_60"].abs().mean())
    res["p0_dispersion"]["ctrl_abs"] = float(cab.reindex(P["event_id"]).mean())
    cfg("P0 dispersion |adj 60| event - controls")

    # ---- 4. one-day / one-symbol / one-month carry
    conc = {}
    sy = P.groupby("symbol")["e_60"].sum().sort_values(ascending=False)
    conc["top_symbols"] = {k: float(v) for k, v in sy.head(5).items()}
    conc["bottom_symbols"] = {k: float(v) for k, v in sy.tail(5).items()}
    conc["sum_abs_symbol"] = float(sy.abs().sum())
    conc["wo_best_symbol"] = cell(P[P["symbol"] != sy.index[0]], "e_60")
    conc["wo_top5_symbols"] = cell(P[~P["symbol"].isin(sy.index[:5])], "e_60")
    conc["wo_worst5_symbols"] = cell(P[~P["symbol"].isin(sy.index[-5:])], "e_60")
    conc["by_month"] = {m: cell(g, "e_60") for m, g in P.groupby("month")}
    conc["leave_month_out"] = {m: cell(P[P["month"] != m], "e_60") for m in sorted(P["month"].unique())}
    seas = (P["session"] >= "2026-07-14") & (P["session"] <= "2026-08-14")
    conc["earnings_season_0714_0814"] = cell(P[seas], "e_60")
    conc["outside_season"] = cell(P[~seas], "e_60")
    b14 = P["m_s"] >= 270
    conc["batch_1400"] = cell(P[b14], "e_60")
    conc["batch_other"] = cell(P[~b14], "e_60")
    conc["batch_1400_share"] = float(b14.mean())
    # T1 gross concentration
    syg = P.groupby("symbol")["t1_gross_R_60"].sum().sort_values(ascending=False)
    conc["t1_gross_wo_top5_symbols"] = cell(P[~P["symbol"].isin(syg.index[:5])], "t1_gross_R_60")
    conc["t1_gross_top5"] = {k: float(v) for k, v in syg.head(5).items()}
    conc["t1_net_by_month"] = {m: cell(g, "t1_R_60")["avg"] for m, g in P.groupby("month")}
    res["concentration"] = conc
    for nm in ("month x5", "leave-month-out x5", "season in/out", "batch 14:00 / other", "w/o symbols x3"):
        cfg("P0 carry cut: " + nm)

    # ---- 5. matching quality
    mq = {}
    for v in ("absX", "atr_pct", "dv_med20", "p_dec", "turnover", "fresh_share", "spread_proxy_bp", "beta",
              "ln_from_prev_close", "cost_strict_bp"):
        ee, cc = P[v].astype(float), P[f"c_{v}"].astype(float)
        if v in ("dv_med20", "p_dec", "turnover"):
            # log scale for skewed fields (control side: log of mean)
            ee, cc = np.log(ee.clip(lower=1e-9)), np.log(cc.clip(lower=1e-9))
        if v == "ln_from_prev_close":
            ee, cc = ee * P["side"], cc * P["side"]
        d = ee - cc
        tmp = P.assign(_d=d.values)
        mq[v] = {"event": float(ee.mean()), "control": float(cc.mean()), "diff": float(d.mean()),
                 "smd": float(d.mean() / ee.std(ddof=1)), "day_t": cell(tmp, "_d")["day_t"]}
    mq["note"] = "dv_med20, p_dec, turnover in logs; ln_from_prev_close signed by event side"
    mq["D_share_event"] = float((P["D"] / P["X"]).median())
    mq["D_share_ctrl"] = float((P["c_D"] / P["c_X"]).median())
    res["matching"] = mq

    # regression adjustment of the matched excess on covariate gaps (intercept = excess at zero gap)
    Z = pd.DataFrame({
        "absX": P["absX"] - P["c_absX"], "ldv": np.log(P["dv_med20"]) - np.log(P["c_dv_med20"]),
        "atr": P["atr_pct"] - P["c_atr_pct"], "lturn": np.log(P["turnover"].clip(lower=1e-6)) - np.log(P["c_turnover"].clip(lower=1e-6)),
        "fresh": P["fresh_share"].clip(-2, 2) - P["c_fresh_share"].clip(-2, 2),
        "day": (P["ln_from_prev_close"] - P["c_ln_from_prev_close"]) * P["side"],
        "lpx": np.log(P["p_dec"]) - np.log(P["c_p_dec"])}).fillna(0.0)
    res["matching_regression"] = ols_cluster(P["e_60"].values, Z, P["session"].values)
    cfg("P0 excess regression-adjusted for covariate gaps")

    # ---- pool: my own matcher, stricter rules, fixed-effect regression, shuffled-label null
    pcols = ["session", "symbol", "m_s", "m_d", "absX", "X", "side", "elig_ctrl", "is_earn", "in_u", "dv_terc",
             "atr_terc", "adj_atr_60", "dv_med20", "atr_pct", "turnover", "fresh_share", "ln_from_prev_close",
             "n_tag_day", "p_dec", "spread_proxy_bp"]
    po = pd.read_parquet(os.path.join(a.scratch, "pool_dev.parquet"), columns=pcols)
    e0 = ev[(ev["delay"] == 0) & (~ev["is_earn"]) & (ev["absX"] >= 0.10)][["session", "symbol", "m_s", "m_d", "event_id", "hclass"]]
    po = po.merge(e0, on=["session", "symbol", "m_s", "m_d"], how="left")
    po["is_ev"] = po["event_id"].notna()
    po = po[(po["is_ev"] | po["elig_ctrl"]) & po["absX"].notna() & po["adj_atr_60"].notna()].reset_index(drop=True)
    res["pool"] = {"rows": int(len(po)), "events_found": int(po["is_ev"].sum()), "events_expected": int(len(e0)),
                   "windows": int(po.groupby(["session", "m_s", "m_d"]).ngroups)}
    po["sgn"] = np.sign(po["X"]).astype(int)
    po["ldv"] = np.log(po["dv_med20"])
    po["lturn"] = np.log(po["turnover"].clip(lower=1e-6))
    po["daymove"] = po["ln_from_prev_close"] * po["sgn"]
    wins = [g for _, g in po.groupby(["session", "m_s", "m_d"], sort=True) if g["is_ev"].any()]

    def run_match(flagcol=None, flags=None, extra_fn=None, lo=0.8, hi=1.25, keep_pairs=False):
        """Returns per-event DataFrame (session, symbol, e_60, n_ctrl)."""
        rows, pairs = [], []
        for wi, g in enumerate(wins):
            is_ev = g["is_ev"].values if flags is None else flags[wi]
            elig = np.ones(len(g), bool)
            absx, sgn, y = g["absX"].values, g["sgn"].values, g["adj_atr_60"].values
            ex = (lambda i, c, g=g: extra_fn(g, i, c)) if extra_fn is not None else None
            for i, c in match_window(absx, sgn, g["dv_terc"].values, g["atr_terc"].values, g["symbol"].values,
                                     is_ev, elig, lo=lo, hi=hi, extra=ex):
                if absx[i] < 0.10 or len(c) == 0:
                    continue
                rows.append((g["session"].iat[0], g["symbol"].iat[i], y[i] - y[c].mean(), len(c)))
                if keep_pairs:
                    pairs.append((g["session"].iat[0], g["symbol"].iat[i], tuple(sorted(g["symbol"].values[c]))))
        d = pd.DataFrame(rows, columns=["session", "symbol", "e_60", "n_ctrl"])
        return (d, pairs) if keep_pairs else d

    mine, pairs = run_match(keep_pairs=True)
    # reproduction of the builder's control sets
    bc = ct[(ct["variant"] == "P") & (ct["delay"] == 0)].groupby("event_id")["symbol"].apply(lambda s: tuple(sorted(s)))
    same = sum(1 for s, y, c in pairs if bc.get(f"{s}_{y}") == c)
    res["matcher_check"] = {"my_events": int(len(mine)), "builder_events": int(len(P)), "identical_control_sets": int(same),
                            "mine": cell(mine, "e_60")}

    strict = {}

    def x_tight(g, i, c):
        return np.ones(len(c), bool)
    strict["S-A |X| ratio 0.9-1.11"] = cell(run_match(extra_fn=x_tight, lo=0.9, hi=1.0 / 0.9), "e_60")

    def liq(g, i, c):
        return (np.abs(g["ldv"].values[c] - g["ldv"].values[i]) <= math.log(2.0)) & \
               (np.abs(np.log(g["atr_pct"].values[c] / g["atr_pct"].values[i])) <= math.log(1.25))
    strict["S-B + dollar volume within 2x, ATR% within 1.25x"] = cell(run_match(extra_fn=liq, lo=0.9, hi=1.0 / 0.9), "e_60")

    def liq_turn(g, i, c):
        return liq(g, i, c) & (np.abs(g["lturn"].values[c] - g["lturn"].values[i]) <= math.log(2.0)) & \
               (np.abs(g["daymove"].values[c] - g["daymove"].values[i]) <= 0.02)
    strict["S-C + turnover within 2x, day move so far within 2 pts"] = cell(run_match(extra_fn=liq_turn, lo=0.9, hi=1.0 / 0.9), "e_60")

    def fresh(g, i, c):
        return liq(g, i, c) & (np.abs(g["fresh_share"].clip(-2, 2).values[c] - np.clip(g["fresh_share"].values[i], -2, 2)) <= 0.25)
    strict["S-D S-B + share of move in last 10 min within 0.25"] = cell(run_match(extra_fn=fresh, lo=0.9, hi=1.0 / 0.9), "e_60")
    def liq_px(g, i, c):
        return liq(g, i, c) & (np.abs(np.log(g["p_dec"].values[c] / g["p_dec"].values[i])) <= math.log(1.5))
    strict["S-E S-B + share price within 1.5x"] = cell(run_match(extra_fn=liq_px, lo=0.9, hi=1.0 / 0.9), "e_60")
    strict["L-A looser (ratio 0.5-2.0, same terciles)"] = cell(run_match(lo=0.5, hi=2.0), "e_60")
    res["strict_rematch"] = strict
    for k in strict:
        cfg("re-match " + k)

    # fixed-effect regression: all P0-size events and all eligible no-news rows with |X| >= 0.10 in the same window
    big = pd.concat([g[g["absX"] >= 0.10] for g in wins], ignore_index=True)
    big["w"] = big["session"] + "_" + big["m_s"].astype(str) + "_" + big["m_d"].astype(str) + "_" + big["sgn"].astype(str)
    Xf = pd.DataFrame({"news": big["is_ev"].astype(float), "absX": big["absX"], "ldv": big["ldv"], "atr": big["atr_pct"],
                       "lturn": big["lturn"], "fresh": big["fresh_share"].clip(-2, 2).fillna(0), "day": big["daymove"],
                       "lpx": np.log(big["p_dec"])})
    Xd = Xf - Xf.groupby(big["w"]).transform("mean")
    yd = big["adj_atr_60"] - big.groupby("w")["adj_atr_60"].transform("mean")
    res["fe_regression"] = ols_cluster(yd.values, Xd, big["session"].values, const=False)
    res["fe_regression"]["rows"] = int(len(big))
    res["fe_regression"]["events"] = int(big["is_ev"].sum())
    Xd1 = Xd[["news"]]
    res["fe_regression_news_only"] = ols_cluster(yd.values, Xd1, big["session"].values, const=False)
    cfg("FE regression news flag + covariates (window x sign FE)")
    cfg("FE regression news flag only")

    # ---- 7. shuffled-label null: permute the news flag within session x window among |X| >= 0.10 units
    rng = np.random.default_rng(20261228)
    obs = cell(mine, "e_60")
    perm_full = []
    elig_units = [np.flatnonzero((g["absX"].values >= 0.10)) for g in wins]
    n_ev = [int(g["is_ev"].sum()) for g in wins]
    for s in range(a.seeds):
        flags = []
        for g, u, k in zip(wins, elig_units, n_ev):
            f = np.zeros(len(g), bool)
            f[rng.choice(u, size=k, replace=False)] = True
            flags.append(f)
        c = cell(run_match(flags=flags), "e_60")
        perm_full.append((c["day_mean"], c["day_t"], c["n"], c["avg"]))
    pf = np.array(perm_full)
    res["shuffle_matched"] = {"seeds": int(a.seeds), "obs_day_mean": obs["day_mean"], "obs_day_t": obs["day_t"],
                              "null_day_mean_mean": float(pf[:, 0].mean()), "null_day_mean_sd": float(pf[:, 0].std(ddof=1)),
                              "null_day_t_mean": float(pf[:, 1].mean()), "null_day_t_sd": float(pf[:, 1].std(ddof=1)),
                              "null_day_t_q05_q95": [float(np.quantile(pf[:, 1], 0.05)), float(np.quantile(pf[:, 1], 0.95))],
                              "null_day_mean_q05_q95": [float(np.quantile(pf[:, 0], 0.05)), float(np.quantile(pf[:, 0], 0.95))],
                              "p_one_sided_ge": float((1 + (pf[:, 0] >= obs["day_mean"]).sum()) / (a.seeds + 1)),
                              "p_two_sided": float((1 + (np.abs(pf[:, 0] - pf[:, 0].mean()) >= abs(obs["day_mean"] - pf[:, 0].mean())).sum()) / (a.seeds + 1)),
                              "null_n_mean": float(pf[:, 2].mean())}
    cfg(f"shuffled-label null, PREREG re-match, {a.seeds} seeds (one test)")

    # fast version, many seeds: FE statistic (event mean minus same-window same-sign no-news mean), 2000 seeds
    b2 = big[["session", "w", "is_ev", "adj_atr_60"]].copy()
    b2["wid"] = b2["session"] + "_" + b2["w"].str.split("_").str[1] + "_" + b2["w"].str.split("_").str[2]

    def fe_stat(flag):
        t = b2.assign(f=flag)
        g = t.groupby(["w", "f"])["adj_atr_60"].agg(["sum", "count"]).unstack("f")
        ok = (g[("count", True)] > 0) & (g[("count", False)] > 0)
        g = g[ok]
        diff = g[("sum", True)] / g[("count", True)] - g[("sum", False)] / g[("count", False)]
        wgt = g[("count", True)]
        ses = pd.Series(diff.index.str[:10], index=diff.index)
        num = (diff * wgt).groupby(ses).sum()
        den = wgt.groupby(ses).sum()
        dmn = (num / den).values
        return float(dmn.mean()), tstat(dmn)

    obs_fe = fe_stat(b2["is_ev"].values)
    wid_codes = b2.groupby("wid").indices
    nev_w = {k: int(b2["is_ev"].values[v].sum()) for k, v in wid_codes.items()}
    nullfe = []
    for s in range(a.fast_seeds):
        f = np.zeros(len(b2), bool)
        for k, v in wid_codes.items():
            if nev_w[k]:
                f[rng.choice(v, size=nev_w[k], replace=False)] = True
        nullfe.append(fe_stat(f))
    nf = np.array(nullfe)
    res["shuffle_fe"] = {"seeds": int(a.fast_seeds), "obs_day_mean": obs_fe[0], "obs_day_t": obs_fe[1],
                         "null_mean": float(nf[:, 0].mean()), "null_sd": float(nf[:, 0].std(ddof=1)),
                         "null_t_sd": float(nf[:, 1].std(ddof=1)),
                         "null_q025_q975": [float(np.quantile(nf[:, 0], 0.025)), float(np.quantile(nf[:, 0], 0.975))],
                         "p_one_sided_ge": float((1 + (nf[:, 0] >= obs_fe[0]).sum()) / (a.fast_seeds + 1)),
                         "p_two_sided": float((1 + (np.abs(nf[:, 0] - nf[:, 0].mean()) >= abs(obs_fe[0] - nf[:, 0].mean())).sum()) / (a.fast_seeds + 1))}
    cfg(f"shuffled-label null, same-window same-sign mean difference, {a.fast_seeds} seeds (one test)")

    # ---- 6. MDE / interval, in ATR, bp, R
    dmb = P.groupby("session")["e_bp"].mean()
    res["interval"] = {"atr": ci_t(dm.values), "bp": ci_t(dmb.values),
                       "cost_strict_atr": float(P["cost_strict_atr"].mean()), "cost_lr8_atr": float(P["cost_lr8_bp"].mean() / P["cost_strict_bp"].mean() * P["cost_strict_atr"].mean()),
                       "placebo": placebo(ct)}
    # raw event carry interval (the tradable number)
    res["interval"]["raw_bp"] = ci_t(P.groupby("session")["raw_bp"].mean().values)
    res["interval"]["t1_gross_R"] = ci_t(P.groupby("session")["t1_gross_R_60"].mean().values)
    res["interval"]["t1_net_R"] = ci_t(P.groupby("session")["t1_R_60"].mean().values)
    # sub-cell intervals
    sub = {}
    for nm, m in (("HARD>=0.10", cls_mask(P, "HARD")), ("ANALYST>=0.10", cls_mask(P, "ANALYST")),
                  ("ALL>=0.20", P["absX"].values >= 0.20), ("HARD>=0.20", cls_mask(P, "HARD") & (P["absX"].values >= 0.20))):
        sub[nm] = ci_t(P[m].groupby("session")["e_60"].mean().values)
        sub[nm]["n"] = int(m.sum())
    res["interval"]["subcells_60"] = sub

    # ---- break "no lift": stale stamps -> events whose move was made AFTER the stamp
    brk = {}
    R_share = (P["R"] / P["X"])
    brk["post_stamp_share>=0.5"] = cell(P[R_share >= 0.5], "e_60")
    cfg("break: post-stamp share of X >= 0.5")
    brk["post_stamp |R|>=0.05 same sign"] = cell(P[(P["R"] * P["side"] >= 0.05)], "e_60")
    cfg("break: post-stamp reaction >= 0.05 ATR in the direction of X")
    # dose-response: slope of e_60 on post-stamp share (clipped), clustered by session
    zz = pd.DataFrame({"post_share": R_share.clip(-1, 2).fillna(0) - R_share.clip(-1, 2).fillna(0).mean(),
                       "absX": P["absX"] - P["absX"].mean()})
    brk["slope_regression"] = ols_cluster(P["e_60"].values, zz, P["session"].values)
    cfg("break: slope of excess on post-stamp share and |X|")
    # non-14:00 batches, hard news only (smaller batch = less stale?)
    brk["HARD not 14:00 batch"] = cell(P[cls_mask(P, "HARD") & (P["m_s"] < 270)], "e_60")
    cfg("break: HARD, not the 14:00 batch")
    res["break_no_lift"] = brk

    # D16 and D13 / D14 quick recompute
    res["D16"] = cell(excess_table(ev, ct, delay=5), "e_60")
    res["D14"] = cell(excess_table(ev, ct, variant="D14"), "e_60")
    res["D13"] = cell(excess_table(ev, ct, lo=0.0, hi=0.10), "e_60")
    res["S4"] = cell(excess_table(ev, ct, variant="S4"), "e_60")
    for k in ("D16", "D14", "D13", "S4 controls"):
        cfg("recompute " + k)

    res["p0_day_means"] = {k: float(v) for k, v in dm.items()}
    res["configs"] = {"n": len(CONFIGS), "list": CONFIGS}
    json.dump(res, open(os.path.join(a.out, "dev_results.json"), "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in res.items() if k not in ("p0_day_means", "configs")}, indent=1, default=float))
    print("CONFIGS", len(CONFIGS))


def ols_cluster(y, X: pd.DataFrame, g, const: bool = True) -> dict:
    Xm = X.values.astype(float)
    names = list(X.columns)
    if const:
        Xm = np.column_stack([np.ones(len(Xm)), Xm])
        names = ["const"] + names
    y = np.asarray(y, float)
    XtXi = np.linalg.pinv(Xm.T @ Xm)
    b = XtXi @ Xm.T @ y
    u = y - Xm @ b
    sc = pd.DataFrame(Xm * u[:, None]).groupby(np.asarray(g)).sum().values
    G = sc.shape[0]
    V = XtXi @ (sc.T @ sc) @ XtXi * G / (G - 1)
    se = np.sqrt(np.diag(V))
    return {n: {"b": float(bb), "se": float(s), "t": float(bb / s) if s > 0 else 0.0} for n, bb, s in zip(names, b, se)}


def placebo(ct: pd.DataFrame) -> dict:
    """Control rank 1 minus the mean of the event's other controls (P, delay 0)."""
    c = ct[(ct["variant"] == "P") & (ct["delay"] == 0)]
    a1 = c[c["ctrl_rank"] == c.groupby("event_id")["ctrl_rank"].transform("min")].set_index("event_id")
    rest = c[c["ctrl_rank"] != c.groupby("event_id")["ctrl_rank"].transform("min")].groupby("event_id")["adj_atr_60"].mean()
    d = a1.join(rest.rename("rest"), how="inner")
    d = d[d["event_absX"] >= 0.10]
    d["pl"] = d["adj_atr_60"] - d["rest"]
    out = cell(d, "pl")
    out["mde80_93"] = 2.49 * out["sd_day"] / math.sqrt(out["sessions"])
    return out


# ----------------------------------------------------------------------------------------------- WHO lead (analyst B)
def run_who(a) -> None:
    """Analyst B's exploratory 'same-time movers' lead, re-tested on DEV with my own matcher and a shuffled null."""
    res: dict = {}
    ev, ct = load(a.scratch, "dev")
    cols = ["session", "symbol", "m_s", "m_d", "absX", "X", "elig_ctrl", "in_cat", "dv_terc", "atr_terc", "dv_med20",
            "atr_pct", "turnover", "p_dec", "fwd90_up_atr", "fwd90_dn_atr", "n_tag_day"]
    po = pd.read_parquet(os.path.join(a.scratch, "pool_dev.parquet"), columns=cols)
    wk = ["session", "m_s", "m_d"]
    pw = po[po["in_cat"] & np.isfinite(po["fwd90_up_atr"]) & np.isfinite(po["fwd90_dn_atr"])]
    th = pw.groupby(wk).agg(tu=("fwd90_up_atr", lambda s: s.nlargest(25).iloc[-1]),
                            td=("fwd90_dn_atr", lambda s: s.nlargest(25).iloc[-1]))
    po = po.merge(th, left_on=wk, right_index=True, how="left")
    po["lab"] = ((po["fwd90_up_atr"] >= po["tu"]) | (po["fwd90_dn_atr"] >= po["td"])).astype(float)
    e0 = ev[(ev["delay"] == 0) & (~ev["is_earn"]) & ev["in_cat"]][["session", "symbol", "m_s", "m_d", "event_id"]]
    po = po.merge(e0, on=["session", "symbol", "m_s", "m_d"], how="left")
    po["is_ev"] = po["event_id"].notna()
    po = po[(po["is_ev"] | po["elig_ctrl"]) & po["absX"].notna() & po["fwd90_up_atr"].notna() & (po["absX"] > 0)].reset_index(drop=True)
    po["sgn"] = np.sign(po["X"]).astype(int)
    po["ldv"], po["lturn"], po["lpx"] = np.log(po["dv_med20"]), np.log(po["turnover"].clip(lower=1e-6)), np.log(po["p_dec"])
    wins = [g for _, g in po.groupby(wk, sort=True) if g["is_ev"].any()]
    res["events"] = int(po["is_ev"].sum())

    def run(flags=None, cat_only=False, liq=False, lo_abs=0.0, hi_abs=9e9):
        rows = []
        for wi, g in enumerate(wins):
            is_ev = g["is_ev"].values if flags is None else flags[wi]
            elig = g["in_cat"].values if cat_only else np.ones(len(g), bool)
            absx, y = g["absX"].values, g["lab"].values
            ex = None
            if liq:
                ldv, la, lt = g["ldv"].values, np.log(g["atr_pct"].values), g["lturn"].values
                ex = lambda i, c: (np.abs(ldv[c] - ldv[i]) <= math.log(2)) & (np.abs(la[c] - la[i]) <= math.log(1.25)) & (np.abs(lt[c] - lt[i]) <= math.log(2))
            for i, c in match_window(absx, g["sgn"].values, g["dv_terc"].values, g["atr_terc"].values,
                                     g["symbol"].values, is_ev, elig, extra=ex):
                if len(c) and lo_abs <= absx[i] < hi_abs:
                    rows.append((g["session"].iat[0], g["symbol"].iat[i], y[i] - y[c].mean(), y[i], y[c].mean()))
        return pd.DataFrame(rows, columns=["session", "symbol", "d", "ev", "ct"])

    def summ(d):
        c = cell(d, "d")
        c.update(ev_rate=float(d["ev"].mean()), ct_rate=float(d["ct"].mean()))
        c.update({k: v for k, v in clusters(d, "d").items() if k.startswith("t_")})
        return c
    base = run()
    res["all_events_vs_P"] = summ(base)
    res["all_events_vs_P_controls_in_catalogue_universe"] = summ(run(cat_only=True))
    res["all_events_strict_liquidity_turnover"] = summ(run(cat_only=True, liq=True))
    res["absX>=0.10_vs_P"] = summ(run(lo_abs=0.10))
    res["absX<0.10_vs_P"] = summ(run(hi_abs=0.10))
    # fixed-effect regression of the label on the news flag and covariates
    big = pd.concat([g[g["in_cat"]] for g in wins], ignore_index=True)
    big["w"] = big["session"] + "_" + big["m_s"].astype(str) + "_" + big["m_d"].astype(str)
    Xf = pd.DataFrame({"news": big["is_ev"].astype(float), "absX": big["absX"].clip(upper=2), "ldv": big["ldv"],
                       "latr": np.log(big["atr_pct"]), "lturn": big["lturn"], "lpx": big["lpx"]})
    Xd = Xf - Xf.groupby(big["w"]).transform("mean")
    yd = big["lab"] - big.groupby("w")["lab"].transform("mean")
    res["fe_regression"] = ols_cluster(yd.values, Xd, big["session"].values, const=False)
    res["fe_regression_news_only"] = ols_cluster(yd.values, Xd[["news"]], big["session"].values, const=False)
    res["fe_rows"] = int(len(big))
    # shuffled-label null (flag permuted among catalogue-universe units of the window)
    rng = np.random.default_rng(1228)
    units = [np.flatnonzero(g["in_cat"].values) for g in wins]
    nev = [int(g["is_ev"].sum()) for g in wins]
    null = []
    for s in range(a.seeds):
        flags = []
        for g, u, k in zip(wins, units, nev):
            f = np.zeros(len(g), bool)
            f[rng.choice(u, size=k, replace=False)] = True
            flags.append(f)
        c = cell(run(flags=flags), "d")
        null.append((c["day_mean"], c["day_t"]))
    nl = np.array(null)
    o = res["all_events_vs_P"]
    res["shuffle"] = {"seeds": a.seeds, "obs_day_mean": o["day_mean"], "obs_day_t": o["day_t"],
                      "null_mean": float(nl[:, 0].mean()), "null_sd": float(nl[:, 0].std(ddof=1)),
                      "null_max": float(nl[:, 0].max()), "null_t_mean": float(nl[:, 1].mean()), "null_t_sd": float(nl[:, 1].std(ddof=1)),
                      "null_t_max": float(nl[:, 1].max()),
                      "z_vs_null": float((o["day_mean"] - nl[:, 0].mean()) / nl[:, 0].std(ddof=1)),
                      "p_one_sided": float((1 + (nl[:, 0] >= o["day_mean"]).sum()) / (a.seeds + 1))}
    res["configs"] = 8
    json.dump(res, open(os.path.join(a.out, "who_results.json"), "w"), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float))


# ----------------------------------------------------------------------------------------------- HOLDOUT (frozen P0 only)
def run_holdout(a) -> None:
    os.makedirs(a.out, exist_ok=True)
    ev, ct = load(a.scratch, "holdout")
    P = excess_table(ev, ct)                       # delay 0, not is_earn, absX >= 0.10, >= 1 P control: FROZEN section 1
    res = {"sessions": [ev["session"].min(), ev["session"].max(), int(ev["session"].nunique())],
           "symbols": int(P["symbol"].nunique()),
           "excess_atr": cell(P, "e_60"), "excess_bp": cell(P, "e_bp"), "event_adj": cell(P, "adj_atr_60"),
           "ctrl_adj": cell(P, "c_adj_atr_60"), "raw_bp": cell(P, "raw_bp"), "net_lr8_bp": cell(P, "net_lr8_bp"),
           "net_strict_bp": cell(P, "net_strict_bp"), "t1_net": cell(P, "t1_R_60"), "t1_gross": cell(P, "t1_gross_R_60"),
           "t1_ctrl_net": cell(P, "c_t1_R_60"), "t1_excess": cell(P, "e_t1"),
           "cost_strict_bp_mean": float(P["cost_strict_bp"].mean()), "cost_strict_R_mean": float(P["cost_strict_R"].mean()),
           "cluster": clusters(P, "e_60")}
    allp0 = ev[(ev["delay"] == 0) & (~ev["is_earn"]) & (ev["absX"] >= 0.10)]
    res["unmatched_share"] = 1 - len(P) / len(allp0)
    dm = P.groupby("session")["e_60"].mean()
    res["ci_t"] = ci_t(dm.values)
    res["boot"] = boot_ci(dm.values)
    res["D16"] = cell(excess_table(ev, ct, delay=5), "e_60")     # PREREG condition 5, frozen
    res["day_means"] = {k: float(v) for k, v in dm.items()}
    dev = json.load(open(os.path.join(a.out, "dev_results.json")))
    d = np.array(list(dev["p0_day_means"].values()))
    h = dm.values
    se = math.sqrt(d.var(ddof=1) / len(d) + h.var(ddof=1) / len(h))
    allm = np.concatenate([d, h])
    res["dev_vs_holdout"] = {"dev_mean": float(d.mean()), "hold_mean": float(h.mean()), "diff": float(h.mean() - d.mean()),
                             "welch_t": float((h.mean() - d.mean()) / se), "sd_dev": float(d.std(ddof=1)),
                             "sd_hold": float(h.std(ddof=1)), "combined": ci_t(allm), "combined_t": tstat(allm),
                             "combined_sessions": int(len(allm))}
    json.dump(res, open(os.path.join(a.out, "holdout_recheck.json"), "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in res.items() if k != "day_means"}, indent=1, default=float))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["dev", "holdout", "who"])
    ap.add_argument("--scratch", default="/home/user/kh02-scratch")
    ap.add_argument("--out", required=True)
    ap.add_argument("--seeds", type=int, default=40)
    ap.add_argument("--fast-seeds", type=int, default=1000)
    a = ap.parse_args()
    {"dev": run_dev, "holdout": run_holdout, "who": run_who}[a.stage](a)
