# 1222: copy of research/bdi/1221 (setup names = those in the 1222 NOTES).
# 1221: copy of research/bdi/1218 (setup names = those in the 1221 NOTES).
# 1218: copy of research/bdi/1217 (setup names = those in the 1218 NOTES).
# 1217: copy of research/bdi/1216 (date + inputs only).
# 1217: copy of research/bdi/1215 (setup names = those in the 1217 NOTES).
"""BDI 1218: whole Live record (run 1, all 10 journals, identical signals once) of the setups named in NOTES: n, sessions, avg R,
w/o best day (+ share), w/o top-2 days, day t, shrunk n/(n+150)*avg + 150/(n+150)*(-0.10). R = pnl_adj / $risk.
Usage: python rec.py <scratch>. Educational only - not financial advice."""
import sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
S = Path(sys.argv[1]); fr = []
NAMES = ['RW7-gapdn-bounce-early-short-FD', 'GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short', 'L3-gap-slope-fromopen-FD', 'RW3-gapdn-rsi5pop-flowsell-short-FD', 'RW5-heat30-flowsell-rsi5pop-gapdn-short-FD', 'GEN-261205-14-FlowShiftge0p42-ATRdge7p9-SMA20dlem0p58-AM-BRvwgt0p6-t1s1-short', 'GEN-261027-04-VWAPatrge0-Gaplem2-FromOpenlem2-PM-SPYdn-t1s1-short', 'GEN-261125-09-NewLOD-Gaplem2-FromOpenlem2-MID-SPYdn-t1s1-short', 'GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long', 'GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long']
for a in ("p", "od", "ta", "tb", "tc", "td", "te", "tf", "gen", "gy"):
    q = "select date, symbol, strategy, side, entry_time, entry, stop, shares, pnl_adj from trades where run_id=1 and strategy in (%s)" % ",".join("?" * len(NAMES))
    x = pd.read_sql(q, sqlite3.connect(S / a / "journal.db"), params=NAMES); x["acct"] = a; fr.append(x)
T = pd.concat(fr); T["k"] = pd.to_datetime(T.entry_time, utc=True, format="mixed").dt.floor("min")
T = T.drop_duplicates(["strategy", "symbol", "side", "k"]); T["R"] = T.pnl_adj / ((T.entry - T.stop).abs() * T.shares)
for s, X in T.groupby("strategy"):
    g = X.groupby("date").R.sum(); gm = X.groupby("date").R.mean(); n = len(X); mu = X.R.mean(); top = g.sort_values(ascending=False)
    t = gm.mean() / (gm.std(ddof=1) / np.sqrt(len(gm))) if len(gm) > 2 else np.nan
    share = top.iloc[0] / g.sum() if g.sum() > 0 else np.nan
    print(f"{s}: n {n}, {len(g)} sessions ({g.index.min()}..{g.index.max()}), total {g.sum():+.2f}R, avg {mu:+.3f}; w/o best day {X[X.date != top.index[0]].R.mean():+.3f} "
          f"(best {top.index[0]} {top.iloc[0]:+.2f}R = {share:.0%} of total); w/o top 2 {X[~X.date.isin(top.index[:2])].R.mean():+.3f}; day t {t:+.2f}; "
          f"shrunk {n / (n + 150) * mu + 150 / (n + 150) * -0.10:+.3f}; homes {sorted(X.acct.unique())}")
print("Educational only - not financial advice.")
