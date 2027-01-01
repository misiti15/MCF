"""I14 T1 report: results/T1.md (tables straight from the t1_*.csv files + the plain reading in results/t1_reading.md if present).
usage: python t1_report.py RESULTS_DIR. No fit, no configuration. Source of every number: 2-year backtest bars. Adapted from ../ind-micro/code/t1_report.py.
Educational only - not financial advice."""
import sys, json, os
from pathlib import Path
import pandas as pd
RES = Path(sys.argv[1])
M = pd.read_csv(RES / "t1_main.csv"); C = pd.read_csv(RES / "t1_checks.csv"); J = json.load(open(RES / "t1_run.json")); mo = pd.read_csv(RES / "t1_months.csv"); D = pd.read_csv(RES / "t1_direction.csv").set_index("variant")
assert not J.get("dry") or os.environ.get("DRY"), "DRY output is not a result"
GRP = {**{v: "z-score of the close" for v in ["bb_z20", "bb_z12", "bb_z60", "bb_z12_5m", "kc_z20", "bb_z20d"]}, **{v: "band event" for v in ["bb_out20", "bb_re20", "bb_wick20", "bb_walk20", "bb_dz3"]},
       **{v: "band width" for v in ["bb_width20", "bb_squeeze"]}, "bb_xs20": "across names", "bb_spy20": "market (SPY)", "ret1": "control", "ticker": "control"}
ORDER = ["bb_z20", "bb_z12", "bb_z60", "bb_z12_5m", "kc_z20", "bb_z20d", "bb_out20", "bb_re20", "bb_wick20", "bb_walk20", "bb_dz3", "bb_width20", "bb_squeeze", "bb_xs20", "bb_spy20"]
CTRL = ["ret1", "ticker"]; A = M.set_index("variant"); assert set(ORDER + CTRL) == set(A.index)
f4 = lambda x: "n/a" if pd.isna(x) else f"{x:+.4f}"; f2 = lambda x: "n/a" if pd.isna(x) else f"{x:+.2f}"; sh = lambda x: "n/a" if pd.isna(x) else f"{100 * x:.1f}%"
def tab(head, rows): return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(x) for x in r) + " |" for r in rows])
K = {k: C[C.kind == k].set_index("variant") for k in C.kind.unique()}; NAMES = {"bounce": "first-minute label", "ret1": "on top of `ret1`"}
def cell(k, v, ci=False):
    r = K[k].loc[v]; return f"{f4(r.brier_skill)}" + (f" [{f4(r.lo)}, {f4(r.hi)}]" if ci else "") + f" (t {f2(r.t)})" + (" **Holm**" if bool(r.pass_holm) else "")
hp = J["holm_passes"]; ha = J["holm_passes_all_rows_only"]; q5 = J["ret1_q5_baseline"]
o = ["Educational only — not financial advice", "", "# I14 T1: each Bollinger / band reading alone (2-year backtest bars)", "",
     f"Source of every number on this page: **2-year backtest bars** (1-min SIP, Hunch's 200 names), walk-forward by month, test months 2025-09..2026-12: "
     f"{J['test_sessions']} sessions, {J['test_rows']:,} rows. Label: next 3-min close > this close (a tie = no; ties are {100 * J['tie_share']:.2f}% of rows; out-of-sample up-rate {100 * J['base_rate_oos']:.2f}%). "
     f"Model: `ielib.Bin1` (20 training-quantile bins, or the categories for the 3 category readings, k = 2000; missing = its own cell). Skill = 100 x (1 - loss / loss of the training base rate), Brier primary. "
     f"CI and t are clustered by day ({J['df']} df); \"t bar\" uses the date x bar standard error (printed beside it, not used for the verdict). "
     f"Holm over 15 (first step |t| >= {J['holm_first_step_t']:.2f}, positive skill required); queue bar t >= {J['queue_bar_t']}. "
     f"A Holm or queue-bar pass counts only if it also holds on the rows where the reading exists (critic clarification 1).",
     "", f"**Configurations scored in T1: {J['configs']}** ({J['planned']} planned: 15 readings + 2 controls + 15 after-last-bar + 15 bounce; {J['added']} added, none dropped).", "",
     "This test measures next-bar guess quality only. Nothing here is a gate, a switch or a filter proposal (rule 26). The 15 readings overlap heavily (five are functions of `bb_z20`): several passing together is one finding.", ""]
