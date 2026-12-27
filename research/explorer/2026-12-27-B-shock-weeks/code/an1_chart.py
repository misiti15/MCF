"""B18 analyst 1: charts/episodes.png from results/an1_episodes.csv. Educational only - not financial advice."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd
H = __file__.rsplit("/", 2)[0]; e = pd.read_csv(H + "/results/an1_episodes.csv"); n = len(e); assert n == 27
INK, MUTE, UP, DN, AP = "#191919", "#5c5c5c", "#257de0", "#ec4647", "#f2a600"
y = np.where(e.per == "FIT", np.arange(n), np.arange(n) + 1.2); w = lambda p: np.average(e.fade_net[e.per == p], weights=e.days[e.per == p])
c = np.where(e.per == "APR25", AP, np.where(e.fade_net > 0, UP, DN)); plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK})
f, a = plt.subplots(figsize=(6.4, 10.4), facecolor="white"); f.subplots_adjust(left=.285, right=.97, top=.835, bottom=.095)
k = (e.per == "FIT").sum(); a.axhspan(-1.55, k - .45, color="#eaf2fc", lw=0, zorder=0); a.axhspan(k - .35, y[-1] + .6, color="#f3f3f3", lw=0, zorder=0)
a.barh(y, e.fade_net, .66, color=c, zorder=3); a.vlines([0, 0], [-.5, k + .7], [k - .5, y[-1] + .6], color=INK, lw=1, zorder=4)
for i in range(n):
    v = e.fade_net[i]; ap = e.per[i] == "APR25"
    a.text(v + (3 if v > 0 else -3), y[i], f"{v:+.0f}", va="center", ha="left" if v > 0 else "right", fontsize=9.5, color=INK, weight="bold" if ap else "normal", zorder=5)
    if ap: a.text(70, y[i] - .95, "April 2025: not counted", va="center", ha="center", fontsize=10.5, weight="bold")
a.text(-58, -1.0, f"2016-2020, idea picked here: {w('FIT'):+.1f} a day", va="center", ha="left", fontsize=10.5, weight="bold", zorder=5); a.text(-58, k + .2, f"2021-2026, idea tested here: {w('HOLD'):+.1f} a day", va="center", ha="left", fontsize=10.5, weight="bold", zorder=5)
a.set_yticks(y, [f"{pd.Timestamp(s):%-d %b %Y} ({d}d)" for s, d in zip(e.start, e.days)], fontsize=10); a.set_ylim(y[-1] + .6, -1.55); a.set_xlim(-62, 176); a.set_xticks([-50, 0, 50, 100, 150]); a.tick_params(length=0, labelsize=10, colors=INK); a.grid(axis="x", color="#d5d5d5", lw=.7, zorder=1); a.hlines([-1.0, k + .2], 45, 176, color=["#eaf2fc", "#f3f3f3"], lw=22, zorder=2)
for s in a.spines.values(): s.set_visible(False)
a.set_xlabel("Average gain per day after costs, in basis points (100 = 1%)", fontsize=10.5, color=INK, x=.40)
f.text(.03, .977, "Betting against the 11:00 index move\nin shock weeks: no steady payoff", fontsize=15.5, weight="bold", va="top", linespacing=1.2)
f.text(.03, .905, "Trade: SPY + QQQ against their 09:50-11:00 move, held 11:00 to 15:50.\nOne bar per shock spell, by start date (trading days in brackets).\nBlue = gained, red = lost.", fontsize=10, color=MUTE, va="top", linespacing=1.35)
f.text(.03, .012, "10-minute event study, not live trades. Educational only, not financial advice.", fontsize=9, color=MUTE)
f.savefig(H + "/charts/episodes.png", dpi=160, facecolor="white"); print(w("FIT"), w("HOLD"), int((e.fade_net[e.per == "FIT"] > 0).sum()), int((e.fade_net[e.per == "HOLD"] > 0).sum()))
