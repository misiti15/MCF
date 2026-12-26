"""B15 check: are the 1-minute packs complete on every session? Counts only (minutes with bars, last minute, holes) and the lots whose window touches missing minutes.
Educational only - not financial advice."""
import os
from pathlib import Path
import numpy as np, pandas as pd
from lib15 import load, RES
S = Path(os.environ["B15"]); x = load(False); R = []; bad = []
for d in sorted(x.date.unique()):
    b = pd.read_parquet(S / f"bars/1min-{d}.parquet", columns=["symbol", "ts"]); t = b.ts.dt.tz_convert("America/New_York"); b["m"] = t.dt.hour * 60 + t.dt.minute - 570; b = b[(b.m >= 0) & (b.m < 390)]
    e = 210 if d in ("2026-11-27", "2026-12-24") else 390; n = b.groupby("m").symbol.nunique().reindex(range(e)).fillna(0); spy = set(b[b.symbol == "SPY"].m); hole = [m for m in range(e) if m not in spy]
    g = x[x.date == d]; me, mx = (g.es // 60).clip(0, e), (g["xs"] // 60).clip(0, e); H = np.zeros(e + 1); H[hole] = 1; C = np.r_[0, np.cumsum(H)]; k = np.array([(C[min(int(q) , e)] - C[max(int(p) - 1, 0)]) for p, q in zip(me, mx)])
    L = np.array([(q >= 1 and H[min(int(q) - 1, e - 1)] > 0) or (p >= 1 and H[min(int(p) - 1, e - 1)] > 0) for p, q in zip(me, mx)]); bad += list(g.lot[L])
    R.append(dict(date=d, spy_min=len(spy), holes=len(hole), first_hole=min(hole, default=-1), last_hole=max(hole, default=-1), med_symbols=int(n.median()), min_symbols=int(n.min()), lots=len(g), lots_bad_price=int(L.sum()), longs_bad=int((L & (g.side == 1).to_numpy()).sum())))
D = pd.DataFrame(R); D.to_csv(RES / "a2_bars.csv", index=False); print(D[(D.holes > 0) | (D.min_symbols < 500)].to_string()); print("sessions", len(D), "bad lots", len(bad)); pd.Series(bad, name="lot").to_csv(RES / "a2_bad_lots.csv", index=False)
