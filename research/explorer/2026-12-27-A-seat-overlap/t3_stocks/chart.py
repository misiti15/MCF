"""Chart for A14 T3 (reads d3_pairs.csv.gz, d4_arrivals.csv, results.json). Educational only - not financial advice."""
import json, os, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); r = json.load(open(f"{H}/results.json")); d = pd.read_csv(f"{H}/d3_pairs.csv.gz"); a = pd.read_csv(f"{H}/d4_arrivals.csv")
B, O, K, G = "#257de0", "#f47230", "#191919", "#666666"; plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": K, "axes.labelcolor": G, "xtick.color": G, "ytick.color": G})
f, ax = plt.subplots(1, 3, figsize=(15, 5.6), facecolor="white"); c = r["fit_older"]; o, w = r["D3_older"], r["D3_arrivals"]
for x, k, col, t in ((ax[0], "older", B, f"Older setups: {o['pairs']:,} pairs\nscore {o['score']:.2f} (cross-fit)"), (ax[1], "arrivals", O, f"December arrivals: {w['pairs']} pairs, {w['n_new_setups']} new setups\nscore {w['score']:.2f} (line fitted on older pairs only)")):
    g = d[d.set == k]; x.scatter(g.screen * 100, g.live * 100, s=26, color=col, alpha=.3 if k == "older" else .55, edgecolor="white", lw=.4); z = np.array([0, 100]); x.plot(z, z, color="#9c9c9c", lw=1, ls=(0, (4, 3))); x.plot(z, 100 * c["intercept"] + c["slope"] * z, color=K, lw=2)
    x.text(56, 66, "equal", color=G, ha="right"); x.annotate("fitted line", (90, 65.5), (84, 47), color=K, ha="center", arrowprops=dict(arrowstyle="-", color=G, lw=.8)); x.set_title(t, loc="left", fontsize=11, fontweight="bold"); x.set_xlabel("Shared stock-days in the 2-year screen (%)"); x.set_ylabel("Shared stock-days Live (%)")
g = a[(a.active > 0) & a.max_overlap_same_side.notna()]; q = r["D4"]
jit = np.random.default_rng(1).uniform(-1.6, 1.6, len(g))
ax[2].scatter(g.max_overlap_same_side * 100, g.fresh_share * 100 + jit, s=28 * g.active, color=O, alpha=.55, edgecolor="white", lw=.8)
ax[2].set_title(f"{q['usable']} arrivals, {q['usable_active_days']} active days\ncorrelation {q['primary_max_overlap_same_side']['corr_weighted_by_active_days']:.2f}; only {q['with_5plus']} arrivals have 5+ days", loc="left", fontsize=11, fontweight="bold"); ax[2].set_xlabel("Highest screen overlap with a seated setup (%)"); ax[2].set_ylabel("Fresh share of Live active days (%)")
ax[2].text(56, 78, "dot size = active days (1 to 9)", color=G, fontsize=9)
for x in ax: x.set_xlim(-4, 104); x.set_ylim(-5, 105); x.grid(color="#e8e8e8", lw=.7); x.set_axisbelow(True); [x.spines[s].set_visible(False) for s in ("top", "right")]
f.suptitle("Screen overlap forecasts shared Live stock-days: strongly for near-copies, moderately for the rest", x=.012, ha="left", fontsize=14, fontweight="bold")
f.text(.012, .012, "Live = paper trades, testing accounts, no Graveyard; same-side pairs, days both traded, 10+ stock-days each. Older pairs 10-06..12-04, arrivals 12-07..12-24. Screen = Jan-Mar, Aug, Sep 1-15 2026.\nWithout near-copies the scores drop to 0.45, 0.63 and -0.35. Educational only - not financial advice.", color=G, fontsize=9)
f.tight_layout(rect=(0, .07, 1, .95)); os.makedirs(f"{H}/../charts", exist_ok=True); f.savefig(f"{H}/../charts/t3_stocks.png", dpi=130)
