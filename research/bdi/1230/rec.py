# 1230: copy of research/bdi/1223 (date + inputs only) unless noted.
# 1230: setup names = today's traded candidates + the 4 best / 4 worst non-Graveyard setups + GY GEN-261020-08.
# 1223: copy of research/bdi/1222 (date + inputs only) unless noted.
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
NAMES = ['CWT14-failbrk-orl-p10-long-WB5', 'GEN-261020-08-FlowShiftlem0p41-Compress6le0p077-OPEN-QQQup-t05s05-long', 'GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long', 'GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short', 'GEN-261022-05-MACDhge0p079-UpWickge0p71-ORHdistlem0p38-PM-BRoplt0p35-holdtr-short', 'GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiffge0p29-LAM-SPYltm0p25-t1s05-short', 'GEN-261028-06-RSI5le13-VWAPatrlem0p15-DayRngVsPrevle0p34-MID-BRoplt0p35-hold-short', 'GEN-261125-08-MACDhlem0p12-BarRngATRge0p18-ADX7ge57-LAM-BRvwlt0p3-holdtr-short', 'GEN-261205-03-BearDiv-Ret15mge0p54-OPEN-BRvwlt0p3-hold-short', 'GEN-261205-04-VolRatioge0p98-RVolDayle0p47-LAM-SPYltm0p5-holdtr-short', 'GEN-261205-08-RSI5ge96-DayRngVsPrevge1p9-LUNCH-BRoplt0p35-hold-short', 'GEN-261205-23-RSI5ge88-BarRngATRge0p14-DayRngVsPrevge1p2-PM-BRoplt0p35-t1s1-short', 'GEN-261220-02-BBpctle0p092-SMA20slopege0p29-AM-BRvwlt0p3-hold-long', 'GEN-261227-01-MACDhge0p078-Slope6lem0p018-OPEN-BRvwlt0p4-hold-long', 'NM-RWN3-ns3-spyup-early-short']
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
