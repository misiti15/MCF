"""STEADY-1201 rules step 2: 5-minute bars, features, condition bits and the fixed-bracket outcome of every eligible
(symbol, session, signal bar, side) row. Rows are written per period (FIT / CHECK / T2) so the search reads FIT only.
The locked block 2024-11-01..2025-02-28 is dropped at read time. Usage: python build.py. Writes WORK/rows_<P>.npz,
WORK/days.parquet. Educational only - not financial advice."""
import json
import os
import sys
from multiprocessing import Pool
import numpy as np
import pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(H + "/../../..")
sys.path.insert(0, H); sys.path.insert(0, ROOT + "/research/primshorts_1126")
from common import HIST, FRESH, LOCK, WORK, ETFS, period  # noqa: E402
import library as L  # noqa: E402
import calib_live as CL  # noqa: E402

CELLS = json.load(open(ROOT + "/research/primshorts_1126/cells_live.json"))
WMIN = L.wmin_table(CELLS)
U = json.load(open(f"{WORK}/universe.json"))
ETB = pd.read_csv("/home/user/MCF/data/universe.csv").set_index("symbol").easy_to_borrow.astype(bool).to_dict()
NB = 78


def load_1m(sym):
    parts = []
    f = f"{FRESH}/{sym}.parquet"
    if os.path.exists(f):
        x = pd.read_parquet(f); parts.append(x[x.index < pd.Timestamp("2024-09-14", tz="America/New_York")])
    f = f"{HIST}/{sym}.parquet"
    if os.path.exists(f):
        x = pd.read_parquet(f); parts.append(x[x.index >= pd.Timestamp("2024-09-14", tz="America/New_York")])
    ex = f"{WORK}/extra5/{sym}.parquet"     # 2026-11-05..11-27 5-min bars (GET), already 5-minute
    x = pd.concat(parts) if parts else pd.DataFrame(columns=["open", "high", "low", "close", "volume"])
    d = x.index.strftime("%Y-%m-%d")
    x = x[(d < LOCK[0]) | (d > LOCK[1])]
    return x, (pd.read_parquet(ex) if os.path.exists(ex) else None)


