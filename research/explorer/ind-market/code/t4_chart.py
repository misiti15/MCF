"""I11 T4 chart: Brier skill of each reading alone, month by month (h = 1), from results/t4_months.csv. usage: t4_chart.py RESULTS_DIR CHARTS_DIR. Educational only - not financial advice."""
import sys; from pathlib import Path; import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
R, C = Path(sys.argv[1]), Path(sys.argv[2]); m = pd.read_csv(R / "t4_months.csv"); m = m[m.label == "h1"]; order = list(dict.fromkeys(m.reading)); p = m.pivot(index="reading", columns="month", values="brier_skill").loc[order]
pos = (p > 0).sum(axis=1); lim = 0.05; cm = LinearSegmentedColormap.from_list("d", ["#b2361f", "#efefef", "#1f5fa8"])
fig, ax = plt.subplots(figsize=(11, 6.2), dpi=110); im = ax.imshow(p.to_numpy(), cmap=cm, norm=TwoSlopeNorm(0, -lim, lim), aspect="auto")
ax.set_xticks(range(p.shape[1])); ax.set_xticklabels([c[2:] for c in p.columns], fontsize=8); ax.set_yticks(range(len(order))); ax.set_yticklabels([f"{r}   {pos[r]}/16" for r in order], fontsize=8)
for i in range(p.shape[0]):
    for j in range(p.shape[1]):
        v = p.iat[i, j]; ax.text(j, i, f"{v:+.3f}".replace("0.", "."), ha="center", va="center", fontsize=6.5, color="#ffffff" if abs(v) > 0.6 * lim else "#222222")
ax.set_xticks(np.arange(-.5, p.shape[1]), minor=True); ax.set_yticks(np.arange(-.5, len(order)), minor=True); ax.grid(which="minor", color="#ffffff", lw=2); ax.tick_params(which="both", length=0)
for s in ax.spines.values(): s.set_visible(False)
ax.set_title("I11 market context: Brier skill of each reading alone, by month (next 3-min bar, % over the base rate)\n2-year backtest bars, 16 full months. Right of each name: months above 0 (bars: 12 of 16 STRONG, 10 of 16 USEFUL). Blue = above 0, red = below.", fontsize=9, loc="left")
cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01); cb.set_label("Brier skill % (colour clipped at +-0.05)", fontsize=8); cb.ax.tick_params(labelsize=7); cb.outline.set_visible(False)
fig.text(0.01, 0.005, "Educational only — not financial advice", fontsize=7, color="#555555"); fig.tight_layout(rect=(0, 0.015, 1, 1)); fig.savefig(C / "t4_monthly_skill.png"); print("saved", (C / "t4_monthly_skill.png").stat().st_size)
