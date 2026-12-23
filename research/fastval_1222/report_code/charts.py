"""Render the two final-report charts. Educational only - not financial advice."""
import json, sys, os
import pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
F = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fastval"
sys.path.insert(0, F + "/baseline")
import score_method as sm
OUT = F + "/charts"

def ps(rows):
    d = pd.DataFrame(rows); return d[["mean_live", "mean_pred"]].rename(columns={"mean_live": "live", "mean_pred": "pred"})
def j(p): return json.load(open(F + "/" + p))
cover = pd.read_csv(F + "/baseline/tools/replay_aslive_cover.csv")
def scored(pq, cov=cover, which="holdout"):
    p = pd.read_parquet(F + "/" + pq)
    return ps(sm.score(p, cover=cov, which=which, scope="all")["per_setup"])

panels = []
panels.append(("R0 Session replay (today)", ps(j("baseline/tools/replay_aslive_scores.json")["holdout/all"]["per_setup"]), "8 hold-out"))
panels.append(("R1 LP1 fill model", ps(j("r1/livepath/lp1_holdout_scores.json")["results"]["('cell', True, False)|all"]["per_setup"]), "8 hold-out"))
panels.append(("R1 Pairlearn", ps(j("r1/pairlearn/out_holdout_scores.json")["pairlearn/holdout/all"]["per_setup"]), "8 hold-out"))
try: panels.append(("R1 Vendors (NBBO re-price)", scored("r1/vendors/pred_Q2_fit.parquet"), "8 hold-out"))
except Exception as e: print("vendors", e)
try: panels.append(("R2 Polltape", scored("r2/polltape/out/pred_ho_chosen.parquet"), "8 hold-out"))
except Exception as e: print("polltape", e)
panels.append(("R2 FASTSIG", ps(j("r2/fastsig/scores_holdout_O2.json")["scores"]["P1-T0-O2/all"]["per_setup"]), "8 hold-out"))
w = pd.read_csv(F + "/r2/verdict/per_setup_WIDE.csv")
panels.append(("R2 Verdict (replay -0.036R)", pd.DataFrame({"live": w.mean_l, "pred": w.mean_p + 0.035}), "75 wide hold-out"))
f = pd.read_csv(F + "/r3/walkfwd/step2_fidelity_per_setup.csv")
panels.append(("R3 Walkfwd (new GEN stream)", pd.DataFrame({"live": f.mean_l, "pred": f.mean_p}), f"{len(f)} never-calibrated"))
a = pd.read_csv(F + "/r3/anchor/setups_scored.csv").set_index("setup"); h = pd.read_csv(F + "/r3/anchor/pred_lofo.csv", index_col=0)
a = a[(a["pop"] == "WIDE") & (a["scorable"] == True)].join(h["H"], how="inner")
panels.append(("R3 Anchor hybrid H", pd.DataFrame({"live": a.live_avg, "pred": a.H}), f"{len(a)} wide hold-out"))
try:
    p = pd.read_parquet(F + "/r3/timemachine/out/pred_early_VA.parquet")
    dts = sorted(pd.to_datetime(p.entry_time).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d").unique()) if pd.to_datetime(p.entry_time).dt.tz is not None else sorted(pd.to_datetime(p.entry_time).dt.strftime("%Y-%m-%d").unique())
    r = sm.score(p, cover=list(dts), which="all", scope="all")
    panels.append(("R3 Timemachine (earlier window)", ps(r["per_setup"]), f"{len(r['per_setup'])} setups, 10-22..11-16"))
except Exception as e: print("tm", e)
k = pd.read_csv(F + "/r4/knownanswer/out/per_setup_KA_HOLD_parents.csv"); k = k[(k.count_live >= 10) & (k.count_pred >= 10)]
panels.append(("R4 Knownanswer FASTSIG-KA (best)", pd.DataFrame({"live": k.mean_live, "pred": k.mean_pred}), f"{len(k)} hold-out parents, leak-free"))

BLUE, GRAY, INK, INK2 = "#257de0", "#9c9c9c", "#191919", "#666666"
n = len(panels); cols = 4; rows = int(np.ceil(n / cols))
fig, axs = plt.subplots(rows, cols, figsize=(16, 4.1 * rows), facecolor="white")
lim = (-1.0, 0.5)
for ax, (t, d, sub) in zip(axs.flat, panels):
    d = d.dropna(); best = "best" in t
    ax.plot(lim, lim, color=INK2, lw=1, ls="--", zorder=1)
    ax.axhline(0, color="#e0e0e0", lw=0.8, zorder=0); ax.axvline(0, color="#e0e0e0", lw=0.8, zorder=0)
    ax.scatter(d.live.clip(*lim), d.pred.clip(*lim), s=40 if best else 34, color=BLUE if best else GRAY,
               edgecolor="white", linewidth=1.2, zorder=3)
    r = np.corrcoef(d.live, d.pred)[0, 1] if len(d) > 2 else np.nan
    sg = (np.sign(d.live) == np.sign(d.pred)).mean() * 100
    ax.set_title(t, fontsize=10.5, color=INK, loc="left", fontweight="bold" if best else "normal")
    ax.text(0.03, 0.97, f"{sub}\nr = {r:.2f}, sign right {sg:.0f}%", transform=ax.transAxes, va="top", fontsize=8.5, color=INK2)
    ax.set_xlim(lim); ax.set_ylim(lim)
    for s in ["top", "right"]: ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]: ax.spines[s].set_color("#cccccc")
    ax.tick_params(colors=INK2, labelsize=8)
    if best:
        for s in ["left", "bottom"]: ax.spines[s].set_color(BLUE); ax.spines[s].set_linewidth(1.5)
