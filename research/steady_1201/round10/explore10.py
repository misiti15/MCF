"""ROUND 10 FIT exploration (in sample only), directions 1-3:
  sel {comp, agap} x K {5, 10, 20} x score {abs, rank} x time {10:00, 10:15, 10:30, 11:00, 11:30, scan}
  x theta (abs {0.25, 0.40, 0.55}; rank {0.30, 0.50, 0.70}) x agree {0, 1} x N {1, 2, 3}
  x pair {none, bal, spy, sec} x exit rule (10)  = 51,840 cells.
Per cell: n, trades/day, R, day-clustered t (all FIT sessions, no-trade days = 0), green days (no-trade days are not
green), green weeks, LR8 + spread R, mid / spread / cost / hedge components in R, long / short R, R without the best
day, best-day share, SPY up / down / flat R.
  python explore10.py -> out/explore_fit.csv.gz. Educational only - not financial advice."""
import itertools, math, time
import numpy as np, pandas as pd
import r10lib as L, book10 as B

R = pd.read_parquet(L.DATA / "rows_FIT.parquet").reset_index(drop=True)
QC = L.QuoteCache("FIT")
t0 = time.time()
PT = B.price_table(R, QC)
print("price table", f"{time.time()-t0:.0f}s", flush=True)
days = sorted(R.date.unique())
di = pd.to_datetime(pd.Index(days))
TH = {"abs": (0.25, 0.40, 0.55), "rank": (0.30, 0.50, 0.70)}


def stats(T):
    if len(T) < 10:
        return dict(n=len(T))
    ds = T.groupby("date").R.sum().reindex(days).fillna(0.0)
    wk = ds.groupby(di.to_period("W")).sum().values
    sd = ds.std(ddof=1); tot = ds.sum(); bd = ds.idxmax()
    r = T.R.to_numpy()
    dt = T.daytype.to_numpy()
    return dict(n=len(T), tpd=len(T) / len(days), r=r.mean(), t=ds.mean() / sd * math.sqrt(len(ds)) if sd > 0 else np.nan,
                gd=(ds > 0).mean(), gw=(wk > 0).mean(), r_lr8=T.R_lr8.mean(), mid=T.mid_R.mean(),
                spr=T.spread_R.mean(), cost=T.cost_R.mean(), hedge=T.hedge_R.mean(),
                rL=T.R[T.side > 0].mean() if (T.side > 0).any() else np.nan,
                rS=T.R[T.side < 0].mean() if (T.side < 0).any() else np.nan,
                r_wo_best=(r.sum() - ds[bd]) / max(1, len(r) - int((T.date == bd).sum())),
                best_share=ds.max() / tot if tot > 0 else np.nan,
                up=r[dt == "up"].mean() if (dt == "up").any() else np.nan,
                down=r[dt == "down"].mean() if (dt == "down").any() else np.nan,
                flat=r[dt == "flat"].mean() if (dt == "flat").any() else np.nan)


rows = []
for sel, K, score in itertools.product(("comp", "agap"), (5, 10, 20), ("abs", "rank")):
    M = B.scored(R, sel, K, score)
    for tm, th, ag, N, pair in itertools.product((30, 45, 60, 90, 120, "scan"), TH[score], (0, 1), (1, 2, 3),
                                                 ("none", "bal", "spy", "sec")):
        S = B.select(M, tm, N, th, ag, pair)
        for rule in B.RULES:
            T = B.lookup(PT, S, rule, pair)
            rows.append(dict(sel=sel, K=K, score=score, time=str(tm), theta=th, agree=ag, N=N, pair=pair, rule=rule,
                             **stats(T)))
    print(sel, K, score, len(rows), f"{time.time()-t0:.0f}s", flush=True)
E = pd.DataFrame(rows)
E.to_csv(L.HERE / "out/explore_fit.csv.gz", index=False, float_format="%.5f")
print(len(E), "cells;", int((E.r > 0).sum()), "positive;", int((E.t >= 2).sum()), "t>=2")
print(E[E.n >= 100].sort_values("t", ascending=False).head(40).round(3).to_string())
