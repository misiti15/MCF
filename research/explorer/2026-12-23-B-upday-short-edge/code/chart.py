"""Chart: the six up-day shorts under three ways of averaging (2-year screen, LR8). Numbers from results/ (p1a, sk_stats)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
ids = ["006", "117", "128", "144", "166", "188"]
rows = [("All up-day trades", [.042, .094, .075, .029, -.002, .655], "#2a78d6", "o"),
        ("Without its best up day", [.009, -.321, -.037, -.007, -.147, -.108], "#eb6834", "s"),
        ("Every up day counted equally", [-.209, -.388, -.078, -.086, -.073, -.120], "#1baf7a", "D")]
fig, ax = plt.subplots(figsize=(8.4, 4.6), dpi=200, facecolor="#fcfcfb"); ax.set_facecolor("#fcfcfb")
for i in range(6):
    v = [r[1][i] for r in rows]; ax.plot([min(v), max(v)], [i, i], color="#d9d8d3", lw=2, zorder=1)
for lab, v, c, m in rows:
    ax.scatter(v, range(6), s=70, color=c, marker=m, label=lab, zorder=3, edgecolor="#fcfcfb", linewidth=1.5)
ax.axvline(0, color="#52514e", lw=1, zorder=2)
ax.set_yticks(range(6), [f"POOL1222-{i}" for i in ids]); ax.invert_yaxis()
ax.set_xlabel("Average R per trade on SPY-up days, after LR8 costs", color="#52514e")
ax.annotate("+0.66R: 104% of its total\nis one day, 2025-04-07", (.655, 5), (.40, 3.95), fontsize=8.5, color="#52514e")
ax.grid(axis="x", color="#eceae4", lw=.8); ax.set_axisbelow(True); ax.tick_params(length=0, colors="#52514e")
for s in ax.spines.values(): s.set_visible(False)
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, fontsize=9, handletextpad=.3, borderaxespad=0)
fig.suptitle("The six \"up-day\" shorts earn on a few big days, not on up days", x=.02, ha="left", fontsize=12.5, color="#0b0b0b")
fig.text(.02, .01, "Source: 2-year screen (generator panel). Educational only, not financial advice.", fontsize=8, color="#52514e")
fig.tight_layout(rect=(0, .03, 1, .97)); fig.savefig(Path(__file__).parents[1] / "charts" / "six_upday_shorts.png")