def to_grid(x, ex):
    """-> dates (list), O,Hh,Lo,C,V arrays (ndays, 78)."""
    mins = x.index.hour * 60 + x.index.minute - 570
    keep = (mins >= 0) & (mins < 390)
    x = x[keep]; mins = mins[keep]
    g = pd.DataFrame({"date": x.index.strftime("%Y-%m-%d"), "b": mins // 5, "o": x.open.to_numpy(), "h": x.high.to_numpy(),
                      "l": x.low.to_numpy(), "c": x.close.to_numpy(), "v": x.volume.to_numpy()})
    a = g.groupby(["date", "b"]).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), v=("v", "sum"))
    if ex is not None and len(ex):
        m2 = ex.index.hour * 60 + ex.index.minute - 570
        k2 = (m2 >= 0) & (m2 < 390)
        e = ex[k2]
        e2 = pd.DataFrame({"date": e.index.strftime("%Y-%m-%d"), "b": (m2[k2] // 5), "o": e.open.to_numpy(),
                           "h": e.high.to_numpy(), "l": e.low.to_numpy(), "c": e.close.to_numpy(),
                           "v": e.volume.to_numpy()}).set_index(["date", "b"])
        e2 = e2[e2.index.get_level_values(0) > (a.index.get_level_values(0).max() if len(a) else "")]
        a = pd.concat([a, e2])
    dates = sorted(a.index.get_level_values(0).unique())
    full = pd.MultiIndex.from_product([dates, range(NB)], names=["date", "b"])
    a = a.reindex(full)
    nbar = a.c.notna().groupby(level=0).sum()
    good = nbar[nbar >= 60].index
    a = a.loc[good]
    dates = list(good)
    C = a.c.to_numpy().reshape(len(dates), NB)
    C = pd.DataFrame(C.T).ffill().bfill().to_numpy().T      # within-day fill (ffill, then the first bars backfilled)
    O = a.o.to_numpy().reshape(len(dates), NB); Hh = a.h.to_numpy().reshape(len(dates), NB)
    Lo = a.l.to_numpy().reshape(len(dates), NB); V = np.nan_to_num(a.v.to_numpy().reshape(len(dates), NB))
    miss = np.isnan(O)
    O = np.where(miss, C, O); Hh = np.where(miss, C, Hh); Lo = np.where(miss, C, Lo)
    return dates, O, Hh, Lo, C, V


def ema(x, n):
    return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()


def rsi(x, n):
    d = np.diff(x, prepend=x[0])
    up = pd.Series(np.maximum(d, 0)).ewm(alpha=1 / n, adjust=False).mean().to_numpy()
    dn = pd.Series(np.maximum(-d, 0)).ewm(alpha=1 / n, adjust=False).mean().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(dn > 0, 100 - 100 / (1 + up / dn), 100.0)


def features(dates, O, Hh, Lo, C, V):
    nd = len(dates)
    f = lambda a: a.reshape(-1)  # noqa: E731
    o, h, l, c, v = f(O), f(Hh), f(Lo), f(C), f(V)
    pc = np.r_[np.nan, c[:-1]]
    tr = np.maximum(h, pc) - np.minimum(l, pc)
    first = np.tile(np.arange(NB) == 0, nd)
    tr = np.where(first, h - l, tr)
    A = pd.Series(tr).rolling(14, min_periods=14).mean().to_numpy()
    F = {}
    tp = (h + l + c) / 3
    cv = np.cumsum((tp * v).reshape(nd, NB), 1).reshape(-1); cvol = np.cumsum(V, 1).reshape(-1)
    with np.errstate(divide="ignore", invalid="ignore"):
        vwap = np.where(cvol > 0, cv / cvol, c)
        e9, e20, e50 = ema(c, 9), ema(c, 20), ema(c, 50)
        F["vwap_dist"] = (c - vwap) / A
        F["ema20_slope"] = (e20 - np.r_[np.full(3, np.nan), e20[:-3]]) / A
        F["ema9"], F["ema20"], F["ema50"] = e9, e20, e50
        F["ema20_dist"] = (c - e20) / A
        # daily
        dO, dH, dL, dC = O[:, 0], Hh.max(1), Lo.min(1), C[:, -1]
        dpc = np.r_[np.nan, dC[:-1]]
        dtr = np.maximum(dH, dpc) - np.minimum(dL, dpc)
        DA = pd.Series(dtr).rolling(14, min_periods=10).mean().shift(1).to_numpy()
        gap = (dO - dpc) / DA
        dd = pd.to_datetime(pd.Series(dates))
        stale = (dd - dd.shift(1)).dt.days.fillna(99).to_numpy() > 6       # prev session across the lock / a hole
        gap = np.where(stale, np.nan, gap)
        rep = lambda a: np.repeat(a, NB)  # noqa: E731
        DAr, dOr, dpcr = rep(DA), rep(dO), rep(dpc)
        F["day_move"] = (c - dOr) / DAr
        F["rsi2"], F["rsi5"] = rsi(c, 2), rsi(c, 5)
        sma = pd.Series(c).rolling(20).mean().to_numpy(); sd = pd.Series(c).rolling(20).std(ddof=0).to_numpy()
        F["pctb"] = (c - (sma - 2 * sd)) / (4 * sd)
        hod = np.maximum.accumulate(Hh, 1).reshape(-1); lod = np.minimum.accumulate(Lo, 1).reshape(-1)
        F["off_extreme_l"] = (hod - c) / DAr; F["off_extreme_s"] = (c - lod) / DAr
        F["near_extreme_l"] = (hod - c) / A; F["near_extreme_s"] = (c - lod) / A
        for n in (6, 12, 24):
            ph = pd.Series(h).shift(1).rolling(n).max().to_numpy(); pl = pd.Series(l).shift(1).rolling(n).min().to_numpy()
            F[f"new_extreme{n}_l"] = (c > ph).astype(float); F[f"new_extreme{n}_s"] = (c < pl).astype(float)
        cum = np.cumsum(V, 1)
        base = pd.DataFrame(cum).rolling(20, min_periods=5).mean().shift(1).to_numpy()
        F["rvol_cum"] = (cum / base).reshape(-1)
        F["rvol_bar"] = v / pd.Series(v).shift(1).rolling(20).mean().to_numpy()
        upv = pd.Series(np.where(c > o, v, 0.0)).rolling(6).sum().to_numpy()
        dnv = pd.Series(np.where(c < o, v, 0.0)).rolling(6).sum().to_numpy()
        tv = pd.Series(v).rolling(6).sum().to_numpy()
        F["dirvol_share_l"] = upv / tv; F["dirvol_share_s"] = dnv / tv
        F["ret3"] = (c - np.r_[np.full(3, np.nan), c[:-3]]) / A
        F["rng_exp"] = (h - l) / A
        F["dap"] = DAr / dpcr
        F["gap"] = rep(gap); F["absgap"] = np.abs(F["gap"])
        F["r_open"] = c / dOr - 1
        F["above_vwap"] = (c > vwap).astype(float)
    k = np.tile(np.arange(NB), nd)
    F["win"] = np.select([(k >= 1) & (k <= 11), (k >= 12) & (k <= 28), (k >= 29) & (k <= 52), (k >= 53) & (k <= 71)],
                         [1, 2, 3, 4], 0).astype(float)
    F["A"] = A
    return F


def outcomes(O, Hh, Lo, C, A, s):
    """per (day, signal bar k in 1..71): net R (LIVE-L), gross R, exit bar, kind code. Arrays (nd, 78) with NaN off-window."""
    nd = O.shape[0]
    R = np.full((nd, NB), np.nan); G = np.full((nd, NB), np.nan); XB = np.full((nd, NB), -1, int)
    Ar = A.reshape(nd, NB)
    for k in range(L.SIG_K[0], L.SIG_K[1] + 1):
        e = O[:, k + 1]
        pb = CL.pbucket(e)
        wmin = np.array([WMIN.get(p, np.nan) for p in pb]) * e / 1e4
        W = np.fmax(Ar[:, k], wmin)
        stop = e - s * W; tgt = e + s * W
        last = min(k + L.TIME_STOP_BARS, L.LAST_BAR)
        done = np.zeros(nd, bool); px = np.full(nd, np.nan); kind = np.zeros(nd, int); xb = np.full(nd, last)
        for j in range(k + 1, last + 1):
            oj, hj, lj = O[:, j], Hh[:, j], Lo[:, j]
            adv = lj if s > 0 else hj      # adverse extreme
            fav = hj if s > 0 else lj
            gap_stop = (j > k + 1) & (s * (oj - stop) <= 0)
            hit_stop = s * (adv - stop) <= 0
            hit_tgt = s * (fav - tgt) >= 0
            m = ~done & (gap_stop | hit_stop)
            px[m] = np.where(gap_stop[m], oj[m], stop[m]); kind[m] = 1; xb[m] = j; done |= m
            m = ~done & hit_tgt
            px[m] = tgt[m]; kind[m] = 2; xb[m] = j; done |= m
        m = ~done
        px[m] = C[m, last]; kind[m] = 0
        g = s * (px - e) / W
        kd = np.array(["market", "stop", "target"])[kind]
        ok = np.isfinite(g) & (W > 0)
        cost = np.full(nd, np.nan)
        if ok.any():
            cost[ok] = CL.predict_R(CELLS, e[ok], W[ok], kd[ok])
        R[:, k] = g - cost; G[:, k] = g; XB[:, k] = xb
    return R, G, XB


def month_members(sym):
    return {m for m, v in U.items() if sym in v["stocks"] or sym in v["etfs"]}


def index_feats(sym):
    x, ex = load_1m(sym)
    dates, O, Hh, Lo, C, V = to_grid(x, ex)
    F = features(dates, O, Hh, Lo, C, V)
    df = pd.DataFrame({"date": np.repeat(dates, NB), "k": np.tile(np.arange(NB), len(dates)),
                       "vw": F["vwap_dist"], "ro": F["r_open"]})
    return df, pd.DataFrame({"date": dates, "o": O[:, 0], "c": C[:, -1]})


def one(sym):
    mm = month_members(sym)
    x, ex = load_1m(sym)
    if x.empty and ex is None:
        return None
    dates, O, Hh, Lo, C, V = to_grid(x, ex)
    if len(dates) < 30:
        return None
    F = features(dates, O, Hh, Lo, C, V)
    nd = len(dates)
    dd = np.repeat(dates, NB); kk = np.tile(np.arange(NB), nd)
    per = np.array([period(d) for d in dates]); perr = np.repeat(per, NB)
    inu = np.repeat(np.array([d[:7] in mm for d in dates]), NB)
    sel = inu & (perr != "none") & (kk >= L.SIG_K[0]) & (kk <= L.SIG_K[1]) & np.isfinite(F["A"]) & (F["A"] > 0)
    if not sel.any():
        return None
    out = {"date": dd[sel], "k": kk[sel], "per": perr[sel], "sym": np.full(sel.sum(), sym),
           "etf": np.full(sel.sum(), sym in ETFS), "above_vwap": F["above_vwap"][sel]}
    # market features joined later; keep the per-row raw keys needed
    for key in ["vwap_dist", "ema20_slope", "ema9", "ema20", "ema50", "ema20_dist", "day_move", "rsi2", "rsi5", "pctb",
                "off_extreme_l", "off_extreme_s", "near_extreme_l", "near_extreme_s", "rvol_cum", "rvol_bar",
                "dirvol_share_l", "dirvol_share_s", "ret3", "rng_exp", "dap", "gap", "absgap", "r_open", "win"] + \
               [f"new_extreme{n}_{d}" for n in (6, 12, 24) for d in "ls"]:
        out[key] = F[key][sel].astype(np.float32 if key not in ("ema9", "ema20", "ema50") else np.float64)
    shortable = sym in ETFS or bool(ETB.get(sym, False))
    for s, tag in ((1, "L"), (-1, "S")):
        R, G, XB = outcomes(O, Hh, Lo, C, F["A"], s)
        out[f"R{tag}"] = R.reshape(-1)[sel].astype(np.float32)
        out[f"G{tag}"] = G.reshape(-1)[sel].astype(np.float32)
        out[f"X{tag}"] = XB.reshape(-1)[sel].astype(np.int16)
    out["shortable"] = np.full(sel.sum(), shortable)
    return pd.DataFrame(out)


if __name__ == "__main__":
    syms = sorted(set(s for v in U.values() for s in v["stocks"] + v["etfs"]))
    print("symbols", len(syms), flush=True)
    spy, spyd = index_feats("SPY"); qqq, _ = index_feats("QQQ")
    with Pool(4) as p:
        parts = []
        for i, r in enumerate(p.imap_unordered(one, syms, chunksize=2)):
            if r is not None:
                parts.append(r)
            if i % 50 == 0:
                print(i, flush=True)
    X = pd.concat(parts, ignore_index=True)
    assert not X.date.between(*LOCK).any(), "locked row"
    print("rows", len(X), flush=True)
    # market context
    X = X.merge(spy.rename(columns={"vw": "spy_vwap", "ro": "spy_ro"}), on=["date", "k"], how="left")
    X = X.merge(qqq.rename(columns={"vw": "qqq_vwap", "ro": "qqq_ro"})[["date", "k", "qqq_vwap"]], on=["date", "k"], how="left")
    st = X[~X.etf]
    br = st.groupby(["date", "k"]).above_vwap.mean().rename("breadth").reset_index()
    X = X.merge(br, on=["date", "k"], how="left")
    X["relstr"] = (X.r_open - X.spy_ro) / X.dap
    for c in ["spy_vwap", "qqq_vwap", "breadth", "relstr"]:
        X[c] = X[c].astype(np.float32)
    # SPY day type
    spyd["ret"] = spyd.c / spyd.o - 1
    spyd["type"] = np.where(spyd.ret > 0.0025, "up", np.where(spyd.ret < -0.0025, "down", "flat"))
    spyd["per"] = spyd.date.map(period)
    spyd.to_parquet(f"{WORK}/days.parquet", index=False)
    X = X.sort_values(["per", "sym", "date", "k"]).reset_index(drop=True)
    F = {c: X[c].to_numpy() for c in X.columns}
    BL = L.cond_bits(F, 1); BS = L.cond_bits(F, -1)
    lol, hil = L.pack(BL); los, his = L.pack(BS)
    syms_u = np.array(sorted(X.sym.unique())); dates_u = np.array(sorted(X.date.unique()))
    for P in ["FIT", "CHECK", "T2"]:
        m = (X.per == P).to_numpy()
        np.savez(f"{WORK}/rows_{P}.npz", date=np.searchsorted(dates_u, X.date[m].to_numpy()).astype(np.int32),
                 sym=np.searchsorted(syms_u, X.sym[m].to_numpy()).astype(np.int32), k=X.k[m].to_numpy().astype(np.int16),
                 lol=lol[m], hil=hil[m], los=los[m], his=his[m], RL=X.RL[m].to_numpy(), RS=X.RS[m].to_numpy(),
                 GL=X.GL[m].to_numpy(), GS=X.GS[m].to_numpy(), XL=X.XL[m].to_numpy(), XS=X.XS[m].to_numpy(),
                 shortable=X.shortable[m].to_numpy(), etf=X.etf[m].to_numpy(), dates=dates_u, syms=syms_u)
        print(P, int(m.sum()), "rows", X.date[m].nunique(), "sessions", X.sym[m].nunique(), "symbols", flush=True)
    # bit firing rates (FIT only) for the record
    m = (X.per == "FIT").to_numpy()
    rates = {f"{L.BITS[i][0]}#{L.BITS[i][1]}": [float(BL[m, i].mean()), float(BS[m, i].mean())] for i in range(L.NBITS)}
    json.dump(rates, open(f"{WORK}/bit_rates_fit.json", "w"), indent=0)
