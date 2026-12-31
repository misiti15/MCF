"""KQ-05 dealer gamma - adversarial skeptic 1 (data and look-ahead lens).

Educational only - not financial advice.

Usage (PYTHONPATH=/home/user/MCF so mcf.costs is importable, read-only):
    python3 code/skeptic_1.py checks   # everything computed from the files on disk -> results/skeptic_1.json
    python3 code/skeptic_1.py probe    # 4 GET requests (OI stamp of live contracts, SPY cash dividends); nothing
                                       # dated 2024-11-01..2025-02-28 is requested; keys never printed or written

Every cut that is not in PREREG.md is POST HOC and is numbered P1.. in the output (counted in SKEPTIC_1.md).
Written independently of analyst_*.py / replicate.py (own OLS, own Newey-West, own trade loop).
"""
from __future__ import annotations

import datetime as dt
import gzip
import json
import math
import os
import re
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

RUN = Path(__file__).resolve().parents[1]
DATA, RES = RUN / "data", RUN / "results"
LOCK_A, LOCK_B = "2024-11-01", "2025-02-28"
ET = ZoneInfo("America/New_York")
OUT: dict = {}


# ------------------------------------------------------------------------------------------------ small statistics
def nw_ols(X, y, lag=5):
    X, y = np.asarray(X, float), np.asarray(y, float)
    n = len(y)
    xi = np.linalg.inv(X.T @ X)
    b = xi @ X.T @ y
    e = y - X @ b
    u = X * e[:, None]
    s = u.T @ u
    for l in range(1, lag + 1):
        g = u[l:].T @ u[:-l]
        s += (1 - l / (lag + 1)) * (g + g.T)
    se = np.sqrt(np.diag(xi @ s @ xi))
    return b, b / se


def six(x):
    x = np.asarray(x, float)
    s = np.sort(x)
    tot = x.sum()
    return {"n": len(x), "avg": float(x.mean()), "avg_wo_best": float(s[:-1].mean()),
            "best_share": float(s[-1] / tot) if tot > 0 else None,
            "day_t": float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))), "avg_wo_top2": float(s[:-2].mean())}


def r(v, k=4):
    return None if v is None or (isinstance(v, float) and not np.isfinite(v)) else round(float(v), k)


# ------------------------------------------------------------------------------------------------------- loading
def load_all():
    sig = pd.read_csv(DATA / "signal.csv", dtype={"session": str})
    facts = pd.read_csv(DATA / "facts.csv", dtype={"session": str, "prior_session": str})
    oi = pd.read_csv(DATA / "oi.csv.gz", dtype={"session": str, "open_interest_date": str})
    bars = pd.read_csv(DATA / "spy_1min.csv.gz", dtype={"session": str, "minute": str})
    return sig, facts, oi, bars


# ------------------------------------------------------------------------------------------- S1 locked block scan
def s1_locked(sig, facts, oi, bars):
    pat = re.compile(r"20(24-1[12]|25-0[12])-\d\d")
    hits = {}
    for f in sorted(list(DATA.glob("*")) + list(RES.glob("*")) + list((RUN / "code").glob("*.py")) + list(RUN.glob("*.md"))):
        if f.is_dir():
            continue
        txt = gzip.open(f, "rt").read() if f.suffix == ".gz" else f.read_text(errors="replace")
        found = sorted(set(m.group(0) for m in pat.finditer(txt)))
        if found:
            hits[str(f.relative_to(RUN))] = found
    inb = lambda s: s.astype(str).between(LOCK_A, LOCK_B)
    OUT["S1_locked"] = {
        "date_strings_in_locked_block_by_file": hits,
        "bar_rows_in_block": int(inb(bars.session).sum()),
        "oi_sessions_in_block": int(inb(oi.session).sum()),
        "oi_stamp_in_block": int(inb(oi.open_interest_date.fillna("")).sum()),
        "oi_rows_LOCKED_marker": int((oi.open_interest_date == "LOCKED").sum()),
        "oi_LOCKED_rows_with_value": int(((oi.open_interest_date == "LOCKED") & oi.open_interest.notna()).sum()),
        "facts_sessions_in_block": int(inb(facts.session).sum()),
        "facts_prior_session_in_block": int(inb(facts.prior_session.fillna("")).sum()),
        "first_session_after_block": facts.session[facts.session > LOCK_B].min(),
        "first_rv20_after_block": facts.session[(facts.session > LOCK_B) & facts.rv20_ann.notna()].min(),
        "valid_sessions_2025_03": int(((sig.valid == 1) & sig.session.str.startswith("2025-03")).sum()),
    }


