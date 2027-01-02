"""GW1 parts 1-3 on build.py output (sessions.csv, setup_day.csv). Method fixed in PREREG.md.

    PYTHONPATH=<witis4 checkout> python analyze.py <out_dir>   -> results.json + printed tables
Educational only - not financial advice.
"""
from __future__ import annotations

import json
import math
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from mcf.analytics.robust import day_t, wo_top_days

SEED = 20270102
Z80 = 0.8416
FEATS = ["spy_950_state", "spy_rng_0930_0950", "spy_950_1300", "spy_1300_close", "net_side", "stop_share", "lots"]
BOOKS = ["CAND10", "AH", "AHG", "LONG", "SHORT"]
HALF_DAYS = {"2026-12-24"}          # 13:00 close: 13:00->close is not a session move


def p_week(p):                      # P(>= 4 of 5 green) for i.i.d. days
    return sum(math.comb(5, k) * p ** k * (1 - p) ** (5 - k) for k in (4, 5))


def part1(s):
    out = {}
    for b in BOOKS:
        x = s[s.book == b].copy()
        if b == "CAND10":
            x = x[x.cand_membership == "recorded"]
        g, r = x[x.R > 0], x[x.R <= 0]
        rows = {}
        for f in FEATS:
            a, c = g[f].dropna(), r[f].dropna()
            t = stats.ttest_ind(a, c, equal_var=False).statistic if len(a) > 1 and len(c) > 1 else np.nan
            rho = stats.spearmanr(x["R"], x[f], nan_policy="omit").statistic
            rows[f] = {"green_mean": a.mean(), "red_mean": c.mean(), "welch_t": t, "spearman_R": rho}
        out[b] = {"n": len(x), "green": len(g), "features": rows}
    return out


def setup_stats(p: pd.DataFrame, setups):
    res = {}
    for s in setups:
        q = p[p.strategy == s]
        n = q.lots.sum()
        tot = q.R.sum()
        days = {d: [int(l), float(r)] for d, l, r in zip(q.date, q.lots, q.R)}
        best = q.R.max()
        bl = q.loc[q.R.idxmax(), "lots"]
        res[s] = {"lots": int(n), "days": len(q), "R": round(tot, 1), "avg": round(tot / n, 3),
                  "wo_best": round((tot - best) / (n - bl), 3) if n > bl else None,
                  "best_share": round(best / tot, 2) if tot > 0 else None,
                  "day_t": round(day_t((q.R / q.lots).tolist()), 2),
                  "wo_top2": None if wo_top_days(days) is None else round(wo_top_days(days), 3)}
    return res


def part2(s, p):
    out = {}
    for b in ("AH", "CAND10"):
        x = s[s.book == b]
        if b == "CAND10":
            x = x[x.cand_membership == "recorded"]
        red = x[x.R < 0]
        pb = p[p.book == b]
        rows = []
        for d, R in zip(red.date, red.R):
            q = pb[pb.date == d].sort_values("R")
            loss = q.R.sum()
            neg = q[q.R < 0].R.sum()
            rows.append({"date": d, "R": round(R, 1), "setups": len(q), "neg_setups": int((q.R < 0).sum()),
                         "worst1_share": round(q.R.head(1).sum() / loss, 2),
                         "worst3_share": round(q.R.head(3).sum() / loss, 2),
                         "worst5_share": round(q.R.head(5).sum() / loss, 2),
                         "worst3_share_of_gross_loss": round(q.R.head(3).sum() / neg, 2) if neg < 0 else None})
        rd = pb[pb.date.isin(red.date)]
        agg = rd.groupby("strategy").R.sum().sort_values()
        tot_red = red.R.sum()
        top5 = agg.head(5)
        win = x[[c for c in x.columns if c.startswith("R_")]]
        out[b] = {"red_days": rows, "red_total": round(tot_red, 1),
                  "top5_setups_red_loss": {k: round(v, 1) for k, v in top5.items()},
                  "top5_share_of_red_total": round(top5.sum() / tot_red, 2),
                  "setups_with_red_loss": int((agg < 0).sum()), "setups_on_red_days": len(agg),
                  "top5_stats": setup_stats(pb, top5.index),
                  "window_R_red": win[x.R < 0].sum().round(1).to_dict(),
                  "window_R_green": win[x.R > 0].sum().round(1).to_dict(),
                  "window_R_all": win.sum().round(1).to_dict()}
    return out


