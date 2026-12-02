"""Point-in-time monthly universe. For month M, use only the 60 sessions before M's first day (the locked block is absent
from the data, so a window never reads it). Stocks only (ETF/ETN/leveraged products excluded by name and by list).
 A 'low-cost zone': median close $10-60, median dollar volume >= $40M, top 40 by median 5-minute range (bps).
 B 'liquid large caps': median close >= $20, top 40 by median dollar volume, not already in A.
Educational only - not financial advice."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ncommon as N

D = pd.read_parquet(N.ND + "/daily.parquet")
etfs = N.etf_set()
D = D[~D.sym.isin(etfs | {"GOOG"})]  # GOOG: dual class of GOOGL
dates = np.array(sorted(D.date.unique()))
months = sorted({d[:7] for d in dates if d >= "2022-12-01"})
out = []
for m in months:
    w = dates[dates < m + "-01"][-60:]
    if len(w) < 60:
        continue
    x = D[D.date.isin(w)].groupby("sym").agg(n=("c", "size"), price=("c", "median"), dv=("dv", "median"), r5=("r5bps", "median"))
    x = x[x.n >= 50]
    a = x[(x.price >= 10) & (x.price <= 60) & (x.dv >= 40e6)].nlargest(40, "r5")
    b = x[(x.price >= 20) & ~x.index.isin(a.index)].nlargest(40, "dv")
    out += [dict(month=m, sym=s, grp="A", price=r.price, dv=r.dv, r5=r.r5) for s, r in a.iterrows()]
    out += [dict(month=m, sym=s, grp="B", price=r.price, dv=r.dv, r5=r.r5) for s, r in b.iterrows()]
U = pd.DataFrame(out)
U = U[N.split_of(U.month + "-15") != "OUT"]  # months fully inside the locked block are never traded
U.to_parquet(N.ND + "/univ.parquet", index=False)
U.to_csv(os.path.dirname(os.path.abspath(__file__)) + "/out/universe_monthly.csv", index=False)
print(U.groupby("month").size().describe(), U.sym.nunique())
print(U[U.month == "2026-11"].sym.tolist())