# ------------------------------------------------------------------------ S2 bar label, DST, half days, price point
def s2_bars(sig, facts, bars):
    piv_v = bars.pivot(index="session", columns="minute", values="v")
    cnt = bars.groupby("session").size()
    f = facts.set_index("session")
    dst_days = ["2024-03-08", "2024-03-11", "2025-03-07", "2025-03-10", "2025-10-31", "2025-11-03", "2026-03-06",
                "2026-03-09", "2026-10-30", "2026-11-02"]
    c0949 = bars[bars.minute == "09:49"].set_index("session").c
    o0950 = bars[bars.minute == "09:50"].set_index("session").o
    c1559 = bars[bars.minute == "15:59"].set_index("session").c
    o1600 = bars[bars.minute == "16:00"].set_index("session")
    gap_bp = (o0950 / c0949 - 1).abs() * 1e4
    full = f.index[f.is_half_day == 0]
    OUT["S2_bars"] = {
        "median_volume_by_bar_start": {m: float(piv_v[m].median()) for m in ("09:30", "09:31", "09:49", "09:50",
                                                                            "15:58", "15:59", "16:00")},
        "share_sessions_0930_volume_gt_0931": float((piv_v["09:30"] > piv_v["09:31"]).mean()),
        "share_full_sessions_1600_volume_gt_1559": float((piv_v.loc[full, "16:00"] > piv_v.loc[full, "15:59"]).mean()),
        "max_abs_open_official_minus_open_0930": float((f.open_official - f.open_0930).abs().max()),
        "bar_counts": {str(k): int(v) for k, v in cnt.value_counts().items()},
        "bar_counts_around_dst": {d: int(cnt.get(d, 0)) for d in dst_days},
        "minutes_min_max": [bars.minute.min(), bars.minute.max()],
        "px_0950_equals_close_0949_all": bool(np.allclose(f.px_0950, c0949.reindex(f.index))),
        "open_0950_bar_equals_open_0950_all": bool(np.allclose(f.open_0950_bar, o0950.reindex(f.index))),
        "gap_close0949_to_open0950_bp": {"median": float(gap_bp.median()), "p99": float(gap_bp.quantile(.99)),
                                         "max": float(gap_bp.max())},
        "close_1559_vs_official_close_next_prior_close_bp": None,
        "half_days_in_valid": int(((sig.valid == 1) & (sig.is_half_day == 1)).sum()),
        "valid_by_block": sig[sig.valid == 1].groupby("block").size().to_dict(),
    }
    # the official close (next session's prior_close) vs the 15:59 bar close and vs the 16:00 bar open
    nxt = f.prior_close.shift(-1)
    same_part = pd.Series(f.prior_session.shift(-1).values == f.index.values, index=f.index)
    d1 = ((c1559.reindex(f.index) / nxt - 1).abs() * 1e4)[same_part & (f.is_half_day == 0)]
    OUT["S2_bars"]["close_1559_vs_official_close_next_prior_close_bp"] = {
        "median": float(d1.median()), "p95": float(d1.quantile(.95)), "max": float(d1.max())}
    # strikes versus prices: is the 09:50 price inside the listed strikes, and how far is the OI centre?
    OUT["S2_bars"]["px_0950_range"] = [float(f.px_0950.min()), float(f.px_0950.max())]


