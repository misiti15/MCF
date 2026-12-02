"""Cost table from the live chain snapshots (snap.py): median full bid-ask spread (% of mid) by name x DTE bucket
(0 / 1-2 / 3-7 / 8-14) x delta bucket (0.3: |delta| 0.2-0.4, 0.5: 0.4-0.6, 0.7: 0.6-0.8), pooled over snapshots,
calls and puts.  Same-day expiries carry no greeks in the snapshot: their delta is computed by Black-Scholes from
the quote mid's own implied vol.  Cells with < 3 contracts borrow the name's next DTE bucket, then the group median.
    python spreads.py SNAPDIR -> spreads_intraday.csv (+ spreads_by_snapshot.csv)
Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import idlib as L

snaps = sorted(Path(sys.argv[1]).glob("snap_*.csv.gz"))
D = pd.concat([pd.read_csv(f) for f in snaps])
D = D[(D.mid > 0.02) & (D.bid > 0) & (D.ask > D.bid)].copy()
t = pd.to_datetime(D.snap_t, utc=True).dt.tz_convert(L.TZ)
D["snap"] = t.dt.strftime("%H:%M")
miss = D.delta.isna()
for i in np.flatnonzero(miss.to_numpy()):
    r = D.iloc[i]
    day = str(t.iloc[i].date()); m = (t.iloc[i] - L.et(day, "09:30")).total_seconds() / 60
    T = L.t_years(day, m, r.expiry); c = r.type == "C"
    v = L.iv(r.mid, r.spot, r.strike, T, c)
    D.iat[i, D.columns.get_loc("delta")] = L.bs_delta(r.spot, r.strike, T, v, c) if v == v else np.nan
D["dte_b"] = [L.dte_bucket(x) for x in D.dte]
ad = D.delta.abs()
D["delta_b"] = np.select([(ad >= .2) & (ad < .4), (ad >= .4) & (ad < .6), (ad >= .6) & (ad < .8)], ["0.3", "0.5", "0.7"], "x")
D = D[D.delta_b != "x"]
by = D.groupby(["under", "dte_b", "delta_b", "snap"]).spr_pct.median().unstack()
by.round(2).to_csv(Path(__file__).parent / "spreads_by_snapshot.csv")
G = D.groupby(["under", "dte_b", "delta_b"]).agg(spr_pct=("spr_pct", "median"), n=("spr_pct", "size"),
                                                 p75=("spr_pct", lambda x: x.quantile(.75)), mid=("mid", "median")).reset_index()
rows = []
order = ["0", "1-2", "3-7", "8-14"]
for u in L.NAMES:
    for b in order:
        for db in ("0.3", "0.5", "0.7"):
            x = G[(G.under == u) & (G.dte_b == b) & (G.delta_b == db) & (G.n >= 3)]
            src = "own"
            if not len(x):
                for b2 in order[order.index(b) + 1:]:
                    x = G[(G.under == u) & (G.dte_b == b2) & (G.delta_b == db) & (G.n >= 3)]
                    if len(x):
                        src = f"from {b2}"; break
            if not len(x):
                v = G[(G.dte_b == b) & (G.delta_b == db)].spr_pct.median(); rows.append((u, b, db, v, 0, np.nan, "group")); continue
            x = x.iloc[0]; rows.append((u, b, db, x.spr_pct, x.n, x.p75, src))
S = pd.DataFrame(rows, columns=["under", "dte_b", "delta_b", "spr_pct", "n", "p75", "src"])
with open(Path(__file__).parent / "spreads_intraday.csv", "w") as f:
    f.write(f"# median full spread % of mid; snapshots {', '.join(s.name for s in snaps)}; Educational only - not financial advice\n")
    S.round(2).to_csv(f, index=False)
print(S.pivot_table(index="under", columns=["dte_b", "delta_b"], values="spr_pct").round(1).to_string())
print(by.round(1).head(40).to_string())
