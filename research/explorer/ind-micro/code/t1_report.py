"""I12 T1 report: results/T1.md (tables straight from the t1_*.csv files + the plain reading in results/t1_reading.md if present).
usage: python t1_report.py RESULTS_DIR. No fit, no configuration. Source of every number: 2-year backtest bars. Educational only - not financial advice."""
import sys, json
from pathlib import Path
import pandas as pd
RES = Path(sys.argv[1])
M = pd.read_csv(RES / "t1_main.csv"); C = pd.read_csv(RES / "t1_checks.csv"); J = json.load(open(RES / "t1_run.json")); mo = pd.read_csv(RES / "t1_months.csv"); D = pd.read_csv(RES / "t1_direction.csv").set_index("variant")
import os; assert not J.get("dry") or os.environ.get("DRY"), "DRY output is not a result"
GRP = {**{v: "last bar (v2's own)" for v in ["clv0", "body", "uwick", "lwick", "clv1", "m_last_clv"]}, **{v: "last 3 bars" for v in ["ms_clv3", "ms_body3", "ms_pos3", "ms_wick3"]},
       **{v: "streak" for v in ["ms_streak", "ms_hhll", "ms_updn5"]}, **{v: "pattern" for v in ["ms_inout", "ms_engulf", "ms_pin"]}, "ret1": "control", "ticker": "control"}
ORDER = ["clv0", "body", "uwick", "lwick", "clv1", "m_last_clv", "ms_clv3", "ms_body3", "ms_pos3", "ms_wick3", "ms_streak", "ms_hhll", "ms_updn5", "ms_inout", "ms_engulf", "ms_pin"]
CTRL = ["ret1", "ticker"]; A = M.set_index("variant"); assert set(ORDER + CTRL) == set(A.index)
f4 = lambda x: "n/a" if pd.isna(x) else f"{x:+.4f}"; f2 = lambda x: "n/a" if pd.isna(x) else f"{x:+.2f}"; sh = lambda x: "n/a" if pd.isna(x) else f"{100 * x:.1f}%"
def tab(head, rows): return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(x) for x in r) + " |" for r in rows])
K = {k: C[C.kind == k].set_index("variant") for k in C.kind.unique()}; NAMES = {"bounce": "first-minute label", "ret1": "over `ret1`", "ticker": "over the ticker rate", "tie": "changed closes"}
def cell(k, v, ci=False):
    r = K[k].loc[v]; return f"{f4(r.brier_skill)}" + (f" [{f4(r.lo)}, {f4(r.hi)}]" if ci else "") + f" (t {f2(r.t)})" + (" **Holm**" if bool(r.pass_holm) else "")
hp = J["holm_passes"]
o = ["Educational only — not financial advice", "", "# I12 T1: each bar micro-structure reading alone (2-year backtest bars)", "",
     f"Source of every number on this page: **2-year backtest bars** (1-min SIP, Hunch's 200 names), walk-forward by month, test months 2025-09..2026-12: "
     f"{J['test_sessions']} sessions, {J['test_rows']:,} rows. Label: next 3-min close > this close (a tie = no; ties are {100 * J['tie_share']:.2f}% of rows; out-of-sample up-rate {100 * J['base_rate_oos']:.2f}%). "
     f"Model: `ielib.Bin1` (20 training-quantile bins, or the categories for the 6 category readings, k = 2000). Skill = 100 x (1 - loss / loss of the training base rate), Brier primary. "
     f"CI and t are clustered by day ({J['df']} df); \"t bar\" uses the date x bar standard error (printed beside it, not used for the verdict). "
     f"Holm over 16 (first step |t| >= {J['holm_first_step_t']:.2f}, positive skill required); queue bar t >= {J['queue_bar_t']}.",
     "", f"**Configurations scored in T1: {J['configs']}** ({J['planned']} planned: 16 readings + 2 controls + 16 x 4 checks; {J['added']} added, none dropped).", "",
     "This test measures next-bar guess quality only. Nothing here is a gate, a switch or a filter proposal (rule 26).", ""]
