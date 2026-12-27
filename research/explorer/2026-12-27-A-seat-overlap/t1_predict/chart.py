"""Chart + [added] side-only score on P2 pairs (1 added configuration, description only)."""
import json, os, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(f"{O}/results.json")); p = pd.read_csv(f"{O}/p2_pairs.csv"); w = p.n - 3
def wc(a, b): a = a - np.average(a, weights=w); b = b - np.average(b, weights=w); return float((w * a * b).sum() / np.sqrt((w * a * a).sum() * (w * b * b).sum()))
J["added"] = {"P2_side_only_score": wc(p.same_side, p.z), "check_P2_Both": wc(p.pred_z, p.z)}; J["configs"] = {"planned_T1": 8, "added": 1}
print(J["added"], p.loc[p.overlap.idxmax(), ["a", "b", "overlap", "x1"]].tolist(), p.x1.max()); json.dump(J, open(f"{O}/results.json", "w"), indent=1)
bl, og, ink, mut, grid = "#257de0", "#f47230", "#191919", "#666666", "#e1e0d9"
plt.rcParams.update({"font.size": 10, "text.color": ink, "axes.labelcolor": mut, "xtick.color": mut, "ytick.color": ink, "axes.edgecolor": grid, "figure.facecolor": "#ffffff", "axes.facecolor": "#ffffff"})
f, (a, b) = plt.subplots(1, 2, figsize=(13, 5.8), gridspec_kw=dict(wspace=.28, left=.17, right=.97, top=.77, bottom=.16))
nm = [("Both", "All three clues\n(stocks, results, rules)"), ("Screen", "2-year screen\n(stocks, results)"), ("SideOnly", "Just: long or short?"), ("Text", "Shared rules only"), ("Rule60", "60% overlap rule"), ("Label", "Same family label")]
for i, (k, l) in enumerate(nm):
    m = J["P1"]["models"][k]; c = bl if k != "SideOnly" else mut; a.plot([m["ci"]["lower"], m["ci"]["upper"]], [-i, -i], color=c, lw=2); a.plot(m["score"], -i, "o", ms=9, color=c, mec="#ffffff", mew=2); a.text(m["score"], -i + .2, f"{m['score']:.2f}", ha="center", color=ink)
a.set_yticks([-i for i in range(6)], [l for _, l in nm]); a.axvline(0, color=mut, lw=1); a.set_xlim(-.02, .55); a.set_ylim(-5.6, .7); a.grid(axis="x", color=grid, lw=.7); a.set_axisbelow(True); a.tick_params(length=0)
a.set_title("Older setups (6,040 pairs, Oct 6 to Dec 4)", loc="left", fontsize=11, fontweight="bold"); a.set_xlabel("Forecast score (0 = useless, 1 = perfect); line = 95% range")
for s, c, l, mk in ((1, bl, "Same side", "o"), (-1, og, "Opposite sides", "^")):
    g = p[p.same_side == s]; b.scatter(g.pred_r, g.r, s=34, color=c, marker=mk, alpha=.75, ec="#ffffff", lw=.8, label=f"{l} ({len(g)} pairs, average {np.average(g.r, weights=g.n - 3):+.2f})")
b.axhline(0, color=mut, lw=.8); b.axvline(0, color=mut, lw=.8); b.grid(color=grid, lw=.7); b.set_axisbelow(True); b.tick_params(length=0); b.set_ylim(-1.05, 1.05)
b.set_title("12 new setups (231 pairs, Dec 7 to 24; only 5-9 shared days each)", loc="left", fontsize=11, fontweight="bold"); b.set_xlabel("Forecast correlation"); b.set_ylabel("Actual Live correlation"); b.legend(loc="upper left", bbox_to_anchor=(-.12, -.12), ncol=2, columnspacing=1, handletextpad=.2, frameon=False, fontsize=9)
f.suptitle("Knowing long or short tells us about as much as the full forecast", x=.02, ha="left", fontsize=15, fontweight="bold", y=.97)
f.text(.02, .885, "Can we tell before seating a setup how closely its daily Live results will move with another setup's?  Forecast from the 2-year screen and rule text; results are Live, after costs.", color=mut, fontsize=10)
f.text(.02, .015, "Educational only — not financial advice", color=mut, fontsize=8.5); [x.spines[["top", "right", "left"]].set_visible(False) for x in (a, b)]; f.savefig(os.path.join(O, "../charts/t1_predict.png"), dpi=130)
