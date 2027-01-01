"""Educational only - not financial advice

KH-16 SKEPTIC LEAK, step 5 (bar study, HOLDOUT Live session bars; post-hoc rows, nothing re-tuned):
  a) C1 taken apart: restricted / borrow-only, by class -> 06_c1_decomposition.csv, 06_c1_lost_names.csv
  b) ex-dividend references: same-day trips that would not trip against (prior close - dividend)
     (needs skeptic_leak/02_dividends.csv from step 2) -> 05_exdividend_false_trips.csv
No Alpaca request here.
"""
import os

import numpy as np
import pandas as pd

P = "/home/user/kh16-scratch/panel/"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skeptic_leak")


def c1(d, lost, null=5.0):
    g = d.assign(l=lost).groupby("session").agg(n=("l", "size"), l=("l", "sum"))
    v = 100 * g.l / g.n
    se = v.std(ddof=1) / np.sqrt(len(v))
    return dict(mean=v.mean(), day_t=(v.mean() - null) / se, null=null, sessions=len(v), names=int(g.n.sum()),
                lost=int(g.l.sum()), wo_best=v.sort_values().iloc[:-1].mean(), wo_top2=v.sort_values().iloc[:-2].mean(),
                ci_lo=v.mean() - 1.96 * se, ci_hi=v.mean() + 1.96 * se, pooled=100 * g.l.sum() / g.n.sum())


def main():
    ses = pd.read_csv(P + "sessions.csv", keep_default_na=False).set_index("session")
    nm = pd.read_parquet(P + "holdout_outcomes_names.parquet",
                         columns=["session", "symbol", "tier", "in_uliq", "in_uwide", "ref_ok", "pc", "line_px", "state",
                                  "t10", "day_low", "rfrom", "r_e", "rdn950_rk", "dn950_rank", "dn950_left_atr",
                                  "borrow_known", "borrow_ok", "b_shortable", "common", "cls3"])
    nm = nm[(nm.tier == "live") & (nm.session.map(ses.scored.astype(str)) == "True")].copy()
    b = lambda c: nm[c].fillna(False).astype(bool)  # noqa: E731
    den = nm.in_uliq & (nm.rdn950_rk >= 0) & (nm.rdn950_rk < 50) & nm.dn950_rank.between(1, 25) & b("ref_ok") \
        & (nm.dn950_left_atr >= 0.25) & (nm.session != "2026-10-06")
    d = nm[den].copy()
    d["free"] = ~d.r_e.fillna(False).astype(bool)
    bok = d.borrow_ok.fillna(False).astype(bool)
    d["cat"] = np.where(~d.free & bok, "restricted only", np.where(~d.free, "restricted+borrow",
                        np.where(bok, "takeable", np.where(~d.borrow_known.fillna(False).astype(bool),
                                                           "borrow unknown", "not shortable"))))
    com = d.common.fillna(False).astype(bool)
    rows = [{"row": "C1 as claimed (restriction + dated borrow)", **c1(d, d.cat != "takeable")},
            {"row": "restriction only", **c1(d, ~d.free)},
            {"row": "common stocks only: restriction + borrow", **c1(d[com], d[com].cat != "takeable")},
            {"row": "common stocks only: restriction only", **c1(d[com], ~d[com].free)},
            {"row": "class-known names only: restriction + borrow", **c1(d[d.cls3 != "unknown"], d[d.cls3 != "unknown"].cat != "takeable")},
            {"row": "not common (fund, leveraged, unknown class)", **c1(d[~com], d[~com].cat != "takeable")},
            {"row": "borrow add-on (free but flagged not shortable), null 0", **c1(d, d.cat == "not shortable", 0.0)}]
    pd.DataFrame(rows).to_csv(OUT + "/06_c1_decomposition.csv", index=False, float_format="%.3f")
    d[d.cat != "takeable"][["session", "symbol", "cat", "cls3", "state", "dn950_left_atr"]].to_csv(
        OUT + "/06_c1_lost_names.csv", index=False)
    print(pd.DataFrame(rows).round(2).to_string())
    print(d.cat.value_counts().to_dict())
    # ---- ex-dividend
    div = pd.read_csv(OUT + "/02_dividends.csv")
    dv = div.groupby(["ex_date", "symbol"]).rate.sum().reset_index().rename(columns={"ex_date": "session"})
    x = nm[nm.ref_ok.fillna(False).astype(bool)].merge(dv, on=["session", "symbol"], how="left")
    x["rate"] = x.rate.fillna(0.0)
    out = []
    for U in ("in_uliq", "in_uwide"):
        u = x[x[U]]
        tr = u[u.t10 >= 0]
        f = tr[(tr.rate > 0) & (tr.day_low > 0.9 * (tr.pc - tr.rate))]
        print(U, "rows", len(u), "ex-date rows", int((u.rate > 0).sum()), "dividend >= 2%", int((u.rate / u.pc >= .02).sum()),
              "same-day trips", len(tr), "on an ex-date", int((tr.rate > 0).sum()), "false under adjusted reference", len(f))
        out.append(f.assign(universe=U))
    pd.concat(out)[["universe", "session", "symbol", "pc", "rate", "day_low", "line_px", "state", "dn950_rank", "cls3"]].to_csv(
        OUT + "/05_exdividend_false_trips.csv", index=False)


if __name__ == "__main__":
    main()
