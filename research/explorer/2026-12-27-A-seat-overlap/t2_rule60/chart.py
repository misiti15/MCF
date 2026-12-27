import json, sys, os
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
h = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(h + "/results.json")); BN = ["0-20", "20-40", "40-60", "60+"]
fig, ax = plt.subplots(2, 2, figsize=(11, 7.6), sharey="row", facecolor="#fcfcfb"); ink, mut = "#1a1a19", "#6b6a66"
for c, (sd, t) in enumerate((("same_side", "Same side (both long or both short)"), ("opposite_side", "Opposite sides"))):
    for r, (k, rk, yl) in enumerate((("live_r", "live_r_range", "Live daily-result correlation"), ("same_stock_day_share", "share_range", "Share of stock-days in common, Live"))):
        a = ax[r, c]; a.set_facecolor("#fcfcfb"); a.axhline(0, color="#b9b8b3", lw=1)
        for w, col, dx, lab in (("D2_main_1006_1204", "#257de0", -.12, "Oct 6 - Dec 4 (main)"), ("D2_arena_1202_1224", "#f47230", .12, "Dec 2 - Dec 24 (ARENA)")):
            for i, b in enumerate(R[w][sd]["bands"]):
                if k not in b: continue
                a.plot([i + dx] * 2, b[rk], color=col, lw=2, solid_capstyle="round"); a.plot(i + dx, b[k], "o", color=col, ms=9, mec="#fcfcfb", mew=1.5, label=lab if i == 0 else None)
                a.annotate(f"{b[k]:.2f}" if r == 0 else f"{b[k]:.0%}", (i + dx, b[k]), xytext=(-8 if dx < 0 else 8, 0), textcoords="offset points", ha="right" if dx < 0 else "left", va="center", fontsize=9, color=ink)
        if c == 1: a.text(3 if r else 3, .1 if r else .35, "no pairs with\n5+ shared days", ha="center", fontsize=9, color=mut)
        def lb(i):
            m, q = [R[w][sd]["bands"][i]["pairs"] for w in ("D2_main_1006_1204", "D2_arena_1202_1224")]; return f"{BN[i].replace("+", "%+") if "+" in BN[i] else BN[i] + "%"}\n{m:,} / {q:,} pairs"
        a.set_xticks(range(4), [lb(i) for i in range(4)], fontsize=9, color=mut); a.set_xlim(-.6, 3.6); a.grid(axis="y", color="#e8e7e3", lw=.8); a.set_axisbelow(True); a.tick_params(length=0, colors=mut)
        for s in a.spines.values(): s.set_visible(False)
        if c == 0: a.set_ylabel(yl, color=ink)
        else: a.tick_params(labelleft=False)
        if r == 0: a.set_title(t, loc="left", fontsize=11, color=ink)
        else:
            a.set_xlabel("Overlap in the 2-year screen (pairs: main / ARENA)", color=mut, fontsize=9); a.yaxis.set_major_formatter(lambda v, p: f"{v:.0%}")
ax[0, 0].legend(frameon=False, loc="upper left", fontsize=9, labelcolor=ink)
fig.suptitle("Older setups: the more two overlap in the screen, the more they repeat Live. It climbs steadily, with no proven step at 60%", x=.02, ha="left", fontsize=14, color=ink, weight="bold")
fig.text(.02, .012, "Older setups only. Dots: average; lines: 95% range (wider of resampling setups or days). Live = paper trades after costs. Educational only — not financial advice.", fontsize=8.5, color=mut)
fig.tight_layout(rect=(0, .03, 1, .96)); fig.savefig(h + "/../charts/t2_rule60.png", dpi=130)
