"""Chart: R of the trades each spread floor would have skipped, by window (non-Graveyard). Educational only - not financial advice."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent
r = json.loads((H / "results.json").read_text())["nonGY"]
W = [("W1_card", "Nov 30 - Dec 11\n(10 sessions, card window)"), ("W2_oos", "Dec 14 - Dec 16\n(3 sessions, out-of-sample)"),
     ("W12_all", "All 13 sessions")]
C = {"F6": "#257de0", "F8": "#f47230"}
fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
w = 0.36
for i, k in enumerate(["F6", "F8"]):
    xs = [j + (i - 0.5) * (w + 0.02) for j in range(len(W))]
    vals = [r[wn][k]["skipped_R"] for wn, _ in W]
    ns = [r[wn][k]["n"] for wn, _ in W]
    ax.bar(xs, vals, w, color=C[k], label=f"{k}: skip if stop < {k[1]} spreads", zorder=3)
    for x, v, n in zip(xs, vals, ns):
        ax.text(x, v - 4, f"{v:+.1f}R\n{n} trades", ha="center", va="top", fontsize=8.5, color="#191919")
ax.axhline(0, color="#666666", lw=1, zorder=4)
ax.set_xticks(range(len(W)), [l for _, l in W], fontsize=9, color="#191919")
ax.set_ylabel("R of the trades the floor would skip (after costs)", fontsize=9, color="#666666")
ax.set_ylim(min(r["W12_all"]["F8"]["skipped_R"], -10) * 1.35, 10)
ax.grid(axis="y", color="#e6e6e6", zorder=0)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.spines["left"].set_color("#cccccc"); ax.spines["bottom"].set_color("#cccccc")
ax.legend(frameon=False, fontsize=9, loc="lower left")
ax.set_title("Spread floor: the trades it would skip lost money in every window\n"
             "Live paper journals, Testing A-H + Gen (Graveyard out), R after costs (LR8 basis)", fontsize=10.5, loc="left")
fig.text(0.01, 0.01, "Below zero = the skipped trades lost R, so skipping them would have helped. "
         "Out-of-sample window is 3 sessions only. Educational only - not financial advice.", fontsize=7.5, color="#666666")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(H / "skipped_R_by_window.png")
