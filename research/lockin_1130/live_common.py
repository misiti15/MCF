"""LOCKIN-1130 live loaders shared by live_anatomy.py and live_replay.py: per account-day open+closed curve per minute
(closed lots at exit minute with LR8 R; open lots from poll marks, or from 1-minute bars on days without poll marks, marks
clipped to [-1.5, +3] R), SPY / QQQ grids, net $ exposure. Educational only - not financial advice."""
import os
import numpy as np, pandas as pd

LIVE = os.environ["LOCKIN_LIVE"]
NAMES = {"primary": "Primary", "testing": "On Deck", "testing2": "Testing A", "explore1": "Testing B", "livelab": "Testing C",
         "testingd": "Testing D", "testinge": "Testing E", "testingf": "Testing F"}
J = pd.read_parquet(f"{LIVE}/journals.parquet")
J["cost"] = J.gross_r - J.r
GRID = np.arange(570, 960)


BP = pd.read_parquet(f"{LIVE}/bars_pre.parquet")
BP["ts"] = pd.to_datetime(BP.ts, utc=True).dt.tz_convert("America/New_York")
BP["date"] = BP.ts.dt.strftime("%Y-%m-%d"); BP["m"] = BP.ts.dt.hour * 60 + BP.ts.dt.minute
IDX = pd.read_parquet(f"{LIVE}/idx_live.parquet")
IDX["ts"] = pd.to_datetime(IDX.ts, utc=True).dt.tz_convert("America/New_York")
IDX["date"] = IDX.ts.dt.strftime("%Y-%m-%d"); IDX["m"] = IDX.ts.dt.hour * 60 + IDX.ts.dt.minute
HIST = "/home/user/MCF/data/cache_hist/1Min"
_hc = {}


def grid_close(sym, d):
    """390 closes (ffilled) for sym on day d from the fetched bars, else data/cache_hist; None if missing."""
    x = BP[(BP.symbol == sym) & (BP.date == d)]
    if not len(x) and d <= "2026-11-04":
        if sym not in _hc:
            f = f"{HIST}/{sym}.parquet"
            try:
                b = pd.read_parquet(f, columns=["close"]) if os.path.exists(f) else None
                if b is not None:
                    b.index = pd.DatetimeIndex(b.index).tz_convert("America/New_York"); b = b[b.index >= "2026-10-22"]
            except Exception:
                b = None
            _hc[sym] = b
        b = _hc[sym]
        if b is None:
            return None
        bb = b[b.index.strftime("%Y-%m-%d") == d]
        if not len(bb):
            return None
        x = pd.DataFrame({"m": bb.index.hour * 60 + bb.index.minute, "close": bb.close.to_numpy()})
    if not len(x):
        return None
    g = pd.Series(np.nan, index=GRID); x = x[(x.m >= 570) & (x.m < 960)]
    g.loc[x.m.to_numpy()] = x.close.to_numpy()
    return g.ffill().bfill().to_numpy()


def idx_grid(sym, d):
    x = IDX[(IDX.symbol == sym) & (IDX.date == d) & (IDX.m >= 570) & (IDX.m < 960)]
    g = pd.Series(np.nan, index=GRID); g.loc[x.m.to_numpy()] = x.close.to_numpy()
    return g.ffill().bfill().to_numpy()


def curves(a):
    P = pd.read_parquet(f"{LIVE}/polls_{a}.parquet"); Ps = pd.read_parquet(f"{LIVE}/pos_{a}.parquet")
    j = J[J.acct == a]
    cbar = j[j.date < "2026-11-12"].cost.mean() if (j.date < "2026-11-12").any() else 0.0
    out = {}
    for d, jd in j.groupby("date"):
        p = P[(P.date == d) & (P.tm >= 570)].sort_values("tm")
        xm = jd.xm.to_numpy(); r = jd.r.to_numpy(); em = jd.em.to_numpy()
        closed = np.array([r[xm <= m + 0.999].sum() for m in GRID])
        lotmark = None
        if len(p) >= 30:
            o = p.ur.to_numpy() - (cbar * (p.nl + p.ns).to_numpy() if d < "2026-11-12" else 0.0)
            idx = np.searchsorted(p.tm.to_numpy(), GRID + 0.999, side="right") - 1
            op = np.where(idx >= 0, o[np.clip(idx, 0, None)], 0.0)
            src = "polls"
        else:
            if d >= "2026-11-06":
                continue
            lotmark = {}; op = np.zeros(len(GRID)); miss = 0
            for q in jd.itertuples():
                g = grid_close(q.symbol, d)
                life = (GRID >= q.em) & (GRID + 0.999 < q.xm)
                if g is None:
                    miss += 1; continue
                rk = abs(q.entry - q.stop)
                mk = np.where(life, np.clip(q.side * (g - q.entry) / rk - q.cost, -1.5, 3.0), np.nan) if rk > 0 else np.full(len(GRID), np.nan)
                lotmark[q.Index] = mk; op += np.nan_to_num(mk)
            src = f"bars(miss {miss}/{len(jd)})"
        cu = closed + op
        cu[-1] = jd.r.sum()
        notional = (jd.entry * jd.shares.abs() * jd.side).to_numpy()
        netg = np.array([notional[(em <= m + 0.999) & (xm > m + 0.999)].sum() for m in GRID])
        out[d] = dict(cu=cu, spy=idx_grid("SPY", d), qqq=idx_grid("QQQ", d), net=netg, polls=p, pos=Ps[Ps.date == d], j=jd,
                      lotmark=lotmark, src=src, cbar=cbar if d < "2026-11-12" else 0.0)
    return out


