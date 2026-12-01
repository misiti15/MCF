"""Charts for the options translation study. Educational only - not financial advice.
Usage (repo root): python research/options_1201/options/chart.py"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

D = "research/options_1201/options/"
SIG, CTL, STK, INK, INK2, GRID = "#257de0", "#9c9c9c", "#f47230", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False})
FOOT = "Educational only — not financial advice. Real Alpaca option prices 2024-01-18..2026-11, costs in (spread x1.5 + fees)."

r = pd.read_csv(D + "results.csv")
t = pd.read_csv(D + "trades.csv.gz")

# 1. every config: signal vs random-day control (pooled real-price trades)
a = r[r.split == "ALL"].sort_values("cid", ascending=False)
fig, ax = plt.subplots(figsize=(9, 8))
y = np.arange(len(a))
ax.axvline(0, color=INK2, lw=1)
for yi, (_, row) in zip(y, a.iterrows()):
    ax.plot([row.ctl_mean * 100, row.sig_mean * 100], [yi, yi], color=GRID, lw=3, zorder=1)
ax.scatter(a.ctl_mean * 100, y, s=60, color=CTL, label="Same option, random day", zorder=2, edgecolor="white", lw=2)
ax.scatter(a.sig_mean * 100, y, s=60, color=SIG, label="Same option, on the dip signal", zorder=3, edgecolor="white", lw=2)
ax.set_yticks(y, [f"#{c}  {s}" for c, s in zip(a.cid, a.config)])
ax.set_xlabel("Average return on premium paid, after costs (%)")
ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.axhline(10.5, color=INK2, lw=0.8, ls=":")
ax.text(ax.get_xlim()[1], 10.8, "1-2 day holds (RSI2 dip) above", ha="right", va="bottom", color=INK2, fontsize=9)
ax.text(ax.get_xlim()[1], 10.2, "3-7 day holds (2-ATR stretch) below", ha="right", va="top", color=INK2, fontsize=9)
ax.legend(loc="lower left", frameon=False)
ax.set_title("No option choice turns the dip signals into a reliable edge\n(all 22 pre-registered configs; the gaps are within noise, best t = 1.26)",
             loc="left", color=INK, fontsize=11)
fig.text(0.01, 0.005, FOOT, fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.02, 1, 1)); fig.savefig(D + "fig_configs.png", dpi=130); plt.close(fig)

# 2. break-even: option return vs stock move (call 0.50, 1-2 day 14DTE and 3-7 day 40DTE)
fig, axs = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True)
for ax, cid, ttl in [(axs[0], 5, "1-2 day hold: 0.50-delta call, ~14 days to expiry"),
                     (axs[1], 16, "3-7 day hold: 0.50-delta call, ~40 days to expiry")]:
    g = t[t.cid == cid]
    x, yv = g.stock * 100, g.ret.clip(-1, 2) * 100
    ax.scatter(x, yv, s=10, color=SIG, alpha=0.35, lw=0)
    b = np.polyfit(g.stock * 100, g.ret * 100, 1)
    be = -b[1] / b[0]
    xx = np.linspace(-8, 8, 50)
    ax.plot(xx, b[0] * xx + b[1], color=INK, lw=2)
    ax.axhline(0, color=INK2, lw=1); ax.axvline(0, color=INK2, lw=1)
    ax.axvline(be, color=STK, lw=2, ls="--")
    ax.text(be + 0.3, 150, f"stock must rise\n~{be:.1f}% just to\nbreak even", color=INK, fontsize=9)
    ax.set_xlim(-8, 8); ax.set_ylim(-110, 210)
    ax.set_title(ttl, loc="left", fontsize=10, color=INK)
    ax.set_xlabel("Stock / ETF move over the hold (%)")
    ax.grid(color=GRID, lw=0.8); ax.set_axisbelow(True)
    print(cid, "break-even move %", round(be, 2), "slope", round(b[0], 1))
axs[0].set_ylabel("Option return on premium (%)")
fig.suptitle("A call is a bet that the stock moves MORE than the cost of the option", x=0.01, ha="left", fontsize=11, color=INK)
fig.text(0.01, 0.005, FOOT, fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.03, 1, 0.97)); fig.savefig(D + "fig_breakeven.png", dpi=130); plt.close(fig)

# 3. by period: the best-looking configs were good only in FIT (2025-03..09)
cids = [5, 13, 16, 20]
sp = ["T2", "FIT", "CHECK"]
lab = {"T2": "T2 2024-01..09", "FIT": "FIT 2024-10, 2025-03..09", "CHECK": "CHECK 2025-10..2026-11"}
fig, axs = plt.subplots(1, len(cids), figsize=(12, 3.8), sharey=True)
for ax, cid in zip(axs, cids):
    g = r[(r.cid == cid) & r.split.isin(sp)].set_index("split").loc[sp]
    xs = np.arange(3)
    ax.bar(xs - 0.2, g.sig_mean * 100, 0.38, color=SIG, label="dip signal")
    ax.bar(xs + 0.2, g.ctl_mean * 100, 0.38, color=CTL, label="random day")
    ax.axhline(0, color=INK2, lw=1)
    ax.set_xticks(xs, [lab[s].split(" ")[0] for s in sp])
    ax.set_title(f"#{cid} {g.config.iloc[0]}", fontsize=9, loc="left", color=INK)
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
axs[0].set_ylabel("Avg return on premium, after costs (%)")
axs[0].legend(frameon=False, fontsize=8)
fig.suptitle("The good numbers come from one period (FIT = the 2025 spring/summer rebound); CHECK is flat or negative",
             x=0.01, ha="left", fontsize=11, color=INK)
fig.text(0.01, 0.005, FOOT + "  T2 = 2024-01-18..09 (real option prices start 2024-01-18).", fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.03, 1, 0.95)); fig.savefig(D + "fig_by_period.png", dpi=130); plt.close(fig)