# ------------------------------------------------------------------------------- S3 independent rebuild of the NGR
def s3_signal(sig, facts, oi):
    f = facts.set_index("session")
    o = oi.copy()
    o["open_interest"] = pd.to_numeric(o.open_interest, errors="coerce").fillna(0.0)
    mx, n, flips = 0.0, 0, 0
    strike_ok = []
    for s, g in o[o.open_interest > 0].groupby("session"):
        row = sig[sig.session == s].iloc[0]
        if row.valid != 1:
            continue
        S, sg = float(f.px_0950[s]), max(float(f.rv20_ann[s]), 0.08)
        T = 370 / 390 / 252
        v = sg * math.sqrt(T)
        d1 = (np.log(S / g.strike.values) + 0.5 * sg * sg * T) / v
        gam = np.exp(-0.5 * d1 ** 2) / math.sqrt(2 * math.pi) / (S * v) * g.open_interest.values
        c, p = gam[(g.type == "call").values].sum(), gam[(g.type == "put").values].sum()
        ngr = (c - p) / (c + p)
        mx = max(mx, abs(ngr - row.ngr))
        flips += int(np.sign(ngr) != np.sign(row.ngr))
        n += 1
        strike_ok.append(g.strike.min() < S < g.strike.max())
    OUT["S3_signal_rebuild"] = {"sessions": n, "max_abs_diff_ngr": mx, "sign_flips": flips,
                                "px_0950_inside_strike_range_all": bool(all(strike_ok))}


# ---------------------------------------------------------- S4 POST HOC P1/P2: is the "same day" stamp end-of-day OI?
def s4_stamp(sig, facts, oi, bars):
    f = facts.set_index("session")
    pcl = bars[bars.minute == "15:59"].set_index("session").c
    o0950 = bars[bars.minute == "09:50"].set_index("session").o
    o = oi.copy()
    o["open_interest"] = pd.to_numeric(o.open_interest, errors="coerce").fillna(0.0)
    o = o[o.open_interest > 0]
    rows = []
    for s, g in o.groupby("session"):
        srow = sig[sig.session == s].iloc[0]
        if srow.valid != 1:
            continue
        pc = float(f.prior_close[s])
        near = g[(g.strike >= pc * 0.97) & (g.strike <= pc * 1.03)]      # band fixed on the PRIOR close
        cen = float((near.strike * near.open_interest).sum() / near.open_interest.sum())
        tot = near.groupby("strike").open_interest.sum()
        rows.append({"session": s, "era": srow.oi_date_convention, "block": srow.block,
                     "cen_bp": 1e4 * (cen / pc - 1), "peak_bp": 1e4 * (float(tot.idxmax()) / pc - 1),
                     "day_bp": 1e4 * math.log(float(pcl[s]) / pc),
                     "morn_bp": 1e4 * math.log(float(f.px_0950[s]) / pc),
                     "post_bp": 1e4 * math.log(float(pcl[s]) / float(o0950[s])),
                     "oi_total": float(g.open_interest.sum()), "weekday": srow.weekday,
                     "prev_bp": (1e4 * math.log(pc / float(f.prior_close[f.prior_session[s]]))
                                 if f.prior_session[s] in f.index and not pd.isna(f.prior_close[f.prior_session[s]])
                                 else np.nan),
                     "ngr": srow.ngr, "alt1": srow.alt1_ngr_prior_close})
    d = pd.DataFrame(rows).sort_values("session").reset_index(drop=True)
    res = {}
    for era, g in d.groupby("era"):
        one = np.ones(len(g))
        e = {"n": int(len(g)), "first": g.session.min(), "last": g.session.max(),
             "median_total_oi_mon_thu": float(g.oi_total[g.weekday != "Fri"].median())}
        for ycol in ("cen_bp", "peak_bp"):
            for xcol in ("day_bp", "post_bp", "morn_bp"):
                b, t = nw_ols(np.column_stack([one, g[xcol]]), g[ycol])
                e[f"slope_{ycol}_on_{xcol}"] = [r(b[1]), r(t[1], 2)]
        # positive control: the centroid is measured from the D-1 close, so it must LAG the D-1 move (negative
        # slope). This shows the measure reacts to price moves that the OI count has really seen.
        gg = g.dropna(subset=["prev_bp"])
        b, t = nw_ols(np.column_stack([np.ones(len(gg)), gg.prev_bp]), gg.cen_bp)
        e["CONTROL_slope_cen_bp_on_prior_day_move_bp"] = [r(b[1]), r(t[1], 2), int(len(gg))]
        b, t = nw_ols(np.column_stack([np.ones(len(gg)), gg.prev_bp, gg.day_bp]), gg.cen_bp)
        e["slope_cen_bp_on_day_bp_given_prior_day"] = [r(b[2]), r(t[2], 2)]
        # OI level: does the count grow with the size of D's own move (it would if D's trading were inside it)?
        wd = pd.get_dummies(gg.weekday).astype(float).values
        b, t = nw_ols(np.column_stack([wd, gg.day_bp.abs() / 100, gg.prev_bp.abs() / 100]), np.log(gg.oi_total))
        e["log_total_oi_per_100bp_abs_move_D"] = [r(b[-2]), r(t[-2], 2)]
        e["log_total_oi_per_100bp_abs_move_Dminus1"] = [r(b[-1]), r(t[-1], 2)]
        # P2: the signal itself against what happens AFTER the decision
        for scol in ("ngr", "alt1"):
            e[f"spearman_{scol}_vs_post_bp"] = r(g[scol].rank().corr(g.post_bp.rank()), 3)
            e[f"spearman_{scol}_vs_abs_post_bp"] = r(g[scol].rank().corr(g.post_bp.abs().rank()), 3)
        res[era] = e
    # same test on the D-1 era restricted to DEV (same block as the "same day" era) and to HOLDOUT
    for lab, g in (("D-1 era, DEV only", d[(d.era == "prior session (D-1)") & (d.block == "DEV")]),
                   ("D-1 era, HOLDOUT", d[(d.era == "prior session (D-1)") & (d.block == "HOLDOUT")])):
        b, t = nw_ols(np.column_stack([np.ones(len(g)), g.day_bp]), g.cen_bp)
        res[lab] = {"n": int(len(g)), "slope_cen_bp_on_day_bp": [r(b[1]), r(t[1], 2)]}
    OUT["S4_stamp_lookahead_POSTHOC_P1_P2"] = res


