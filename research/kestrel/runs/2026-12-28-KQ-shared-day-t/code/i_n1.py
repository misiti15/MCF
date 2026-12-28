"""KQ-02 INTEGRATOR: section 5 N1 read-out for arena W-ALL re-run with analyst A's tool (cross-check of analyst C).
Usage: PYTHONDONTWRITEBYTECODE=1 python code/i_n1.py      (from the run folder)
Source: Live closed lots, R after LR8 costs; nulls are "Live, resampled sessions". Educational only - not financial
advice. Rule-change note: ARENA rulebook from session 12-02 (W-ALL pools two regimes); LR8 re-costed on one basis.

What it does: the date draws come from A's tool (shared_day_boot.draw_counts) and the per-setup session statistics
from A's tool (unit_arrays). The null-centred day t of every setup in every draw is (theta_day* - theta_day) / SE_dayw*,
the same quantity the tool uses for its bootstrap-t p; this script asserts that it reproduces the tool's own
p_boot_day and c95_day for every setup before any read-out is made.
 - registered seeds 2026122831..35, B = 9,999, L = 1 (N1) and L = 3 (sensitivity)
 - N2 (independent arm) built with the tool as well: a separate tool draw per setup (seed * 1000 + setup number)
 - extra: the same N1 on A's seeds 2026122801..05 = date draws C never used ("post hoc, not pre-registered")
Writes results/i_n1_seeds.csv, i_n1_vs_c.csv, i_n1_h6.csv.
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from shared_day_boot import boot_from_arrays, draw_counts, unit_arrays, MIN_DISTINCT  # noqa: E402

B = 9999
SEEDS = [2026122831 + i for i in range(5)]
SEEDS_OWN = [2026122801 + i for i in range(5)]
SUMS = ["max_t", "min_t", "n_t_gt_2", "n_t_gt_1.5", "n_t_lt_-2", "n_t_lt_-1.5"]

X = pd.read_csv(os.path.join(RUN, "data", "lots.csv.gz"), usecols=["date", "graveyard", "setup", "r", "dup"])
X = X[(X.dup == 0) & (X.graveyard == 0) & (X.date >= "2026-10-06") & (X.date <= "2026-12-24")].reset_index(drop=True)
PU = pd.read_csv(os.path.join(RUN, "data", "prereg_units.csv"))
names = sorted(PU[(PU.population == "arena") & (PU.window == "ALL") & (PU.unit_class == "SETUP") & (PU.eligible == 1)].unit)
ses = np.array(sorted(X.date.unique()))
D = len(ses)
assert len(X) == 31831 and D == 57 and len(names) == 75, (len(X), D, len(names))
day_idx = X.date.map({s: i for i, s in enumerate(ses)}).values
U = []
for s in names:
    mk = (X.setup == s).values
    U.append(unit_arrays(day_idx[mk], np.zeros(mk.sum(), dtype=np.int64), X.r.values[mk], D))
ACT = np.column_stack([u["act"] for u in U])        # D x S
M = np.column_stack([u["m"] for u in U])            # D x S (0 when inactive)
Dn = ACT.sum(0)
th = M.sum(0) / Dn
se = np.sqrt(((M - th) ** 2 * ACT).sum(0) / (Dn - 1) / Dn)
tobs = th / se


def summ(t):
    with np.errstate(invalid="ignore"):
        return np.column_stack([np.nanmax(t, 1), np.nanmin(t, 1), (t > 2).sum(1), (t > 1.5).sum(1),
                                (t < -2).sum(1), (t < -1.5).sum(1)]).astype(float)


def tstar(W, cols=None):
    """Null-centred day t of each setup in each draw (B x S), nan where the draw is invalid for the setup.
    Same arithmetic as shared_day_boot.boot_from_arrays (theta_day block)."""
    a = ACT if cols is None else ACT[:, cols]
    m = M if cols is None else M[:, cols]
    t0 = th if cols is None else th[cols]
    with np.errstate(divide="ignore", invalid="ignore"):
        Ds = W @ a
        thd = (W @ m) / Ds
        ss = W @ (m * m) - Ds * thd ** 2
        sed = np.sqrt(np.maximum(ss, 0.0) / (Ds - 1) / Ds)
        t = (thd - t0) / sed
    t[((W > 0).astype(float) @ a) < MIN_DISTINCT] = np.nan
    return t


def check_against_tool(W, t):
    """My t* matrix must reproduce the tool's own p_boot_day and c95_day for every setup."""
    worst_p = worst_c = 0.0
    for j, u in enumerate(U):
        o = boot_from_arrays(u, W)
        col = t[:, j]
        ok = ~np.isnan(col)
        # the tool sets |t*| = inf when a draw's SE is 0 and the numerator is not; mirror that for the comparison
        a = np.abs(col[ok])
        p = (1 + int((a >= abs(tobs[j])).sum())) / (ok.sum() + 1)
        assert ok.sum() == o["B_valid"], (names[j], ok.sum(), o["B_valid"])
        worst_p = max(worst_p, abs(p - o["p_boot_day"]))
        worst_c = max(worst_c, abs(float(np.quantile(a, 0.95)) - o["c95_day"]))
    return worst_p, worst_c


