"""Two PNG charts for REPORT.md. Educational only - not financial advice. Usage: python plots.py <daily.parquet>"""
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).parent))
from score import per_symbol, bs_call  # noqa: E402

HERE = Path(__file__).parent
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE = "#257de0", "#f47230"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": TXT2, "axes.labelcolor": TXT, "xtick.color": TXT2,
                     "ytick.color": TXT2, "axes.spines.top": False, "axes.spines.right": False})
FOOT = "Educational only - not financial advice. Daily SIP bars, 10 bp round-trip cost, locked block 2024-11..2025-02 never read."

r = json.load(open(HERE / "out/results.json"))
cf = r["configs"]
labs = [f"{k}\n{v['name']}" for k, v in cf.items()]
t2 = [cf[k]["T2"]["x5_mean_pct"] for k in cf]
ck = [cf[k]["CHECK"]["x5_mean_pct"] for k in cf]
x = np.arange(len(labs))
fig, ax = plt.subplots(figsize=(11, 4.8))
ax.bar(x - 0.2, t2, 0.38, color=BLUE, label="T2 (2023-01..2024-09)", edgecolor="white", linewidth=2)
ax.bar(x + 0.2, ck, 0.38, color=ORANGE, label="CHECK (2025-10..2026-11)", edgecolor="white", linewidth=2)
ax.axhline(0, color=TXT2, lw=1)
ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.set_xticks(x, labs, fontsize=8)
ax.set_ylabel("5-day return minus random-day return (%)")
ax.set_title("No long entry signal beats a random day on both test periods by a useful margin", loc="left", color=TXT)
ax.legend(frameon=False, loc="upper left")
fig.text(0.01, 0.01, FOOT, fontsize=7, color=TXT2)
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(HERE / "fig_excess_by_config.png", dpi=130); plt.close(fig)

# SPY: 5-day underlying move vs what a 10-session ATM call needs (model)
df = pd.read_parquet(sys.argv[1])
g = per_symbol(df[df.symbol == "SPY"].copy())
g = g[g.elig & g.split.isin(["T2", "CHECK", "FIT"])].dropna(subset=["r5", "rv20"])
E, sig = g.entry.values, 1.15 * g.rv20.values
V0 = bs_call(E, E, 10 / 252, sig) * 1.02
grid = np.linspace(0.0, 0.06, 601)
be = []
for e, s, v in zip(E, sig, V0):
    val = bs_call(e * (1 + grid), e, 5 / 252, s) * 0.98
    be.append(grid[np.argmax(val >= v)] * 100 if (val >= v).any() else np.nan)
be_med = float(np.nanmedian(be))
ret = (g.r5.values + 0.001) * 100
share = float((ret >= be_med).mean())
fig, ax = plt.subplots(figsize=(9, 4.6))
ax.hist(ret, bins=np.arange(-8, 8.25, 0.25), color=BLUE, edgecolor="white", linewidth=1)
ax.axvline(be_med, color=TXT, lw=2, ls="--")
ax.text(be_med + 0.15, ax.get_ylim()[1] * 0.9, f"call break-even after 5 days\n~ +{be_med:.1f}% (model)\n"
        f"SPY got there {share:.0%} of days", color=TXT, fontsize=9, va="top")
ax.set_xlabel("SPY move from entry open to day-5 close (%), 2023-01..2026-11 excl. locked block")
ax.set_ylabel("Number of days")
ax.set_title(f"A 2-week at-the-money SPY call held 5 days needs about +{be_med:.1f}%: SPY got there on {share:.0%} of days", loc="left", color=TXT)
ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
fig.text(0.01, 0.01, FOOT + " Call priced with Black-Scholes, IV = 1.15 x 20-day realised vol, 2% spread.",
         fontsize=6.5, color=TXT2)
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(HERE / "fig_spy_call_breakeven.png", dpi=130); plt.close(fig)
print("SPY breakeven median %", round(be_med, 2), "share reaching", round(share, 3), "n", len(ret))