# ------------------------------------------------------------------------------- S5 independent trade engine + LR8
def s5_trades(sig, bars):
    import yaml
    from mcf.costs import lot_costs
    model = yaml.safe_load(open("/home/user/MCF/config/default.yaml"))["costs"]["live_model"]
    v = sig[sig.valid == 1].sort_values("session")
    by = {s: g.set_index("minute") for s, g in bars[bars.session.isin(set(v.session))].groupby("session")}

    def trade(g, side, t_in, t_out, h, sigma, ses):
        entry = float(g.at[t_in, "o"])
        dist = entry * sigma / math.sqrt(252) * math.sqrt(h / 390)
        stop = entry - side * dist
        px, why = float(g.at[t_out, "o"]), "timestop"
        w = g.loc[t_in:t_out].iloc[:-1]
        for o_, h_, l_ in zip(w.o.values, w.h.values, w.l.values):
            if (side > 0 and l_ <= stop) or (side < 0 and h_ >= stop):
                px = float(o_) if (side > 0 and o_ < stop) or (side < 0 and o_ > stop) else stop
                why = "stop"
                break
        lc = lot_costs(side, entry, 100, [(100, px, why)], None, ses, model)
        cost = lc["total"] / 100
        return (side * (px - entry) - cost) / dist, 1e4 * side * (px - entry) / entry, 1e4 * cost / entry, \
            1e4 * dist / entry, why == "stop", lc

    rows, comp = [], None
    for x in v.itertuples(index=False):
        g = by[x.session]
        rod = math.log(float(g.at["15:29", "c"]) / x.prior_close)
        m12 = math.log(float(g.at["11:59", "c"]) / float(g.at["09:50", "o"]))
        a_m = trade(g, int(np.sign(rod)), "15:30", "15:59", 29, x.sigma_used, x.session)
        a_f = trade(g, -int(np.sign(rod)), "15:30", "15:59", 29, x.sigma_used, x.session)
        b_m = trade(g, int(np.sign(m12)), "12:00", "15:55", 235, x.sigma_used, x.session)
        b_f = trade(g, -int(np.sign(m12)), "12:00", "15:55", 235, x.sigma_used, x.session)
        if comp is None and x.block == "HOLDOUT" and x.session >= "2026-04-06" and not a_m[4]:
            comp = {"session": x.session, "side": int(np.sign(rod)), "entry": float(g.at["15:30", "o"]),
                    "components_per_100_shares": {k: r(val, 5) for k, val in a_m[5].items()},
                    "cost_bp": r(a_m[2], 3), "stop_distance_bp": r(a_m[3], 2)}
        rows.append({"session": x.session, "block": x.block, "regime": x.ngr_regime, "A_mom": a_m[0], "A_fade": a_f[0],
                     "B_mom": b_m[0], "B_fade": b_f[0], "A_mom_bp": a_m[1], "A_cost_bp": a_m[2], "A_dist_bp": a_m[3],
                     "B_cost_bp": b_m[2], "B_dist_bp": b_m[3], "A_mom_stop": a_m[4], "B_mom_stop": b_m[4],
                     "A_fade_bp": a_f[1], "A_fade_cost_bp": a_f[2]})
    t = pd.DataFrame(rows)
    cfgs = {"A9": ("A_mom", None), "A10": ("A_mom", "low"), "A11": ("A_mom", "high"), "A12": ("A_fade", "high"),
            "B7": ("B_mom", None), "B8": ("B_mom", "low"), "B9": ("B_mom", "high"), "B10": ("B_fade", "high")}
    mine = {}
    for blk in ("DEV", "HOLDOUT"):
        d = t[t.block == blk]
        for cid, (col, reg) in cfgs.items():
            x = d[col] if reg is None else d.loc[d.regime == reg, col]
            mine[f"{cid}_{blk}"] = {k: r(val) for k, val in six(x.values).items()}
    # compare with the analysts' json
    theirs = {}
    for blk, fa, fb in (("DEV", "A_dev.json", "B_dev.json"), ("HOLDOUT", "A_holdout.json", "B_holdout.json")):
        for fn in (fa, fb):
            js = json.load(open(RES / fn))

            def walk(o):
                if isinstance(o, dict):
                    cid = o.get("config") or o.get("id")
                    if cid in cfgs and "avg" in o and "n" in o:
                        theirs[f"{cid}_{blk}"] = {"n": o["n"], "avg": r(o["avg"]), "day_t": r(o.get("day_t"))}
                    for k, val in o.items():
                        if isinstance(val, dict) and k in cfgs and "avg" in val:
                            theirs[f"{k}_{blk}"] = {"n": val["n"], "avg": r(val["avg"]), "day_t": r(val.get("day_t"))}
                        walk(val)
                elif isinstance(o, list):
                    for i in o:
                        walk(i)
            walk(js)
    diffs = {k: [mine[k]["avg"], theirs[k]["avg"]] for k in mine if k in theirs
             and (abs(mine[k]["avg"] - theirs[k]["avg"]) > 2e-4 or mine[k]["n"] != theirs[k]["n"])}
    OUT["S5_trades"] = {
        "mine": mine, "matched_rows": int(sum(k in theirs for k in mine)), "rows_that_differ": diffs,
        "cost_bp_A_mean_by_block": t.groupby("block").A_cost_bp.mean().round(3).to_dict(),
        "cost_bp_B_mean_by_block": t.groupby("block").B_cost_bp.mean().round(3).to_dict(),
        "cost_bp_A_time_exit_mean_by_year": t[~t.A_mom_stop].groupby(t.session.str[:4]).A_cost_bp.mean().round(3).to_dict(),
        "stop_distance_bp_median": {"A": r(t.A_dist_bp.median(), 2), "B": r(t.B_dist_bp.median(), 2)},
        "cost_as_share_of_1R_median": {"A": r((t.A_cost_bp / t.A_dist_bp).median(), 3),
                                       "B": r((t.B_cost_bp / t.B_dist_bp).median(), 3)},
        "one_trade_cost_components": comp,
        # P5 post hoc: fade of the day's move in the last half hour on ALL days (mirror of A9), LR8 in
        "P5_POSTHOC_A_fade_all_days": {blk: {k: r(val) for k, val in six(t.loc[t.block == blk, "A_fade"].values).items()}
                                       | {"bp_before_cost": r(t.loc[t.block == blk, "A_fade_bp"].mean(), 2),
                                          "cost_bp": r(t.loc[t.block == blk, "A_fade_cost_bp"].mean(), 2)}
                                       for blk in ("DEV", "HOLDOUT")},
    }
    return t


