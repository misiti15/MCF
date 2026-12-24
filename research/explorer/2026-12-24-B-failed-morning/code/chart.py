"""B5 chart from results/sk1_days.csv (the independent rebuild). Educational only - not financial advice."""
import lib, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
a = pd.read_csv(lib.RES + "/sk1_days.csv"); B, I, M = "#257de0", "#191919", "#666666"; plt.rcParams.update({"font.size": 10, "text.color": I, "axes.edgecolor": "#cccccc", "xtick.color": M, "ytick.color": M, "axes.labelcolor": M})
f, (p, q) = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw=dict(width_ratios=[1, 1.35]))
for y, (n, g) in enumerate([("Both periods\n107 days", a), ("2026\n59 days", a[a.day >= "2026"]), ("2024-25\n48 days", a[a.day < "2026"])]):
    m, e = g.adj.mean(), 1.96 * g.adj.std(ddof=1) / len(g) ** .5; p.plot([m - e, m + e], [y, y], color=B, lw=2); p.plot(m, y, "o", color=B, ms=9); p.text(m, y + .16, f"{m:+.1f} bp", ha="center")
p.set_yticks([0, 1, 2], ["Both periods\n107 days", "2026\n59 days", "2024-25\n48 days"]); p.set_ylim(-.5, 2.6); p.set_xlim(-40, 40); p.axvline(0, color="#999999", lw=1)
for s in (-33, 33): p.axvline(s, color=I, lw=1, ls="--"); p.text(s - np.sign(s) * 1, -.42, "cost 33 bp", ha="left" if s < 0 else "right", color=M)
p.set_xlabel("Morning leaders minus laggards after the turn, bp, before costs\n(right = leaders follow the turn, left = they resist; bars = 95% range)"); p.set_title("The gap between stocks is far below cost", loc="left", fontweight="bold")
x = np.arange(len(a)); q.bar(x, a.fin1, color=B, width=.75); q.axhline(0, color="#999999", lw=1); s = int((a.day < "2026").sum()) - .5; q.axvline(s, color=I, lw=1, ls="--"); q.text(s + 1, 880, "2026 starts", color=M)
j = int(a.fin1.idxmax()); q.annotate(f"9 April 2025: {a.fin1[j]:+.0f} bp", (j, a.fin1[j]), (j + 3, a.fin1[j] - 30)); q.set_xticks([]); q.set_ylabel("bp a day after costs")
q.set_xlabel(f"107 failed mornings in date order. Average {a.fin1.mean():+.1f} bp, without 9 April 2025 {a.fin1.drop(j).mean():+.1f} bp"); q.set_title("Finalist 1, after costs: one day made the profit", loc="left", fontweight="bold")
for z in (p, q): z.spines[["top", "right"]].set_visible(False)
f.text(.01, .005, "2-year history bars, event study. Educational only, not financial advice.", color=M, fontsize=8); f.tight_layout(rect=(0, .03, 1, 1)); f.savefig(lib.HERE + "/../charts/failed_morning.png", dpi=150)
