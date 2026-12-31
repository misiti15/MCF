"""B22 Analyst 1 charts (from results/a1 csv files only). Source label: 10-year bars event study. Educational only - not financial advice."""
import os, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); R = H + "/../results/a1/"; C = H + "/../charts/"
INK, SUB, GRID = "#191919", "#666666", "#e6e6e6"; BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": SUB, "xtick.color": SUB, "ytick.color": SUB, "text.color": INK, "axes.spines.top": False, "axes.spines.right": False})
NOTE = "Source: 10-year bars event study (5-minute bars; news mornings dropped; locked block never read). Educational only - not financial advice."

# 1. when did the pull-back start? treated against control, by calendar period
x = pd.read_csv(R + "a1_x1_blockS_by_quarter.csv"); bk = sorted(x.bucket.unique()); lab = {"2025Q2": "May-Jun\n2025", "2025Q3": "Jul-Sep\n2025", "2025Q4": "Oct 2025-\n15 Jan 2026", "2026Q1": "Feb-Mar\n2026", "2026Q2": "Apr-Jun\n2026", "2026Q3": "Jul-Sep\n2026", "2026Q4": "Oct-Dec\n2026"}
fig, ax = plt.subplots(figsize=(10, 5.4)); ax.axhline(0, color=SUB, lw=0.8)
for g, col, mk, off, nm in (("pool (30 controls)", ORANGE, "s", -0.06, "30 control stocks (no weekday expiries)"), ("wave 1 (8 names)", BLUE, "o", 0.06, "8 stocks that got Monday / Wednesday expiries on 2 Feb 2026")):
    q = x[x.group == g].set_index("bucket").loc[bk]; xs = [i + off for i in range(len(bk))]
    ax.errorbar(xs, q.slope, yerr=q.se, color=col, lw=2, marker=mk, ms=8, capsize=3, elinewidth=1, label=nm, markeredgecolor="white", markeredgewidth=1.5)
ax.axvline(2.5, color=INK, lw=1, ls="--"); ax.text(2.55, 0.068, "weekday expiries listed\n(2 Feb 2026)", fontsize=9, color=SUB, va="top")
ax.set_xticks(range(len(bk))); ax.set_xticklabels([lab[b] for b in bk]); ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True); ax.set_ylim(-0.27, 0.08)
ax.set_ylabel("share of the 09:50-13:00 move that continues (+) or comes back (-)\nbetween 13:00 and 15:55"); ax.legend(frameon=False, loc="lower left")
ax.set_title("The afternoon pull-back grew in 2026 in BOTH groups, not only where weekday options were added", loc="left", fontsize=12, fontweight="bold")
fig.text(0.01, 0.035, "Bars = 1 standard error (days as clusters). Moves are net of SPY and scaled by each stock's usual daily range. Periods were cut after the fact (description only).", fontsize=8, color=SUB)
fig.text(0.01, 0.01, NOTE, fontsize=8, color=SUB); fig.tight_layout(rect=(0, 0.06, 1, 1)); fig.savefig(C + "a1_blockS_slope_by_period.png", dpi=150); plt.close(fig)

# 2. every pre-registered difference-in-differences with its 90% interval
d = pd.read_csv(R + "a1_did.csv"); nm = {"C01": "C01 PRIMARY: 8 stocks vs 30 controls", "C03": "C03 wave 2 (AMD, MU, INTC) vs controls", "C04": "C04 both waves stacked", "C05": "C05 = C01 without the SPY hedge", "C06": "C06 = C01, matched controls only",
     "C07": "C07 SPY + QQQ vs IWM, Tue / Thu (2022)", "C08": "C08 IWM vs SPY + QQQ, Tue / Thu (2024)", "C09": "C09 both ETF events stacked", "C10": "C10 weeklies vs monthly-only stocks, Fridays"}
fig, ax = plt.subplots(figsize=(10, 5.2)); ys = list(range(len(d)))[::-1]; ax.axvline(0, color=SUB, lw=0.8); ax.axvline(-0.10, color=INK, lw=1, ls="--")
ax.hlines(ys, d.lo90, d.hi90, color=BLUE, lw=2); ax.plot(d["did"], ys, "o", color=BLUE, ms=8, markeredgecolor="white", markeredgewidth=1.5)
for y, r in zip(ys, d.itertuples()): ax.text(0.31, y, f"{r.did:+.3f}  (t {r.t:+.1f})", va="center", fontsize=9, color=INK)
ax.set_yticks(ys); ax.set_yticklabels([nm[c] for c in d.config]); ax.set_xlim(-0.24, 0.42); ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.text(-0.105, -0.55, "a tenth of the morning\nmove comes back", ha="right", va="center", fontsize=8.5, color=SUB); ax.set_ylim(-1.0, len(d) - 0.5)
ax.set_xlabel("extra pull-back where and when the short-dated options exist (difference-in-differences of slopes)\nleft of zero = what the dealer-hedging story predicts;  line = 90% interval")
fig.suptitle("No extra pull-back where short-dated options were added: nothing is reliably left of zero", x=0.01, ha="left", fontsize=12, fontweight="bold")
fig.text(0.01, 0.01, NOTE, fontsize=8, color=SUB); fig.tight_layout(rect=(0, 0.03, 1, 0.96)); fig.savefig(C + "a1_did_all_configs.png", dpi=150); plt.close(fig)
