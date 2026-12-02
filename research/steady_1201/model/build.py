"""STEADY_1201/model build (PREREG.md). Per symbol: 5-minute bars from 1-minute RTH bars, 30 point-in-time features at
every decision bar 09:50..15:00 (5-minute bar closes, slots 3..65), and the outcome of the two pre-registered fixed
brackets (BA, BB) long and short, walked on 1-minute bars from the minute after the decision bar.
  FIT  : writes features + labels (OUT/fit.parquet).
  CHECK/T2 : loads the FROZEN models (models.pkl), writes model scores + labels only (OUT/<split>.parquet).
The locked block 2024-11-01..2025-02-28 is filtered at load (pyarrow) and asserted absent.
Usage: python build.py SPLIT OUTDIR [MODELS.pkl]. Educational only - not financial advice."""
import json
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.dataset as pads
from numba import njit

TZ = "America/New_York"
LOCK = ("2024-11-01", "2025-02-28")
HERE = Path(__file__).resolve().parent
HIST = Path("/home/user/MCF/data/cache_hist/1Min"); FRESH = Path("/home/user/MCF/data/cache_fresh/1Min")
EXTRA = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/sdata/extra.parquet")
SLOTS = np.arange(3, 66)            # 5-minute bar index; slot 3 closes 09:50, slot 65 closes 15:00
LAST_MIN = 384                      # minute 15:54 -> time-stop fill at its close (~15:55)
HOLD = 60
BRACKETS = {"BA": (1.0, 0.0, 1.5), "BB": (2.0, 0.005, 1.0)}   # (stop x ATR5, stop floor frac of price, target R)
FEATS = ["rsi2", "rsi5", "rsi14", "vwap_dist", "vwap_slope", "ema20_dist", "ema9_slope", "ema50_slope", "macd_h",
         "bb_pctb", "vol_tod", "vol3_tod", "upvol6", "range_pos", "day_range_atr", "gap", "prev_ret", "day_ret",
         "spy_day", "spy_30m", "spy_vwap", "qqq_day", "rs_day", "rs_30m", "tod", "atr5_bps", "noise_bps", "speed3",
         "speed1", "is_etf"]
ETFS = {"SPY", "QQQ", "IWM", "DIA", "XLB", "XLC", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "SMH", "GLD",
        "SLV", "TLT", "HYG", "LQD", "EEM", "EFA", "FXI", "KWEB", "ARKK", "XBI", "KRE", "XOP", "GDX", "IBIT", "USO", "VOO",
        "IVV", "VTI", "SOXX", "IEMG", "EWZ", "UNG", "XRT", "IYR", "VNQ", "XHB", "ITB", "JETS", "BITO", "MCHI", "EWJ",
        "INDA", "RSP", "XME", "GDXJ", "SHY", "IEF", "AGG", "BND", "XLRE", "TQQQ", "SQQQ"}
MKT = {}


def period(d):
    if ("2024-10-01" <= d <= "2024-10-31") or ("2025-03-01" <= d <= "2025-09-30"):
        return "FIT"
    if "2025-10-01" <= d <= "2026-11-27":
        return "CHECK"
    if "2023-01-03" <= d <= "2024-09-13":
        return "T2"
    return "none"


def no_locked(dates):
    d = pd.Series(list(dates)).astype(str)
    assert not ((d >= LOCK[0]) & (d <= LOCK[1])).any(), "locked block row found"


def load(sym, split):
    f = pads.field("__index_level_0__")
    if split == "T2":
        src, lo, hi = FRESH, "2022-10-01", "2024-09-14"
    elif split == "FIT":
        src, lo, hi = HIST, "2024-09-01", "2025-10-01"
    else:
        src, lo, hi = HIST, "2025-03-01", "2026-11-05"
    flt = (f >= pd.Timestamp(lo, tz=TZ)) & (f < pd.Timestamp(hi, tz=TZ)) & \
          ((f < pd.Timestamp(LOCK[0], tz=TZ)) | (f >= pd.Timestamp("2025-03-01", tz=TZ)))
    b = pads.dataset(str(src / f"{sym}.parquet"), format="parquet").to_table(filter=flt).to_pandas()
    if "__index_level_0__" in b.columns:
        b = b.set_index("__index_level_0__")
    b.index = pd.DatetimeIndex(b.index).tz_convert(TZ)
    if split == "CHECK" and EXTRA.exists():
        x = pd.read_parquet(EXTRA, filters=[("sym", "=", sym)]).drop(columns="sym")
        x.index = pd.DatetimeIndex(x.index).tz_convert(TZ)
        b = pd.concat([b, x[x.index >= pd.Timestamp("2026-11-05", tz=TZ)]])
    b = b[~b.index.duplicated()].sort_index()
    mm = (b.index.hour * 60 + b.index.minute).to_numpy() - 570
    b = b[(mm >= 0) & (mm < 390)]
    no_locked(np.unique(b.index.date.astype(str)))
    return b


