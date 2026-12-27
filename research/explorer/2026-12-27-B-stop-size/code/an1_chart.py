"""B17 chart (prefix an1): charts/smaller_not_better.png from results/an1_spread_*.csv and the two *_answer.csv files. Educational only - not financial advice."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd
B = Path(__file__).resolve().parents[1]; R = B / "results"; (B / "charts").mkdir(exist_ok=True)
INK, SUB, GRID = "#191919", "#666666", "#e4e4e4"; COL = {"events": "#257de0", "pool": "#f47230", "random minutes": "#00b894"}; NAME = {"events": "chart events", "pool": "our generator rules", "random minutes": "random minutes"}; MK = {"events": "o", "pool": "s", "random minutes": "D"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "text.color": INK, "axes.edgecolor": GRID, "xtick.color": SUB, "ytick.color": SUB, "axes.labelcolor": SUB})
s = pd.read_csv(R / "an1_spread_old.csv"); f, (a, b) = plt.subplots(1, 2, figsize=(16, 9), dpi=100, gridspec_kw=dict(width_ratios=[1, 1.12])); f.subplots_adjust(left=.065, right=.975, top=.76, bottom=.155, wspace=.30)
x = np.arange(3); V = {w: s[s.what == w].sort_values("stop").netR.to_numpy() for w in COL}
for w, v in V.items():
    a.plot(x, v[0] * np.array([1, .5, .25]), ls=(0, (1, 1.6)), lw=2.4, color=COL[w], zorder=2, alpha=.9); a.plot(x, v, lw=2, color=COL[w], marker=MK[w], ms=9, mec="white", mew=1.5, zorder=3)
a.axhline(0, color=SUB, lw=1.2); a.text(-.28, .0035, "break-even", color=SUB, fontsize=12); a.set_xlim(-.3, 2.5); a.set_ylim(-.125, .018); a.set_xticks(x, ["0.25\n(house stop)", "0.5\n(2x as wide)", "1.0\n(4x as wide)"]); a.set_xlabel("stop distance, in average daily ranges (ATR)"); a.set_ylabel("average R per trade, after costs"); a.grid(axis="y", color=GRID, lw=.8); a.set_axisbelow(True)
a.text(-.2, V["pool"][0] + .022, f"{NAME['pool']}\n{V['pool'][0]:+.3f}R", fontsize=12.5)
top, bot = sorted(("events", "random minutes"), key=lambda w: -V[w][0])
a.text(.36, -.094, f"{NAME[top]}  {V[top][0]:+.3f}R", fontsize=12.5); a.plot([.05, .34], [V[top][0], -.0925], color=COL[top], lw=1); a.text(.36, -.108, f"{NAME[bot]}  {V[bot][0]:+.3f}R", fontsize=12.5); a.plot([.05, .34], [V[bot][0], -.1065], color=COL[bot], lw=1)
a.text(1.12, -.069, "solid = what happened\ndotted = same loss, only\ndivided by the wider stop", color=SUB, fontsize=12.5, va="top")
a.text(2.07, V["pool"][2], f"{V['pool'][2]:+.3f}R", fontsize=12.5, va="center"); a.text(2.07, V[top][2] + .002, f"{V[top][2]:+.3f}R\n{V[bot][2]:+.3f}R", fontsize=12.5, va="center")
q = pd.concat([pd.read_csv(R / f"{n}_answer.csv").assign(p=p) for n, p in (("main", "2021-24"), ("recent", "2025-26"))]); q = q[(q.exit == "H") & q.what.isin(COL)]; y = 0; yt, yl = [], []
for w in COL:
    for r in q[q.what == w].sort_values(["stop", "p"]).itertuples():
        b.plot([r.lo, r.hi], [y, y], color=COL[w], lw=3, solid_capstyle="round"); b.plot(r.price_bp, y, MK[w], color=COL[w], ms=10, mec="white", mew=1.5); b.text(r.hi + .22, y, f"{r.price_bp:+.1f}", va="center", fontsize=12); yt.append(y); yl.append(f"{r.stop:g} ATR, {r.p}"); y += 1
    b.text(-2.7, y - (4 if w != "pool" else 2) - .62, NAME[w], fontsize=12.5, weight="bold", ha="left", bbox=dict(fc="white", ec="none", pad=1.5)); y += 1.0
b.set_yticks(yt, yl); b.set_ylim(y - .9, -1.3); b.set_xlim(-2.8, 8.4); b.axvline(0, color=SUB, lw=1.2); b.axvline(7, color=INK, lw=2, ls="--"); b.text(6.85, y - 1.15, "one round trip\ncosts about 7 bp", ha="right", va="bottom", fontsize=12.5); b.grid(axis="x", color=GRID, lw=.8); b.set_axisbelow(True); b.set_xlabel("extra move per trade vs the 0.25 stop, before costs, in bp (100 bp = 1%)")
for k in (a, b): [k.spines[z].set_visible(False) for z in ("top", "right", "left")]; k.tick_params(length=0)
f.text(.065, .945, "A wider stop makes the loss look smaller, not the trade better", fontsize=23, weight="bold"); f.text(.065, .907, "Same entries, held to 15:55. No average gets above zero, and the extra price move is about nothing.", fontsize=14, color=SUB)
for k, t, u in ((a, "In R the loss shrinks almost only because 1R got bigger", "2021-24, average of each group"), (b, "What the wider stop adds in price", "Bar = 95% range. Dashed line = what one round trip costs")): p = k.get_position(); f.text(p.x0, .835, t, fontsize=14.5, weight="bold"); f.text(p.x0, .802, u, fontsize=12.5, color=SUB)
f.text(.065, .012, "Dates: 2021-24 = Apr 2021 to Sep 2024, 2025-26 = May 2025 to Dec 2026. Generator rules were picked on the recent years, so only 2021-24 is shown.\nOne-off 5-minute simulator (E4, B17), costs in. Today's symbol list, so dead names are missing. Educational only, not financial advice.", fontsize=11.5, color=SUB); f.savefig(B / "charts/smaller_not_better.png", facecolor="white")
