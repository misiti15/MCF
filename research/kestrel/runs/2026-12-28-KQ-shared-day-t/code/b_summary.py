"""KQ-02 analyst B: class summaries, headline table and the post hoc Newey-West check on the day-mean series.
Reads results/b_units.csv (+ lots for the post hoc line). Source: Live, R after LR8 costs.
Educational only - not financial advice."""
import numpy as np, pandas as pd, os
from b_common import *

R = pd.read_csv(os.path.join(RES, "b_units.csv"))
order = ["BOOK", "SIDE", "ORIGIN_SIDE", "FG", "FG_SIDE", "SETUP"]
rows = []
for (pop, w, cls), g in R.groupby(["population", "window", "unit_class"]):
    q = lambda c, p: float(np.nanpercentile(g[c], p)) if g[c].notna().any() else np.nan
    sh = lambda c, lo, hi: float(((g[c] >= lo) & (g[c] < hi)).sum() / g[c].notna().sum()) if g[c].notna().any() else np.nan
    e = g[g.S >= 2]
    rows.append(dict(population=pop, window=w, unit_class=cls, n_units=len(g),
                     IRa_median=q("IRa_analytic", 50), IRa_min=q("IRa_analytic", 0), IRa_max=q("IRa_analytic", 100),
                     IRa_share_ge_1p15=sh("IRa_analytic", 1.15, 1e9), IRa_share_lt_0p90=sh("IRa_analytic", -1e9, 0.90),
                     IRb_median=q("IRb_analytic", 50), IRb_min=q("IRb_analytic", 0), IRb_max=q("IRb_analytic", 100),
                     IRb_share_ge_1p15=sh("IRb_analytic", 1.15, 1e9),
                     sqrt_deff_lot_median=q("sqrt_deff_lot", 50), sqrt_deff_cell_median=q("sqrt_deff_cell", 50),
                     geff_over_D_median=float((g.g_eff / g.D).median()), D_median=float(g.D.median()),
                     n_abs_ta_gt_1p96=int((g.t_a.abs() > 1.96).sum()), n_abs_tb_gt_1p96=int((g.t_b.abs() > 1.96).sum()),
                     n_abs_tc_gt_2=int((g.t_c.abs() > 2).sum()), n_p_c_tD1_lt_05=int((g.p_c_tD1 < 0.05).sum()),
                     n_p_f1_lt_05=int((g.p_f1_tD1 < 0.05).sum()), n_p_f2_lot_lt_05=int((g.p_f2_lot < 0.05).sum()),
                     n_p_f2_day_lt_05=int((g.p_f2_day < 0.05).sum()), expected_by_chance_5pct=0.05 * len(g),
                     n_e_units=len(e), n_e_fallback=int(e.e_flag_fallback.sum()) if len(e) else 0,
                     n_p_e_lt_05=int((e.p_e < 0.05).sum()) if len(e) else 0,
                     se2way_over_seday_median=float((e.se_2way / e.se_day_cr1).median()) if len(e) else np.nan,
                     max_abs_p_f1_minus_f2lot=float((g.p_f1_tD1 - g.p_f2_lot).abs().max()),
                     max_abs_p_c_minus_f2day=float((g.p_c_tD1 - g.p_f2_day).abs().max()),
                     c95_f2_lot_median=q("c95_f2_lot", 50), c95_f2_day_median=q("c95_f2_day", 50),
                     crit_tD1_median=q("crit_tD1", 50)))
C = pd.DataFrame(rows)
C["o"] = C.unit_class.map({k: i for i, k in enumerate(order)})
C = C.sort_values(["population", "window", "o"]).drop(columns="o")
C.to_csv(os.path.join(RES, "b_class_summary.csv"), index=False, float_format="%.5g")

# post hoc, not pre-registered: Newey-West (Bartlett, m = 3) SE of the day-mean estimator over SE_dayw
L = load_lots(); ph = []
for pop, w in (("arena", "ALL"), ("arena", "PRE"), ("graveyard", "ALL")):
    Y = popwin(L, pop, w)
    for unit in ("book", "long", "short"):
        x = Y if unit == "book" else Y[Y.side == unit]
        g = x.groupby("date").r.agg(["size", "sum"]).sort_index()
        m = (g["sum"] / g["size"]).values; D = len(m); h = m - m.mean()
        v0 = (h ** 2).sum(); v = v0
        for j in range(1, 4):
            v += 2 * (1 - j / 4) * (h[j:] * h[:-j]).sum()
        ph.append(dict(population=pop, window=w, unit=unit, D=D, nw_ratio_day_mean=np.sqrt(v / v0),
                       acf1=(h[1:] * h[:-1]).sum() / v0))
P = pd.DataFrame(ph); P.to_csv(os.path.join(RES, "b_posthoc_nw_daymean.csv"), index=False, float_format="%.5g")

# headlines
I = pd.read_csv(os.path.join(RES, "b_icc.csv"))
hl = []
for w, tag in (("ALL", "H1-H3"), ("PRE", "H4")):
    b = R[(R.population == "arena") & (R.window == w) & (R.unit_class == "BOOK")].iloc[0]
    ic = I[(I.population == "arena") & (I.window == w) & (I.basis == "raw") & (I.unit == "book")]
    drop = ic[ic.largest_day != "kept"]
    hl.append(dict(headline=tag, window=w, D=b.D, N=b.N, C=b.C,
                   IRa_SEday_over_SElot=b.IRa_analytic, IRa_boot_expected=b.IRa_boot_expected,
                   IRa_sqrt_deff=b.sqrt_deff_lot,
                   IRa_wo_largest_day=float(drop[drop.level == "lots_within_session"].se_ratio.iloc[0]),
                   IRb_sessclu_over_SEcell=b.IRb_analytic, IRb_boot_expected=b.IRb_boot_expected,
                   IRb_sqrt_deff=b.sqrt_deff_cell,
                   IRb_wo_largest_day=float(drop[drop.level == "cells_within_session"].se_ratio.iloc[0]),
                   IRc_CR1_over_SEdayw=1.0, IRc_boot_expected=b.IRc_boot_expected,
                   t_a=b.t_a, t_b=b.t_b, t_c=b.t_c, t_f1=b.t_f1, t_e=b.t_e, t_cell_sessclu=b.t_cell_sessclu))
H = pd.DataFrame(hl); H.to_csv(os.path.join(RES, "b_headlines.csv"), index=False, float_format="%.5g")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
print(H.T.round(4).to_string())
print(C.round(3).T.to_string())
print(P.round(3).to_string())
# configuration counts
pooled = R[R.unit_class != "SETUP"]; st = R[R.unit_class == "SETUP"]
n3 = len(pooled) * 6 + int((pooled.S >= 2).sum()) + len(st) * 5
print("section 3 closed-form statistics:", n3, "| pooled", len(pooled), "with >=2 setups", int((pooled.S >= 2).sum()), "setups", len(st))
print("b flags e fallback", int(pooled[pooled.S >= 2].e_flag_fallback.sum()), "of", int((pooled.S >= 2).sum()))
# IR_c check and misc: setups in ALL arena
a = R[(R.population == "arena") & (R.window == "ALL")]
print(a.groupby("unit_class")[["IRa_analytic", "IRb_analytic"]].describe().round(2).T.to_string())
print(R.groupby("f2_mode").size())