rd = RES / "t1_reading.md"
if rd.exists(): o += ["## Plain reading", "", rd.read_text().replace("Educational only — not financial advice", "", 1).strip(), ""]
o += ["## 1. Each reading alone, against the training base rate", "",
      tab(["Reading", "Group", "Brier skill %", "95% CI (day)", "t day", "w/o best day", "Best-day share", "w/o top 2 days", "First-minute (bounce) skill %", "Holm over 16", "Queue bar (t >= 3.73)"],
          [(f"`{v}`", GRP[v], f4(A.brier_skill[v]), f"[{f4(A.lo[v])}, {f4(A.hi[v])}]", f2(A.t[v]), f4(A.wo_best_day[v]), sh(A.best_day_share[v]), f4(A.wo_top2_days[v]),
            "" if v in CTRL else cell("bounce", v), "" if v in CTRL else ("pass" if A.pass_holm[v] else "no") + f" (p {A.p_holm[v]:.2g})", "" if v in CTRL else ("pass" if A.pass_queue_bar[v] else "no")) for v in ORDER + CTRL]), "",
      "Best-day share = the best day's part of the total gain over the base rate (shown only when the total is positive). The two controls are outside Holm. "
      "The first-minute column is a separate fit on \"next close > the close of the next bar's own first minute\", against that label's own base rate; **Holm** there = passes Holm over 16 inside that column.", "",
      "### Companion numbers of the same fits", "",
      tab(["Reading", "t bar", "Log-loss skill %", "Days better", "Hit / majority %", "ECE (base rate's)", "Calib. slope", "Cells", "Missing"],
          [(f"`{v}`", f2(A.t_bar[v]), f4(A.ll_skill[v]), f"{100 * A.days_better[v]:.0f}%", f"{100 * A.hit[v]:.2f} / {100 * A.hit_majority[v]:.2f}", f"{A.ece[v]:.4f} ({A.ece_base[v]:.4f})",
            "n/a" if pd.isna(A.calib_slope[v]) else f"{A.calib_slope[v]:.2f}", "" if v in CTRL else int(A.cells_max[v]), "" if v in CTRL else f"{100 * A.missing_share[v]:.2f}%") for v in ORDER + CTRL]), "",
      "Hit = share of rows where guessing \"up\" when P > 0.5 was right; majority = always guessing the training majority. Calibration slope 1 = well calibrated. Cells counts the missing cell.", "",
      "## 2. The four checks, all 16 readings", "",
      "Brier skill % [95% CI] (day-clustered t). **First-minute** = bounce check (see above). **Over `ret1`** = 20 `ret1` bins x the reading's cells against the `ret1`-only table (\"adds beyond the last bar's move\"). "
      "**Over the ticker rate** = second baseline, the reading's lean added to each name's own up-rate, against that rate. **Changed closes** = refit and scored on rows whose next close moved (tie check). "
      "**Holm** marks a pass of Holm over 16 inside that column (positive skill required).", "",
      tab(["Reading", "Alone", "First-minute label", "Over `ret1`", "Over the ticker rate", "Changed closes"],
          [(f"`{v}`", f"{f4(A.brier_skill[v])} [{f4(A.lo[v])}, {f4(A.hi[v])}] (t {f2(A.t[v])})" + (" **Holm**" if A.pass_holm[v] else ""), cell("bounce", v, 1), cell("ret1", v, 1), cell("ticker", v, 1), cell("tie", v, 1)) for v in ORDER]), "",
      f"Passes of Holm over 16: alone {hp['reading']}; first-minute label {hp['bounce']}; over `ret1` {hp['ret1']}; over the ticker rate {hp['ticker']}; changed closes {hp['tie']}. Queue bar alone: {int(A.loc[ORDER].pass_queue_bar.sum())}.", "",
      "Without the top 2 days, per check (Brier skill %):", "",
      tab(["Reading", "Alone", "First-minute label", "Over `ret1`", "Over the ticker rate", "Changed closes"], [(f"`{v}`", f4(A.wo_top2_days[v])) + tuple(f4(K[k].wo_top2_days[v]) for k in ("bounce", "ret1", "ticker", "tie")) for v in ORDER]), ""]
P = [v for v in ORDER if A.pass_holm[v]]
o += ["## 2b. Every reading that passes Holm alone, with its four check numbers", ""]
if P:
    for v in P:
        o.append(f"- `{v}` alone {f4(A.brier_skill[v])}% [{f4(A.lo[v])}, {f4(A.hi[v])}], t {f2(A.t[v])}" + (", passes the queue bar" if A.pass_queue_bar[v] else ", below the queue bar") +
                 f"; without the best day {f4(A.wo_best_day[v])}% (best day's share {sh(A.best_day_share[v])}), without the top 2 days {f4(A.wo_top2_days[v])}%; "
                 + "; ".join(f"{NAMES[k]} {f4(K[k].brier_skill[v])}% (t {f2(K[k].t[v])}{', Holm' if K[k].pass_holm[v] else ''})" for k in ("bounce", "ret1", "ticker", "tie")) + ".")
