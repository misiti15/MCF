"""Educational only - not financial advice

KH-16 SKEPTIC LEAK, step 3: halts (LULD pauses) and lane B.  Bar study, HOLDOUT (already scored; nothing re-tuned):
2-year history bars + Live session bars.  A 5-minute pause leaves a run of minutes without a bar; the builder's
`possible_halt` looks only at the 5 minutes right after the event.  Here: the longest run of missing minutes in
(m, m+30] from the stored minute paths, for the trip (X) and for each control, and B1 re-read
  (i) as claimed, (ii) without any X or control with a run >= 5, (iii) only X with a run >= 3,
  (iv) with X events that the scorer dropped because no bar starts at m+1 put back (next available bar).
Exploratory post-hoc rows, counted in SKEPTIC_LEAK.md.
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyst_b_stall as B  # noqa: E402

P = "/home/user/kh16-scratch/panel/"
OUT = os.path.join(HERE, "..", "skeptic_leak")


def day_t(x):
    x = x.dropna()
    return x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 else np.nan


def main():
    ev = pd.read_parquet(P + "holdout_outcomes_events.parquet")
    pr = pd.read_parquet(P + "holdout_outcomes_pairs.parquet")
    px = pd.read_parquet(P + "holdout_outcomes_paths.parquet")
    pres = ~np.isnan(np.stack(px.C.to_numpy()))
    key = {(s, y): i for i, (s, y) in enumerate(zip(px.session, px.symbol))}

    def run(s, y, m, a, b):
        i = key.get((s, y))
        if i is None:
            return np.nan
        w = pres[i, max(0, int(m) + a):min(int(m) + b + 1, 390)]
        best = cur = 0
        for v in w:
            cur = 0 if v else cur + 1
            best = max(best, cur)
        return best

    rows = []
    for kind, side in (("main", "dn"), ("mirror", "up"), ("placebo", "dn")):
        e = B.add_outcomes(ev[ev.in_uliq].copy())
        p = B.pair_table(pr, e, kind, side)
        p["x_gap"] = [run(s, y, m, 1, 30) for s, y, m in zip(p.session, p.x_symbol, p.x_m)]
        p["c_gap"] = [run(s, y, m, 1, 30) for s, y, m in zip(p.session, p.ctl_symbol, p.ctl_m)]
        p["x_gap_pre"] = [run(s, y, m, -10, -1) for s, y, m in zip(p.session, p.x_symbol, p.x_m)]
        xs = p.drop_duplicates(["session", "x_symbol"])
        print(kind, "X events", len(xs), "no path", int(xs.x_gap.isna().sum()),
              "gap>=3", int((xs.x_gap >= 3).sum()), "gap>=5", int((xs.x_gap >= 5).sum()),
              "no outcome (o_next empty)", int(xs.x_a_30.isna().sum()),
              "| control rows gap>=5", int((p.c_gap >= 5).sum()), "of", len(p))
        for lab, q in (("as claimed", p),
                       ("no X or control with a >=5-minute bar gap in 30 min", p[(p.x_gap.fillna(0) < 5) & (p.c_gap.fillna(0) < 5)]),
                       ("no X or control with a >=3-minute gap", p[(p.x_gap.fillna(0) < 3) & (p.c_gap.fillna(0) < 3)]),
                       ("only X with a >=3-minute gap", p[p.x_gap >= 3]),
                       ("no X with a >=3-minute gap in the 10 min BEFORE", p[p.x_gap_pre.fillna(0) < 3])):
            v = B.pair_values(q, "30")
            s = v.groupby("session").d_a.mean()
            rows.append({"design": kind, "cut": lab, "x_events": len(v), "sessions": len(s),
                         "mean_atr14": s.mean(), "day_t": day_t(s), "pooled": v.d_a.mean()})
        if kind == "main":
            xs.assign(kind=kind)[["session", "x_symbol", "x_m", "x_gap", "x_gap_pre", "x_a_30"]].to_csv(
                OUT + "/03_main_x_gaps.csv", index=False)
    r = pd.DataFrame(rows)
    r.to_csv(OUT + "/03_halt_rows.csv", index=False, float_format="%.5f")
    print(r.to_string())


if __name__ == "__main__":
    main()