def romano_wolf_min(t):
    A = np.abs(tobs)
    order = np.argsort(-A)
    N = np.where(np.isnan(t), -np.inf, np.abs(t))[:, order]
    cm = np.maximum.accumulate(N[:, ::-1], axis=1)[:, ::-1]
    p = (1 + (cm >= A[order][None, :]).sum(0)) / (t.shape[0] + 1)
    p = np.maximum.accumulate(p)
    return float(p.min()), int((p < 0.10).sum())


obs = summ(tobs[None, :])[0]
print("Educational only - not financial advice. Source: Live / Live, resampled sessions; R after LR8 costs.")
print("Rule-change note: ARENA rulebook from session 12-02 (W-ALL pools two regimes); LR8 re-costed on one basis.")
print("arena W-ALL, 75 eligible setups, 57 sessions. observed:", dict(zip(SUMS, np.round(obs, 3))))
rows, h6 = [], []
for label, seeds in (("registered", SEEDS), ("post hoc own draws", SEEDS_OWN)):
    for seed in seeds:
        W = draw_counts(D, 1.0, B, seed)
        t = tstar(W)
        wp, wc = check_against_tool(W, t)
        assert wp < 1e-12 and wc < 1e-9, (wp, wc)
        t = np.where(np.isfinite(t), t, np.nan)   # drop draws with zero SE (as C does); counted below
        arms = {"N1": t}
        if label == "registered":
            W3 = draw_counts(D, 3.0, B, seed)
            t3 = tstar(W3)
            arms["N1_L3"] = np.where(np.isfinite(t3), t3, np.nan)
        # N2: a separate tool draw of dates per setup
        t2 = np.empty((B, len(names)))
        for j in range(len(names)):
            Wj = draw_counts(D, 1.0, B, seed * 1000 + j)
            t2[:, j] = tstar(Wj, [j])[:, 0]
        arms["N2"] = np.where(np.isfinite(t2), t2, np.nan)
        sds = {}
        for nl, tt in arms.items():
            s = summ(tt)
            for i, name in enumerate(SUMS):
                col = s[:, i]
                rows.append(dict(seed_set=label, null=nl, seed=seed, summary=name, observed=obs[i],
                                 null_mean=col.mean(), null_sd=col.std(ddof=1), null_p5=np.percentile(col, 5),
                                 null_p95=np.percentile(col, 95),
                                 p_at_or_above=(1 + (col >= obs[i]).sum()) / (B + 1),
                                 p_at_or_below=(1 + (col <= obs[i]).sum()) / (B + 1),
                                 share_setups_dropped=float(np.isnan(tt).mean())))
            sds[nl] = (s[:, 2].std(ddof=1), s[:, 4].std(ddof=1), np.percentile(s[:, 0], 95))
        rwmin, rwn = romano_wolf_min(arms["N1"])
        h6.append(dict(seed_set=label, seed=seed, sd_gt2_N1=sds["N1"][0], sd_gt2_N2=sds["N2"][0],
                       H6_sd_ratio=sds["N1"][0] / sds["N2"][0], sd_ratio_lt_m2=sds["N1"][1] / sds["N2"][1],
                       max_t_p95_N1=sds["N1"][2], max_t_p95_N2=sds["N2"][2],
                       H6_L3_over_N2=(sds["N1_L3"][0] / sds["N2"][0]) if "N1_L3" in sds else np.nan,
                       rw_min_adj_p=rwmin, rw_n_below_0p10=rwn, tool_check_max_p_diff=wp, tool_check_max_c95_diff=wc))
        print(f"  {label} seed {seed}: H6 {h6[-1]['H6_sd_ratio']:.3f}  sd N1 {sds['N1'][0]:.3f} N2 {sds['N2'][0]:.3f}"
              f"  max-t p95 {sds['N1'][2]:.2f} / {sds['N2'][2]:.2f}  RW min adj p {rwmin:.3f}", flush=True)

