"""B19 chart: average move in units of its own round-trip cost, both periods. Educational only - not financial advice."""
import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = __file__.rsplit("/", 2)[0]; f, c = (pd.read_csv(f"{R}/results/{k}.csv").set_index("test") for k in ("fit", "check_all"))
N = {"T4b": "Buy last year's losers, early January", "T4a": "Short losers, late December", "T2": "Fade the index-rebalance push, next day", "T3a": "Expiry day, 10:00: toward the strike", "T3b": "Expiry day, 13:00: toward the strike", "T1a": "Buy after a halt on the way down", "T1c": "   same, 30 minutes only", "T1b": "Short after a halt on the way up*", "T1d": "   same, 30 minutes only"}
fig, a = plt.subplots(figsize=(10, 5.6), dpi=200, facecolor="#ffffff"); a.set_facecolor("#ffffff"); a.axvspan(-1, 1, color="#e9e8e4", lw=0, zorder=0); a.axvline(0, color="#a9a8a2", lw=1)
for i, t in enumerate(N):
    for d, col, off, lab in ((f, "#257de0", -.15, "2016-2020"), (c, "#f47230", .15, "2021-2026")):
        r = d.loc[t]; k = -1 if t == "T3a" else 1; y = i + off; a.plot([k * r.lo90 / r.cost, k * r.hi90 / r.cost], [y, y], color=col, lw=2, solid_capstyle="round"); a.plot(k * r.move / r.cost, y, "o", ms=8, color=col, mec="#ffffff", mew=1.5, label=lab if i == 0 else None)
a.set_yticks(range(len(N)), N.values(), color="#33322e"); a.invert_yaxis(); a.set_xlabel("Average move before cost, in round-trip costs (line = 90% range). Right of the grey band = more than cost", color="#5b5a54"); a.grid(axis="x", color="#e9e8e4", lw=.8); a.set_axisbelow(True); a.tick_params(length=0, colors="#33322e")
for s in a.spines.values(): s.set_visible(False)
a.legend(frameon=False, loc="lower left", labelcolor="#33322e"); a.set_title("Forced traders: no trade beat its cost clearly in both periods", loc="left", color="#1d1c19", fontsize=13, weight="bold")
fig.text(.01, .01, "*Mostly stocks that probably could not be shorted normally; easy-to-borrow names made about zero after cost. Event study, not Live. Educational only — not financial advice", fontsize=7.5, color="#5b5a54"); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(f"{R}/charts/forced.png")
