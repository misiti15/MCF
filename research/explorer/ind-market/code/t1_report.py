"""I11 T1 report: results/T1.md (tables straight from the t1_*.csv files + the plain reading in results/t1_reading.md if present) and two charts.
usage: python t1_report.py RESULTS_DIR CHARTS_DIR. No fit, no configuration. Source of every number: 2-year backtest bars. Educational only - not financial advice."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
RES, CH = Path(sys.argv[1]), Path(sys.argv[2]); CH.mkdir(exist_ok=True, parents=True)
M = pd.read_csv(RES / "t1_main.csv"); C = pd.read_csv(RES / "t1_checks.csv"); J = json.load(open(RES / "t1_run.json")); mo = pd.read_csv(RES / "t1_months.csv")
try: OT = pd.read_csv(RES / "t1_over_ticker.csv")
except Exception: OT = pd.DataFrame()
if "brier_skill" not in OT.columns: OT = pd.DataFrame()
GRP = {**{v: "Compass" for v in ["mk_w60v", "mk_w60c", "mk_c30", "mk_gate1", "mk_chk"]}, **{v: "SPY day type" for v in ["mk_spy950", "mk_bkt", "mk_rngpos", "mk_bkt_held", "spy_fo"]},
       **{v: "QQQ" for v in ["mk_qqq950", "mk_qqq_sign", "qqq_ret1", "mk_qmS950", "mk_agree950"]}, "mk_spy950_bs": "per name", "ret1": "control", "ticker": "control", "bar_of_day": "control"}
ORDER = ["mk_w60v", "mk_w60c", "mk_c30", "mk_gate1", "mk_chk", "mk_spy950", "mk_bkt", "mk_rngpos", "mk_bkt_held", "spy_fo", "mk_qqq950", "mk_qqq_sign", "qqq_ret1", "mk_qmS950", "mk_agree950", "mk_spy950_bs"]
CTRL = ["ret1", "ticker", "bar_of_day"]; A = M.set_index("variant"); f4 = lambda x: "n/a" if pd.isna(x) else f"{x:+.4f}"; f2 = lambda x: "n/a" if pd.isna(x) else f"{x:+.2f}"
def tab(head, rows): return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(x) for x in r) + " |" for r in rows])

o = ["Educational only — not financial advice", "", "# I11 T1: each market-context reading alone (2-year backtest bars)", "",
     f"Source of every number on this page: **2-year backtest bars** (1-min SIP, Hunch's 200 names), walk-forward by month, test months 2025-09..2026-12: "
     f"{J['test_sessions']} sessions, {J['test_rows']:,} rows. Label: next 3-min close > this close (a tie = no; ties are {100 * J['tie_share']:.2f}% of rows; out-of-sample up-rate {100 * J['base_rate_oos']:.2f}%). "
     f"Model: `ielib.Bin1` (20 training-quantile bins or the categories, k = 2000). Skill = 100 x (1 - loss / loss of the training base rate), Brier primary. "
     f"CI and t are clustered by day ({J['df']} df); \"t bar\" uses the date x bar standard error (printed beside it, not used for the verdict). "
     f"Holm over 16 (first step |t| >= {J['holm_first_step_t']:.2f}); queue bar t >= {J['queue_bar_t']}; the 20 x 16 bar is t >= {J['queue_bar_20x16_t']:.2f}.",
     "", f"**Configurations scored in T1: {J['configs']}** ({J['planned']} planned + {J['ticker_baselines']} conditional ticker second baselines; none added, none dropped).", "",
     "This test measures next-bar guess quality only. Nothing here is a gate, a switch or a filter proposal (rule 26).", ""]
rd = RES / "t1_reading.md"
if rd.exists(): o += ["## Plain reading", "", rd.read_text().replace("Educational only — not financial advice", "", 1).strip(), ""]
o += ["## 1. Each reading alone, against the training base rate", "",
      tab(["Reading", "Group", "Brier skill %", "95% CI (day)", "t day", "t bar", "Log-loss skill %", "w/o best day", "w/o top 2 days", "Best-day share", "Hit / majority", "ECE (base)", "Calib. slope", "Holm p", "Holm", "Queue bar"],
          [(f"`{v}`", GRP[v], f4(A.brier_skill[v]), f"[{f4(A.lo[v])}, {f4(A.hi[v])}]", f2(A.t[v]), f2(A.t_bar[v]), f4(A.ll_skill[v]), f4(A.wo_best_day[v]), f4(A.wo_top2_days[v]),
            "n/a" if pd.isna(A.best_day_share[v]) else f"{100 * A.best_day_share[v]:.0f}%", f"{100 * A.hit[v]:.2f} / {100 * A.hit_majority[v]:.2f}", f"{A.ece[v]:.4f} ({A.ece_base[v]:.4f})",
            "n/a" if pd.isna(A.calib_slope[v]) else f"{A.calib_slope[v]:.2f}", "" if v in CTRL else f"{A.p_holm[v]:.3g}", "" if v in CTRL else ("pass" if A.pass_holm[v] else "no"), "" if v in CTRL else ("pass" if A.pass_queue_bar[v] else "no"))
           for v in ORDER + CTRL]), "",
      "Best-day share is shown only when the total is positive. The three controls are outside Holm. Missing share on test rows: " +
      ", ".join(f"`{v}` {100 * A.missing_share[v]:.2f}%" for v in ORDER if A.missing_share[v] > 0) + "; the rest 0.", ""]
K = {k: C[C.kind == k].set_index("variant") for k in C.kind.unique()}
def cell(k, v):
    if k not in K or v not in K[k].index: return ""
    r = K[k].loc[v]; return f"{f4(r.brier_skill)} (t {f2(r.t)})" + (" **Holm**" if bool(r.get("pass_holm", False)) else "")
o += ["## 2. The five checks (and the Compass one-bar lag)", "",
      "Brier skill % (day-clustered t). First-minute = refit on \"next close > the close of the next bar's first minute\" (bounce check). Over `ret1` = joint table against the `ret1`-only table. "
      "Over time of day = against the bar-of-day rate. Changed closes = rows whose next close moved (tie check). Placebo = the same reading taken from another session (whole-session swap): what such a column earns by chance. "
      "**Holm** marks a pass of Holm over 16 inside that column (positive skill required); the placebo and lag columns are described only.", "",
      tab(["Reading", "Alone", "First-minute label", "Over `ret1`", "Over time of day", "Changed closes", "Placebo", "One bar earlier"],
          [(f"`{v}`", f"{f4(A.brier_skill[v])} (t {f2(A.t[v])})" + (" **Holm**" if A.pass_holm[v] else ""), cell("bounce", v), cell("ret1", v), cell("tod", v), cell("tie", v), cell("placebo", v), cell("lag", v)) for v in ORDER]), "",
      "Passes of Holm over 16: alone " + str(int(A.loc[ORDER].pass_holm.sum())) + "; " + "; ".join(f"{n} {int(K[k].pass_holm.sum())}" for k, n in (("bounce", "first-minute label"), ("ret1", "over ret1"), ("tod", "over time of day"), ("tie", "changed closes"))) + ".",
      "Placebo range: " + f"{K['placebo'].brier_skill.min():+.4f}% to {K['placebo'].brier_skill.max():+.4f}% (t {K['placebo'].t.min():+.2f} to {K['placebo'].t.max():+.2f}); {int((K['placebo'].brier_skill > 0).sum())} of 16 above 0.", ""]
if len(OT): o += ["## 2b. Second baseline (readings that pass Holm alone): over the per-ticker rate", "", tab(["Reading", "Brier skill % over the ticker rate", "95% CI", "t day", "w/o top 2 days"], [(f"`{r.variant}`", f4(r.brier_skill), f"[{f4(r.lo)}, {f4(r.hi)}]", f2(r.t), f4(r.wo_top2_days)) for r in OT.itertuples()]), ""]
else: o += ["## 2b. Second baseline (over the per-ticker rate)", "", "Not run: it is conditional on a Holm pass alone, and no reading passed.", ""]
def piv(fn, title, note, kinds=("reading", "control")):
    S = pd.read_csv(RES / fn); S = S[S.kind.isin(kinds)]; b = list(dict.fromkeys(S.bucket)); P = S.set_index(["variant", "bucket"]); nn = S.groupby("bucket").agg(n=("n", "max"), days=("days", "max"))
    return [f"## {title}", "", note + " Rows / sessions per bucket: " + "; ".join(f"{x}: {int(nn.n[x]):,} / {int(nn.days[x])}" for x in b) + ".", "",
            tab(["Reading"] + b, [[f"`{v}`"] + [f"{f4(P.brier_skill[(v, x)])} (t {f2(P.t[(v, x)])})" if (v, x) in P.index else "" for x in b] for v in ORDER + CTRL if v in set(S.variant)]), ""]
o += piv("t1_time.csv", "3. By Hunch's five time buckets (all after 09:50)", "Brier skill % against the training base rate (day-clustered t). A split of the same predictions, no verdict.")
o += piv("t1_daytype.csv", "4a. By hindsight SPY day type: open-to-close terciles", f"Terciles cut on the {J['test_sessions']} test sessions at {J['spy_tercile_cuts_pct'][0]:+.3f}% / {J['spy_tercile_cuts_pct'][1]:+.3f}%. Known only after the close: a report split, never an input.")
o += piv("t1_daytype950.csv", "4b. By hindsight SPY day type: 09:50 to the close at +-0.3%", "The dashboard's day type (SPY from the 09:50 reference to the session's last 1-min close). Known only after the close: a report split, never an input.")
o += piv("t1_betasign.csv", "5a. By the sign of `beta_spy`", "Names that move against SPY (inverse ETFs and other negative-beta names) against the rest; same predictions.")
o += piv("t1_nameclass.csv", "5b. By name class", "I5's classes (`../ind-rs/results/name_class.csv`): 155 single stocks, 34 plain ETFs, 11 leveraged / inverse.")
mm = mo[mo.kind.isin(["reading", "control"])]; months = sorted(mm.bucket.unique()); Pm = mm.pivot(index="variant", columns="bucket", values="brier_skill")
o += ["## 6. By month (16 full test months)", "", "Brier skill % against the training base rate, per calendar month (T4 owns the stability verdict; this is the same predictions).", "",
      tab(["Reading", "Months > 0"] + [x[2:] for x in months], [[f"`{v}`", f"{int((Pm.loc[v] > 0).sum())} of {len(months)}"] + [f"{Pm.loc[v, x]:+.3f}" for x in months] for v in ORDER + CTRL]), "",
      "## Files", "", "`t1_main.csv` (16 readings + 3 controls), `t1_checks.csv` (bounce, over ret1, over time of day, tie, placebo, lag), `t1_over_ticker.csv`, `t1_months.csv`, `t1_time.csv`, `t1_daytype.csv`, `t1_daytype950.csv`, "
      "`t1_betasign.csv`, `t1_nameclass.csv`, `t1_bins.csv` (realised up / down / unchanged share per cell), `t1_scoreboard.txt`, `t1_run.json`. Charts: `../charts/t1_skill.png`, `../charts/t1_months.png`. Code: `../code/t1.py`, `../code/t1_report.py`.", ""]
(RES / "T1.md").write_text("\n".join(o))

# ---- charts (static PNG, light surface; labels carry identity, colour is not the only cue) ----
INK, INK2, GRID, AXIS, BLUE = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#257de0"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK, "text.color": INK, "font.family": "DejaVu Sans"})
names = ORDER + CTRL; y = np.arange(len(names))[::-1]; fig, ax = plt.subplots(figsize=(8.6, 6.4), dpi=130)
ax.axvline(0, color=AXIS, lw=1); ax.set_axisbelow(True); ax.grid(axis="x", color=GRID, lw=.6)
for yy, v in zip(y, names):
    ax.plot([A.lo[v], A.hi[v]], [yy, yy], color=BLUE, lw=2, solid_capstyle="round", zorder=2); ax.plot(A.brier_skill[v], yy, "o", color=BLUE, ms=6.5, mec="white", mew=1, zorder=3)
    if v in K["placebo"].index: ax.plot(K["placebo"].brier_skill[v], yy, "D", mfc="white", mec=INK2, mew=1.2, ms=5, zorder=4)
ax.plot([], [], "o-", color=BLUE, lw=2, ms=6.5, mec="white", label="reading alone, 95% CI clustered by day"); ax.plot([], [], "D", mfc="white", mec=INK2, mew=1.2, ms=5, label="placebo: same reading from another session")
ax.set_yticks(y); ax.set_yticklabels([f"{v}  ({GRP[v]})" for v in names]); ax.axhline(2.5, color=AXIS, lw=.8, ls=(0, (3, 3)))
ax.set_xscale("symlog", linthresh=.02, linscale=1.5); tk = [-.05, -.02, -.01, 0, .01, .02, .05, .1, .2]; ax.set_xticks(tk); ax.set_xticklabels([f"{x:+g}" if x else "0" for x in tk])
ax.set_xlabel("Brier skill against the training base rate, %\n(axis stretched near 0; 0 = no better than always guessing the base rate)")
ax.set_title(f"I11 T1: market-context readings alone, next 3-min bar up\n2-year backtest bars, {J['test_sessions']} test sessions 2025-09..2026-12, {J['test_rows'] / 1e6:.2f}M rows", loc="left", fontsize=10.5)
ax.legend(loc="lower right", frameon=False, fontsize=8.5)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.tick_params(axis="y", length=0); fig.text(.01, .008, "Educational only — not financial advice. Controls below the dashed line.", fontsize=7.5, color=INK2); fig.tight_layout(rect=(0, .02, 1, 1)); fig.savefig(CH / "t1_skill.png"); plt.close(fig)

Z = Pm.loc[ORDER + CTRL, months].to_numpy(); lim = float(np.nanpercentile(np.abs(Pm.loc[ORDER, months].to_numpy()), 98)); cmap = LinearSegmentedColormap.from_list("div", ["#dc3c3d", "#efefef", "#257de0"])
fig, ax = plt.subplots(figsize=(10.2, 6.2), dpi=130); im = ax.imshow(np.clip(Z, -lim, lim), cmap=cmap, norm=TwoSlopeNorm(0, -lim, lim), aspect="auto")
ax.set_xticks(range(len(months))); ax.set_xticklabels([x[2:] for x in months], rotation=0, fontsize=8); ax.set_yticks(range(len(names))); ax.set_yticklabels(names)
ax.set_xticks(np.arange(-.5, len(months)), minor=True); ax.set_yticks(np.arange(-.5, len(names)), minor=True); ax.grid(which="minor", color="white", lw=2); ax.tick_params(which="both", length=0)
for i in range(Z.shape[0]):
    for j in range(Z.shape[1]): ax.text(j, i, f"{Z[i, j]:+.3f}", ha="center", va="center", fontsize=5.8, color="white" if abs(Z[i, j]) > .62 * lim else INK)
ax.axhline(len(ORDER) - .5, color=INK2, lw=1)
for s in ax.spines.values(): s.set_visible(False)
cb = fig.colorbar(im, ax=ax, fraction=.025, pad=.02); cb.outline.set_visible(False); cb.set_label(f"Brier skill % (colour clipped at +-{lim:.3g})", color=INK2)
ax.set_title("I11 T1: Brier skill by month, each reading alone against the training base rate (red = worse than the base rate)\n2-year backtest bars, 16 full test months; controls below the line", loc="left", fontsize=10.5)
fig.text(.01, .008, "Educational only — not financial advice.", fontsize=7.5, color=INK2); fig.tight_layout(rect=(0, .02, 1, 1)); fig.savefig(CH / "t1_months.png"); plt.close(fig)
print("wrote", RES / "T1.md", "and 2 charts")
