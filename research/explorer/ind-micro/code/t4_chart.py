"""I12 T4 charts from results/t4_horizon.csv and t4_months.csv (no fit, no new number). usage: t4_chart.py RESULTS_DIR CHARTS_DIR. Educational only - not financial advice.
t4_skill_by_reading.png  next-bar Brier skill of each reading alone with its day-clustered 95% CI
t4_monthly_skill.png     the same skill month by month (16 full months), I11's heat map
t4_skill_by_horizon.png  skill at next bar / 2 bars / 3 bars / bar 2 alone / bar 3 alone
Colour: blue = above 0, red = below 0, grey = 0 (one diverging pair); the colour scale is clipped at the 90th percentile of |value| of the table shown."""
import sys; from pathlib import Path; import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
R, C = Path(sys.argv[1]), Path(sys.argv[2]); C.mkdir(exist_ok=True); T = pd.read_csv(R / "t4_horizon.csv"); M = pd.read_csv(R / "t4_months.csv"); order = list(dict.fromkeys(T.reading))
BLUE, RED, INK, SUB = "#1f5fa8", "#b2361f", "#191919", "#666666"; cm = LinearSegmentedColormap.from_list("d", [RED, "#efefef", BLUE]); FOOT = "Educational only — not financial advice"
OWN = {"clv0", "body", "uwick", "lwick", "clv1", "m_last_clv"}; nm = lambda r: f"{r} (v2 has it)" if r in OWN else r

def heat(p, title, fn, ylab, xlab, w=11, h=6.2, fs=6.5):
    lim = float(np.nanquantile(np.abs(p.to_numpy()), .9)) or 0.01; fig, ax = plt.subplots(figsize=(w, h), dpi=110); im = ax.imshow(p.to_numpy(), cmap=cm, norm=TwoSlopeNorm(0, -lim, lim), aspect="auto")
    ax.set_xticks(range(p.shape[1])); ax.set_xticklabels(xlab, fontsize=8, color=INK); ax.set_yticks(range(p.shape[0])); ax.set_yticklabels(ylab, fontsize=8, color=INK)
    for i in range(p.shape[0]):
        for j in range(p.shape[1]):
            v = p.iat[i, j]; ax.text(j, i, f"{v:+.3f}", ha="center", va="center", fontsize=fs, color="#ffffff" if abs(v) > 0.6 * lim else INK)
    ax.set_xticks(np.arange(-.5, p.shape[1]), minor=True); ax.set_yticks(np.arange(-.5, p.shape[0]), minor=True); ax.grid(which="minor", color="#ffffff", lw=2); ax.tick_params(which="both", length=0)
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_title(title, fontsize=9, loc="left", color=INK); cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01); cb.set_label(f"Brier skill % (colour clipped at +-{lim:.3f})", fontsize=8, color=SUB); cb.ax.tick_params(labelsize=7); cb.outline.set_visible(False)
    fig.text(0.01, 0.005, FOOT, fontsize=7, color=SUB); fig.tight_layout(rect=(0, 0.015, 1, 1)); fig.savefig(C / fn); plt.close(fig); print("saved", fn, (C / fn).stat().st_size)

# 1. by reading (h = 1): dot + 95% CI, sorted as in the plan
g = T[T.label == "h1"].set_index("reading").loc[order]; y = np.arange(len(order))[::-1]; fig, ax = plt.subplots(figsize=(9, 6), dpi=110); col = [BLUE if lo > 0 else RED if hi < 0 else "#8a8a8a" for lo, hi in zip(g.lo, g.hi)]
ax.axvline(0, color=INK, lw=1); ax.hlines(y, g.lo, g.hi, color=col, lw=2); ax.scatter(g.skill, y, s=42, color=col, zorder=3, edgecolor="#ffffff", linewidth=1)
span = max(g.hi.max(), 0) - min(g.lo.min(), 0)
for yi, r in zip(y, order): ax.text(max(g.hi[r], 0) + span * 0.015, yi, f"{g.skill[r]:+.4f}   {int(g.months_pos[r])}/16 months", va="center", fontsize=7.5, color=INK)
ax.set_xlim(min(g.lo.min(), 0) - span * 0.03, max(g.hi.max(), 0) + span * 0.30)
ax.set_yticks(y); ax.set_yticklabels([nm(r) for r in order], fontsize=8, color=INK); ax.set_xlabel("Brier skill, % better than always guessing the base rate (line = 95% range, days as the unit)", fontsize=8, color=SUB); ax.tick_params(axis="x", labelsize=7.5, colors=SUB); ax.tick_params(axis="y", length=0)
ax.grid(axis="x", color="#e6e6e6", lw=.8); ax.set_axisbelow(True)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#cccccc")
ax.set_title("I12 bar shape: how much each reading alone improves the guess of the next 3-min bar\n2-year backtest bars, 336 sessions 2025-09..2026-12. Right: the skill and how many of 16 months were above 0.\nBlue = whole range above 0, red = whole range below 0, grey = range includes 0.", fontsize=9, loc="left", color=INK)
fig.text(0.01, 0.005, FOOT, fontsize=7, color=SUB); fig.tight_layout(rect=(0, 0.015, 1, 1)); fig.savefig(C / "t4_skill_by_reading.png"); plt.close(fig); print("saved t4_skill_by_reading.png")

# 2. by month (h = 1)
m = M[M.label == "h1"]; p = m.pivot(index="reading", columns="month", values="brier_skill").loc[order]; pos = (p > 0).sum(axis=1)
heat(p, "I12 bar shape: Brier skill of each reading alone, by month (next 3-min bar, % over the base rate)\n2-year backtest bars, 16 full months. Right of each name: months above 0 (bars: 12 of 16 STRONG, 10 of 16 USEFUL). Blue = above 0, red = below.", "t4_monthly_skill.png", [f"{nm(r)}   {pos[r]}/16" for r in order], [c[2:] for c in p.columns])

# 3. by horizon
LN = {"h1": "next bar", "h2": "2 bars later", "h3": "3 bars later", "m2": "bar 2 alone", "m3": "bar 3 alone"}; q = T.pivot(index="reading", columns="label", values="skill").loc[order, list(LN)]
heat(q, "I12 bar shape: does the skill last beyond the next bar?\nBrier skill of each reading alone, % over its own base rate. 2-year backtest bars, 336 sessions.\n\"2 / 3 bars later\" = the close then against this close.\n\"bar 2 / bar 3 alone\" = that bar's own move only. Blue = above 0, red = below.", "t4_skill_by_horizon.png", [nm(r) for r in order], list(LN.values()), w=8, h=6.4, fs=7.5)