rd = RES / "t1_reading.md"
if rd.exists(): o += ["## Plain reading", "", rd.read_text().replace("Educational only — not financial advice", "", 1).strip(), ""]
o += ["## 1. Each reading alone, against the training base rate", "",
      tab(["Reading", "Group", "Brier skill %", "95% CI (day)", "t day", "Where the reading exists: skill % (t)", "w/o best day", "Best-day share", "w/o top 2 days", "Holm over 15", "Queue bar (t >= 3.73)"],
          [(f"`{v}`", GRP[v], f4(A.brier_skill[v]), f"[{f4(A.lo[v])}, {f4(A.hi[v])}]", f2(A.t[v]), "" if v in CTRL else f"{f4(A.ex_brier_skill[v])} ({f2(A.ex_t[v])})", f4(A.wo_best_day[v]), sh(A.best_day_share[v]), f4(A.wo_top2_days[v]),
            "" if v in CTRL else ("pass" if A.pass_holm[v] else "no") + f" (p {A.p_holm[v]:.2g}; exists p {A.ex_p_holm[v]:.2g})", "" if v in CTRL else ("pass" if A.pass_queue_bar[v] else "no")) for v in ORDER + CTRL]), "",
      "Best-day share = the best day's part of the total gain over the base rate (shown only when the total is positive). The two controls are outside Holm. "
      "\"Where the reading exists\" = the same predictions scored only on rows with a value (for `bb_z60` and `bb_z12_5m` that drops the bars before 10:30, whose missing cell would otherwise score the early-session base rate).", "",
      "### Companion numbers of the same fits", "",
      tab(["Reading", "t bar", "Log-loss skill %", "Days better", "Hit / majority %", "ECE (base rate's)", "Calib. slope", "Cells", "Missing"],
          [(f"`{v}`", f2(A.t_bar[v]), f4(A.ll_skill[v]), f"{100 * A.days_better[v]:.0f}%", f"{100 * A.hit[v]:.2f} / {100 * A.hit_majority[v]:.2f}", f"{A.ece[v]:.4f} ({A.ece_base[v]:.4f})",
            "n/a" if pd.isna(A.calib_slope[v]) else f"{A.calib_slope[v]:.2f}", "" if v in CTRL else int(A.cells_max[v]), "" if v in CTRL else f"{100 * A.missing_share[v]:.2f}%") for v in ORDER + CTRL]), "",
      "Hit = share of rows where guessing \"up\" when P > 0.5 was right; majority = always guessing the training majority. Calibration slope 1 = well calibrated. Cells counts the missing cell.", "",
      "## 2. The two checks, all 15 readings", "",
      "Brier skill % [95% CI] (day-clustered t). **On top of `ret1`** = the after-last-bar control: 5 `ret1` quintiles (cut on training rows) x the reading's cells, k = 2000, against `ret1` alone in the same 5 quintiles "
      f"(that baseline itself scores {f4(q5['brier_skill'])}% over the base rate, t {f2(q5['t'])}; the 20-bin `ret1` control is in table 1). "
      "**First-minute label** = bounce check: a separate fit on \"next close > the close of the next bar's own first minute\", against that label's own base rate "
      f"(out-of-sample up-rate {100 * J['base_rate_firstmin_oos']:.2f}%; {J['rows_without_first_minute']:,} rows without a first-minute trade are left out). **Holm** marks a pass of Holm over 15 inside that column.", "",
      tab(["Reading", "Alone", "On top of `ret1`", "Same, where the reading exists", "First-minute label", "Same, where the reading exists"],
          [(f"`{v}`", f"{f4(A.brier_skill[v])} [{f4(A.lo[v])}, {f4(A.hi[v])}] (t {f2(A.t[v])})" + (" **Holm**" if A.pass_holm[v] else ""), cell("ret1", v, 1), f"{f4(K['ret1'].ex_brier_skill[v])} (t {f2(K['ret1'].ex_t[v])})",
            cell("bounce", v, 1), f"{f4(K['bounce'].ex_brier_skill[v])} (t {f2(K['bounce'].ex_t[v])})") for v in ORDER]), "",
      f"Passes of Holm over 15 (all rows and rows where the reading exists): alone {hp['reading']}; on top of `ret1` {hp['ret1']}; first-minute label {hp['bounce']}. "
      f"On all rows only: alone {ha['reading']}; on top of `ret1` {ha['ret1']}; first-minute {ha['bounce']}. Queue bar alone: {int(A.loc[ORDER].pass_queue_bar.sum())}.", "",
      "Without the best day / without the top 2 days, per check (Brier skill %), and log-loss skill:", "",
      tab(["Reading", "Alone: w/o best / top 2", "On top of `ret1`: w/o best / top 2 (best-day share)", "First-minute: w/o best / top 2 (best-day share)", "Log-loss: alone / on `ret1` / first-minute"],
          [(f"`{v}`", f"{f4(A.wo_best_day[v])} / {f4(A.wo_top2_days[v])}") + tuple(f"{f4(K[k].wo_best_day[v])} / {f4(K[k].wo_top2_days[v])} ({sh(K[k].best_day_share[v])})" for k in ("ret1", "bounce"))
           + (f"{f4(A.ll_skill[v])} / {f4(K['ret1'].ll_skill[v])} / {f4(K['bounce'].ll_skill[v])}",) for v in ORDER]), ""]
