"""A16 T3 chart. Educational only - not financial advice."""
import re
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pandas as pd
from matplotlib.lines import Line2D
INK, MUT, GRID, BAND, BLUE, OR = "#191919", "#666666", "#ececec", "#d9d9d9", "#257de0", "#f47230"
s = pd.read_csv("setups.csv").sort_values("avg_r", ascending=False).reset_index(drop=True)
def nm(x):
    m = re.match(r"(GEN-\d+-\d+)-.*?(long|short)(-WB\d+)?$", x)
    return f"{m[1]}{m[3] or ''} {m[2]}" if m else x
s["nm"] = s.setup.map(nm); assert s.nm.is_unique
s["flip"] = s.flip_avg | s.flip_wo_best
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
h = (len(s) + 1) // 2; fig, ax = plt.subplots(1, 2, figsize=(17, 12.5), sharex=True, facecolor="white")
lo = (s.avg_r - s.se).min(); hi = (s.avg_r + s.se).max()
for a, d in zip(ax, (s[:h], s[h:])):
    a.set_xlim(min(lo, -.9) - .05, hi + .32); a.set_ylim(h - .4, -.6)
    a.axvline(0, color="#9c9c9c", lw=1, zorder=1)
    for i, r in enumerate(d.itertuples()):
        c = BLUE if r.b2_pass else OR
        a.plot([r.avg_r - r.se, r.avg_r + r.se], [i, i], color=BAND, lw=12, solid_capstyle="butt", zorder=2)
        a.plot([r.stop_lo, r.stop_hi], [i, i], color=c, lw=6, solid_capstyle="butt", zorder=3)
        a.plot([r.avg_r] * 2, [i - .36, i + .36], color=INK, lw=1.6, solid_capstyle="butt", zorder=4)
        if r.flip: a.text(hi + .30, i, "sign can flip", va="center", ha="right", fontsize=9, color=INK)
    a.set_yticks(range(len(d))); a.set_yticklabels(d.nm, fontsize=9, color=INK)
    for t, ok in zip(a.get_yticklabels(), d.b2_pass): t.set_fontweight("normal" if ok else "bold")
    a.grid(axis="x", color=GRID, lw=.8); a.set_axisbelow(True); a.tick_params(length=0, colors=MUT); a.tick_params(axis="y", labelcolor=INK)
    for k in a.spines.values(): k.set_visible(False)
    a.set_xlabel("Average R per trade, after costs", color=MUT)
m = int((~s.b2_pass).sum()); f = int(s.flip.sum())
fig.text(.012, .972, f"{m} of {len(s)} setups move more than the bar allows if the daily stop fires a moment earlier or later", fontsize=17, fontweight="bold", color=INK)
fig.text(.012, .949, f"Live record 12-02 to 12-24, sorted by average R. {f} setups can change sign, on average R or on average R without the best day (the second is not drawn).", fontsize=11.5, color=MUT)
fig.legend(handles=[Line2D([], [], marker="|", ls="", ms=14, mew=1.8, color=INK, label="Live average R"),
    Line2D([], [], color=BAND, lw=9, label="Day-to-day noise (1 standard error each side)"),
    Line2D([], [], color=BLUE, lw=4, label="Stop range, within the bar"),
    Line2D([], [], color=OR, lw=4, label="Stop range over the bar (more than a quarter of the noise); name in bold")],
    loc="upper left", bbox_to_anchor=(.008, .94), ncol=4, frameon=False, fontsize=10.5, labelcolor=INK)
fig.text(.012, .012, "Educational only — not financial advice. Stop range = 5th to 95th percentile of 5,000 draws; stops that fire later add offline (Yardstick) estimates, never Live trades. No visible coloured bar = the range is zero or tiny.", fontsize=9.5, color=MUT)
fig.tight_layout(rect=(0, .03, 1, .91), w_pad=2); fig.savefig("../charts/stop_range.png", dpi=110)
from PIL import Image
P = "../charts/stop_range.png"; Image.open(P).convert("RGB").quantize(64, dither=0).save(P, optimize=True)  # small file
