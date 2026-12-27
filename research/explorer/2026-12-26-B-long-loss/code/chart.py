"""B15 chart: where the Live long R goes, before and since ARENA (all sessions, as registered). Educational only - not financial advice."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
from lib15 import *
x = load(); x = x[x.side == 1]; x["mg"] = x.market + x["group"]
P = [("r", "Net result"), ("mg", "Market and\nsimilar stocks"), ("pick", "Picking the stock"), ("trading", "Trading cost\n(fills + cost model)")]
fig, ax = plt.subplots(figsize=(8, 4.4), dpi=200); fig.patch.set_facecolor("#fcfcfb"); ax.set_facecolor("#fcfcfb")
for j, (a, c, l) in enumerate(((False, "#257de0", "Before ARENA, 10-06 to 12-01 (12,170 trades, 40 days)"), (True, "#f47230", "ARENA, 12-02 to 12-24 (3,530 trades, 17 days)"))):
    s = [stat(x[x.arena == a][k], x[x.arena == a].date) for k, _ in P]; m = np.array([q["avg"] for q in s]); e = 1.96 * np.array([q["se"] for q in s]); X = np.arange(4) + (j - .5) * .38; print(l, m.round(4), e.round(3))
    ax.bar(X, m, .35, color=c, label=l); ax.errorbar(X, m, e, fmt="none", ecolor="#52514e", lw=1)
    for u, v, w in zip(X, m, e): ax.text(u, v + (w + .008) * np.sign(v), f"{v:+.2f}R", ha="center", va="bottom" if v > 0 else "top", fontsize=9, color="#0b0b0b")
ax.axhline(0, color="#52514e", lw=.8); ax.set_xticks(range(4), [n for _, n in P]); ax.set_ylim(-.33, .20); ax.set_ylabel("Average R per trade"); ax.grid(axis="y", color="#e1e0d9", lw=.6); ax.set_axisbelow(True); [ax.spines[k].set_visible(False) for k in ("top", "right", "left", "bottom")]; ax.tick_params(length=0)
ax.legend(frameon=False, fontsize=8, loc="upper left"); ax.set_title("Live longs pay about the same trading cost before and since ARENA", loc="left", fontsize=11)
fig.text(.01, .01, "Live, after LR8 costs. Lines = 95% range, days as the unit. Net = the other three added up. Educational only, not financial advice.", fontsize=7, color="#52514e"); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(RES.parent / "charts/long_split.png")
