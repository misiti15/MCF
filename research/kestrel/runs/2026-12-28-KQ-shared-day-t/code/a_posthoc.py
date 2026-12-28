"""KQ-02 analyst A: POST HOC, NOT PRE-REGISTERED (cannot move the verdict). 2 extra looks, 12 figures:
  PH1 (6 figures): is the arena W-ALL L = 3 inflation of the day t (IR_c 1.19 for the book) day-to-day carry-over, or
       only the level shift at the ARENA rulebook (12-02)? Re-run IR_c at L = 1 and L = 3 for book / long / short
       after taking each regime's own mean out of the session means (pre 12-02, from 12-02).
  PH2 (6 figures): lag-1 autocorrelation of the session means m_d, raw and regime-demeaned (book / long / short).
Source: Live, resampled sessions; R after LR8 costs. Educational only - not financial advice."""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from shared_day_boot import draw_counts  # noqa: E402

SEEDS = [2026122801, 2026122802, 2026122803, 2026122804, 2026122805]
X = pd.read_csv(os.path.join(RUN, "data", "lots.csv.gz"), usecols=["date", "graveyard", "side", "r", "dup"])
X = X[(X.dup == 0) & (X.graveyard == 0)]
ses = np.array(sorted(X.date.unique()))
D = len(ses)
post = ses >= "2026-12-02"
rows = []
print("Educational only - not financial advice. POST HOC, not pre-registered. Live, resampled sessions, R after LR8.")
print("Rule-change note: ARENA rulebook from session 12-02; LR8 re-costed on one basis.")
for unit, Y in (("book", X), ("long", X[X.side == "long"]), ("short", X[X.side == "short"])):
    g = Y.groupby("date").r.agg(["sum", "count"]).reindex(ses)
    m = (g["sum"] / g["count"]).values
    md = m.copy()
    md[post] -= m[post].mean()
    md[~post] -= m[~post].mean()

    def ac1(v):
        v = v - v.mean()
        return float((v[1:] * v[:-1]).sum() / (v * v).sum())
    d = dict(unit=unit, mean_pre=m[~post].mean(), mean_post=m[post].mean(), ac1_raw=ac1(m), ac1_demeaned=ac1(md))
    for tag, v in (("raw", m), ("demeaned", md)):
        se = v.std(ddof=1) / np.sqrt(D)
        for L in (1, 3):
            ir = [float(np.std((draw_counts(D, float(L), 9999, s) @ v) / D, ddof=1) / se) for s in SEEDS]
            d[f"IR_c_{tag}_L{L}"] = np.mean(ir)
            d[f"IR_c_{tag}_L{L}_min"], d[f"IR_c_{tag}_L{L}_max"] = min(ir), max(ir)
    rows.append(d)
R = pd.DataFrame(rows)
R.round(4).to_csv(os.path.join(RUN, "results", "a_posthoc.csv"), index=False)
with pd.option_context("display.width", 250, "display.max_columns", 40):
    print(R.round(3).T.to_string())
