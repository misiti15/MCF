"""I12 T4 (I11's t4_report.py; section 4 is filled from t4_models_*.csv when they exist): writes results/T4.md from the t4_*.csv tables (no fit, no new number). usage: t4_report.py RESULTS_DIR. Educational only - not financial advice."""
import sys; from pathlib import Path; import pandas as pd, numpy as np
R = Path(sys.argv[1]); T = pd.read_csv(R / "t4_horizon.csv"); M = pd.read_csv(R / "t4_months.csv"); F = pd.read_csv(R / "t4_flip.csv"); H = pd.read_csv(R / "t4_halves.csv"); order = list(dict.fromkeys(T.reading)); f = lambda x, d=4: f"{x:+.{d}f}"
def tab(head, rows): return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows])
g = lambda l: T[T.label == l].set_index("reading")
LN = {"h1": "next bar (h = 1, T1's fit again)", "h2": "2 bars later (h = 2)", "h3": "3 bars later (h = 3)", "m2": "bar 2 alone", "m3": "bar 3 alone"}
o = ["Educational only — not financial advice", "", "# I12 bar micro-structure, Test 4: stability (months, horizons, direction flips)", ""]
o += [open(Path(__file__).parent / "t4_head.txt").read().rstrip(), ""]
o += ["## 1. Horizons: each reading alone, against its own base rate", "", "Source: 2-year backtest bars. Brier skill in % with the day-clustered 95% CI (336 days); `t` = day-clustered, `t bar` = clustered by date x bar. `ielib.Bin1`, same folds as T1.", ""]
o += [tab(["Reading", "h = 1", "h = 2", "h = 3", "bar 2 alone", "bar 3 alone"], [[f"`{r}`"] + [f"{f(g(l).skill[r])} [{f(g(l).lo[r])}, {f(g(l).hi[r])}] t {g(l).t[r]:.2f} / t bar {g(l).t_bar[r]:.2f}" for l in LN] for r in order]), ""]
o += ["Same fits, companion numbers (h = 1 / h = 2 / h = 3): without the best day, without the top 2 days, log-loss skill, and skill on the rows that have all three labels.", ""]
o += [tab(["Reading", "w/o best day", "w/o top 2 days", "log-loss skill", "common rows"], [[f"`{r}`"] + [" / ".join(f(g(l)[c][r]) for l in ("h1", "h2", "h3")) for c in ("wo_best_day", "wo_top2_days", "logloss_skill", "common_rows_skill")] for r in order]), ""]
o += ["Rows scored: " + ", ".join(f"{LN[l]} {int(g(l).n.iloc[0]):,}" for l in LN) + ". \"Best day's share\" is not defined when the total is below 0, so it is not shown.", ""]
o += ["## 2. Months: each reading alone, next bar (h = 1)", "", "Source: 2-year backtest bars. Brier skill in % per calendar month; all 16 months are full. Bars from the plan: 12 of 16 (STRONG), 10 of 16 (USEFUL).", ""]
p = M[M.label == "h1"].pivot(index="reading", columns="month", values="brier_skill").loc[order]
o += [tab(["Reading"] + [c[2:] for c in p.columns] + ["months > 0", "worst", "best", "months with calibration slope <= 0"], [[f"`{r}`"] + [f(v, 3) for v in p.loc[r]] + [f"{int(g('h1').months_pos[r])} of 16", f(g('h1').worst_month[r], 3), f(g('h1').best_month[r], 3), int(g('h1').months_slope_neg[r])] for r in order]), ""]
o += ["Months above 0 at the other labels (of 16):", "", tab(["Reading"] + list(LN.values()), [[f"`{r}`"] + [int(g(l).months_pos[r]) for l in LN] for r in order]), ""]
o += ["![skill by reading](../charts/t4_skill_by_reading.png)", "", "![monthly skill](../charts/t4_monthly_skill.png)", "", "![skill by horizon](../charts/t4_skill_by_horizon.png)", ""]
o += ["## 3. Direction: does it flip?", "", "Direction = up-rate of the next bar in the reading's top fifth minus its bottom fifth, in points (fifths cut on training rows; categories: highest against lowest cells). Splits of the h = 1 predictions, no new fit. Month t values are day-clustered on about 21 days each.", ""]
x = F[F.label == "h1"].set_index("reading"); h = H[H.label == "h1"].set_index("reading")
o += [tab(["Reading", "months + / -", "sign changes month to month (of 15)", "months t > 1.96 / t < -1.96", "lowest .. highest month", "median month", "plain mean", "all 16 months pooled (t)", "first 8 months (t)", "last 8 months (t)", "halves differ, z", "sign flips between halves"],
          [[f"`{r}`", f"{x.months_plus[r]} / {x.months_minus[r]}", x.sign_changes[r], f"{x.sig_plus[r]} / {x.sig_minus[r]}", f"{f(x.min_pts[r], 2)} .. {f(x.max_pts[r], 2)}", f(x.median_pts[r], 2), f(x.plain_mean_pts[r], 2), f"{f(x.pooled_pts[r], 2)} ({x.pooled_t[r]:.2f})", f"{f(h.h1_spread_pts[r], 2)} ({h.h1_spread_t[r]:.2f})", f"{f(h.h2_spread_pts[r], 2)} ({h.h2_spread_t[r]:.2f})", f"{h.diff_z[r]:.2f}", "yes" if h.spread_sign_flips[r] else "no"] for r in order]), ""]
