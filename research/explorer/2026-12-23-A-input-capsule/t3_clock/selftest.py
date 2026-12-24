"""Own-family blindness: dropping every row of the target's family from the anchors must not change any lag; plus the poll helper. Educational only - not financial advice."""
import json, pandas as pd
from pathlib import Path
from clock import Clock, lag_seconds
A = pd.read_parquet("anchors.parquet"); C = Clock(); t = A[A.day == "2026-12-15"].sample(300, random_state=1); bad = 0
for fam, g in t.groupby("fam"):
    D = Clock(anchors=A[(A.day == "2026-12-15") & (A.fam != fam)])
    for r in g.itertuples():
        for m in ("K2", "K3a", "K3b"):
            a = [c.lag_seconds(r.account, r.day, r.t, r.sym, r.strat, {"setup": r.strat, "side": r.side}, m) for c in (C, D)]; bad += a[0] != a[1]
print("lags changed by hiding own rows:", bad, "of", 3 * len(t))
r = A[A.day == "2026-12-15"].iloc[5]; print(lag_seconds(r.account, r.day, r.t, r.sym, r.fam, {"setup": r.strat, "side": r.side}), C.lags_for_poll(r.account, r.day, r.t, r.strat, [("AAPL", 1), ("ABNB", 1), ("ZM", 1)]))
assert bad == 0