# -------------------------------------------- S6 POST HOC P3/P4: ex-dividend days in the prior close; primaries redone
def primaries(v, bars, prior_close):
    """A1 b3, B1 b, C1 lift + Clark-West t, on DEV and HOLDOUT, with the given prior close series."""
    by = {s: g.set_index("minute") for s, g in bars[bars.session.isin(set(v.session))].groupby("session")}
    rows = []
    for x in v.itertuples(index=False):
        g = by[x.session]
        pc = float(prior_close[x.session])
        w = g.loc["09:50":"15:59"]
        o50, pcl, p1530 = float(g.at["09:50", "o"]), float(g.at["15:59", "c"]), float(g.at["15:29", "c"])
        p12, p1555 = float(g.at["11:59", "c"]), float(g.at["15:54", "c"])
        rows.append({"session": x.session, "block": x.block, "z": x.ngr_z,
                     "g": math.log(x.px_0950 / pc) / (x.sigma_used / math.sqrt(252)),
                     "rod": 1e4 * math.log(p1530 / pc), "lh": 1e4 * math.log(pcl / p1530),
                     "agree": float(np.sign(math.log(p12 / o50)) == np.sign(math.log(p1555 / p12))),
                     "y": math.log((w.h.max() - w.l.min()) / o50), "lsig": math.log(x.sigma_used)})
    d = pd.DataFrame(rows).sort_values("session").reset_index(drop=True)
    f = pd.read_csv(DATA / "facts.csv", dtype={"session": str}).set_index("session")
    d["r20"] = np.log((f.high_0930_0950 - f.low_0930_0950) / f.px_0950).reindex(d.session).values
    out = {}
    for blk in ("DEV", "HOLDOUT"):
        q = d[d.block == blk]
        one = np.ones(len(q))
        b, t = nw_ols(np.column_stack([one, q.rod, q.z, q.rod * q.z, q.g, q.rod * q.g]), q.lh)
        out[f"A1_{blk}"] = [r(b[3]), r(t[3], 2)]
        b, t = nw_ols(np.column_stack([one, q.z, q.g]), q.agree)
        out[f"B1_{blk}"] = [r(b[1]), r(t[1], 2)]
        b, t = nw_ols(np.column_stack([one, q.r20, q.lsig, q.g, q.g.abs(), q.z]), q.y)
        out[f"C1_coef_{blk}"] = [r(b[5]), r(t[5], 2)]
    X0 = np.column_stack([np.ones(len(d)), d.r20, d.lsig, d.g, d.g.abs()])
    X1 = np.column_stack([X0, d.z])
    y = d.y.values
    f0, f1 = np.full(len(d), np.nan), np.full(len(d), np.nan)
    for i in range(120, len(d)):
        f0[i] = X0[i] @ np.linalg.lstsq(X0[:i], y[:i], rcond=None)[0]
        f1[i] = X1[i] @ np.linalg.lstsq(X1[:i], y[:i], rcond=None)[0]
    for blk in ("DEV", "HOLDOUT"):
        m = (d.block == blk).values & np.isfinite(f0)
        e0, e1 = (y[m] - f0[m]) ** 2, (y[m] - f1[m]) ** 2
        cw = e0 - (e1 - (f0[m] - f1[m]) ** 2)
        _, t = nw_ols(np.ones((m.sum(), 1)), cw)
        dd = e0 - e1
        srt = np.sort(dd)
        out[f"C1_{blk}"] = {"n": int(m.sum()), "lift_pct": r(100 * (1 - e1.sum() / e0.sum()), 2), "cw_t": r(t[0], 2),
                            "plain_t": r(dd.mean() / (dd.std(ddof=1) / math.sqrt(len(dd))), 2),
                            "lift_wo_best_pct": r(100 * srt[:-1].sum() / e0.sum(), 2),
                            "lift_wo_top2_pct": r(100 * srt[:-2].sum() / e0.sum(), 2),
                            "best_session": d.session[m].values[int(np.argmax(dd))],
                            "share_of_sessions_helped": r((dd > 0).mean(), 3)}
    return out, d