else: o.append("No reading passed Holm alone.")
o += ["", "## 3. Direction of the link (described, not a configuration)", "",
      "Realised share of next bars that closed up in the top quarter of each reading's cells minus the bottom quarter, in percentage points, day-clustered t. "
      "Above 0 = a high reading was followed by more up bars (continuation, for a signed reading); below 0 = fewer (reversal). The same difference on the first-minute label and on changed-close rows is next to it. "
      "For `uwick` / `lwick` a high value means a long wick, so \"reversal\" for `uwick` means fewer up bars after a long upper wick.", "",
      tab(["Reading", "Link", "Up-rate top / bottom cells %", "Top - bottom, pts (t)", "Same, first-minute label (t)", "Same, changed closes (t)", "Mean next move top / bottom, bp", "Rows in top / bottom"],
          [(f"`{v}`", D.link[v], f"{D.up_top_M1[v]:.2f} / {D.up_bottom_M1[v]:.2f}", f"{D.diff_pts_M1[v]:+.2f} ({f2(D.diff_t_M1[v])})", f"{D.diff_pts_skip[v]:+.2f} ({f2(D.diff_t_skip[v])})", f"{D.diff_pts_tie[v]:+.2f} ({f2(D.diff_t_tie[v])})",
            f"{D.mean_next_bp_top[v]:+.3f} / {D.mean_next_bp_bottom[v]:+.3f}", f"{100 * D.share_top[v]:.1f}% / {100 * D.share_bottom[v]:.1f}%") for v in ORDER]), "",
      "Per-cell detail (realised up / down / unchanged share of each cell): `t1_bins.csv`.", ""]
def piv(fn, title, note):
    S = pd.read_csv(RES / fn); S = S[S.kind.isin(["reading", "control"])]; b = list(dict.fromkeys(S.bucket)); Pv = S.set_index(["variant", "bucket"]); nn = S.groupby("bucket").agg(n=("n", "max"), days=("days", "max"))
    return [f"## {title}", "", note + " Rows / sessions per bucket: " + "; ".join(f"{x}: {int(nn.n[x]):,} / {int(nn.days[x])}" for x in b) + ".", "",
            tab(["Reading"] + b, [[f"`{v}`"] + [f"{f4(Pv.brier_skill[(v, x)])} (t {f2(Pv.t[(v, x)])})" if (v, x) in Pv.index else "" for x in b] for v in ORDER + CTRL if v in set(S.variant)]), ""]
o += piv("t1_time.csv", "4. By Hunch's five time buckets (all after 09:50)", "Brier skill % against the training base rate (day-clustered t). A split of the same predictions, no verdict.")
o += piv("t1_daytype.csv", "5. By hindsight SPY day type: open-to-close terciles", f"Terciles cut on the {J['test_sessions']} test sessions at {J['spy_tercile_cuts_pct'][0]:+.3f}% / {J['spy_tercile_cuts_pct'][1]:+.3f}%. Known only after the close: a report split, never an input.")
tc = J["tick_bp_tercile_cuts_by_fold"]; lo_ = [x[0] for x in tc.values()]; hi_ = [x[1] for x in tc.values()]
o += piv("t1_ticksize.csv", "6. By tick size", f"One cent as a share of the price (`tick_bp`), terciles cut on each fold's training rows (cuts ranged {min(lo_):.2f}-{max(lo_):.2f} bp and {min(hi_):.2f}-{max(hi_):.2f} bp over the 16 folds). Large tick = low-priced names, where a 3-minute range is only a few cents. No verdict.")
mm = mo[mo.kind.isin(["reading", "control"])]; months = sorted(mm.bucket.unique()); Pm = mm.pivot(index="variant", columns="bucket", values="brier_skill")
o += ["## 7. By month (16 full test months)", "", "Brier skill % against the training base rate, per calendar month (T4 owns the stability verdict; these are the same predictions).", "",
      tab(["Reading", "Months > 0"] + [x[2:] for x in months], [[f"`{v}`", f"{int((Pm.loc[v] > 0).sum())} of {len(months)}"] + [f"{Pm.loc[v, x]:+.3f}" for x in months] for v in ORDER + CTRL]), ""]
R1 = mo[mo.kind == "ret1"].pivot(index="variant", columns="bucket", values="brier_skill"); BN = mo[mo.kind == "bounce"].pivot(index="variant", columns="bucket", values="brier_skill")
o += ["Months above 0 in the check tables: " + "; ".join(f"`{v}` over `ret1` {int((R1.loc[v] > 0).sum())}, first-minute {int((BN.loc[v] > 0).sum())}" for v in ORDER) + " (of 16).", "",
      "## Files", "", "`t1_main.csv` (16 readings + 2 controls), `t1_checks.csv` (bounce, over ret1, over ticker, tie), `t1_direction.csv`, `t1_bins.csv`, `t1_months.csv`, `t1_time.csv`, `t1_daytype.csv`, `t1_ticksize.csv` "
      "(the split files hold every kind of fit), `t1_scoreboard.txt`, `t1_run.json`. Code: `../code/t1.py`, `../code/t1_report.py`.", ""]
(RES / "T1.md").write_text("\n".join(o)); print("wrote", RES / "T1.md")
