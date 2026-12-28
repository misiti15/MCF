"""KH-03 costs skeptic, step 7: Analyst B's exploratory DEV row "exchange group, long after up-shocks, 30-minute hold"
(ANALYST_B.md section 6; never frozen, never scored on the holdout, and NOT scored on the holdout here) re-costed
with the measured quote-crossing offsets. DEV rows only. Rough: the offsets are bp-of-price means by name from
2026-06..12 quotes applied to 2025-03..2026-05 trades; BLSH has no sampled quotes and takes the mean of the other
exchange names. Educational only - not financial advice. Robustness check, counted, not a finalist."""
import numpy as np
import pandas as pd

from common import GROUPS, cell_rows, fmt, load, lr8_entry, lr8_fees, lr8_mkt_exit, lr8_stop_exit, tstats

dr, ds = load("dev"), load("dev", "shocks")
nm = pd.read_csv("out/05_offsets_by_name.csv", index_col=0)
h = 30
r = cell_rows(dr, ds, "IBIT_1m_K3", "STK", h, 3)
r = r[r.symbol.isin(GROUPS["EX"]) & (r.side > 0)].copy()
ex = nm.loc[[s for s in GROUPS["EX"] if s in nm.index]]
eo, xo = r.symbol.map(nm.eo).fillna(ex.eo.mean()), r.symbol.map(nm.xo).fillna(ex.xo.mean())
stopped = r[f"t1_stopped_{h}"].astype(bool)
fe = r.F_e
add = lr8_entry(fe) + np.array([lr8_fees(p, s) for p, s in zip(fe, r.session)]) + np.where(
    stopped, lr8_stop_exit(r.t1_fill.fillna(0)), lr8_mkt_exit(fe))
cross = (eo + np.where(stopped, 0, xo)) * fe / 1e4
r["X1"] = (r[f"t1_gross_R_{h}"] * r.one_r - cross - add) / r.one_r
r["X2"] = r.X1 - (np.maximum(0.02, 7.2e-4 * fe) + np.where(stopped, 3e-4 * fe, 0)) / r.one_r
print(f"DEV, exchange group long after up-shocks, 30 min (exploratory row of Analyst B): rows {len(r)}")
for lab, col in (("before costs", f"t1_gross_R_{h}"), ("plain LR8", f"t1_R_lr8_{h}"), ("LR8-strict", f"t1_R_strict_{h}"),
                 ("Q1 quote crossing + LR8", "X1"), ("Q2 MCF fills B", "X2")):
    print(f"  {lab:<26} {fmt(tstats(r, col))}")
print(f"  cost bp: LR8 {r.cost_lr8_bp.mean():.1f}, strict {r.cost_strict_bp.mean():.1f}, Q1 {(r.cost_lr8_bp + eo + xo).mean():.1f}")
print(r.groupby("symbol").apply(lambda z: pd.Series({"n": len(z), "strict_R": z[f"t1_R_strict_{h}"].mean(), "Q1_R": z.X1.mean(),
                                                     "strict_bp": z.cost_strict_bp.mean(), "Q1_bp": (z.cost_lr8_bp + eo[z.index] + xo[z.index]).mean()}),
                                include_groups=False).round(3).to_string())