def s6_exdiv(sig, facts, bars):
    v = sig[sig.valid == 1].sort_values("session")
    pc = facts.set_index("session").prior_close
    base, d0 = primaries(v, bars, pc)
    OUT["S6_primaries_my_code"] = base
    pf = DATA / "skeptic1_dividends.json"
    if not pf.exists():
        OUT["S6_exdiv_POSTHOC_P3"] = "run `probe` first"
        return
    div = json.loads(pf.read_text())["cash_dividends"]
    pc2 = pc.copy()
    info = []
    for ex, amt in div.items():
        if ex in pc2.index and not pd.isna(pc2[ex]):
            row = sig[sig.session == ex].iloc[0]
            info.append({"ex_date": ex, "dividend": amt, "bp_of_prior_close": r(1e4 * amt / pc2[ex], 1),
                         "valid": int(row.valid), "block": row.block, "is_monthly_opex": int(row.is_monthly_opex),
                         "g_s_shift_sd": r(math.log(pc2[ex] / (pc2[ex] - amt)) / (row.sigma_used / math.sqrt(252)), 2)
                         if row.valid == 1 else None})
            pc2[ex] = pc2[ex] - amt
    adj, d1 = primaries(v, bars, pc2)
    flips = d0.session[np.sign(d0.rod) != np.sign(d1.rod)].tolist()
    OUT["S6_exdiv_POSTHOC_P3"] = {"ex_dividend_sessions": info, "primaries_with_dividend_corrected_prior_close": adj,
                                  "sessions_where_sign_of_ROD_pc_flips": flips}
    # P6 POST HOC: last half hour measured to the OFFICIAL close (closing auction; = next session's prior_close)
    # instead of the registered 15:59 bar close. Falls back to the 15:59 close where the next session is not on
    # disk (2024-10-31 -> locked block, 2026-12-29 -> end of the window).
    f = facts.set_index("session")
    nxt = pd.Series(f.prior_close.shift(-1).values, index=f.index).where(f.prior_session.shift(-1).values == f.index.values)
    by = {s: g.set_index("minute") for s, g in bars[bars.session.isin(set(v.session))].groupby("session")}
    rows = []
    for x in v.itertuples(index=False):
        g = by[x.session]
        p1530, c1559 = float(g.at["15:29", "c"]), float(g.at["15:59", "c"])
        off = float(nxt[x.session]) if not pd.isna(nxt[x.session]) else c1559
        rows.append({"session": x.session, "block": x.block, "z": x.ngr_z,
                     "g": math.log(x.px_0950 / x.prior_close) / (x.sigma_used / math.sqrt(252)),
                     "rod": 1e4 * math.log(p1530 / x.prior_close), "lh": 1e4 * math.log(c1559 / p1530),
                     "lh_off": 1e4 * math.log(off / p1530), "auc_bp": 1e4 * math.log(off / c1559)})
    q = pd.DataFrame(rows)
    p6 = {"abs_auction_gap_bp": {"median": r(q.auc_bp.abs().median(), 2), "p95": r(q.auc_bp.abs().quantile(.95), 2),
                                 "max": r(q.auc_bp.abs().max(), 1), "max_session": q.session[q.auc_bp.abs().idxmax()]}}
    for blk in ("DEV", "HOLDOUT"):
        w = q[q.block == blk]
        one = np.ones(len(w))
        for lab, col in (("registered_1559_close", "lh"), ("official_close", "lh_off")):
            b, t = nw_ols(np.column_stack([one, w.rod, w.z, w.rod * w.z, w.g, w.rod * w.g]), w[col])
            b4, t4 = nw_ols(np.column_stack([one, w.rod]), w[col])
            prod = six((np.sign(w.rod) * w[col]).values)
            p6[f"{blk}_{lab}"] = {"A1_b3": [r(b[3]), r(t[3], 2)], "A4_slope": [r(b4[1]), r(t4[1], 2)],
                                  "sign_rod_x_lh_bp": {k: r(val, 2) for k, val in prod.items()}}
    OUT["S6b_official_close_POSTHOC_P6"] = p6


