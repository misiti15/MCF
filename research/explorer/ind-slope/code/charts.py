"""I9 slope / trend charts (I1's charts.py look): skill.png and cells.png from RESULTS/t1_main.csv, t1_counts.csv, t1_cells.csv and, if it exists, t2_paired.csv.
usage: charts.py RESULTS_DIR CHARTS_DIR      after t1.py (and `t2.py score` for the model bar; without t2_paired.csv that bar is left out and the chart says so).
The titles are neutral on purpose (written before any result); env TITLE1 / TITLE2 replace them with a plain-words finding once the numbers exist.
"Best of 15" is picked from the table (highest skill alone) and is labelled as such. If RESULTS_DIR holds a DRY=1 code test (t1_counts.csv says so) both charts are stamped
"CODE TEST - shuffled labels - not a result". Source of every number: 2-year backtest bars. No configuration is scored here ("configs 0"). Educational only - not financial advice."""
import os, sys
from pathlib import Path
import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R, C = Path(sys.argv[1]), Path(sys.argv[2]); C.mkdir(exist_ok=True, parents=True)
INK, SEC, GRID, B, O, G = "#191919", "#666666", "#e7e7e7", "#257de0", "#f47230", "#b3b3b3"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.edgecolor": GRID, "xtick.color": SEC, "ytick.color": INK})
NAMES = {"ret3": "v2's own: change over the last 3 bars", "fo": "v2's own: move since the open", "s_ema9": "slope of the in-day EMA9", "s_ema21": "slope of the EMA21", "s_sma20": "slope of the 20-bar average",
         "s_emadiff": "fast EMA against slow EMA", "s_pema21": "price against its EMA21", "s_stack": "price / EMA9 / EMA21 stacked", "s_lr6": "fitted line through the last 6 bars", "s_fo_datr": "move since the open, in daily ranges",
         "s_a950": "move since 09:50", "s_emadiff_chg3": "change of fast-against-slow EMA", "s_turn": "the fitted line just turned", "s_xs_lr6": "rank of the fitted line among the 200 names", "u_lr6": "steepness of the fitted line, no side"}
def frame(ax):
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.tick_params(length=0); ax.set_axisbelow(True)
t = pd.read_csv(R / "t1_main.csv").query("label=='M1'").set_index("variant"); cn = pd.read_csv(R / "t1_counts.csv").iloc[0]; dry = bool(cn.dry); stamp = "CODE TEST - shuffled labels - not a result. " if dry else ""
foot = f"{stamp}2-year backtest bars, Hunch's 200 names, {cn.first_session} to {cn.last_session}, {int(cn.test_sessions)} test sessions. Educational only - not financial advice."
# 1: skill
rows = []; pf = R / "t2_paired.csv"; note = ""
if pf.exists():
    p = pd.read_csv(pf); k = p[p.astype(str).apply(lambda r: "FULL over base rate" in r.values, axis=1)]; k = k[k.label.astype(str).str.startswith("M1")] if "label" in k else k
    if len(k): k = k.iloc[0]; rows.append(("Hunch v2-like model (all inputs)", k.brier_skill, k.get("brier_lo", k.get("lo")), k.get("brier_hi", k.get("hi")), G))
if not rows: note = " The v2-like model bar is not shown (no t2_paired.csv row)."
best = t[t.kind == "reading"].brier_skill.idxmax(); cols = ["brier_skill", "lo", "hi"]
rows += [("Each stock's own usual up rate", *t.loc["ticker", cols], G), ("Last bar's move alone", *t.loc["ret1", cols], G), ("Slope before the last bar (control)", *t.loc["lag1_lr6", cols], G), ("Slope: " + NAMES["s_lr6"], *t.loc["s_lr6", cols], B)]
if best != "s_lr6": rows.append((f"Best of 15: {NAMES[best]}", *t.loc[best, cols], B))
f, ax = plt.subplots(figsize=(9, 4.6), dpi=160); f.subplots_adjust(left=.36, right=.95, top=.79, bottom=.19); frame(ax); xm = max(max(r[3] for r in rows), 0.01)
for i, (n, s, lo, hi, c) in enumerate(rows):
    y = len(rows) - 1 - i; ax.barh(y, s, height=.42, color=c); ax.plot([lo, hi], [y, y], color=INK, lw=1.2); ax.text(max(hi, s, 0) + .015 * xm, y, f"{s:+.4f}%" if abs(s) < .01 else f"{s:+.3f}%", va="center", fontsize=11)
ax.set_yticks(range(len(rows)), [r[0] for r in rows][::-1]); ax.set_xlim(min(min(r[2] for r in rows), 0) - .03 * xm, 1.2 * xm); ax.axvline(0, color=SEC, lw=.8); ax.grid(axis="x", color=GRID, lw=.8)
ax.set_xlabel("Improvement over always guessing the average up rate (Brier skill, %)", color=SEC)
f.text(.02, .93, stamp + os.environ.get("TITLE1", "Slope and trend: what they tell us about the next bar"), fontsize=14 if not dry else 11, weight="bold"); f.text(.02, .87, "Blue = slope readings, grey = for comparison. Thin black line = 95% range.", color=SEC)
if note: f.text(.02, .825, note.strip(), color=SEC, fontsize=9)
f.text(.02, .025, foot, fontsize=8.5 if not dry else 7, color=SEC); f.savefig(C / "skill.png", facecolor="white"); plt.close(f)
# 2: next-bar lean by decile of the fitted-line slope (described cells, not a test)
l = pd.read_csv(R / "t1_cells.csv").query("reading=='s_lr6'"); Z = [f"decile {j + 1}" for j in range(10)]; N = ["Steepest\ndown"] + [str(j) for j in range(2, 10)] + ["Steepest\nup"]
f, ax = plt.subplots(figsize=(9, 4.8), dpi=160); f.subplots_adjust(left=.1, right=.97, top=.76, bottom=.24); frame(ax); ax.grid(axis="y", color=GRID, lw=.8); ax.axhline(0, color=SEC, lw=.8)
d = l.set_index("cell").reindex(Z); x = list(range(10)); ax.vlines(x, d.lean_pts - 1.96 * d.lean_se, d.lean_pts + 1.96 * d.lean_se, color=B, lw=2); ax.scatter(x, d.lean_pts, s=48, color=B, edgecolor="white", linewidth=.6, zorder=3)
for i in (0, 9):
    if pd.notna(d.lean_pts.iloc[i]): ax.text(x[i] + (-.12 if i == 0 else .12), d.lean_pts.iloc[i], f"{d.lean_pts.iloc[i]:+.2f}", ha="right" if i == 0 else "left", va="center")
ax.set_xticks(range(10), N); ax.set_xlim(-.9, 9.9); ax.set_ylabel("Points of P(up) vs average", color=SEC); ax.set_xlabel("Slope of the last 6 bars (tenths, cut on earlier sessions)", color=SEC)
f.text(.02, .94, stamp + os.environ.get("TITLE2", "Next bar after a steep run down or up"), fontsize=14 if not dry else 11, weight="bold"); f.text(.02, .875, "How often the next 3-minute bar closes up, against average. Lines = 95% range. Described, not a test.", color=SEC)
f.text(.02, .025, foot, fontsize=8.5 if not dry else 7, color=SEC); f.savefig(C / "cells.png", facecolor="white"); print("wrote", C / "skill.png", C / "cells.png", "| source: 2-year backtest bars |", "DRY code test, not a result |" if dry else "", "configs 0")
