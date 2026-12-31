"""B22 Analyst 2 - charts and the one exploratory cut (X1). Reads results/a2/*.csv and the scratch panel.
python a2_charts.py -> results/a2/a2_forest.png, a2_c22_bridge.png, a2_exploratory.csv. Educational only - not financial advice."""
import os, sys
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib, a2_score as A
OUT = A.OUT; BLUE, ORANGE, INK, MUTE = "#257de0", "#f47230", "#191919", "#666666"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "text.color": INK, "axes.labelcolor": MUTE, "xtick.color": MUTE, "ytick.color": MUTE})


def forest():
    r = pd.read_csv(OUT + "/a2_results.csv").iloc[::-1].reset_index(drop=True); fig, ax = plt.subplots(figsize=(10, 5.2)); pl = r.config.isin(["C19", "C20", "C21"])
    for i, q in r.iterrows():
        c = ORANGE if pl[i] else BLUE; ax.plot([q.ci90_lo, q.ci90_hi], [i, i], color=c, lw=2, solid_capstyle="round"); ax.plot(q.estimate, i, "o" if not pl[i] else "s", color=c, ms=8, mec="white", mew=2)
        ax.text(0.47, i, f"{q.estimate:+.3f}  (SE {q.se:.3f})", va="center", fontsize=9, color=INK)
    ax.axvline(0, color="#999999", lw=1); ax.axvline(-0.10, color="#cccccc", lw=1, ls=":"); ax.text(-0.10, -0.45, "-0.10", fontsize=8, color=MUTE, ha="center")
    lab = {"C11": "C11 wave-1 stocks, expiry weekdays", "C12": "C12 same, minus control pool", "C13": "C13 wave-2 stocks (AMD MU INTC)", "C14": "C14 IWM Tue/Thu", "C15": "C15 SPY+QQQ Tue/Thu", "C16": "C16 GLD SLV TLT USO UNG Wed",
           "C17": "C17 GLD Tue/Thu (26 days)", "C18": "C18 dose: high minus low", "C19": "C19 PLACEBO fake date (stocks)", "C20": "C20 PLACEBO fake group (stocks)", "C21": "C21 PLACEBO fake date (IWM)"}
    ax.set_yticks(range(len(r))); ax.set_yticklabels([lab[c] for c in r.config], color=INK); ax.set_xlim(-0.45, 0.75); ax.set_ylim(-0.6, len(r) + 0.2)
    ax.set_xlabel("change in reversal slope (negative = more comes back); line = 90% range")
    ax.set_title("No contrast is clearly below zero. Real tests (blue circles) look like placebos (orange squares)", fontsize=10.5, loc="left")
    fig.text(0.01, 0.005, "Source: 10-year bars event study (5-minute bars, news days out, locked block never read). Educational only - not financial advice.", fontsize=7.5, color=MUTE)
    fig.tight_layout(rect=(0, 0.02, 1, 1)); fig.savefig(OUT + "/a2_forest.png", dpi=150); plt.close(fig)


def bridge():
    t = pd.read_csv(OUT + "/a2_c22_bridge_by_year.csv"); fig, ax = plt.subplots(figsize=(9, 4.6))
    for unit, c, name, dy in (("sectors (11)", BLUE, "11 sector ETFs (hedged with SPY)", -0.035), ("index (SPY QQQ IWM)", ORANGE, "SPY, QQQ, IWM", 0.035)):
        q = t[t.unit == unit]; ax.fill_between(q.year, q.slope - q.se, q.slope + q.se, color=c, alpha=0.15, lw=0); ax.plot(q.year, q.slope, color=c, lw=2, marker="o", ms=8, mec="white", mew=2)
        ax.text(2026.15, q.slope.iloc[-1] + dy, name, color=INK, fontsize=9, va="center")
    ax.axhline(0, color="#999999", lw=1); ax.set_xticks(range(2016, 2027)); ax.set_xlim(2015.7, 2029.2); ax.set_ylabel("slope of afternoon move on morning move")
    ax.set_title("C22 (description): yearly reversal slope. Sector ETFs drift from slightly positive to slightly negative;\nindex ETFs swing year to year with no trend. Band = 1 standard error", fontsize=10.5, loc="left")
    fig.text(0.01, 0.005, "Source: 10-year bars event study. 2024 = Jan-Oct, 2025 = Apr-Dec (locked block never read). Educational only - not financial advice.", fontsize=7.5, color=MUTE)
    fig.tight_layout(rect=(0, 0.02, 1, 1)); fig.savefig(OUT + "/a2_c22_bridge.png", dpi=150); plt.close(fig)


def exploratory():
    """X1 (exploratory, after the fact): the 11 sector ETFs pooled, slope in 2022-26 minus slope in 2016-21 (B4's own split), day-clustered."""
    p = A.load(); b = p[(p.block == "bridge") & p.symbol.isin(lib.SECTOR)].reset_index(drop=True); c = np.where(b.date >= "2022-01-01", "late", "early")
    e, se, info = A.contrast(b, c, {"late": 1.0, "early": -1.0}); z = e / se
    r = pd.DataFrame([dict(config="X1", label="exploratory, after the fact", what="11 sector ETFs: slope 2022-26 minus slope 2016-21", rows=len(b), days=b.date.nunique(), slope_early=round(info["early"][0], 4), slope_late=round(info["late"][0], 4),
                           estimate=round(e, 4), se=round(se, 4), t=round(z, 2), p_two_sided=round(2 * (1 - A.NCDF(abs(z))), 4))]); r.to_csv(OUT + "/a2_exploratory.csv", index=False); print(r.T.to_string())


if __name__ == "__main__": forest(); bridge(); exploratory()
