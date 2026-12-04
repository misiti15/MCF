"""Pyramid round 4 scan: lane B (B1-B9), lane D (D1-D5 + controls), family proxy book, UVXY tape for lane A'.
One pass per month; writes per-month trade tables to OUT. Rules exactly as PREREG.md (pushed before this ran).
    python scan.py OUT WIN [months...]      WIN in T1 / T2
Educational only - not financial advice."""
from __future__ import annotations
import importlib.util, sys, time
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r4lib as L  # noqa: E402
from mcf.research.arena.indicators import compute  # noqa: E402
sys.path.insert(0, str(L.ROOT / "research/bdi/cwt/live"))
import cwt_live_lib as CW  # noqa: E402

NDRAW = 50
RNG = np.random.default_rng(20261205)


def mod(path):
    spec = importlib.util.spec_from_file_location(Path(path).stem.replace("-", "_"), L.ROOT / path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


L3 = mod("research/bdi/fullday/L3-gap-slope-fromopen-FD.py")
RW3 = mod("research/bdi/fullday/RW3-gapdn-rsi5pop-flowsell-short-FD.py")
RW5 = mod("research/bdi/fullday/RW5-heat30-flowsell-rsi5pop-gapdn-short-FD.py")


def take(f, m, side, geom="t1s1", refire=False, cd=1, tag="", etb=None, extra=None):
    idx = np.flatnonzero(m)
    if not len(idx):
        return pd.DataFrame()
    x = f.iloc[idx]
    keep = L.chain(x.symbol.to_numpy(), x.date.to_numpy(), x.tod.to_numpy(), refire, cd)
    s = x.iloc[keep].copy()
    g, k, n, n8 = L.outcomes(s, geom, side)
    o = pd.DataFrame({"cfg": tag, "symbol": s.symbol.to_numpy(), "date": s.date.to_numpy(), "tod": s.tod.to_numpy(),
                      "side": side, "price": s.close.to_numpy(), "gross": g, "kind": k, "net": n, "net8": n8,
                      "row": s.index.to_numpy()})
    return o[np.isfinite(o.net)]


def random_draws(f, T, pools):
    """for each trade: NDRAW random eligible rows at the same (date, tod) and side -> their LIVE-L net R."""
    if not len(T):
        return T
    D = np.full((len(T), NDRAW), np.nan)
    for j, (d, t, s) in enumerate(zip(T.date.to_numpy(), T.tod.to_numpy(), T.side.to_numpy())):
        p = pools[s].get((d, int(t)))
        if p is not None and len(p):
            D[j] = p[RNG.integers(0, len(p), NDRAW)]
    for k in range(NDRAW):
        T[f"rd{k}"] = D[:, k].astype(np.float32)
    return T


def stop_times(f, fam):
    """family short trades -> the tod of the 5-minute bar that first trades through entry + 1R before entry - 1R."""
    c = f.close.to_numpy(float); h = f.high.to_numpy(float); lo = f.low.to_numpy(float); tod = f.tod.to_numpy()
    sy = f.symbol.to_numpy(); dt = f.date.to_numpy()
    key = np.char.add(np.char.add(sy.astype(str), "|"), dt.astype(str))
    starts = np.flatnonzero(np.r_[True, key[1:] != key[:-1]]); ends = np.r_[starts[1:], len(key)]
    seg = np.searchsorted(starts, fam.row.to_numpy(), side="right") - 1
    out = np.full(len(fam), -1)
    for j, (i, sg) in enumerate(zip(fam.row.to_numpy(), seg)):
        R = 0.25 * f.atr_d.iat[i]; e = c[i]
        hh = h[i + 1:ends[sg]]; ll = lo[i + 1:ends[sg]]
        hs = np.flatnonzero(hh >= e + R); ht = np.flatnonzero(ll <= e - R)
        if len(hs) and (not len(ht) or hs[0] < ht[0]):
            out[j] = tod[i + 1 + hs[0]]
    return out


def bar_min(t):
    t = np.asarray(t); return (t // 100) * 60 + t % 100


def month(m, out):
    t0 = time.time()
    f = L.load_month(m)
    f = f[(f.tod >= 950) & (f.tod <= 1500)].reset_index(drop=True)
    x = compute(f, names=["bars_since_hod", "bars_since_lod", "bear_div", "bull_div", "rvol_day"], context=False)
    tod = f.tod.to_numpy(); adv = f.adv20.fillna(0).to_numpy(); px = f.close.to_numpy(float)
    spy = f.spy_fo.to_numpy(float); atr = f.atr_d.to_numpy(float)
    etb = L.etb_ok(f.symbol.to_numpy())
    base = (px >= 5) & (atr > 0)
    with np.errstate(invalid="ignore"):
        bsh = x["bars_since_hod"].to_numpy(float); bsl = x["bars_since_lod"].to_numpy(float)
        bd = x["bear_div"].to_numpy(float); bu = x["bull_div"].to_numpy(float); rv = x["rvol_day"].to_numpy(np.float32).astype(float)
        win = lambda a, b: (tod >= a) & (tod <= b)
        bdS = (bsh <= 0) & (bd == 1) & (spy < -0.25) & (adv >= 95e6) & base & etb
        bdL = (bsl <= 0) & (bu == 1) & (spy > 0.25) & (adv >= 95e6) & base
        r47 = rv <= np.float32(0.47); r60 = rv <= np.float32(0.60)
    T = [take(f, bdS & r47 & win(1030, 1200), -1, tag="B1"),
         take(f, bdS & r47 & win(1000, 1100), -1, tag="B2"),
         take(f, bdS & r60 & win(1000, 1200), -1, tag="B3"),
         take(f, bdL & r47 & win(1030, 1200), 1, tag="B4"),
         take(f, bdL & r60 & win(1000, 1200), 1, tag="B5")]
    # NM1 family (CWT a7 trig 1 with head rows)
    fh = L.with_head(f, L.head_rows(m, m <= "2024-09"))
    real = ~fh["_head"].to_numpy()
    fo = fh.fromOpen.to_numpy(float); sl = fh.sma20_slope_pct.to_numpy(float)
    with np.errstate(invalid="ignore"):
        core = (fo < 0) & (sl > 0)
        a10 = CW.a7(fh, 10, 1) & core; a7_ = CW.a7(fh, 7, 1) & core; a5 = CW.a7(fh, 5, 1) & core
    # map fh rows back to f rows
    fr = fh[real].reset_index(drop=True)
    assert len(fr) == len(f) and (fr.symbol.to_numpy() == f.symbol.to_numpy()).all() and (fr.tod.to_numpy() == tod).all()
    a10, a7_, a5 = a10[real], a7_[real], a5[real]
    nb = base & etb & (adv >= 1e6)
    T += [take(f, a10 & nb & win(1030, 1500), -1, tag="B6"), take(f, a7_ & nb & win(1030, 1500), -1, tag="B7"),
          take(f, a5 & base & etb & (adv >= 20e6) & win(1030, 1500), -1, tag="B8"),
          take(f, a10 & nb & win(1030, 1200), -1, tag="B9")]
    del fh, fr
    # family proxy (Primary short trio) + stop times
    gap = f.gap.to_numpy(float)
    with np.errstate(invalid="ignore"):
        mL3 = np.asarray(L3.mask(f), bool) & (gap <= -2.6573517322540283) & base & etb
        mR3 = np.asarray(RW3.mask(f), bool) & (adv >= 95e6) & base & etb
        mR5 = np.asarray(RW5.mask(f), bool) & (adv >= 95e6) & base & etb
    fam = pd.concat([take(f, mL3 & win(950, 1500), -1, refire=True, cd=1, tag="FAM_L3"),
                     take(f, mR3 & win(950, 1500), -1, tag="FAM_RW3"), take(f, mR5 & win(950, 1500), -1, tag="FAM_RW5")],
                    ignore_index=True)
    fam["stop_tod"] = stop_times(f, fam) if len(fam) else []
    # lane D triggers
    rowkey = pd.Series(np.arange(len(f)), index=pd.MultiIndex.from_arrays([f.symbol.to_numpy(), f.date.to_numpy(), tod]))
    st = fam[fam.stop_tod > 0][["symbol", "date", "stop_tod"]].drop_duplicates(["symbol", "date", "stop_tod"])
    trig_rows = []
    for d, g in st.groupby("date"):
        g = g.sort_values("stop_tod")
        first_stop = g.groupby("symbol").stop_tod.min()
        ev = first_stop.sort_values()
        bars = sorted(set(tod[(f.date.to_numpy() == d)]))
        for K, lo_, hi_, tag in ((10, 1030, 1430, "K10"), (15, 1030, 1430, "K15"), (10, 1030, 1230, "K10E")):
            T_ = None
            for b in bars:
                if b < lo_ or b > hi_:
                    continue
                mb = bar_min(b)
                n = ((bar_min(ev.to_numpy()) <= mb) & (bar_min(ev.to_numpy()) > mb - 10)).sum()
                if n >= K:
                    T_ = b; break
            if T_ is not None:
                trig_rows.append(dict(date=d, trig=tag, T=T_, n_stopped=len(ev)))
    trig = pd.DataFrame(trig_rows)
    dsel = []
    if len(trig):
        for _, r in trig.iterrows():
            g = st[(st.date == r.date)].groupby("symbol").stop_tod.min()
            g = g[(g >= r["T"]) & (g <= 1500)]
            # include the trigger bar's own stops (stopped in the 10-minute trigger window ending at T)
            for sym, t in g.items():
                i = rowkey.get((sym, r.date, t))
                if i is not None:
                    dsel.append((r.trig, int(i)))
            i12 = [rowkey.get((sym, r.date, 1200)) for sym in st[st.date == r.date].symbol.unique()]
            dsel += [(r.trig + "_C12", int(i)) for i in i12 if i is not None]
            i = rowkey.get(("SPY", r.date, int(r["T"])))
            if i is not None:
                dsel.append((r.trig + "_SPY", int(i)))
    cfgmap = {"K10": "D1", "K15": "D2", "K10E": "D3", "K10_SPY": "D4", "K15_SPY": "D5", "K10_C12": "D1_C12",
              "K15_C12": "D2_C12", "K10E_C12": "D3_C12", "K10E_SPY": "D3_SPYdiag"}
    for tg in sorted({a for a, _ in dsel}):
        rows = np.array(sorted({i for a, i in dsel if a == tg}), int)
        msk = np.zeros(len(f), bool); msk[rows] = True
        T.append(take(f, msk & base, 1, tag=cfgmap.get(tg, tg)))
    T = pd.concat([t for t in T if len(t)], ignore_index=True) if any(len(t) for t in T) else pd.DataFrame()
    # random pools (LIVE-L net of every eligible bar, t1s1)
    pools = {}
    for side, ok in ((1, base & (adv >= 20e6)), (-1, base & etb & (adv >= 20e6))):
        sub = f[ok]
        _, _, n, _ = L.outcomes(sub, "t1s1", side)
        s2 = pd.DataFrame({"date": sub.date.to_numpy(), "tod": sub.tod.to_numpy(), "n": n})
        s2 = s2[np.isfinite(s2.n)]
        pools[side] = {k: v.to_numpy() for k, v in s2.groupby(["date", "tod"]).n}
    T = random_draws(f, T, pools)
    fam = random_draws(f, fam, pools)
    # UVXY tape (lane A'): close at each bar / close at the 09:50 bar - 1
    u = f[f.symbol == "UVXY"][["date", "tod", "close"]]
    if len(u):
        u0 = u[u.tod == 950].set_index("date").close
        u = u.assign(uvxy_ret=u.close / u.date.map(u0) - 1)[["date", "tod", "uvxy_ret"]]
        T = T.merge(u, on=["date", "tod"], how="left"); fam = fam.merge(u, on=["date", "tod"], how="left")
    for nm, t in (("trades", T), ("fam", fam), ("trig", trig)):
        if len(t):
            t = t.copy(); t["split"] = L.split_of(t["date"])
            L.no_locked(t["date"].unique())
            t.to_parquet(Path(out) / f"{nm}_{m}.parquet", index=False)
    return m, len(T), len(fam), len(trig), round(time.time() - t0)


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    ms = sys.argv[3:] or L.months(sys.argv[2])
    for m in ms:
        if (out / f"trades_{m}.parquet").exists():
            continue
        print(month(m, out), flush=True)
