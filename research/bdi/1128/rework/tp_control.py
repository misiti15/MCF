"""BD&I 1128: TP1 controls (added after the TP result, labelled post-hoc): day-clustered t of the daily dR, and a random
same-day control (500 draws removing the same number of family lots per account-day). Reads the journals as tp.py and
tp_gaps.csv.gz. Usage: python tp_control.py <scratch>     Educational only - not financial advice."""
import re, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; S = Path(sys.argv[1]); TZ = "America/New_York"
ACC = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]
FAM = re.compile(r"^(RW1-gapdn|RW3-gapdn|RW5-heat30-flowsell-rsi5pop-gapdn|RW7-gapdn|RW3S-gapdn|NM-MF3-qqqdn-gapdn|L3-gap-slope-)")
T = []
for a in ACC:
    t = pd.read_sql("select date, symbol, strategy, entry_time, entry, stop, shares, pnl_adj from trades where run_id=1 and date>='2026-10-23' "
                    "and date<='2026-11-27' and side=-1 and exit is not null", sqlite3.connect(S / a / "journal.db"))
    t["acct"] = a; T.append(t[t.strategy.str.match(FAM)])
T = pd.concat(T, ignore_index=True)
T["em"] = pd.to_datetime(T.entry_time, utc=True, format="mixed").dt.tz_convert(TZ).dt.strftime("%H%M")
T["R"] = T.pnl_adj / ((T.entry - T.stop).abs() * T.shares).replace(0, np.nan)
T = T.drop_duplicates(["date", "symbol", "strategy", "em"]).reset_index(drop=True).merge(pd.read_csv(HERE / "tp_gaps.csv.gz"), on=["date", "symbol"], how="left")
miss = T.gapV.isna() | T.gap_print.isna()
rm = ~miss & (((T.gap_print < 0) != (T.gapV < 0)) | ((T.gap_print - T.gapV).abs() > 1.0))
X = T[rm]; dd = (-X.R).groupby(X.date).sum().reindex(sorted(T.date.unique()), fill_value=0)
t = dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd)))
rng = np.random.default_rng(1128); cnt = X.groupby(["acct", "date"]).size()
grp = {k: T.index[(T.acct == k[0]) & (T.date == k[1])].to_numpy() for k in cnt.index}
sims = np.array([-sum(T.R.values[rng.choice(grp[k], n, replace=False)].sum() for k, n in cnt.items()) for _ in range(500)])
out = (f"TP1 removed {len(X)} of {len(T)} family lots ({len(X) / len(T):.1%}); family avg R {T.R.mean():+.3f}, removed avg R {X.R.mean():+.3f}\n"
       f"dR {-X.R.sum():+.2f}; day-clustered t of daily dR over {len(dd)} sessions: {t:.2f}\n"
       f"random same-day removal (500 draws): mean {sims.mean():+.2f}, p90 {np.percentile(sims, 90):+.2f}; TP1 percentile {(sims < -X.R.sum()).mean():.0%}\n"
       f"removed lots that won (R > 0): {(X.R > 0).sum()} ({(X.R > 0).mean():.0%}), their R {X.R[X.R > 0].sum():+.2f}")
(HERE / "tp_control_out.txt").write_text(out + "\n\nEducational only - not financial advice.\n"); print(out)
