"""Chart of the two gate tests from results.json (2-year screen). Educational only - not financial advice."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent
R = json.load(open(H / "results.json"))
INK, SUB, GRID, BLUE, ORANGE = "#191919", "#666666", "#e4e4e4", "#257de0", "#f47230"
plt.rcParams.update({"font.family": "Inter", "font.size": 11, "text.color": INK, "axes.edgecolor": GRID, "xtick.color": SUB, "ytick.color": INK})
fig, (a, b) = plt.subplots(1, 2, figsize=(14, 6.6), gridspec_kw=dict(width_ratios=[1.15, 1], left=.155, right=.975, top=.71, bottom=.17, wspace=.42))
f3 = lambda v: f"{v:+.3f}R".replace("-", "\u2212")
BOX = dict(fc="white", ec="none", pad=1.5)
rows = [("G1a", "net", "Profit gate\nafter costs"), ("G1a", "gross", "Profit gate\nbefore costs"), ("G5", "net", "Shelf test\nafter costs"), ("G5", "gross", "Shelf test\nbefore costs")]
ys = [3.6, 2.6, 1.2, .2]
for y, (g, k, _) in zip(ys, rows):
    o = R[g]
    lo, hi = o[f"range95_{k}"]
    a.plot([lo, hi], [y, y], color=BLUE, lw=2, solid_capstyle="round")
    a.plot(o[f"gap_{k}"], y, "o", ms=10, color=BLUE, mec="white", mew=2)
    a.text(hi + .005, y, f3(o[f"gap_{k}"]), ha="left", va="center", weight="semibold", bbox=BOX)
a.axvline(0, color=SUB, lw=1.5, ls=(0, (6, 4)), zorder=0)
a.set(yticks=ys, yticklabels=[r[2] for r in rows], ylim=(-.4, 4.35), xlim=(-.1, .125), xticks=[-.1, -.05, 0, .05, .1])
a.set_xlabel("Average R of kept minus rejected setups, each against the average stock", color=SUB, labelpad=8)
a.set_title("Gap: did the gate keep better setups?\nDot and number = gap, line = 95% range; every range includes zero", loc="left", fontsize=12, pad=12)
y2, lab = [3.6, 2.9, 1.2, .5], ["Profit gate\nkept", "Profit gate\nrejected", "Shelf test\nkept", "Shelf test\nrejected"]
for y, (g, s) in zip(y2, [("G1a", "kept"), ("G1a", "rejected"), ("G5", "kept"), ("G5", "rejected")]):
    v = R[g][f"raw_r_{s}"]["avg_r"]
    b.barh(y, v, height=.42, color=BLUE if s == "kept" else ORANGE)
    b.text(v - .004, y, f3(v), ha="right", va="center", weight="semibold", bbox=BOX)
b.axvline(0, color=SUB, lw=1)
b.set(yticks=y2, yticklabels=lab, ylim=(-.05, 4.2), xlim=(-.175, .01), xticks=[-.15, -.1, -.05, 0])
b.set_xlabel("Average R per trade after costs, averaged over setups", color=SUB, labelpad=8)
b.set_title("Plain result after costs: both sides lost\nBlue = kept, orange = rejected", loc="left", fontsize=12, pad=12)
for x in (a, b):
    x.xaxis.set_major_formatter(lambda v, _: f"{v:+.2f}".replace("-", "\u2212") if abs(v) > 1e-9 else "0")
    x.grid(axis="x", color=GRID, lw=1); x.set_axisbelow(True); x.tick_params(length=0)
    [s.set_visible(False) for s in x.spines.values()]
z = R["se_first"]
fig.text(.02, .945, "Neither gate is shown to keep better setups, and what it keeps still lost money after costs", fontsize=16, weight="bold")
fig.text(.02, .865, "Profit gate = made money in both screen blocks up to 7 Oct 2026 (282 kept, 28,147 rejected), then scored on 49 sessions, 8 Oct to 23 Dec.\n"
         "Shelf test = best fifth on the first 27 sessions (5,642 kept, 22,567 rejected), then scored on the next 22.", color=SUB, fontsize=11, linespacing=1.4)
fig.text(.02, .03, f"Source: 2-year screen, not Live. The sample is small: only gaps of about {z['G1a']['smallest_visible_gap_net']:.2f}R (profit gate) and "
         f"{z['G5']['smallest_visible_gap_net']:.2f}R (shelf test) or larger could be seen reliably.  Educational only \u2014 not financial advice.", color=SUB, fontsize=10)
fig.savefig(H.parent / "charts" / "gates.png", dpi=130, facecolor="white")