def matrices(b):
    """day x minute matrices (missing minutes: flat at the last close, volume 0); days with < 350 minutes dropped."""
    dates = b.index.date.astype(str)
    mm = (b.index.hour * 60 + b.index.minute).to_numpy() - 570
    ud, di = np.unique(dates, return_inverse=True)
    cnt = np.bincount(di)
    keep = cnt >= 350
    M = {}
    for k in ("open", "high", "low", "close", "volume"):
        a = np.full((len(ud), 390), np.nan)
        a[di, mm] = b[k].to_numpy(float)
        M[k] = a[keep]
    ud = ud[keep]
    c = pd.DataFrame(M["close"]).T.ffill().bfill().T.to_numpy()
    first_open = pd.DataFrame(M["open"]).T.bfill().T.to_numpy()[:, :1]
    c = np.where(np.isnan(c), first_open, c)
    miss = np.isnan(M["close"])
    o = np.where(miss, c, M["open"]); h = np.where(miss, c, M["high"]); lo = np.where(miss, c, M["low"])
    v = np.where(miss, 0.0, M["volume"])
    return ud, o, h, lo, c, v


def segments(ud):
    dt = pd.to_datetime(ud)
    return np.r_[0, np.cumsum(np.diff(dt.values).astype("timedelta64[D]").astype(int) > 7)]


def rsi(c, n):
    d = np.diff(c, prepend=c[0])
    up = pd.Series(np.maximum(d, 0)).ewm(alpha=1 / n, adjust=False).mean().to_numpy()
    dn = pd.Series(np.maximum(-d, 0)).ewm(alpha=1 / n, adjust=False).mean().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        r = 100 - 100 / (1 + up / dn)
    r[dn == 0] = 100.0
    r[:n * 3] = np.nan
    return r


def ema(x, n):
    return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()


@njit(cache=True)
def walk(o, h, l, c, i0, ie, side, entry, risk, tgt_r):
    """side +1 long / -1 short from entry; stop-first when one bar touches both; gap through the stop fills at the bar
    open, gap through the target fills at the target. returns (gross R, kind 1 stop / 2 target / 0 time, exit minute)."""
    if side > 0:
        stop = entry - risk; tgt = entry + tgt_r * risk
        for i in range(i0, ie + 1):
            if o[i] <= stop:
                return (o[i] - entry) / risk, 1, i
            if l[i] <= stop:
                return -1.0, 1, i
            if h[i] >= tgt:
                return tgt_r, 2, i
    else:
        stop = entry + risk; tgt = entry - tgt_r * risk
        for i in range(i0, ie + 1):
            if o[i] >= stop:
                return (entry - o[i]) / risk, 1, i
            if h[i] >= stop:
                return -1.0, 1, i
            if l[i] <= tgt:
                return tgt_r, 2, i
    return side * (c[ie] - entry) / risk, 0, ie


@njit(cache=True)
def label_all(o, h, l, c, entry, risk, tgt_r, side):
    nd, ns = entry.shape
    R = np.full((nd, ns), np.nan); K = np.full((nd, ns), -1); X = np.full((nd, ns), -1)
    for d in range(nd):
        for j in range(ns):
            if not (risk[d, j] > 0) or not (entry[d, j] > 0):
                continue
            e0 = 5 * (3 + j + 1)
            ie = min(e0 + 59, 384)
            r, k, x = walk(o[d], h[d], l[d], c[d], e0, ie, side, entry[d, j], risk[d, j], tgt_r)
            R[d, j] = r; K[d, j] = k; X[d, j] = x
    return R, K, X


def five(o, h, l, c, v):
    nd = o.shape[0]
    O5 = o[:, ::5]; C5 = c[:, 4::5]
    H5 = h.reshape(nd, 78, 5).max(2); L5 = l.reshape(nd, 78, 5).min(2); V5 = v.reshape(nd, 78, 5).sum(2)
    return O5, H5, L5, C5, V5


