"""B14 chart: the average hedged 60-minute move of each quiet-tape event against its cost (results/t2_scores.csv values as reported in NOTES.md). python chart.py. Educational only - not financial advice."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = [("Range fade", "2021-04 to 2024-09", .16, -.73, 1.04, 9.31), ("Range fade", "2025-05 to 2026-12", -.58, -2.08, .91, 9.10), ("Peer catch-up", "2021-04 to 2024-09", .83, -.25, 1.91, 9.21), ("Peer catch-up", "2025-05 to 2026-12", -.29, -2.09, 1.52, 9.34), ("Own-news carry", "2021-04 to 2024-09", -.38, -5.44, 4.68, 9.57), ("Own-news carry", "2025-05 to 2026-12", -1.57, -8.81, 5.68, 9.67)]
f, a = plt.subplots(figsize=(9.5, 4.6), dpi=160, facecolor="#fcfcfb"); a.set_facecolor("#fcfcfb"); Y = [6.3, 5.6, 4.1, 3.4, 1.9, 1.2]
for (n, p, m, lo, hi, c), y in zip(R, Y):
    a.plot([lo, hi], [y, y], color="#2a78d6", lw=2, solid_capstyle="round", zorder=2, label="Average move before costs, with 95% range" if y == Y[0] else None, marker="o", markevery=[], ms=8); a.plot(m, y, "o", ms=9, color="#2a78d6", mec="#fcfcfb", mew=2, zorder=3)
    a.plot(c, y, "D", ms=8, color="#eb6834", zorder=3, ls="", label="What the trade costs" if y == Y[0] else None); a.text(m, y + .17, f"{m:+.1f}", ha="center", fontsize=9, color="#333"); a.text(c + .4, y, f"{c:.1f}", va="center", fontsize=9, color="#333")
a.axvline(0, color="#888", lw=1, zorder=1); a.set_yticks(Y, [f"{n}\n{p}" for n, p, *_ in R], fontsize=9); a.set_xlim(-10, 12); a.set_ylim(.6, 7); a.set_xlabel("Hedged move in the trade's direction over 60 minutes, bp (100 bp = 1%)", fontsize=9)
a.grid(axis="x", color="#e6e6e3", lw=.7); a.set_axisbelow(True); a.spines[["top", "right", "left"]].set_visible(False); a.tick_params(length=0); a.set_title("On quiet tapes none of the three ideas moves price by what the trade costs", loc="left", fontsize=12.5, weight="bold", color="#222")
a.legend(frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(.4, -.15), ncol=2); f.text(.01, .01, "5-minute event study, days weighted equally. Educational only, not financial advice.", fontsize=7.5, color="#666"); f.tight_layout(rect=(0, .03, 1, 1)); f.savefig(Path(__file__).parents[1] / "charts/move_vs_cost.png")
