"""BDI 1215: whole Live record (run 1, all 10 journals, identical signals once) of the setups named in NOTES: n, sessions, avg R,
w/o best day (+ share), w/o top-2 days, day t, shrunk n/(n+150)*avg + 150/(n+150)*(-0.10). R = pnl_adj / $risk.
Usage: python rec.py <scratch>. Educational only - not financial advice."""
import sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
S = Path(sys.argv[1]); fr = []
NAMES = ["GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short", "GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short",
         "GEN-261205-04-VolRatioge0p98-RVolDayle0p47-LAM-SPYltm0p5-holdtr-short", "GEN-261019-10-FlowShiftge0p42-SMA50dge1p7-PM-BRoplt0p5-t1s1-short",
         "GEN-261205-19-Ret15mATRge0p07-RSI7le30-SMA20slopelem0p29-MID-SPYltm0p25-t1s1-short", "GEN-261029-07-UpWickge0p59-DayRngVsPrevle0p42-LATE-SPYltm0p5-t05s1-short",
         "GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long"]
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