# ----------------------------------------------------------------------------- S7 Benjamini-Hochberg over 18 rows
def s7_bh():
    fam = ["A2", "A6", "A7", "A10", "A11", "A12", "B2", "B3", "B5", "B6", "B8", "B9", "B10", "C2", "C3", "C4", "C5", "C7"]
    ps = {}
    a = json.load(open(RES / "A_holdout.json"))

    def walk(o):
        if isinstance(o, dict):
            if o.get("config") in fam and isinstance(o.get("p"), (int, float)):
                ps[o["config"]] = float(o["p"])
            for val in o.values():
                walk(val)
        elif isinstance(o, list):
            for i in o:
                walk(i)
    walk(a)
    b = json.load(open(RES / "B_holdout.json"))["holdout"]
    for k in ("B2", "B3", "B5", "B6"):
        ps[k] = float(b[k]["p"])
    for k in ("B8", "B9", "B10"):
        ps[k] = float(b[k]["welch_p"])
    c = json.load(open(RES / "C_holdout.json"))

    def find(o, key):
        if isinstance(o, dict):
            if key in o and isinstance(o[key], dict) and "HOLDOUT" in o[key]:
                return o[key]["HOLDOUT"]
            for val in o.values():
                got = find(val, key)
                if got is not None:
                    return got
        return None
    for k in ("C2", "C3", "C4", "C5"):
        ps[k] = float(find(c, k)["cw_p_one_sided"])
    ps["C7"] = float(find(c, "C7")["p_two_sided"])
    order = sorted(ps.items(), key=lambda kv: kv[1])
    m = len(fam)
    surv = [k for i, (k, p) in enumerate(order, 1) if p <= 0.10 * i / m]
    OUT["S7_bh"] = {"found": len(ps), "missing": [x for x in fam if x not in ps],
                    "sorted_p": [[k, r(p, 4), r(0.10 * i / m, 4)] for i, (k, p) in enumerate(order, 1)],
                    "pass_step_up_at_any_rank": surv}


