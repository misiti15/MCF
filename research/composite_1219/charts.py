"""COMP1219 charts (static PNGs). Educational only - not financial advice."""
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
BLUE, ORANGE, AQUA, GRAY, INK = "#257de0", "#f47230", "#00b894", "#8a8a8a", "#333333"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#bbbbbb", "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
S = pd.read_csv("scores.csv"); C = pd.read_csv("live_curve.csv")
fig, ax = plt.subplots(figsize=(8, 4.6), dpi=150)
ax.axhline(0, color="#dddddd", lw=1)
c = C[(C.panel == "P25") & (C.formula == "B1 C3-BAR2 shrunk")]
ax.plot(c.k, c.rho, color=GRAY, lw=2, marker="o", ms=4, label="Live only (C3-BAR2 shrunk, today's practice)")
for f, col, lab in (("EB-btshort tau=0.04", BLUE, "Best composite: short backtest + side, tiny live weight"),
                    ("EB-bt tau=0.04", AQUA, "Runner-up: backtest (both sides) + side")):
    s = S[(S.panel == "P25") & (S.formula == f)].sort_values("k")
    ax.errorbar(s.k + (0.15 if col == AQUA else 0), s.rho, yerr=[s.rho - s.rho_lo, s.rho_hi - s.rho], color=col, lw=2,
                marker="o", ms=8, capsize=3, elinewidth=1, label=lab)
ax.set_xlabel("Live active days used as input (0 = before going live)")
ax.set_ylabel("Rank correlation with LATER live avg R\n(days 16+, after costs)")
ax.set_title("How well each score ranks the 61 most-vetted setups (>= 25 live days)", loc="left", fontsize=11, color=INK)
ax.set_xticks(range(0, 16))
ax.legend(frameon=False, loc="lower left", fontsize=8.5)
ax.text(15, -0.29, "bars = 95% bootstrap range (by setup)", ha="right", fontsize=8, color=GRAY)
fig.text(0.01, 0.005, "Educational only - not financial advice. Live 10-06..12-18, LR8 costs. Best of 32 formulas tried.", fontsize=7, color=GRAY)
fig.tight_layout(); fig.savefig("accuracy_vs_live_days.png"); plt.close(fig)

F = pd.read_csv("replay_fixes.csv"); F = F[F.scope == "pooled"].head(9).iloc[::-1]
lab = {"shortability (ETB)": "Shortability (ETB list differs)", "per-setup -2R latch (open/closed)": "-2R per-setup latch (live 'open' latch not in replay)",
       "spread / quote at decision": "Spread / quote at decision (11-17, no recorded quotes)", "no signal for this symbol that day (scan / data / universe)": "No signal that day (data gaps 12-16, 12-03)",
       "signal at a different time of day (> 5 min)": "Signal > 5 min apart (refire / poll state)", "other side traded": "Order sent, no fill (11-27 half day)",
       "burst brake": "Burst brake", "decision minute differs (1-5 min)": "Decision minute 1-5 min apart", "max positions per setup / slots": "Max positions / slots"}
fig, ax = plt.subplots(figsize=(8, 4.6), dpi=150)
y = range(len(F))
ax.barh(y, F.extra_lots, color=ORANGE, height=0.6, label="extra replay trades (live skipped)")
ax.barh(y, F.missing_lots, left=F.extra_lots + 4, color=BLUE, height=0.6, label="missing replay trades (live took)")
ax.set_yticks(list(y)); ax.set_yticklabels([lab.get(w, w) for w in F.cause], fontsize=8.5)
for i, (e, m) in enumerate(zip(F.extra_lots, F.missing_lots)):
    ax.text(e + m + 12, i, str(e + m), va="center", fontsize=8, color=INK)
ax.set_xlabel("Trades (Session replay vs live, 11-17..12-17, 9 accounts)")
fig.suptitle("Why replay and live trades differ (2,379 unmatched; 14,869 live trades)", x=0.01, ha="left", fontsize=11, color=INK)
ax.legend(frameon=False, loc="lower right", fontsize=8.5)
fig.text(0.01, 0.005, "Educational only - not financial advice. Read-only diagnosis of the 12-18 weekly run.", fontsize=7, color=GRAY)
fig.tight_layout(); fig.savefig("replay_mismatch_causes.png"); plt.close(fig)