for ax in axs.flat[n:]: ax.axis("off")
for ax in axs[-1]: ax.set_xlabel("Live avg R per setup (after costs)", fontsize=9, color=INK2)
for ax in axs[:, 0]: ax.set_ylabel("Method's avg R per setup", fontsize=9, color=INK2)
fig.suptitle("Fast-evaluation methods vs live, per setup, on held-out setups (dashed = perfect agreement)", fontsize=13, color=INK, x=0.01, ha="left")
fig.text(0.01, 0.005, "Educational only - not financial advice. Same sessions as live (11-17..12-18) except Timemachine (earlier window). Values clipped to [-1, +0.5]R. Best partial method in blue.", fontsize=8.5, color=INK2)
fig.tight_layout(rect=(0, 0.02, 1, 0.96)); fig.savefig(OUT + "/1_holdout_avgR_vs_live.png", dpi=130); plt.close(fig)
print("chart1", [(t, len(d)) for t, d, _ in panels])

# chart 2: bar grid
P, H, Fl, NA = "PASS", "PART", "FAIL", "n/a"
grid = [
 ("R0 Session replay (today)", [Fl, Fl, Fl, H]),
 ("R0 Shadow (run 3)", [Fl, Fl, H, Fl]),
 ("R0 2-year backtest", [NA, Fl, Fl, P]),
 ("R1 LP1 fill model", [Fl, H, H, H]),
 ("R1 Pairlearn", [Fl, H, Fl, H]),
 ("R1 Vendors NBBO", [Fl, H, H, H]),
 ("R2 Polltape", [Fl, Fl, H, H]),
 ("R2 FASTSIG", [Fl, H, H, P]),
 ("R2 Verdict yardstick", [H, H, P, H]),
 ("R3 Walkfwd (forward)", [Fl, H, P, P]),
 ("R3 Anchor", [Fl, H, P, P]),
 ("R3 Timemachine", [Fl, H, P, P]),
 ("R4 Knownanswer (best)", [H, Fl, P, H]),
 ("R4 Ctrlvar", [Fl, Fl, Fl, H]),
 ("R4 Mechplateau", [Fl, Fl, Fl, Fl]),
]
col = {P: "#0aac23", H: "#fbb315", Fl: "#dc3c3d", NA: "#efefef"}
tcol = {P: "#ffffff", H: "#0b0b0b", Fl: "#ffffff", NA: "#666666"}
bars = ["B1 trade match\n>=95% / <=2% extra", "B2 R bias\n+/-0.01R, never rosy", "B3 setup ranking\nr>=0.9, sign>=90%", "B4 speed\n60 sessions <= 1 h"]
fig, ax = plt.subplots(figsize=(10, 8.2), facecolor="white")
for i, (name, v) in enumerate(grid):
    for c, s in enumerate(v):
        ax.add_patch(plt.Rectangle((c + 0.04, i + 0.06), 0.92, 0.88, color=col[s], lw=0))
        ax.text(c + 0.5, i + 0.5, s, ha="center", va="center", fontsize=9, color=tcol[s], fontweight="bold")
ax.set_xlim(0, 4); ax.set_ylim(len(grid), 0)
ax.set_xticks(np.arange(4) + 0.5); ax.set_xticklabels(bars, fontsize=9, color="#191919"); ax.xaxis.tick_top()
ax.set_yticks(np.arange(len(grid)) + 0.5); ax.set_yticklabels([g[0] for g in grid], fontsize=9.5, color="#191919")
ax.tick_params(length=0)
for s in ax.spines.values(): s.set_visible(False)
ax.set_title("Viability bars by approach and round (hold-out, pre-registered choice)", fontsize=12.5, loc="left", color="#191919", pad=48)
fig.text(0.01, 0.012, "PASS = met on hold-out. PART = met only in part (matched pairs only, one scope, batched speed, or same-window only).\nFAIL = not met. No approach passed all four. Educational only - not financial advice.", fontsize=8.5, color="#666666")
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(OUT + "/2_bars_by_approach.png", dpi=130); plt.close(fig)
print("chart2 done")
