# Educational only — not financial advice
"""Educational only — not financial advice

KH-04 skeptic LEAK, part 1: pack universe diagnostics (reduced pack data in scratch daily/, no outcome statistic).
Bar study inputs: 2-year history bars (to 2026-10-05) and Live session bars (from 2026-10-06). Not Live trades.
Questions: does pack membership vary by day (a universe chosen with today's data)? holes in packs? tier seam jumps?
"""
import os, sys, json
import numpy as np, pandas as pd
S = "/home/user/kh04-scratch"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skeptic_leak")
st = pd.read_csv(f"{S}/sessions.csv")
assert st.session.min() >= "2025-03-01"
fr = []
for s in st.session:
    d = pd.read_parquet(f"{S}/daily/{s}.parquet", columns=["symbol", "open", "high", "low", "close", "volume", "dv", "n_bars", "m_first", "m_last", "n20", "has_late5"])
    d["session"] = s
    fr.append(d)
D = pd.concat(fr, ignore_index=True)
D.to_parquet(f"{S}/skeptic_leak_daily_all.parquet", index=False)
g = D.groupby("session")
t = g.agg(n_sym=("symbol", "size"), med_bars=("n_bars", "median"), dv_tot=("dv", "sum"), last_med=("m_last", "median"),
          first_med=("m_first", "median")).reset_index().merge(st[["session", "tier", "good", "block"]], on="session")
big = D[D.dv >= 75e6].groupby("session").agg(n_big=("symbol", "size"), big_med_bars=("n_bars", "median"), big_min_bars=("n_bars", "min"),
                                             big_p05_bars=("n_bars", lambda x: x.quantile(.05))).reset_index()
t = t.merge(big, on="session")
t.to_csv(f"{OUT}/pack_sessions.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
print(t.groupby(["tier", "good"])[["n_sym", "med_bars", "n_big", "big_med_bars", "big_p05_bars"]].describe().T.to_string())
print("lowest n_sym good sessions\n", t[t.good].nsmallest(8, "n_sym").to_string())
print("lowest big_p05_bars good\n", t[t.good].nsmallest(8, "big_p05_bars").to_string())
# day-to-day churn of pack membership
ses = st.session.tolist()
sets = {s: set(x) for s, x in D.groupby("session").symbol}
ch = []
for a, b in zip(ses[:-1], ses[1:]):
    ch.append((b, len(sets[b] - sets[a]), len(sets[a] - sets[b])))
ch = pd.DataFrame(ch, columns=["session", "added", "dropped"])
ch.to_csv(f"{OUT}/pack_churn.csv", index=False)
print("churn top\n", ch.sort_values("dropped", ascending=False).head(15).to_string())
print(ch[["added", "dropped"]].describe().to_string())