# ------------------------------------------------------------------------------------------------------- probe
def probe():
    import requests
    now = dt.datetime.now(ET)
    if now.weekday() < 5 and dt.time(9, 25) <= now.time() <= dt.time(16, 5):
        sys.exit("no data pulls between 09:25 and 16:05 ET")
    hdr = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
    import time
    out = {"probed_at_et": now.strftime("%Y-%m-%d %H:%M"), "requests": 0}
    # (a) OI date stamps of the contracts that expired on the last session and of the ones expiring next (live)
    for exp, status in (("2026-12-30", "inactive"), ("2026-12-30", "active"), ("2026-12-31", "active")):
        time.sleep(0.6)
        j = requests.get("https://paper-api.alpaca.markets/v2/options/contracts", headers=hdr, timeout=60,
                         params={"underlying_symbols": "SPY", "status": status, "expiration_date": exp,
                                 "limit": 10000}).json()
        out["requests"] += 1
        cs = [c for c in j.get("option_contracts") or [] if c.get("root_symbol") == "SPY"]
        stamps = pd.Series([c.get("open_interest_date") for c in cs if c.get("open_interest") not in (None, "0")])
        out[f"expiry_{exp}_{status}"] = {"contracts": len(cs), "with_oi": int(len(stamps)),
                                         "oi_date_counts": stamps.value_counts().to_dict(),
                                         "total_oi": int(sum(int(c["open_interest"]) for c in cs if c.get("open_interest")))}
    # (b) SPY cash dividends inside the study window (two ranges; the locked block is never requested)
    divs = {}
    for a, b in (("2024-03-01", "2024-10-31"), ("2025-03-03", "2026-12-29")):
        assert b < LOCK_A or a > LOCK_B
        time.sleep(0.6)
        resp = requests.get("https://data.alpaca.markets/v1/corporate-actions", headers=hdr, timeout=60,
                            params={"symbols": "SPY", "types": "cash_dividend", "start": a, "end": b, "limit": 1000})
        out["requests"] += 1
        if resp.status_code != 200:
            out[f"dividends_{a}"] = f"HTTP {resp.status_code}"
            continue
        for c in (resp.json().get("corporate_actions") or {}).get("cash_dividends") or []:
            assert not (LOCK_A <= c["ex_date"] <= LOCK_B)
            divs[c["ex_date"]] = float(c["rate"])
    (DATA / "skeptic1_dividends.json").write_text(json.dumps({"source": "Alpaca corporate-actions, cash_dividend, SPY",
                                                              "cash_dividends": dict(sorted(divs.items()))}, indent=1))
    (RES / "skeptic_1_probe.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    print(json.dumps(divs, indent=1))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "probe":
        return probe()
    if mode != "checks":
        sys.exit(__doc__)
    sig, facts, oi, bars = load_all()
    s1_locked(sig, facts, oi, bars)
    s2_bars(sig, facts, bars)
    s3_signal(sig, facts, oi)
    s4_stamp(sig, facts, oi, bars)
    s5_trades(sig, bars)
    s6_exdiv(sig, facts, bars)
    s7_bh()
    (RES / "skeptic_1.json").write_text(json.dumps(OUT, indent=1, default=str))
    print(json.dumps(OUT, indent=1, default=str))


if __name__ == "__main__":
    main()