R = pd.DataFrame(rows)
R["source"] = "Live, resampled sessions; R after LR8 costs"
R.round(5).to_csv(os.path.join(RUN, "results", "i_n1_seeds.csv"), index=False)
H = pd.DataFrame(h6)
H.round(5).to_csv(os.path.join(RUN, "results", "i_n1_h6.csv"), index=False)

# side by side with C (per seed, N1 / N2 / N1_L3, registered seeds)
C = pd.read_csv(os.path.join(RUN, "results", "c_sel_seeds.csv"))
C = C[(C.population == "arena") & (C.window == "ALL")]
J = R[R.seed_set == "registered"].merge(C, on=["null", "seed", "summary"], suffixes=("_tool", "_C"))
J["d_mean"] = J.null_mean_tool - J.null_mean_C
J["d_sd"] = J.null_sd_tool - J.null_sd_C
J["d_p_above"] = J.p_at_or_above_tool - J.p_at_or_above_C
J[["null", "seed", "summary", "observed_tool", "observed_C", "null_mean_tool", "null_mean_C", "null_sd_tool",
   "null_sd_C", "null_p5_tool", "null_p5_C", "null_p95_tool", "null_p95_C", "p_at_or_above_tool", "p_at_or_above_C",
   "d_mean", "d_sd", "d_p_above"]].round(5).to_csv(os.path.join(RUN, "results", "i_n1_vs_c.csv"), index=False)
for nl in ("N1", "N2", "N1_L3"):
    j = J[J.null == nl]
    print(f"vs C, {nl}: largest |diff| null mean {j.d_mean.abs().max():.4f}, null sd {j.d_sd.abs().max():.4f}, "
          f"p {j.d_p_above.abs().max():.4f}")
print("\n5-seed means (registered seeds), tool:")
print(R[R.seed_set == "registered"].groupby(["null", "summary"])[["observed", "null_mean", "null_sd", "null_p5",
      "null_p95", "p_at_or_above", "p_at_or_below"]].mean().round(4).to_string())
print("\n5-seed means (post hoc own draws), tool:")
print(R[R.seed_set != "registered"].groupby(["null", "summary"])[["observed", "null_mean", "null_sd", "null_p5",
      "null_p95", "p_at_or_above", "p_at_or_below"]].mean().round(4).to_string())
print("\nH6 by seed set:")
print(H.groupby("seed_set")[["H6_sd_ratio", "sd_ratio_lt_m2", "max_t_p95_N1", "max_t_p95_N2", "H6_L3_over_N2",
                             "rw_min_adj_p"]].agg(["mean", "min", "max"]).round(4).T.to_string())
