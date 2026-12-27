"""A15 chart. Educational only - not financial advice."""
import os, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); a = pd.read_csv(f"{H}/../t2_stretch/stretch.csv").stretch_share * 100; b = pd.read_csv(f"{H}/../t1_coverage/coverage.csv").coverage * 100
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": "#0b0b0b", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"})
fig, ax = plt.subplots(1, 2, figsize=(11, 4.4), facecolor="#fcfcfb", sharey=True)
for x, v, t, l, n in ((ax[0], a, "Most setups: half the trades in one 5-session run", "% of trades made in the busiest 5 sessions in a row", f"{(a >= 50).sum()} of {len(a)} setups\nat 50% or more"),
                      (ax[1], b, "Few repeats of the common kinds of day", "% of all market days whose kind was traded at least twice", f"{(b >= 50).sum()} of {len(b)} setups\nat 50% or more")):
    x.hist(np.minimum(v, 99.99), bins=np.arange(0, 101, 10), color="#2a78d6", rwidth=.94); x.set_facecolor("#fcfcfb"); x.axvline(50, color="#52514e", lw=1, ls="--")
    x.set_title(t, loc="left", fontsize=12, weight="bold"); x.set_xlabel(l); x.set_axisbelow(True); x.grid(axis="y", color="#e6e5e1", lw=.7); x.set_xlim(0, 100)
    x.spines[["top", "right", "left"]].set_visible(False); x.tick_params(length=0); x.text(.98, .97, n, transform=x.transAxes, ha="right", va="top", weight="bold")
ax[0].set_ylabel("Setups"); ax[0].set_ylim(0, 75)
fig.text(.01, .01, "Live (paper) trade counts, 194 setups up to the day each had 15 active days and 30 trades, 2026-10-06..12-24. Educational only — not financial advice.", fontsize=8, color="#52514e")
fig.tight_layout(rect=(0, .04, 1, 1)); fig.savefig(f"{H}/coverage.png", dpi=150)