def seg_features(ud, o, h, l, c, v):
    """features (nd x 78 slots) for one contiguous segment."""
    nd = len(ud)
    O5, H5, L5, C5, V5 = five(o, h, l, c, v)
    fc = C5.ravel(); fh = H5.ravel(); fl = L5.ravel(); fo = O5.ravel(); fv = V5.ravel()
    pc = np.r_[fc[0], fc[:-1]]
    tr = np.maximum(fh, pc) - np.minimum(fl, pc)
    atr5 = pd.Series(tr).rolling(14, min_periods=14).mean().to_numpy()
    F = {}
    shp = (nd, 78)
    for n in (2, 5, 14):
        F[f"rsi{n}"] = rsi(fc, n).reshape(shp)
    e9, e20, e50 = ema(fc, 9), ema(fc, 20), ema(fc, 50)
    with np.errstate(divide="ignore", invalid="ignore"):
        F["ema20_dist"] = ((fc - e20) / atr5).reshape(shp)
        F["ema9_slope"] = ((e9 - np.r_[np.full(3, np.nan), e9[:-3]]) / atr5).reshape(shp)
        F["ema50_slope"] = ((e50 - np.r_[np.full(6, np.nan), e50[:-6]]) / atr5).reshape(shp)
        macd = ema(fc, 12) - ema(fc, 26); hist = macd - ema(macd, 9); hist[:40] = np.nan
        F["macd_h"] = (hist / atr5).reshape(shp)
        s = pd.Series(fc); m = s.rolling(20).mean().to_numpy(); sd = s.rolling(20).std(ddof=0).to_numpy()
        F["bb_pctb"] = ((fc - (m - 2 * sd)) / (4 * sd)).reshape(shp)
        up = np.where(fc > fo, fv, 0.0)
        F["upvol6"] = (pd.Series(up).rolling(6).sum() / pd.Series(fv).rolling(6).sum()).to_numpy().reshape(shp)
        F["speed3"] = ((fc - np.r_[np.full(3, np.nan), fc[:-3]]) / atr5).reshape(shp)
        F["speed1"] = ((fc - fo) / atr5).reshape(shp)
    A5 = atr5.reshape(shp)
    # VWAP from the day's first minute up to each slot's last minute
    tp = (h + l + c) / 3
    cpv = np.cumsum(tp * v, 1); cv = np.cumsum(v, 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        vw = (cpv / cv)[:, 4::5]
    vw = np.where(np.isnan(vw), C5, vw)
    vw_prev = np.c_[np.full((nd, 3), np.nan), vw[:, :-3]]
    with np.errstate(divide="ignore", invalid="ignore"):
        F["vwap_dist"] = (C5 - vw) / A5
        F["vwap_slope"] = (vw - vw_prev) / A5
    # time-of-day volume norm: mean of the same slot over the prior 20 sessions (min 5)
    norm = pd.DataFrame(V5).shift(1).rolling(20, min_periods=5).mean().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        F["vol_tod"] = V5 / norm
        v3 = pd.DataFrame(V5).T.rolling(3).sum().T.to_numpy(); n3 = pd.DataFrame(norm).T.rolling(3).sum().T.to_numpy()
        F["vol3_tod"] = v3 / n3
    dh = np.maximum.accumulate(H5, 1); dl = np.minimum.accumulate(L5, 1)
    # daily
    Od, Cd, Hd, Ld = o[:, 0], c[:, -1], h.max(1), l.min(1)
    pcd = np.r_[np.nan, Cd[:-1]]; ppcd = np.r_[np.nan, np.nan, Cd[:-2]]
    trd = np.maximum(Hd, pcd) - np.minimum(Ld, pcd)
    atrd = pd.Series(trd).shift(1).rolling(14, min_periods=5).mean().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        F["range_pos"] = (C5 - dl) / (dh - dl)
        F["day_range_atr"] = (dh - dl) / atrd[:, None]
        F["gap"] = np.repeat(((Od - pcd) / atrd)[:, None], 78, 1)
        F["prev_ret"] = np.repeat(((pcd - ppcd) / atrd)[:, None], 78, 1)
        F["day_ret"] = (C5 - Od[:, None]) / atrd[:, None]
        F["atr5_bps"] = A5 / C5 * 1e4
        nb = (h - l) / c * 1e4
        cn = np.cumsum(nb, 1)
        e = np.arange(78) * 5 + 4
        prev = np.where(e - 20 >= 0, cn[:, np.maximum(e - 20, 0)], 0.0)
        F["noise_bps"] = (cn[:, e] - prev) / np.minimum(e + 1, 20)
        F["dpct"] = (C5 / Od[:, None] - 1) * 100
        r30x = (fc / np.r_[np.full(6, np.nan), fc[:-6]] - 1) * 100
        F["r30"] = r30x.reshape(shp)
    F["tod"] = np.repeat(np.arange(78, dtype=float)[None, :], nd, 0)
    return F, A5, C5


def symbol_frame(sym, split, is_etf):
    b = load(sym, split)
    if len(b) < 1000:
        return None
    ud, o, h, l, c, v = matrices(b)
    seg = segments(ud)
    out = []
    for sg in np.unique(seg):
        ix = seg == sg
        if ix.sum() < 20:  # isolated short data segments (e.g. a lone day before a gap): no warm-up, skipped
            continue
        F, A5, C5 = seg_features(ud[ix], o[ix], h[ix], l[ix], c[ix], v[ix])
        dsel = np.array([period(d) == split for d in ud[ix]])
        if not dsel.any():
            continue
        js = SLOTS
        rows = {"date": np.repeat(ud[ix][dsel], len(js)), "slot": np.tile(js, dsel.sum()).astype(np.int8)}
        for k in ("rsi2", "rsi5", "rsi14", "vwap_dist", "vwap_slope", "ema20_dist", "ema9_slope", "ema50_slope", "macd_h",
                  "bb_pctb", "vol_tod", "vol3_tod", "upvol6", "range_pos", "day_range_atr", "gap", "prev_ret", "day_ret",
                  "tod", "atr5_bps", "noise_bps", "speed3", "speed1", "dpct", "r30"):
            rows[k] = F[k][dsel][:, js].ravel().astype(np.float32)
        entry = C5[dsel][:, js]; a5 = A5[dsel][:, js]
        rows["price"] = entry.ravel().astype(np.float32); rows["atr5"] = a5.ravel().astype(np.float32)
        oo, hh, ll, cc = o[ix][dsel], h[ix][dsel], l[ix][dsel], c[ix][dsel]
        ok = (entry >= 5) & (a5 > 0)
        for bn, (mult, floor, tr) in BRACKETS.items():
            risk = np.maximum(mult * a5, floor * entry)
            risk = np.where(ok, risk, np.nan)
            rows[f"risk_{bn}"] = risk.ravel().astype(np.float32)
            for sd, sn in ((1, "L"), (-1, "S")):
                R, K, X = label_all(oo, hh, ll, cc, np.ascontiguousarray(entry), np.ascontiguousarray(risk), tr, sd)
                rows[f"g_{bn}_{sn}"] = R.ravel().astype(np.float32)
                rows[f"k_{bn}_{sn}"] = K.ravel().astype(np.int8)
                rows[f"x_{bn}_{sn}"] = X.ravel().astype(np.int16)
        out.append(pd.DataFrame(rows))
    if not out:
        return None
    df = pd.concat(out, ignore_index=True)
    df["sym"] = sym
    df["is_etf"] = np.float32(is_etf)
    no_locked(df.date.unique())
    return df


def add_market(df):
    m = MKT["SPY"].set_index(["date", "slot"]); q = MKT["QQQ"].set_index(["date", "slot"])
    key = pd.MultiIndex.from_arrays([df.date, df.slot])
    df["spy_day"] = m.dpct.reindex(key).to_numpy(np.float32)
    df["spy_30m"] = m.r30.reindex(key).to_numpy(np.float32)
    df["spy_vwap"] = m.vwap_dist.reindex(key).to_numpy(np.float32)
    df["qqq_day"] = q.dpct.reindex(key).to_numpy(np.float32)
    df["rs_day"] = (df.dpct - df.spy_day).astype(np.float32)
    df["rs_30m"] = (df.r30 - df.spy_30m).astype(np.float32)
    return df


MODELS = None


def job(args):
    sym, split, is_etf = args
    try:
        df = symbol_frame(sym, split, is_etf)
    except Exception as e:  # report and skip
        print("ERR", sym, repr(e), flush=True)
        return None
    if df is None:
        return None
    df = add_market(df)
    if MODELS is not None:
        X = df[FEATS].to_numpy(np.float32)
        keepc = ["date", "slot", "sym", "price", "atr5", "is_etf", "spy_day", "tod"] + \
                [c for c in df.columns if c[:2] in ("g_", "k_", "x_") or c.startswith("risk_")]
        o = df[keepc].copy()
        for name, mdl in MODELS["models"].items():
            o["s_" + name] = mdl.score(X).astype(np.float32)
        return o
    return df


if __name__ == "__main__":
    split, outdir = sys.argv[1], Path(sys.argv[2])
    outdir.mkdir(parents=True, exist_ok=True)
    U = json.load(open(HERE / "universe.json"))
    if len(sys.argv) > 3 and sys.argv[3] != "-":
        sys.path.insert(0, str(HERE))
        MODELS = pickle.load(open(sys.argv[3], "rb"))
    for s in ("SPY", "QQQ"):
        d = symbol_frame(s, split, 1.0)
        MKT[s] = d[["date", "slot", "dpct", "r30", "vwap_dist"]]
    jobs = [(s, split, float(s in ETFS)) for s in U["symbols"]]
    if len(sys.argv) > 4:
        jobs = jobs[: int(sys.argv[4])]
    parts = []
    with Pool(4) as p:
        for i, r in enumerate(p.imap_unordered(job, jobs)):
            if r is not None:
                parts.append(r)
            if i % 20 == 0:
                print(i, flush=True)
    df = pd.concat(parts, ignore_index=True)
    df["sym"] = df.sym.astype("category")
    no_locked(df.date.unique())
    df.to_parquet(outdir / f"{split.lower()}.parquet", compression="zstd")
    print(split, df.shape, df.date.min(), df.date.max(), df.date.nunique(), "days", df.sym.nunique(), "symbols")
