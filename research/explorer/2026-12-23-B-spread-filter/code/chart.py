"""Dumbbell chart: ten finalists, FIT vs VALID. 2-year screen. Educational only - not financial advice."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
F = [.306, .021, .122, .103, .156, .003, .091, .053, .009, .362]          # results/finalists_scored.csv, avg R after costs
V = [-.032, -.132, -.004, -.025, -.028, -.167, -.070, -.145, -.150, -.186]
S = ["short", "long", "long", "long", "long", "long", "short", "long", "long", "short"]
fig, ax = plt.subplots(figsize=(8, 4.8), facecolor="#ffffff"); ax.set_facecolor("#ffffff")
for i, (f, v) in enumerate(zip(F, V)):
    ax.plot([v, f], [i, i], color="#c9c8c4", lw=2, zorder=1)
    ax.text(v - .015, i, f"{v:+.2f}", ha="right", va="center", fontsize=9, color="#52514e"); ax.text(f + .015, i, f"{f:+.2f}", ha="left", va="center", fontsize=9, color="#52514e")
ax.scatter(F, range(10), s=70, color="#257de0", edgecolor="#ffffff", lw=1.5, zorder=3, label="Older period used to pick them (to Dec 2025)")
ax.scatter(V, range(10), s=70, color="#f47230", marker="s", edgecolor="#ffffff", lw=1.5, zorder=3, label="2026, not used to pick them")
ax.axvline(0, color="#52514e", lw=1); ax.set_yticks(range(10), [f"F{i+1:02d} {s}" for i, s in enumerate(S)]); ax.invert_yaxis()
ax.set_xlim(-.3, .45); ax.set_xlabel("Average R per trade after costs (2-year screen)", color="#52514e"); ax.grid(axis="x", color="#eceae6", lw=.8); ax.set_axisbelow(True)
ax.tick_params(colors="#52514e", length=0); [s.set_visible(False) for s in ax.spines.values()]
fig.suptitle("All ten 'spread-out profit' picks lost money in 2026", x=.02, ha="left", fontsize=13, color="#0b0b0b", weight="bold")
fig.legend(loc="upper left", bbox_to_anchor=(.01, .93), ncol=2, frameon=False, fontsize=9); fig.text(.02, .01, "Educational only — not financial advice", fontsize=8, color="#8a8984")
fig.tight_layout(rect=(0, .03, 1, .88)); fig.savefig("../charts/finalists.png", dpi=160)
