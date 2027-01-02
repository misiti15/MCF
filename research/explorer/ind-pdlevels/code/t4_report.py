"""I16 T4 part C (ind-bb's t4_report.py adapted: no ret1 refit here, T1's ret1 control is read from t1_months.csv; NOLEV for NOZ; partial T2 files are said to be partial): writes RESULTS/T4.md from the t4_*.csv tables (no fit). usage: t4_report.py RESULTS_DIR     Educational only - not financial advice.
Head text = code/t4_head.md (hand-written after the tables were final). Optional inputs, used when present: t1_main.csv (Holm passers, parity of the h1 refit),
t1_months.csv (parity), t2_months.csv + t2_paired.csv (the two T2 primaries by month; otherwise a marked gap). 2-year backtest bars only."""
import sys; from pathlib import Path; import numpy as np, pandas as pd
R = Path(sys.argv[1]); H = pd.read_csv(R / "t4_horizon.csv"); M = pd.read_csv(R / "t4_months.csv"); F = pd.read_csv(R / "t4_flip.csv"); V = pd.read_csv(R / "t4_halves.csv")
BB = list(H.reading.unique()); assert len(BB) == 15; months = sorted(M.month.unique()); o = []; W = o.append
g = lambda T, v, l: T[(T.reading == v) & (T.label == l)].iloc[0]; has = lambda T, v, l: ((T.reading == v) & (T.label == l)).any()
t1 = pd.read_csv(R / "t1_main.csv") if (R / "t1_main.csv").exists() else None; PASS = None
if t1 is not None:
    a = t1[t1.kind == "reading"].set_index("variant"); PASS = [v for v in BB if bool(a.pass_holm[v])]; QB = [v for v in BB if bool(a.pass_queue_bar[v])]
    d = max(abs(a.brier_skill[v] - g(H, v, "h1").skill) for v in BB); de = max(abs(a.ex_brier_skill[v] - g(H, v, "h1").exists_skill) for v in BB if np.isfinite(a.ex_brier_skill[v]))
    W(f"**Parity with T1 (same fit run twice):** the h = 1 refit here against `t1_main.csv`: largest difference in Brier skill over the 15 readings {d:.6f} points of % (rows where the reading exists: {de:.6f}). T1 Holm passers ({len(PASS)}): {', '.join('`%s`' % v for v in PASS) or 'none'}. Queue bar (t >= 3.73) passers ({len(QB)}): {', '.join('`%s`' % v for v in QB) or 'none'}.")
    if (R / "t1_months.csv").exists():
        tm = pd.read_csv(R / "t1_months.csv"); tm = tm[(tm.kind == "reading") & (tm.split == "month")].set_index(["variant", "bucket"]).brier_skill; mm = M[(M.label == "h1") & M.reading.isin(BB)].set_index(["reading", "month"]).brier_skill
        j = mm.index.intersection(tm.index); W(f" Monthly: {len(j)} reading-months compared with `t1_months.csv`, largest difference {float((mm[j] - tm[j]).abs().max()):.6f}.")
else: W("**T1's `t1_main.csv` was not there when this was written**: Holm passers below are from this run's own h = 1 refit (the same fit as T1's), said so where used.")
W("\n")
def cell(v, l):
    if not has(H, v, l): return "not run (no T1 Holm pass)"
    r = g(H, v, l); return f"{r.skill:+.4f} [{r.lo:+.4f}, {r.hi:+.4f}] t {r.t:.2f} / t bar {r.t_bar:.2f}"