P = [v for v in ORDER if A.pass_holm[v]]
o += ["## 2b. Every reading that passes Holm alone, with its label (critic clarification 3)", ""]
if P:
    for v in P:
        echo = not (K["ret1"].lo[v] > 0) or not (K["bounce"].brier_skill[v] > 0)
        o.append(f"- `{v}` — **WEAK{' (last-bar echo / bounce)' if echo else ''}**: alone {f4(A.brier_skill[v])}% [{f4(A.lo[v])}, {f4(A.hi[v])}], t {f2(A.t[v])}" + (", passes the queue bar" if A.pass_queue_bar[v] else ", below the queue bar") +
                 f"; without the best day {f4(A.wo_best_day[v])}% (best day's share {sh(A.best_day_share[v])}), without the top 2 days {f4(A.wo_top2_days[v])}%; "
                 + "; ".join(f"{NAMES[k]} {f4(K[k].brier_skill[v])}% [{f4(K[k].lo[v])}, {f4(K[k].hi[v])}] (t {f2(K[k].t[v])}{', Holm' if K[k].pass_holm[v] else ''})" for k in ("ret1", "bounce")) + ".")
    o += ["", "The label \"last-bar echo / bounce\" is given when the after-last-bar CI is not above 0 or the first-minute skill is <= 0. The verdict word for the whole indicator is set after T2."]
