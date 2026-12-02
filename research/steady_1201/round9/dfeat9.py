"""ROUND 9: point-in-time daily features per (session, symbol), from daily bars strictly before the session except the
session's own open (known at 09:30): prior close, gap, ADV20 ($, median), ATR20, prior-day range / ATR20, prior-day
return, 60-session beta to SPY and best-correlated SPDR sector (prior sessions only).
Liquidity filter: prior close >= $5, ADV20 >= $10M, >= 15 of the prior 20 sessions traded.
  python dfeat9.py SPLIT -> R9DATA/dfeat_SPLIT.parquet. Educational only - not financial advice."""
import sys
import numpy as np, pandas as pd
import r9lib as L
sp = sys.argv[1]
D = pd.read_parquet(L.DATA / f"daily_{sp}.parquet")
cal = sorted(D[D.sym == "SPY"].date.unique())
sess = set(L.sessions(sp))
P = {k: D.pivot(index="date", columns="sym", values=k).reindex(cal) for k in ("o", "h", "l", "c", "v")}
c, o, h, l, v = P["c"], P["o"], P["h"], P["l"], P["v"]
pc = c.shift(1)
dv = (c * v)
adv = dv.shift(1).rolling(20, min_periods=15).median()
cnt = v.shift(1).notna().rolling(20, min_periods=1).sum()
tr = pd.concat([h - l, (h - c.shift(1)).abs(), (l - c.shift(1)).abs()]).groupby(level=0).max().reindex(cal)
tr = np.maximum(np.maximum(h - l, (h - c.shift(1)).abs()), (l - c.shift(1)).abs())
atr = tr.shift(1).rolling(20, min_periods=10).mean()
rng1 = (h - l).shift(1) / atr
ret1 = (c / c.shift(1) - 1).shift(1)
gap = o / pc - 1
lr = np.log(c / c.shift(1))
rows = []
days = [d for d in cal if d in sess]
for d in days:
    i = cal.index(d)
    ok = (pc.iloc[i] >= 5) & (adv.iloc[i] >= 10e6) & (cnt.iloc[i] >= 15) & o.iloc[i].notna()
    names = [s for s in ok[ok].index if s not in L.ETFS]
    W = lr.iloc[max(0, i - 60):i]
    W = W.loc[:, names + L.ETFS]
    Z = (W - W.mean()) / W.std()
    cs = Z[L.SECTORS].fillna(0)
    corr = (Z[names].fillna(0).T @ cs) / max(1, len(W) - 1)
    sec = corr.idxmax(axis=1)
    spy = W["SPY"]
    beta = W[names].apply(lambda x: x.cov(spy)) / spy.var()
    rows.append(pd.DataFrame({"date": d, "sym": names, "pc": pc.iloc[i][names].values, "o": o.iloc[i][names].values,
                              "gap": gap.iloc[i][names].values, "adv": adv.iloc[i][names].values,
                              "atr_pct": (atr.iloc[i][names] / pc.iloc[i][names]).values,
                              "rng1": rng1.iloc[i][names].values, "ret1": ret1.iloc[i][names].values,
                              "beta": beta.values, "sector": sec.values,
                              "adv_sh": (adv.iloc[i][names] / pc.iloc[i][names]).values}))
F = pd.concat(rows, ignore_index=True)
F.to_parquet(L.DATA / f"dfeat_{sp}.parquet")
print(sp, len(days), "days", len(F), "rows", F.groupby("date").size().describe().round(0).to_dict())
