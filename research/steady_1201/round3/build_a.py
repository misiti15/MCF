"""ROUND 3 (A) table builder: per family x session x decision minute, the underlying's indicator states (only bars that
closed before the decision minute) and the simulated outcome of buying the bull or the bear 3x vehicle at the OPEN of the
decision minute, for every hold H x stop width k. Stops are checked on 1-minute lows (fill at stop, or at the bar open on
a gap through it); 15:55 flatten. Writes FIT rows and holdout rows (CHECK, T2) to separate files - the search reads only
the FIT file. Educational only - not financial advice."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c3 import load, VEH, UND, BREADTH, MD, split_of, assert_unlocked

TIMES = [590, 600, 630, 660, 720, 780, 840]           # 09:50 (drive), 10:00, 10:30, 11:00, 12:00, 13:00, 14:00
HOLDS = [60, 120, 240, 999]                             # 999 = to 15:55
KS = [3, 5, 8]
FLAT = 955
HALF = {"2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28",
        "2025-12-24", "2026-11-27"}


def atr5_bps(b):
    f5 = b[["high", "low", "close"]].resample("5min").agg({"high": "max", "low": "min", "close": "last"}).dropna()
    pc = f5.close.shift(1)
    tr = np.maximum(f5.high - f5.low, np.maximum((f5.high - pc).abs(), (f5.low - pc).abs()))
    a = (tr.rolling(14).mean() / f5.close * 1e4)
    a.index = a.index + pd.Timedelta(minutes=5)          # value known at the END of the 5-min bar
    return a.reindex(b.index, method="ffill")


def vwap_state(b):
    tp = (b.high + b.low + b.close) / 3
    pv = (tp * b.volume).groupby(b.date).cumsum(); v = b.volume.groupby(b.date).cumsum()
    return (b.close - pv / v.replace(0, np.nan))


def at(series_by_date_min, d, m):
    """value of the last bar that closed before minute m (bar m-1)"""
    return series_by_date_min.get((d, m - 1), np.nan)


def breadth_tbl(names):
    out = []
    for s in names:
        b = load(s)
        if b is None:
            continue
        x = (vwap_state(b) > 0).astype(float)
        x = pd.Series(x.to_numpy(), index=pd.MultiIndex.from_arrays([b.date.to_numpy(), b.mn.to_numpy()]))
        out.append(x[x.index.get_level_values(1).isin([t - 1 for t in TIMES])].rename(s))
        print("breadth", s, flush=True)
    return pd.concat(out, axis=1)


def sim(V, d, m, k, H):
    """buy vehicle V at the open of minute m on date d; returns (gross R, kind, entry, exit, width_bps, exit_min) or None"""
    g = V["days"].get(d)
    if g is None:
        return None
    mn, O, Hh, L, C, A = g
    i0 = np.searchsorted(mn, m)
    if i0 >= len(mn) or mn[i0] > m + 2 or not np.isfinite(A[i0]) or A[i0] <= 0:
        return None
    flat = 775 if d in HALF else FLAT
    end = min(m + H, flat) if H < 999 else flat
    i1 = np.searchsorted(mn, end, side="right") - 1
    if i1 <= i0:
        return None
    e = O[i0]; w = k * A[i0]; stop = e * (1 - w / 1e4)
    hit = np.where(L[i0:i1 + 1] <= stop)[0]
    if len(hit):
        j = i0 + hit[0]; px = min(stop, O[j]) if j > i0 else stop; kind = "stop"; xm = mn[j]
    else:
        px = C[i1]; kind = "market"; xm = mn[i1]
    return ((px - e) / (e * w / 1e4), kind, e, px, w, int(xm))


def prep_vehicle(sym):
    b = load(sym)
    if b is None:
        return None
    b["atr"] = atr5_bps(b)
    days = {}
    for d, g in b.groupby("date", sort=False):
        days[d] = (g.mn.to_numpy(), g.open.to_numpy(), g.high.to_numpy(), g.low.to_numpy(), g.close.to_numpy(), g.atr.to_numpy())
    return dict(days=days)


def main():
    spy = load("SPY"); sc = spy.groupby("date").close.last(); spy_ret = sc.pct_change()
    vxx = load("VXX"); vxx_c = pd.Series(vxx.close.to_numpy(), index=pd.MultiIndex.from_arrays([vxx.date.to_numpy(), vxx.mn.to_numpy()]))
    allb = sorted(set(sum(BREADTH.values(), [])))
    BR = breadth_tbl(allb)
    rows = []
    for fam, u in UND.items():
        U = load(u)
        V = {side: prep_vehicle(v) for side, v in zip((1, -1), VEH[fam])}
        print(fam, u, {s: (v is not None and len(v["days"])) for s, v in V.items()}, flush=True)
        dly = U.groupby("date").agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), m0=("mn", "first"))
        dly["pc"] = dly.c.shift(1); dly["clv_prev"] = ((dly.c - dly.l) / (dly.h - dly.l)).shift(1)
        dly["sig20"] = np.log(dly.c / dly.pc).rolling(20).std().shift(1)
        dly["prev_ret"] = (dly.c / dly.pc - 1).shift(1)
        vw = vwap_state(U)
        e5, e15, e60 = (U.close.groupby(U.date).transform(lambda s, sp=sp: s.ewm(span=sp, adjust=False).mean()) for sp in (5, 15, 60))
        key = pd.MultiIndex.from_arrays([U.date.to_numpy(), U.mn.to_numpy()])
        S = {n: pd.Series(x.to_numpy(), index=key) for n, x in
             dict(c=U.close, vw=vw, e5=e5, e15=e15, e60=e60, s5=e5.groupby(U.date).diff(5), s15=e15.groupby(U.date).diff(5), s60=e60.groupby(U.date).diff(5),
                  hi=U.high.groupby(U.date).cummax(), lo=U.low.groupby(U.date).cummin(), v=U.volume.groupby(U.date).cumsum()).items()}
        vol_cum = S["v"]
        bnames = BREADTH.get(fam, allb)
        for d, r in dly.iterrows():
            if r.m0 != 570 or not np.isfinite(r.sig20) or not np.isfinite(r.pc):
                continue
            sp = split_of([d])[0]
            if sp not in ("T2", "FIT", "CHECK"):
                continue
            orh = at(S["hi"], d, 600); orl = at(S["lo"], d, 600); o = r.o
            for m in TIMES:
                c = at(S["c"], d, m)
                if not np.isfinite(c):
                    continue
                c60 = at(S["c"], d, m - 60) if m - 60 > 570 else o
                f = dict(fam=fam, date=d, split=sp, t=m, spy_ret=spy_ret.get(d, np.nan),
                         gap=(o / r.pc - 1) / r.sig20, ret_open=(c / o - 1) / r.sig20, ret_pc=(c / r.pc - 1) / r.sig20,
                         r60=(c / c60 - 1) / r.sig20, clv_prev=r.clv_prev, prev_ret=r.prev_ret / r.sig20,
                         vwap=at(S["vw"], d, m) / c * 1e4, s5=np.sign(at(S["s5"], d, m)), s15=np.sign(at(S["s15"], d, m)),
                         s60=np.sign(at(S["s60"], d, m)), e_stack=np.sign(at(S["e5"], d, m) - at(S["e15"], d, m)) + np.sign(at(S["e15"], d, m) - at(S["e60"], d, m)),
                         orb=(1 if c > orh else -1 if c < orl else 0) if m > 600 else 0,
                         orb_fail=(1 if (at(S["lo"], d, m) < orl and c > orl) else -1 if (at(S["hi"], d, m) > orh and c < orh) else 0) if m > 600 else 0,
                         vxx30=(at(vxx_c, d, m) / at(vxx_c, d, m - 30) - 1) * 1e4 if m - 30 >= 571 else (at(vxx_c, d, m) / vxx_c.get((d, 570), np.nan) - 1) * 1e4,
                         sig20=r.sig20)
                bk = (d, m - 1)
                if bk in BR.index:
                    x = BR.loc[bk, [n for n in bnames if n in BR.columns]]
                    f["breadth"] = float(x.mean()) if x.notna().sum() >= 5 else np.nan
                else:
                    f["breadth"] = np.nan
                for side, Vs in V.items():
                    if Vs is None:
                        continue
                    for H in HOLDS:
                        for k in KS:
                            o_ = sim(Vs, d, m, k, H)
                            if o_ is None:
                                continue
                            rows.append(dict(f, side=side, H=H, k=k, sym=VEH[fam][0 if side == 1 else 1], gross=o_[0], kind=o_[1],
                                             entry=o_[2], exit_px=o_[3], width_bps=o_[4], exit_min=o_[5]))
        print(fam, len(rows), flush=True)
    T = pd.DataFrame(rows)
    assert_unlocked(T.date)
    T.to_parquet(f"{MD}/A_fit.parquet", index=False) if False else None
    T[T.split == "FIT"].to_parquet(f"{MD}/A_fit.parquet", index=False)
    T[T.split != "FIT"].to_parquet(f"{MD}/A_hold.parquet", index=False)
    print(T.groupby(["split", "fam"]).date.nunique())


if __name__ == "__main__":
    main()