W("## 1. Horizons: each reading alone, against its own base rate\n\nSource: 2-year backtest bars. Brier skill in % with the day-clustered 95% CI (336 days); `t` = day-clustered, `t bar` = clustered by date x bar. `ielib.Bin1`, same folds as T1. h = 1 is T1's fit run again (not a new configuration). Bar 2 / bar 3 alone are run only for T1 Holm passers (plan).\n")
W("| Reading | h = 1 | h = 2 | h = 3 | bar 2 alone | bar 3 alone |\n|---|---|---|---|---|---|")
for v in BB: W(f"| `{v}` | " + " | ".join(cell(v, l) for l in ["h1", "h2", "h3", "m2", "m3"]) + " |")
W("\nSame fits, companion numbers (h = 1 / h = 2 / h = 3): without the best day, without the top 2 days, best day's share of the gain, log-loss skill, skill on rows that have all three labels, and (critic clarification 1) skill on rows where the reading exists with its t and the share of rows that have it.\n")
W("| Reading | w/o best day | w/o top 2 days | best-day share | log-loss skill | common rows | reading exists: skill (t) | rows with reading |\n|---|---|---|---|---|---|---|---|")
tri = lambda v, c, f="%+.4f": " / ".join(("n/a" if not np.isfinite(g(H, v, l)[c]) else f % g(H, v, l)[c]) for l in ["h1", "h2", "h3"])
for v in BB: W(f"| `{v}` | {tri(v, 'wo_best_day')} | {tri(v, 'wo_top2_days')} | {' / '.join('n/a (skill <= 0)' if not np.isfinite(g(H, v, l).best_day_share) or g(H, v, l).skill <= 0 else '%.0f%%' % (100 * g(H, v, l).best_day_share) for l in ['h1', 'h2', 'h3'])} | {tri(v, 'logloss_skill')} | {tri(v, 'common_rows_skill')} | " + " / ".join(f"{g(H, v, l).exists_skill:+.4f} ({g(H, v, l).exists_t:.2f})" for l in ["h1", "h2", "h3"]) + f" | {100 * g(H, v, 'h1').exists_n / g(H, v, 'h1').n:.1f}% |")
W("\nA best-day share above 100% means the gain without that day is negative.\n")
W("## 2. Months: Brier skill per calendar month, next bar (h = 1)\n\nSource: 2-year backtest bars, 16 full test months. Skill in %, x 1000 in the month columns to fit (so +17 = +0.017%). `pos` = months above 0 of 16 (12 = the plan's 75% bar, 10 = the 60% bar); `pos (exists)` = the same on rows where the reading exists.\n")
W("| Reading | " + " | ".join(m[2:] for m in months) + " | pos | pos (exists) | worst | best |\n|" + "---|" * (len(months) + 5))
for v in BB:
    f = M[(M.reading == v) & (M.label == "h1")].set_index("month"); W(f"| `{v}` | " + " | ".join(f"{1000 * f.brier_skill[m]:+.0f}" for m in months) + f" | {int((f.brier_skill > 0).sum())} | {int((f.brier_skill_exists > 0).sum())} | {f.brier_skill.min():+.4f} | {f.brier_skill.max():+.4f} |")
if (R / "t1_months.csv").exists():
    f = pd.read_csv(R / "t1_months.csv"); f = f[(f.variant == "ret1") & (f.kind == "control") & (f.split == "month")].set_index("bucket").brier_skill
    if len(f) == 16: W("| `ret1` (control, T1's fit, from `t1_months.csv`) | " + " | ".join(f"{1000 * f[m]:+.0f}" for m in months) + f" | {int((f > 0).sum())} | - | {f.min():+.4f} | {f.max():+.4f} |")
W("\nMonths positive of 16 at each horizon (all rows):\n\n| Reading | h = 1 | h = 2 | h = 3 | bar 2 alone | bar 3 alone |\n|---|---|---|---|---|---|")
for v in BB: W(f"| `{v}` | " + " | ".join(str(int(g(H, v, l).months_pos)) if has(H, v, l) else "not run" for l in ["h1", "h2", "h3", "m2", "m3"]) + " |")
nb = M[(M.label == "h1") & M.reading.isin(BB)].assign(neg=lambda x: x.brier_skill <= 0).groupby("month").neg.sum(); W("\nReadings at or below the base rate per month (of 15, h = 1): " + ", ".join(f"{m} {int(nb[m])}" for m in months) + ".\n")
W("## 3. Direction by month: does the side that does better switch?\n\nSource: 2-year backtest bars, same fits. Direction = up-rate of the top fifth of the reading minus the bottom fifth (fifths cut on training rows; for the categories: values above the common one against values below it, so `pd_zone` = at or above the middle of yesterday's range against below it, `pd_break` = +1 / +2 against -1 / -2 (break and failed break of the same side pooled), `pd_touch` and `rn_cross` = +1 against -1, `on_round` = yes against no), in points, next bar unless said. Negative = a high reading is followed by an up bar LESS often (fade). `sig` = months with |t| > 1.96 (about 21 days a month, so a loose cut). `p months same` = chi-square test that the 16 monthly spreads are one number (small = months differ in size).\n")
W("| Reading | label | pooled spread (t) | median month | range of months | months - / + | sign changes (of 15) | sig - / + | p months same | return gap, bp |\n|---|---|---|---|---|---|---|---|---|---|")
for v in BB:
    for l in ["h1", "m2", "m3"]:
        if not has(F, v, l): continue
        r = g(F, v, l); W(f"| `{v}` | {dict(h1='next bar', m2='bar 2 alone', m3='bar 3 alone')[l]} | {r.pooled_pts:+.2f} ({r.pooled_t:.1f}) | {r.median_pts:+.2f} | {r.min_pts:+.2f} to {r.max_pts:+.2f} | {int(r.months_minus)} / {int(r.months_plus)} | {int(r.sign_changes)} | {int(r.sig_minus)} / {int(r.sig_plus)} | {r.p_same:.3f} | {r.mean_bp:+.2f} |")
