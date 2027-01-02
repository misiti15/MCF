"""GW1 part 4 evidence (exploratory, written AFTER parts 1-3 were seen; labelled as such in NOTES.md).

L1  Existing exit rule, walk-forward: each night, setups whose Live record BEFORE that session meets the
    FOOTRACE-EXIT test (>= 15 active days AND >= 30 lots AND avg R <= 0 AND avg R w/o best day <= 0 AND day t <= -1.5;
    active day approximated by a traded day) are counted as 'would have left'; report their lots / R in the AH book
    per session and the green-day count with and without them. Simple subtraction (slots do not bind: REVIEW.md), no
    re-simulation; what the freed seats would have traded is unknown. 1 configuration.
L2  Tape share: R^2 of AH / SHORT / LONG / CAND10 day R on SPY 09:50->close (%), and on (09:50->13:00, 13:00->close).
L3  F2 deviation: CAND10 correlation with >= 5 common days (pre-registered >= 8 gave no pairs) + the infinite-count
    cap on P(green) = Phi((m/s)/sqrt(rho)) for observed and shrunk per-setup-day edges.

    PYTHONPATH=<witis4 checkout> python levers.py <journal_dir> <out_dir>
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

sys.path.insert(0, str(Path(__file__).parent))
from build import load  # noqa: E402

from mcf.analytics.robust import day_t  # noqa: E402


def footrace_fail(prior: pd.DataFrame) -> set[str]:
    out = set()
    for s, q in prior.groupby("strategy"):
        dd = q.groupby("date").r.agg(["size", "sum"])
        n, tot = dd["size"].sum(), dd["sum"].sum()
        if len(dd) < 15 or n < 30:
            continue
        bi = dd["sum"].idxmax()
        wo = (tot - dd.loc[bi, "sum"]) / (n - dd.loc[bi, "size"]) if n > dd.loc[bi, "size"] else 0
        dt = day_t((dd["sum"] / dd["size"]).tolist())
        if tot / n <= 0 and wo <= 0 and dt <= -1.5:
            out.add(s)
    return out


def main(jdir, outd):
    outd = Path(outd)
    t = load(Path(jdir))
    t = t[t.account != "gen"]            # AH book; per-account lots (the real book)
    days = sorted(d for d in t.date.unique() if "2026-12-02" <= d <= "2026-12-31")
    rows, names = [], {}
    for d in days:
        fail = footrace_fail(t[t.date < d])
        g = t[t.date == d]
        out = g[g.strategy.isin(fail)]
        rows.append({"date": d, "R": g.r.sum(), "R_without_fail": g.r.sum() - out.r.sum(),
                     "fail_setups": len(fail), "fail_lots": len(out), "fail_R": out.r.sum()})
        for s, v in out.groupby("strategy").r.sum().items():
            names[s] = names.get(s, 0) + v
    L1 = pd.DataFrame(rows)
    per = sorted(((round(v, 1), s) for s, v in names.items()))
    l1 = {"sessions": len(L1), "R": round(L1.R.sum(), 1), "R_without_fail": round(L1.R_without_fail.sum(), 1),
          "fail_lots": int(L1.fail_lots.sum()), "fail_R": round(L1.fail_R.sum(), 1),
          "green": int((L1.R > 0).sum()), "green_without_fail": int((L1.R_without_fail > 0).sum()),
          "days_improved": int((L1.fail_R < 0).sum()), "days_worsened": int((L1.fail_R > 0).sum()),
          "fail_R_day_t": round(day_t(L1.fail_R.tolist()), 2),
          "median_day": round(L1.R.median(), 1), "median_day_without": round(L1.R_without_fail.median(), 1),
          "worst_day": round(L1.R.min(), 1), "worst_day_without": round(L1.R_without_fail.min(), 1),
          "per_setup_R_removed": per}
    L1.to_csv(outd / "lever1_footrace_wf.csv", index=False, float_format="%.3f")

    s = pd.read_csv(outd / "sessions.csv")
    s.loc[s.date == "2026-12-24", "spy_1300_close"] = 0.0     # 13:00 close: no afternoon session (bars after are ext.)
    s["spy_950_close"] = (1 + s.spy_950_1300 / 100) * (1 + s.spy_1300_close / 100) * 100 - 100
    l2 = {}
    for b in ("AH", "SHORT", "LONG", "CAND10"):
        x = s[s.book == b]
        if b == "CAND10":
            x = x[x.cand_membership == "recorded"]
        r1 = stats.linregress(x.spy_950_close, x.R)
        X = np.column_stack([np.ones(len(x)), x.spy_950_1300, x.spy_1300_close])
        beta, *_ = np.linalg.lstsq(X, x.R, rcond=None)
        res = x.R - X @ beta
        r2 = 1 - (res ** 2).sum() / ((x.R - x.R.mean()) ** 2).sum()
        l2[b] = {"r2_950_close": round(r1.rvalue ** 2, 3), "slope_R_per_pct": round(r1.slope, 1),
                 "r2_two_legs": round(r2, 3), "coef_950_1300": round(beta[1], 1), "coef_1300_close": round(beta[2], 1),
                 "resid_sd": round(res.std(ddof=3), 2), "raw_sd": round(x.R.std(), 2)}

    p = pd.read_csv(outd / "setup_day.csv")
    q = p[(p.book == "CAND10") & (p.date >= "2026-12-08")]
    piv = q.pivot_table(index="date", columns="strategy", values="R")
    cs = []
    for a, b in combinations([c for c in piv.columns if piv[c].notna().sum() >= 5], 2):
        j = piv[[a, b]].dropna()
        if len(j) >= 5 and j[a].std() > 0 and j[b].std() > 0:
            cs.append(j[a].corr(j[b]))
    ah = p[p.book == "AH"]
    l3 = {"cand10_pairs_ge5": len(cs), "cand10_rho_ge5": round(float(np.mean(cs)), 3) if cs else None}
    for lab, rho in (("rho_AH_0.074", 0.074), ("rho_short_0.375", 0.375), ("rho_cand_ge5", l3["cand10_rho_ge5"])):
        if rho is None or rho <= 0:
            continue
        for edge, m, sd in (("cand_obs", q.R.mean(), q.R.std()),
                            ("cand_shrunk", 0.0693 * q.lots.mean(), q.R.std()),
                            ("ah_obs", ah.R.mean(), ah.R.std())):
            cap = (m / sd) / math.sqrt(rho)
            l3[f"cap_{edge}_{lab}"] = {"m_over_s": round(m / sd, 3), "cap_mu_over_sigma": round(cap, 3),
                                       "cap_p_green": round(stats.norm.cdf(cap), 3),
                                       "m_over_s_needed_80": round(0.8416 * math.sqrt(rho), 3)}
    res = {"L1": l1, "L2": l2, "L3": l3}
    json.dump(res, open(outd / "levers.json", "w"), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
