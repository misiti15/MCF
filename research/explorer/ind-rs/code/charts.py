"""I5 charts (I1's charts.py, same look): skill.png and cells.png from RESULTS/t1_main.csv, t2_paired.csv, t1_cells.csv.
usage: charts.py [RESULTS_DIR [CHARTS_DIR]]     default ../results and ../charts; after t1.py, t1_added.py and `t2.py score`.
The titles are neutral on purpose (written before any result); env TITLE1 / TITLE2 replace them with a plain-words finding once the numbers exist.
"Best of 15" is picked from the table (highest skill alone) and is labelled as such. 2-year backtest bars. Educational only - not financial advice."""
import os, sys
from pathlib import Path
import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parents[1] / "results"; C = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parents[1] / "charts"; C.mkdir(exist_ok=True, parents=True)
INK, SEC, GRID, B, O, G = "#191919", "#666666", "#e7e7e7", "#257de0", "#f47230", "#b3b3b3"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.edgecolor": GRID, "xtick.color": SEC, "ytick.color": INK})
NAMES = {"rs_spy950": "vs SPY since 09:50", "rs_qqq950": "vs QQQ since 09:50", "rs_b950": "vs beta x SPY since 09:50", "rs_datr950": "vs SPY since 09:50, in daily ranges", "rs_rank950": "rank of the move since 09:50",
         "rs_open_spy": "vs SPY since the open", "rs_open_univ": "vs the median name since the open", "rs_spy1": "vs SPY, last 3 min", "rs_spy5": "vs SPY, last 15 min", "rs_spy10": "vs SPY, last 30 min", "rs_accel": "change of the 15-min reading",
         "rs_hilo": "new high / low of the line vs SPY", "rs_div": "stock and SPY in opposite directions", "resid_fo": "v2's own: beta-adjusted, since the open", "resid1": "v2's own: beta-adjusted, last bar"}
def frame(ax):
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.tick_params(length=0); ax.set_axisbelow(True)
t = pd.read_csv(R / "t1_main.csv").query("label=='M1'").set_index("variant"); p = pd.read_csv(R / "t2_paired.csv").query("label=='M1'").set_index("cmp"); n_days = int(t.days.max())
foot = f"2-year backtest bars, Hunch's 200 names, 2025-09 to 2026-12-24, {n_days} test sessions. Educational only - not financial advice."
# 1: skill
best = t[t.kind == "reading"].brier_skill.idxmax(); rows = [("Hunch v2-like model (all inputs)", *p.loc["FULL over base rate", ["brier_skill", "brier_lo", "brier_hi"]], G),
        ("Each stock's own usual up rate", *t.loc["ticker", ["brier_skill", "lo", "hi"]], G), ("Last bar's move alone", *t.loc["ret1", ["brier_skill", "lo", "hi"]], G), ("Own move since 09:50 (no market leg)", *t.loc["ctl_own950", ["brier_skill", "lo", "hi"]], G),
        ("Relative strength: " + NAMES["rs_spy950"], *t.loc["rs_spy950", ["brier_skill", "lo", "hi"]], B)]
if best != "rs_spy950": rows.append((f"Best of 15: {NAMES[best]}", *t.loc[best, ["brier_skill", "lo", "hi"]], B))
f, ax = plt.subplots(figsize=(9, 4.6), dpi=160); f.subplots_adjust(left=.36, right=.95, top=.79, bottom=.19); frame(ax); xm = max(max(r[3] for r in rows), 0.01)
for i, (n, s, lo, hi, c) in enumerate(rows):
    y = len(rows) - 1 - i; ax.barh(y, s, height=.42, color=c); ax.plot([lo, hi], [y, y], color=INK, lw=1.2); ax.text(max(hi, s, 0) + .015 * xm, y, f"{s:+.4f}%" if abs(s) < .01 else f"{s:+.3f}%", va="center", fontsize=11)
ax.set_yticks(range(len(rows)), [r[0] for r in rows][::-1]); ax.set_xlim(min(min(r[2] for r in rows), 0) - .03 * xm, 1.2 * xm); ax.axvline(0, color=SEC, lw=.8); ax.grid(axis="x", color=GRID, lw=.8)
ax.set_xlabel("Improvement over always guessing the average up rate (Brier skill, %)", color=SEC)
f.text(.02, .93, os.environ.get("TITLE1", "Relative strength vs SPY: what it tells us about the next bar"), fontsize=14, weight="bold"); f.text(.02, .87, "Blue = relative-strength readings, grey = for comparison. Thin black line = 95% range.", color=SEC)
f.text(.02, .025, foot, fontsize=8.5, color=SEC); f.savefig(C / "skill.png", facecolor="white"); plt.close(f)
# 2: next-bar lean by decile of the headline reading
l = pd.read_csv(R / "t1_cells.csv").query("split=='all' and reading=='rs_spy950'"); Z = [f"decile {j + 1}" for j in range(10)]; N = ["Weakest\n10%"] + [str(j) for j in range(2, 10)] + ["Strongest\n10%"]
f, ax = plt.subplots(figsize=(9, 4.8), dpi=160); f.subplots_adjust(left=.1, right=.97, top=.74, bottom=.24); frame(ax); ax.grid(axis="y", color=GRID, lw=.8); ax.axhline(0, color=SEC, lw=.8)
for lab, c, dx, n in (("whole next bar", B, -.1, "Whole next bar"), ("next bar after its first minute", O, .1, "Next bar after its first minute")):
    d = l[l.label == lab].set_index("cell").reindex(Z); x = [i + dx for i in range(10)]
    ax.vlines(x, d.lean_pts - 1.96 * d.lean_se, d.lean_pts + 1.96 * d.lean_se, color=c, lw=2); ax.scatter(x, d.lean_pts, s=48, color=c, edgecolor="white", linewidth=.6, zorder=3, label=n)
    for i in (0, 9):
        if pd.notna(d.lean_pts.iloc[i]): ax.text(x[i] + (-.09 if dx < 0 else .09), d.lean_pts.iloc[i], f"{d.lean_pts.iloc[i]:+.2f}", ha="right" if dx < 0 else "left", va="center")
ax.set_xticks(range(10), N); ax.set_xlim(-.8, 9.8); ax.set_ylabel("Points of P(up) vs average", color=SEC); ax.set_xlabel("Stock's move since 09:50 minus SPY's (tenths, cut on earlier sessions)", color=SEC)
f.legend(loc="upper left", bbox_to_anchor=(.012, .845), ncol=2, frameon=False, handletextpad=.3)
f.text(.02, .94, os.environ.get("TITLE2", "Next bar after a strong or weak run against SPY"), fontsize=14, weight="bold"); f.text(.02, .875, "How often the next 3-minute bar closes up, against average. Bars = 95% range. Described, not a test.", color=SEC)
f.text(.02, .025, foot, fontsize=8.5, color=SEC); f.savefig(C / "cells.png", facecolor="white"); print("wrote", C / "skill.png", C / "cells.png")
