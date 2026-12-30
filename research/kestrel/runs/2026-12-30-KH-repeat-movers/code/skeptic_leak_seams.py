# Educational only — not financial advice
"""Educational only — not financial advice

KH-04 skeptic LEAK, part 2: price-basis seams.  Cached bars are split-adjusted as of the pull date (KNOWLEDGE 2026-12-28).
Where packs were pulled at different times, a name's price basis can jump between two sessions with no real move.
Counts overnight jumps |ln(open / prior close)| by size and date among names that traded >= $20M that day.
Reduced pack data only (2-year history bars to 2026-10-05, Live session bars after); no outcome statistic.
"""
import numpy as np, pandas as pd, os
S = "/home/user/kh04-scratch"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skeptic_leak")
D = pd.read_parquet(f"{S}/skeptic_leak_daily_all.parquet")
st = pd.read_csv(f"{S}/sessions.csv")
ses = st.session.tolist(); si = {s: i for i, s in enumerate(ses)}
D["i"] = D.session.map(si)
D = D.sort_values(["symbol", "i"])
g = D.groupby("symbol")
D["pc"] = g.close.shift(); D["pi"] = g.i.shift()
D["j"] = np.log(D.open / D.pc).abs()
X = D[(D.pi == D.i - 1) & (D.dv >= 20e6)]
t = X.groupby("session").agg(n=("j", "size"), n10=("j", lambda v: (v >= np.log(1.10)).sum()), n25=("j", lambda v: (v >= np.log(1.25)).sum()),
                             n50=("j", lambda v: (v >= np.log(1.5)).sum()), n90=("j", lambda v: (v >= np.log(1.9)).sum())).reset_index()
t.to_csv(f"{OUT}/overnight_jumps_by_session.csv", index=False)
pd.set_option("display.width", 200)
print(t[["n10", "n25", "n50", "n90"]].describe().to_string())
print(t.sort_values("n50", ascending=False).head(12).to_string())
print("seam 2026-10-06:\n", t[t.session.between("2026-10-01", "2026-10-09")].to_string())
big = X[X.j >= np.log(1.9)].copy()
big["ratio"] = (big.open / big.pc).round(4)
print(len(big), "jumps >= 1.9x among $20M+ names; by tier-month:")
print(big.groupby(big.session.str[:7]).size().to_string())
print(big[["session", "symbol", "ratio", "dv"]].sort_values("session").tail(40).to_string())
# ratios that look like splits (near integer or 1/integer)
r = big.ratio.where(big.ratio >= 1, 1 / big.ratio)
print("share of >=1.9x jumps within 3% of an integer ratio:", round(float(((r - r.round()).abs() / r <= 0.03).mean()), 3))
big.to_csv(f"{OUT}/overnight_jumps_ge1p9.csv", index=False)
