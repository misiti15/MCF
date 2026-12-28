"""KQ-02 analyst A: formula check of the tool against open implementations (PREREG section 6, "Formula check").
Needs statsmodels and arch installed OUTSIDE the repo:
    pip install --target /tmp/kq02_scratch/A/pylib statsmodels arch
    PYTHONPATH=/tmp/kq02_scratch/A/pylib python code/a_formula_check.py
Checks on the arena book (W-ALL, W-PRE, W-POST):
  1. se_lot and the session-clustered CR1 SE vs statsmodels OLS(R ~ 1) nonrobust / cov_type="cluster";
     the PREREG two-way formula (session + setup - cell) vs statsmodels two-way cluster (reference for the integrator).
  2. the tool's date draws vs arch.bootstrap.IIDBootstrap / StationaryBootstrap (L = 1, 2, 3): SE_boot of the three
     estimators from arch's indices vs the tool's, and the mean block length of both.
Source: Live / Live, resampled sessions; R after LR8 costs. Educational only - not financial advice."""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import arch  # noqa: E402
import statsmodels  # noqa: E402
import statsmodels.api as sm  # noqa: E402
from arch.bootstrap import IIDBootstrap, StationaryBootstrap  # noqa: E402
from shared_day_boot import boot_from_arrays, counts_from_indices, draw_counts, draw_indices, unit_arrays  # noqa: E402

print("Educational only - not financial advice")
print("statsmodels", statsmodels.__version__, "arch", arch.__version__, "numpy", np.__version__)
print("Rule-change note: ARENA rulebook from session 12-02; LR8 re-costed on one basis.")
X = pd.read_csv(os.path.join(RUN, "data", "lots.csv.gz"), usecols=["date", "graveyard", "setup", "r", "dup"])
X = X[(X.dup == 0) & (X.graveyard == 0)]
WIN = {"ALL": ("2026-10-06", "2026-12-24"), "PRE": ("2026-10-06", "2026-12-01"), "POST": ("2026-12-02", "2026-12-24")}
rows = []
for w, (a, b) in WIN.items():
    Y = X[(X.date >= a) & (X.date <= b)]
    ses = np.array(sorted(Y.date.unique()))
    D = len(ses)
    day = Y.date.map({s: i for i, s in enumerate(ses)}).values
    _, st = np.unique(Y.setup.values.astype(str), return_inverse=True)
    r = Y.r.values
    u = unit_arrays(day, st, r, D)
    o = boot_from_arrays(u, draw_counts(D, 1.0, 9999, 2026122801))
    ones = np.ones((len(r), 1))
    ols = sm.OLS(r, ones)
    se_nr = float(ols.fit().bse[0])
    se_cl = float(ols.fit(cov_type="cluster", cov_kwds={"groups": day}).bse[0])
    se_2w_sm = float(ols.fit(cov_type="cluster", cov_kwds={"groups": np.column_stack([day, st])}).bse[0])
    # PREREG (e) formula
    N, th = len(r), r.mean()
    res = r - th

    def V(g):
        s = np.bincount(g, weights=res)
        G = len(np.unique(g))
        return G / (G - 1) * (s ** 2).sum() / N ** 2
    _, cell = np.unique(st.astype(np.int64) * D + day, return_inverse=True)
    v_day, v_set, v_cell = V(day), V(st), V(cell)
    se_2w = float(np.sqrt(v_day + v_set - v_cell))
    for name, mine, ref in (("se_lot vs statsmodels nonrobust", o["se_lot"], se_nr),
                            ("CR1 session-clustered vs statsmodels cluster", o["se_cr1"], se_cl),
                            ("PREREG two-way vs statsmodels two-way", se_2w, se_2w_sm)):
        rows.append(dict(window=w, check=name, tool=mine, reference=ref, ratio=mine / ref))
    # bootstrap draws vs arch
    Ls = [1] if w == "POST" else [1, 2, 3]
    for L in Ls:
        bs = (IIDBootstrap(np.arange(D), seed=2026122801) if L == 1
              else StationaryBootstrap(L, np.arange(D), seed=2026122801))
        idx = np.array([d[0][0] for d in bs.bootstrap(9999)])
        oa = boot_from_arrays(u, counts_from_indices(idx, D))
        ot = boot_from_arrays(u, draw_counts(D, float(L), 9999, 2026122801))
        mine_idx = draw_indices(D, L, 9999, np.random.default_rng(2026122801))

        def blocklen(ix):  # mean run length of "next = previous + 1 (circular)"
            cont = ((ix[:, 1:] - ix[:, :-1]) % D) == 1
            return ix.shape[1] / (ix.shape[1] - cont.sum(1)).mean()
        for k in ("lot", "cell", "day"):
            rows.append(dict(window=w, check=f"SE_boot theta_{k} L={L}: tool draws vs arch draws",
                             tool=ot[f"se_boot_{k}"], reference=oa[f"se_boot_{k}"],
                             ratio=ot[f"se_boot_{k}"] / oa[f"se_boot_{k}"]))
        rows.append(dict(window=w, check=f"mean block length L={L}: tool vs arch", tool=blocklen(mine_idx),
                         reference=blocklen(idx), ratio=blocklen(mine_idx) / blocklen(idx)))
        rows.append(dict(window=w, check=f"boot-t p theta_day L={L}: tool draws vs arch draws",
                         tool=ot["p_boot_day"], reference=oa["p_boot_day"], ratio=np.nan))
        rows.append(dict(window=w, check=f"c95 theta_lot L={L}: tool draws vs arch draws",
                         tool=ot["c95_lot"], reference=oa["c95_lot"], ratio=ot["c95_lot"] / oa["c95_lot"]))
R = pd.DataFrame(rows)
R.round(6).to_csv(os.path.join(RUN, "results", "a_formula_check.csv"), index=False)
with pd.option_context("display.width", 200, "display.max_colwidth", 70):
    print(R.round(5).to_string(index=False))
x = R[R.check.str.contains("statsmodels")]
print("closed-form checks: max |ratio - 1| =", float((x.ratio - 1).abs().max()))
x = R[R.check.str.startswith("SE_boot")]
print("bootstrap SE, tool vs arch draws: max |ratio - 1| =", float((x.ratio - 1).abs().max()),
      "(Monte-Carlo noise at B = 9,999 is about 1-2%)")
