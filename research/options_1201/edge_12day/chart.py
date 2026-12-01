"""Charts for EDGE_12DAY REPORT. Educational only - not financial advice."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

D = "research/options_1201/edge_12day/"
R = json.load(open(D + "results.json"))
SPL = ["EARLY", "T2", "FIT", "CHECK"]
COL = {"EARLY": "#257de0", "T2": "#f47230", "FIT": "#00b894", "CHECK": "#f2a600"}
NAMES = {"C1": "C1 RSI2 pullback\nin uptrend", "C2": "C2 2-ATR\nstretch down", "C3": "C3 index dip,\nVIX calm",
         "C4": "C4 20-day\nbreakout + vol", "C5": "C5 turn of\nmonth", "C6": "C6 C1 + SPY\nabove 50DMA"}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#999999", "text.color": "#191919", "axes.labelcolor": "#191919"})

fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
for ax, (key, lab, scale) in zip(axes, [("ex_r2", "2-day return above the same names' normal 2 days (%)", 100),
                                        ("ex_h1a", "Extra chance of +1 ATR before -1 ATR (points)", 100)]):
    x = np.arange(6); w = 0.19
    for i, sp in enumerate(SPL):
        v = [R[f"C{k}_E1"][sp].get(key, np.nan) * scale for k in range(1, 7)]
        ax.bar(x + (i - 1.5) * w, v, w - 0.02, color=COL[sp], label=sp)
    ax.axhline(0, color="#666666", lw=0.8)
    ax.set_xticks(x); ax.set_xticklabels([NAMES[f"C{k}"] for k in range(1, 7)], fontsize=8.5)
    ax.set_title(lab, fontsize=10.5, loc="left")
    ax.grid(axis="y", color="#e6e6e6", lw=0.6); ax.set_axisbelow(True)
axes[0].legend(title="period", frameon=False, fontsize=9)
fig.suptitle("Long signals, buy into the close, hold 2 days (costs in). Survivors: C1, C6 (C2 weaker). "
             "Educational only - not financial advice.", fontsize=10.5, x=0.01, ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.94))
fig.savefig(D + "edge_by_period.png", dpi=110)

# move size / timing for the survivor C6_E1 vs base, CHECK+T2
fig, ax = plt.subplots(figsize=(8, 4.6))
labels = ["+0.5 ATR", "+1 ATR", "+2 ATR", "+1%", "+2%", "+3%"]
keys = ["h0.5a", "h1a", "h2a", "h1p", "h2p", "h3p"]
for j, (cfg, col, nm) in enumerate([("C6_E1", "#257de0", "C6 signal"), (None, "#999999", "any day, same names")]):
    vals = []
    for k in keys:
        c, t = R["C6_E1"]["CHECK"], R["C6_E1"]["T2"]
        if cfg:
            vals.append((c[k] * c["n"] + t[k] * t["n"]) / (c["n"] + t["n"]) * 100)
        else:
            vals.append((c["BASE"][k] + t["BASE"][k]) / 2 * 100)
    xs = np.arange(len(keys)) + (j - 0.5) * 0.36
    ax.bar(xs, vals, 0.34, color=col, label=nm)
    for xx, vv in zip(xs, vals):
        ax.text(xx, vv + 1, f"{vv:.0f}", ha="center", fontsize=8, color="#191919")
ax.set_xticks(np.arange(len(keys))); ax.set_xticklabels(labels)
ax.set_ylabel("% of trades reaching the target\nbefore a -1 ATR drop, within 2 days")
ax.set_title("C6 (pullback in a healthy market): how often the move comes, T2 + CHECK", loc="left", fontsize=10.5)
ax.legend(frameon=False); ax.grid(axis="y", color="#e6e6e6", lw=0.6); ax.set_axisbelow(True)
fig.text(0.01, 0.01, "Educational only - not financial advice. Daily highs/lows; both hit on one day = counted as a loss.", fontsize=8, color="#666666")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(D + "move_odds_c6.png", dpi=110)