else: o.append("No reading passed Holm alone.")
o += ["", "## 3. Direction of the link (described, not a configuration)", "",
      "Realised share of next bars that closed up in the top quarter of each reading's cells minus the bottom quarter, in percentage points, day-clustered t. "
      "Above 0 = a high reading was followed by more up bars (continuation, for a signed reading); below 0 = fewer (reversal / fade). The same difference on the first-minute label is next to it. "
      "For the three categories top = +1, bottom = -1. `bb_width20` and `bb_squeeze` are unsigned (high = wide bands).", "",
      tab(["Reading", "Link", "Up-rate top / bottom cells %", "Top - bottom, pts (t)", "First-minute label: top / bottom %", "Same, pts (t)", "Mean next move top / bottom, bp", "Rows in top / bottom"],
          [(f"`{v}`", D.link[v], f"{D.up_top_M1[v]:.2f} / {D.up_bottom_M1[v]:.2f}", f"{D.diff_pts_M1[v]:+.2f} ({f2(D.diff_t_M1[v])})", f"{D.up_top_skip[v]:.2f} / {D.up_bottom_skip[v]:.2f}", f"{D.diff_pts_skip[v]:+.2f} ({f2(D.diff_t_skip[v])})",
            f"{D.mean_next_bp_top[v]:+.3f} / {D.mean_next_bp_bottom[v]:+.3f}", f"{100 * D.share_top[v]:.1f}% / {100 * D.share_bottom[v]:.1f}%") for v in ORDER]), "",
      "Per-cell detail (realised up / down / unchanged share of each cell, and the first-minute lean): `t1_bins.csv`.", ""]
def piv(fn, title, note):
    S = pd.read_csv(RES / fn); S = S[S.kind.isin(["reading", "control"])]; b = list(dict.fromkeys(S.bucket)); Pv = S.set_index(["variant", "bucket"]); nn = S.groupby("bucket").agg(n=("n", "max"), days=("days", "max"))
    return [f"## {title}", "", note + " Rows / sessions per bucket: " + "; ".join(f"{x}: {int(nn.n[x]):,} / {int(nn.days[x])}" for x in b) + ".", "",
            tab(["Reading"] + b, [[f"`{v}`"] + [f"{f4(Pv.brier_skill[(v, x)])} (t {f2(Pv.t[(v, x)])})" if (v, x) in Pv.index else "" for x in b] for v in ORDER + CTRL if v in set(S.variant)]), ""]
o += piv("t1_time.csv", "4. By Hunch's five time buckets (all after 09:50)", "Brier skill % against the training base rate (day-clustered t). A split of the same predictions, no verdict.")
o += piv("t1_daytype.csv", "5. By hindsight SPY day type: open-to-close terciles", f"Terciles cut on the {J['test_sessions']} test sessions at {J['spy_tercile_cuts_pct'][0]:+.3f}% / {J['spy_tercile_cuts_pct'][1]:+.3f}%. Known only after the close: a report split, never an input.")
mm = mo[mo.kind.isin(["reading", "control"])]; months = sorted(mm.bucket.unique()); Pm = mm.pivot(index="variant", columns="bucket", values="brier_skill")
o += ["## 6. By month (16 full test months)", "", "Brier skill % against the training base rate, per calendar month (T4 owns the stability verdict; these are the same predictions).", "",
      tab(["Reading", "Months > 0"] + [x[2:] for x in months], [[f"`{v}`", f"{int((Pm.loc[v] > 0).sum())} of {len(months)}"] + [f"{Pm.loc[v, x]:+.3f}" for x in months] for v in ORDER + CTRL]), ""]
R1 = mo[mo.kind == "ret1"].pivot(index="variant", columns="bucket", values="brier_skill"); BN = mo[mo.kind == "bounce"].pivot(index="variant", columns="bucket", values="brier_skill")
o += ["Months above 0 in the check tables: " + "; ".join(f"`{v}` on top of `ret1` {int((R1.loc[v] > 0).sum())}, first-minute {int((BN.loc[v] > 0).sum())}" for v in ORDER) + " (of 16).", "",
      "## Files", "", "`t1_main.csv` (15 readings + 2 controls; `ex_` columns = rows where the reading exists), `t1_checks.csv` (bounce, on top of ret1), `t1_direction.csv`, `t1_bins.csv`, `t1_months.csv`, `t1_time.csv`, `t1_daytype.csv` "
      "(the split files hold every kind of fit: column `kind`), `t1_scoreboard.txt`, `t1_run.json`. Code: `../code/t1.py`, `../code/t1_report.py`.", ""]
(RES / "T1.md").write_text("\n".join(o)); print("wrote", RES / "T1.md")
