"""Two charts of the silent days (A11 T3). Reads T1's classes and T4's coded table. Educational only - not financial advice."""
import sys; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "t1_classes")); from lib import *; sys.path.insert(0, str(S)); from pop import d as POP
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import Patch
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 13, "axes.edgecolor": "#d0d0d0", "text.color": "#191919", "axes.labelcolor": "#666666", "xtick.color": "#666666", "ytick.color": "#191919"})
N = pd.read_csv(H.parent / "t1_classes/classes.csv.gz"); N["c"] = N.cls.str[0]; T4 = json.load(open(H.parent / "t4_coded/results.json")); cm = pd.Series([m["date"] for m in T4["missed"]]).value_counts(); cod = POP[(POP.type != "lab") & POP.nosig].groupby("date").size()
n = {c: int((N.c == c).sum()) for c in "012345"}; ms = n["1"] + len(T4["missed"]); cq = int(cod.sum()) - len(T4["missed"]); assert sum(n.values()) + int(cod.sum()) == int(POP.nosig.sum()) == 1608
BL, OR, AQ, YE, GR, RE = "#257de0", "#f47230", "#00b894", "#f2a600", "#a9a9a9", "#ec4647"
rows = [("The market condition it waits for never came", "e.g. it only trades when the S&P 500 is up 0.5%", n["2"], BL), ("No stock showed the pattern it looks for", "the market was right, or the setup needs no market condition", n["4"], OR), ("Market and stock both lined up, never at the same moment", "", n["3"], AQ), ("Hand-coded setups: their trigger never came", "mostly index-dip setups; the index never dipped enough", cq, GR), ("Half day: closed before its trading hours began", "24 December only", n["0"], YE), ("Could not be checked", "", n["5"], GR), ("Missed: there was a trigger, but nothing was logged", "", ms, RE)]
foot = "Testing A-H and the Setup Generator, 2-24 December 2026 (17 sessions). Triggers recomputed afterwards from recorded prices, not Live results. Educational only - not financial advice."
f, a = plt.subplots(figsize=(16, 9), dpi=100); f.patch.set_facecolor("white"); f.subplots_adjust(left=.40, right=.93, top=.82, bottom=.10)
for i, (t, s, v, c) in enumerate(rows):
    y = -i; a.barh(y, v, height=.52, color=c); a.text(v + 10, y, f"{v:,}  ({100 * v / 1608:.0f}%)", va="center", fontsize=16, fontweight="bold")
    a.text(-14, y + (.13 if s else 0), t, ha="right", va="center", fontsize=15)
    if s: a.text(-14, y - .22, s, ha="right", va="center", fontsize=12, color="#666666")
a.set_xlim(0, 1060); a.set_ylim(-6.6, .6); a.set_yticks([]); a.set_xticks([]); [a.spines[k].set_visible(False) for k in ("top", "right", "bottom")]
f.text(.03, .93, f"Why setups were silent: {100 * n['2'] / 1608:.0f}% of the time the market never gave them the go-ahead", fontsize=23, fontweight="bold"); f.text(.03, .882, f"1,608 silent days (one setup, one session, no signal logged), sorted by reason", fontsize=16, color="#666666"); f.text(.03, .03, foot, fontsize=11, color="#666666"); f.savefig(H.parent / "charts/1_what_silent_days_were.png"); plt.close(f)
g = N.groupby(["date", "c"]).size().unstack(fill_value=0).reindex(DAYS); g["miss"] = g["1"] + cm.reindex(DAYS).fillna(0).astype(int); g["oth"] = g["5"] + cod.reindex(DAYS).fillna(0).astype(int) - cm.reindex(DAYS).fillna(0).astype(int)
ser = [("2", "Market condition never came", BL), ("4", "No stock showed the pattern", OR), ("3", "Never at the same moment", AQ), ("0", "Half day: closed too early", YE), ("oth", "Hand-coded setups with no trigger, or could not be checked", GR), ("miss", "Missed trigger", RE)]
f, a = plt.subplots(figsize=(16, 9), dpi=100); f.patch.set_facecolor("white"); f.subplots_adjust(left=.05, right=.98, top=.76, bottom=.13); b = np.zeros(len(DAYS)); x = np.arange(len(DAYS)); seated = POP.groupby("date").size().reindex(DAYS)
for k, t, c in ser:
    v = g[k].to_numpy(); a.bar(x, v, bottom=b, width=.68, color=c, edgecolor="white", linewidth=1.5)
    for i in x:
        if v[i] >= 11 and k in ("2", "4", "0"): a.text(i, b[i] + v[i] / 2, str(v[i]), ha="center", va="center", fontsize=13, color="white" if k == "2" else "#191919")
    b += v
assert b.sum() == 1608
for i in x: a.text(i, b[i] + 2, f"{int(b[i])}", ha="center", va="bottom", fontsize=15, fontweight="bold", bbox=dict(fc="white", ec="none", pad=1))
a.set_xticks(x, [pd.Timestamp(d).strftime("%a\n%-d Dec") for d in DAYS], fontsize=13); a.set_ylim(0, 142); a.set_yticks([0, 40, 80, 120]); a.tick_params(length=0, axis="both"); a.tick_params(axis="y", colors="#666666"); a.grid(axis="y", color="#ececec"); a.set_axisbelow(True); [a.spines[k].set_visible(False) for k in ("top", "right", "left")]
f.legend(handles=[Patch(color=c, label=t) for _, t, c in ser], loc="upper left", bbox_to_anchor=(.025, .865), ncol=3, frameon=False, fontsize=14, handlelength=1, handleheight=1, columnspacing=2.2)
f.text(.03, .93, "On every session, waiting for the right market was the main reason for silence", fontsize=23, fontweight="bold"); f.text(.03, .885, f"Silent setups per session, by reason (about {int(seated.min())}-{int(seated.max())} setups had a seat each day)", fontsize=16, color="#666666"); f.text(.03, .03, foot, fontsize=11, color="#666666"); f.savefig(H.parent / "charts/2_silent_days_by_session.png"); print(g.to_string(), rows, seated.to_dict())