def f2(p, book):
    q = p[p.book == book]
    piv = q.pivot_table(index="date", columns="strategy", values="R")
    side = q.groupby("strategy").side.mean()
    n_act = piv.notna().sum(axis=1).mean()
    m, sd = q.R.mean(), q.R.std()
    lots_sd = q.lots.mean()
    same, cross = [], []
    cols = [c for c in piv.columns if piv[c].notna().sum() >= 8]
    for a, b in combinations(cols, 2):
        j = piv[[a, b]].dropna()
        if len(j) < 8 or j[a].std() == 0 or j[b].std() == 0:
            continue
        c = j[a].corr(j[b])
        (same if np.sign(side[a]) == np.sign(side[b]) else cross).append(c)
    allc = same + cross
    rho = float(np.mean(allc)) if allc else np.nan
    need = {}
    for n in (5, 10, 20, 40):
        for lab, r in (("rho_obs", rho), ("rho_half", rho / 2)):
            k = Z80 * math.sqrt(1 + (n - 1) * r) / math.sqrt(n)
            need[f"n{n}_{lab}"] = {"m_per_setup_day": round(k * sd, 3), "m_per_lot": round(k * sd / lots_sd, 3)}
    obs_ratio = math.sqrt(n_act) * (m / sd) / math.sqrt(1 + (n_act - 1) * rho) if sd > 0 else np.nan
    return {"setups_active_per_day": round(n_act, 1), "setup_day_mean": round(m, 3), "setup_day_sd": round(sd, 3),
            "lots_per_setup_day": round(lots_sd, 2), "mean_lot_R": round(q.R.sum() / q.lots.sum(), 4),
            "rho_all": round(rho, 3), "rho_same_side": round(float(np.mean(same)), 3) if same else None,
            "rho_cross_side": round(float(np.mean(cross)), 3) if cross else None,
            "pairs_same": len(same), "pairs_cross": len(cross),
            "model_mu_over_sigma": round(obs_ratio, 3), "model_p_green": round(stats.norm.cdf(obs_ratio), 3),
            "needed_for_80pct": need}


def boot(x, rng, block=1, B=20000):
    n = len(x)
    if block == 1:
        w = x[rng.integers(0, n, size=(B, 5))]
    else:
        starts = rng.integers(0, n - 1, size=(B, 3))
        w = np.concatenate([x[starts], x[starts + 1]], axis=1)[:, :5]
    g = (w > 0)
    return float(g.mean()), float((g.sum(axis=1) >= 4).mean())


def part3(s, sess_lots):
    rng = np.random.default_rng(SEED)
    out = {}
    for b in ["CAND10", "CAND5", "CAND8", "CAND12", "AH", "AHG", "LONG", "SHORT"]:
        x = s[s.book == b]
        if b.startswith("CAND"):
            x = x[x.cand_membership == "recorded"]
        r = x.R.to_numpy(float)
        mu, sd = r.mean(), r.std(ddof=1)
        g = stats.skew(r, bias=False)
        z = -Z80
        zcf = z + (z * z - 1) * g / 6
        lots = x.lots.sum()
        avg = r.sum() / lots if lots else 0.0
        shrunk = lots / (lots + 150) * avg + 150 / (lots + 150) * (-0.10)
        mu_shr = shrunk * x.lots.mean()
        res = {"n_days": len(r), "green_days": int((r > 0).sum()), "zero_days": int((r == 0).sum()),
               "mean": round(mu, 2), "sd": round(sd, 2), "skew": round(g, 2), "median": round(float(np.median(r)), 2),
               "lots_per_day": round(x.lots.mean(), 1), "avg_R_per_lot": round(avg, 4),
               "shrunk_per_lot": round(shrunk, 4), "shrunk_mean_day": round(mu_shr, 2),
               "day_t": round(mu / (sd / math.sqrt(len(r))), 2),
               "F1_mu_over_sigma": round(mu / sd, 3), "F1_p_green": round(stats.norm.cdf(mu / sd), 3),
               "F1_p_4of5": round(p_week(stats.norm.cdf(mu / sd)), 3),
               "F1_mu_needed_80": round(Z80 * sd, 2), "F1b_mu_needed_80_skewadj": round(-zcf * sd, 2),
               "F1_per_lot_needed_80": round(Z80 * sd / x.lots.mean(), 3) if x.lots.mean() else None}
        for lab, shift in (("a_obs", 0.0), ("b_shrunk", mu_shr - mu), ("c_zero", -mu)):
            y = r + shift
            for blk in (1, 2):
                pg, pw = boot(y, rng, blk)
                res[f"F3_{lab}_block{blk}"] = {"p_green": round(pg, 3), "p_4of5": round(pw, 3)}
        out[b] = res
    return out


def main(outd):
    outd = Path(outd)
    s = pd.read_csv(outd / "sessions.csv")
    s.loc[s.date.isin(HALF_DAYS), "spy_1300_close"] = np.nan
    p = pd.read_csv(outd / "setup_day.csv")
    res = {"part1": part1(s), "part2": part2(s, p), "part3": part3(s, None),
           "F2": {b: f2(p if b != "CAND10" else p[p.date >= "2026-12-08"], b) for b in ("CAND10", "AH", "LONG", "SHORT")}}
    # long vs short daily link (AH)
    ah = s[s.book == "AH"]
    res["long_short_corr_AH"] = round(ah.long_R.corr(ah.short_R), 3)
    res["short_R_vs_spy_1300_close"] = round(ah.short_R.corr(ah.spy_1300_close), 3)
    res["long_R_vs_spy_day"] = round(ah.long_R.corr(ah.spy_day), 3)
    res["short_R_vs_spy_day"] = round(ah.short_R.corr(ah.spy_day), 3)
    json.dump(res, open(outd / "results.json", "w"), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float)[:20000])


if __name__ == "__main__":
    main(sys.argv[1])