W("\nMonthly spread, next bar, points x 10 (so -23 = -2.3 points):\n\n| Reading | " + " | ".join(m[2:] for m in months) + " |\n|" + "---|" * (len(months) + 1))
for v in BB:
    f = M[(M.reading == v) & (M.label == "h1")].set_index("month"); W(f"| `{v}` | " + " | ".join(f"{10 * f.top_bottom_up_pts[m]:+.0f}" for m in months) + " |")
W("\n## 4. First half against second half of the test period\n\nSource: 2-year backtest bars, same fits, next bar. First half = 2025-09..2026-04 (167 sessions), second = 2026-05..2026-12 (169). Skill in % (day-clustered t); `z` = second minus first over the joint standard error.\n")
W("| Reading | skill 1st half (t) | skill 2nd half (t) | z skill | spread 1st half (t) | spread 2nd half (t) | z spread | sign flips | both significant, opposite |\n|---|---|---|---|---|---|---|---|---|")
for v in BB:
    r = g(V, v, "h1"); W(f"| `{v}` | {r.h1_skill:+.4f} ({r.h1_t:.2f}) | {r.h2_skill:+.4f} ({r.h2_t:.2f}) | {r.skill_diff_z:+.2f} | {r.h1_spread_pts:+.2f} ({r.h1_spread_t:.1f}) | {r.h2_spread_pts:+.2f} ({r.h2_spread_t:.1f}) | {r.diff_z:+.2f} | {'yes' if r.spread_sign_flips else 'no'} | {'yes' if r.both_sig_opposite else 'no'} |")
W("\nHalves at h = 2 / h = 3 (skill 1st half -> 2nd half):\n\n| Reading | h = 2 | h = 3 |\n|---|---|---|")
for v in BB: W(f"| `{v}` | " + " | ".join(f"{g(V, v, l).h1_skill:+.4f} -> {g(V, v, l).h2_skill:+.4f} (z {g(V, v, l).skill_diff_z:+.2f})" for l in ["h2", "h3"]) + " |")
W("\n## 5. The two T2 primaries by month (PLUS over FULL, FULL over NOLEV)\n")
if (R / "t2_months.csv").exists():
    T2 = pd.read_csv(R / "t2_months.csv"); T2 = T2[(T2.label == "M1") & (T2.role == "primary")]; W("Source: 2-year backtest bars, `t2_months.csv` (T2's own fits, not refitted here). Paired Brier skill in %, x 1000 in the month columns.\n"); TH = ("| Comparison | " + " | ".join(m[2:] for m in months) + " | months above 0 | 1st half mean | 2nd half mean |\n|" + "---|" * (len(months) + 4))
    nm2 = T2.month.astype(str).nunique()
    if nm2 < 16: W(f"**PARTIAL: `t2_months.csv` held {nm2} of 16 months when this page was written** (T2 was still fitting). The counts below are of the months present only; for the full 16 see T2.md.\n")
    W(TH)
    hm = lambda f, ms: ("%+.5f" % f[[m for m in ms if m in f.index]].mean()) if any(m in f.index for m in ms) else "n/a"
    for c, f in T2.groupby("cmp", sort=False):
        f = f.set_index("month").brier_skill; f.index = f.index.astype(str); W(f"| {c} | " + " | ".join(f"{1000 * f[m]:+.1f}" if m in f.index else "n/a" for m in months) + f" | {int((f > 0).sum())} of {len(f)} | {hm(f, months[:8])} | {hm(f, months[8:])} |")
    W("\nHalf means are plain means of the monthly skills (not row-weighted); the pooled figure and its CI are in T2's own table.\n")
else: W("**GAP, NOT RUN HERE:** `results/t2_months.csv` did not exist when T4 finished. The writer must fill the months-positive count of PLUS over FULL and FULL over NOLEV (of 16) from T2's own output: see T2.md; nothing on this page stands in for it.\n")
head = (Path(__file__).parent / "t4_head.md").read_text() if (Path(__file__).parent / "t4_head.md").exists() else "Educational only — not financial advice\n\n# I16 T4 (head not written yet)\n"
tail = (Path(__file__).parent / "t4_tail.md").read_text() if (Path(__file__).parent / "t4_tail.md").exists() else ""
(R / "T4.md").write_text(head.rstrip("\n") + "\n\n" + "\n".join(o).replace("\n\n\n", "\n\n") + "\n" + tail); print("wrote", R / "T4.md", len("\n".join(o)))
