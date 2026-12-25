"""B8 chart: stock-choice part of each setup's profit against its cost. 2-year screen. Educational only - not financial advice."""
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, pandas as pd
m = pd.read_csv("../results/t6_map.csv"); m = m[m.source == "2-year screen"].copy(); m["gap"] = m.rest - m.cost; m = m.sort_values("gap"); y = range(len(m))
ink, mute, A, C = "#0b0b0b", "#52514e", "#2a78d6", "#eb6834"; fig, ax = plt.subplots(figsize=(9, 9.6), dpi=200); fig.patch.set_facecolor("#fcfcfb"); ax.set_facecolor("#fcfcfb")
ax.hlines(y, m.cost, m.rest, color="#c9c8c3", lw=2, zorder=1); ax.axvline(0, color="#8a8984", lw=1, zorder=0)
ax.scatter(m.cost, y, s=64, color=C, edgecolor="#fcfcfb", lw=1.5, zorder=3, marker="D", label="Trading cost"); ax.scatter(m.rest, y, s=74, color=A, edgecolor="#fcfcfb", lw=1.5, zorder=4, label="Earned by picking the stock (before costs)")
ax.set_yticks(list(y)); ax.set_yticklabels([f"{k}  (#{r})" for k, r in zip(m.key, m["rank"])], color=ink, fontsize=8.5); ax.tick_params(length=0, colors=mute); ax.set_xlabel("R per trade", color=mute); ax.grid(axis="x", color="#e8e7e3", lw=.8); ax.set_axisbelow(True)
for s in ax.spines.values(): s.set_visible(False)
n = int((m.gap > 0).sum()); fig.text(.02, .972, f"Stock picking covers its own cost in {n} of {len(m)} top setups", fontsize=14, weight="bold", color=ink); fig.text(.02, .95, "The rest of the profit is the average stock moving our way at the same minute. (#) = rank in the top 30", fontsize=9.5, color=mute)
ax.legend(loc="lower right", frameon=False, fontsize=9, labelcolor=ink); fig.text(.02, .008, "2-year screen, 2024-10 to 2026-10-05, 1R = 0.25 daily ATR. #21 not testable. Educational only, not financial advice.", fontsize=8, color=mute)
fig.subplots_adjust(left=.2, right=.97, top=.93, bottom=.075); fig.savefig("../charts/stock_part_vs_cost.png"); print(n)
