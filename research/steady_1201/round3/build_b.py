"""ROUND 3 (B) table builder: news-timed drift. Events = (stock, session) with an Alpaca news headline published
07:00-11:00 ET for a name in that month's point-in-time universe (groups A+B of ../neutral/out/universe_monthly.csv).
The reaction window starts at max(09:30, headline minute + 1); after W in {15, 30} minutes the indicators below are read
from bars that closed before the decision minute, and both directions are simulated from the OPEN of the decision minute
for every hold H x stop width k (stops on 1-minute lows/highs, 15:55 flatten). First event per stock-session only.
News history for this account starts 2026-04-29 (probed), so B has one window: B-FIT 2026-04-29..07-31, B-HOLD
2026-08-01..11-27. Educational only - not financial advice."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c3 import load, MD, assert_unlocked
from build_a import atr5_bps, vwap_state, HALF

WS = [15, 30]; HOLDS = [30, 60, 120, 180]; KS = [2, 3, 5]
HERE = os.path.dirname(os.path.abspath(__file__))


def sim(mn, O, Hh, L, C, A, m, side, k, H, flat):
    i0 = np.searchsorted(mn, m)
    if i0 >= len(mn) or mn[i0] > m + 2 or not np.isfinite(A[i0]) or A[i0] <= 0:
        return None
    i1 = np.searchsorted(mn, min(m + H, flat), side="right") - 1
    if i1 <= i0:
        return None
    e = O[i0]; w = k * A[i0]; stop = e * (1 - side * w / 1e4)
    hit = np.where((L[i0:i1 + 1] <= stop) if side > 0 else (Hh[i0:i1 + 1] >= stop))[0]
    if len(hit):
        j = i0 + hit[0]
        px = (min(stop, O[j]) if side > 0 else max(stop, O[j])) if j > i0 else stop; kind = "stop"
    else:
        px = C[i1]; kind = "market"
    return side * (px - e) / (e * w / 1e4), kind, e, px, w


def main():
    n = pd.read_csv(f"{MD}/news.tsv.gz", sep="\t")
    n["ts"] = pd.to_datetime(n.created_at, utc=True).dt.tz_convert("America/New_York")
    n = n[(n.ts.dt.hour >= 7) & (n.ts.dt.hour < 11)].copy()
    n["date"] = n.ts.dt.strftime("%Y-%m-%d"); n["mnt"] = n.ts.dt.hour * 60 + n.ts.dt.minute
    U = pd.read_csv(HERE + "/../neutral/out/universe_monthly.csv")
    uni = U.groupby("month").sym.apply(set).to_dict()
    ev = []
    for _, r in n.iterrows():
        for s in str(r.symbols).split("|"):
            if s in uni.get(r.date[:7], ()):
                ev.append((s, r.date, r.mnt))
    E = pd.DataFrame(ev, columns=["sym", "date", "mnt"]).sort_values("mnt").drop_duplicates(["sym", "date"])
    print("events", len(E), E.sym.nunique(), flush=True)
    spy = load("SPY"); spy_c = pd.Series(spy.close.to_numpy(), index=pd.MultiIndex.from_arrays([spy.date.to_numpy(), spy.mn.to_numpy()]))
    spy_d = spy.groupby("date").close.last().pct_change()
    rows = []
    for s, ge in E.groupby("sym"):
        b = load(s)
        if b is None:
            continue
        b = b[b.date >= "2026-02-01"].copy()
        b["atr"] = atr5_bps(b); b["vw"] = vwap_state(b)
        dly = b.groupby("date").agg(c=("close", "last"), m0=("mn", "first"))
        dly["pc"] = dly.c.shift(1); dly["sig20"] = np.log(dly.c / dly.pc).rolling(20).std().shift(1)
        days = {d: g for d, g in b.groupby("date", sort=False)}
        dl = list(dly.index)
        for _, e in ge.iterrows():
            d = e.date
            if d not in days or d not in dly.index:
                continue
            r = dly.loc[d]
            if r.m0 != 570 or not np.isfinite(r.sig20) or not np.isfinite(r.pc):
                continue
            g = days[d]; mn = g.mn.to_numpy(); O, Hh, L, C, A, V, VW = (g[c].to_numpy() for c in ("open", "high", "low", "close", "atr", "volume", "vw"))
            pre = e.mnt < 570
            r0 = 570 if pre else e.mnt + 1
            ix = dl.index(d); prev = [days[x] for x in dl[max(0, ix - 20):ix] if x in days]
            flat = 775 if d in HALF else 955
            for W in WS:
                m = r0 + W
                if m > 690:
                    continue
                w = (mn >= r0) & (mn < m)
                if w.sum() < W // 2:
                    continue
                ref = r.pc if pre else (C[mn < r0][-1] if (mn < r0).any() else O[0])
                cl = C[w][-1]; hi = Hh[w].max(); lo = L[w].min()
                pv = [x.volume[(x.mn >= r0) & (x.mn < m)].sum() for x in prev]
                rvol = V[w].sum() / np.mean(pv) if len(pv) >= 10 and np.mean(pv) > 0 else np.nan
                sp0 = spy_c.get((d, r0 - 1), np.nan) if not pre else spy_d.get(d, np.nan) * 0 + spy_c.get((d, 570), np.nan)
                sret = (spy_c.get((d, m - 1), np.nan) / sp0 - 1) if sp0 == sp0 else np.nan
                last5 = cl / C[(mn < m - 5)][-1] - 1 if (mn < m - 5).any() else np.nan
                f = dict(sym=s, date=d, mnt=e.mnt, pre=pre, W=W, t=m, react=(cl / ref - 1) / r.sig20,
                         react_open=(cl / O[0] - 1) / r.sig20 if pre else np.nan, gap=(O[0] / r.pc - 1) / r.sig20,
                         rvol=rvol, vwap=VW[w][-1] / cl * 1e4, clv=(cl - lo) / (hi - lo) if hi > lo else 0.5,
                         spy_w=sret * 1e4 if sret == sret else np.nan, last5=last5 / r.sig20 if last5 == last5 else np.nan,
                         sig20=r.sig20, spy_ret=spy_d.get(d, np.nan))
                for side in (1, -1):
                    for H in HOLDS:
                        for k in KS:
                            o = sim(mn, O, Hh, L, C, A, m, side, k, H, flat)
                            if o is not None:
                                rows.append(dict(f, side=side, H=H, k=k, gross=o[0], kind=o[1], entry=o[2], exit_px=o[3], width_bps=o[4]))
        print(s, len(rows), flush=True)
    T = pd.DataFrame(rows); assert_unlocked(T.date)
    T["split"] = np.where(T.date <= "2026-07-31", "BFIT", "BHOLD")
    T[T.split == "BFIT"].to_parquet(f"{MD}/B_fit.parquet", index=False)
    T[T.split == "BHOLD"].to_parquet(f"{MD}/B_hold.parquet", index=False)
    print(T.groupby("split").agg(ev=("date", "size")) // (2 * len(HOLDS) * len(KS) ), T.groupby("split").date.nunique())


if __name__ == "__main__":
    main()