o += ["Brier skill by half (h = 1, day-clustered 95% CI; first 8 months = 2025-09..2026-04, 167 days; last 8 = 2026-05..2026-12, 169 days):", ""]
o += [tab(["Reading", "first 8 months", "last 8 months"], [[f"`{r}`", f"{f(h.h1_skill[r])} [{f(h.h1_lo[r])}, {f(h.h1_hi[r])}]", f"{f(h.h2_skill[r])} [{f(h.h2_lo[r])}, {f(h.h2_hi[r])}]"] for r in order]), ""]
k = F.groupby("label", sort=False).agg(a=("sig_plus", "sum"), b=("sig_minus", "sum"), c=("sign_changes", "mean"), p=("p_same", lambda s: int((s < 0.05).sum())), q=("p_same", lambda s: int((s < 0.05 / 16).sum()))); hh = H.groupby("label", sort=False).agg(fl=("spread_sign_flips", "sum"), op=("both_sig_opposite", "sum"), z=("diff_z", lambda s: s.abs().max()))
o += ["All five labels (16 readings each):", "", tab(["Label", "month cells t > 1.96", "month cells t < -1.96", "mean sign changes (of 15)", "readings whose months differ (Q test p < 0.05)", "same, Holm first step (p < 0.05 / 16)", "readings whose sign flips between halves", "significant in both halves with opposite signs", "largest |z| between halves"],
          [[LN[l], int(k.a[l]), int(k.b[l]), f"{k.c[l]:.1f}", k.p[l], k.q[l], int(hh.fl[l]), int(hh.op[l]), f"{hh.z[l]:.2f}"] for l in LN]), ""]
o += [open(Path(__file__).parent / "t4_notes.txt").read().rstrip(), ""]
o += ["## 4. PLUS over FULL and FULL over NOMICRO: months and horizons (the h = 1 models from T2)", ""]
if (R / "t4_models_horizon.csv").exists():
    mh, mm = pd.read_csv(R / "t4_models_horizon.csv"), pd.read_csv(R / "t4_models_months.csv")
    o += ["Source: 2-year backtest bars; the T2 analyst's saved predictions (fitted on the next bar), paired Brier skill in % on the same rows, day-clustered 95% CI. h = 2, 3 score the SAME h = 1 probabilities against the longer labels. Bars: 12 of 16 months (STRONG), 10 of 16 (USEFUL).", ""]
    o += [tab(["Comparison", "label", "skill [95% CI]", "t / t bar", "w/o best day", "log-loss skill", "months above 0 (of 16)", "worst .. best month", "part that is only a level shift"],
              [[r.comparison, f"h = {r.h}", f"{f(r.skill)} [{f(r.lo)}, {f(r.hi)}]", f"{r.t:.2f} / {r.t_bar:.2f}", f(r.wo_best_day), f(r.logloss_skill), int(r.months_pos), f"{f(r.worst_month, 3)} .. {f(r.best_month, 3)}", f(r.level_shift_part)] for r in mh.itertuples()]), ""]
    pm = mm[mm.h == 1].pivot(index="comparison", columns="month", values="brier_skill"); o += ["Per month, h = 1:", "", tab(["Comparison"] + [c[2:] for c in pm.columns], [[c] + [f(v, 3) for v in pm.loc[c]] for c in pm.index]), ""]
else:
    o += ["**GAP - not run here.** `code/t4_models.py` is ready, but the T2 analyst's prediction files (FULL, NOMICRO, PLUS for 16 months) were not all there when T4 finished. These 4 planned configurations (2 comparisons x h = 2, 3) are **not scored yet**.", "To fill in after `t2.py fit`: `python code/t4_models.py PACK_DIR T2OUT_DIR results`, then `python code/t4_report.py results`.", "",
          tab(["Comparison", "Months above 0 (of 16; bars 12 / 10)", "Skill h = 1 [95% CI]", "h = 2", "h = 3"], [["PLUS over FULL", "_to be joined from T2_", "_T2_", "_not run_", "_not run_"], ["FULL over NOMICRO", "_to be joined from T2_", "_T2_", "_not run_", "_not run_"]]), ""]
o += [open(Path(__file__).parent / "t4_tail.txt").read().rstrip(), ""]
open(R / "T4.md", "w").write("\n".join(o)); print("written", len("\n".join(o)))
