"""ROUND 7 check: the vectorised Market Compass in build7.py vs mcf.report.compass_live.compute (the live code) on
sample FIT days, same universe (round-4 stocks) for breadth. Prints agreement of votes / W60 / C30 / GATE1 /
checkpoint at the 5 decision marks. Educational only - not financial advice."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "round4"))
import build as R4  # noqa: E402
import common7 as K  # noqa: E402
from mcf.report import compass_live as CL  # noqa: E402

LV = {"UP-confirmed": 2, "leaning up": 1, "mixed": 0, "leaning down": -1, "DOWN-confirmed": -2}
GT = {"UP": 1, "DOWN": -1, "MIXED": 0}
CK = {"UP": 1, "DOWN": -1, "UNCONFIRMED": 0}
days = sys.argv[1:] or ["2024-10-08", "2025-04-04", "2025-06-18", "2025-08-01", "2025-09-12", "2025-03-27"]
mine = K.load("FIT", ["sym", "date", "t", "cmp_votes", "cmp_w60", "cmp_c30", "cmp_gate1", "cmp_chk"]).drop_duplicates(["date", "t"])
names = R4.U["stocks"]
rows = []
for d in days:
    bars = {}
    for s in names + ["SPY", "QQQ", "IWM"]:
        p = R4.HIST / f"{s}.parquet"
        if p.exists():
            b = R4._read(p, d, str((pd.Timestamp(d) + pd.Timedelta(days=1)).date()))
            if len(b):
                bars[s] = b
    out = CL.compute(bars, d, pd.Timestamp(f"{d} 17:00", tz="America/New_York"), names=names)
    o = {r["T"]: r for r in out}
    for t, T in enumerate(["10:00", "10:30", "11:30", "13:00", "14:30"]):
        r = o.get(T)
        m = mine[(mine.date == d) & (mine.t == t)]
        if r is None or not len(m):
            continue
        m = m.iloc[0]
        rows.append(dict(date=d, T=T, votes=(r["votes"], m.cmp_votes), w60=(LV[r["w60"]], m.cmp_w60),
                         c30=(LV.get(r["c30"], np.nan), m.cmp_c30), gate1=(GT.get(r["gate1_state"], np.nan), m.cmp_gate1),
                         chk=(CK.get(r["checkpoint"], np.nan), m.cmp_chk)))
R = pd.DataFrame(rows)
print(R.to_string())
for c in ("votes", "w60", "c30", "gate1", "chk"):
    a = np.array([x[0] for x in R[c]], float); b = np.array([x[1] for x in R[c]], float)
    ok = np.isfinite(a) & np.isfinite(b)
    print(c, f"agree {(a[ok] == b[ok]).mean():.3f} of {ok.sum()}")
