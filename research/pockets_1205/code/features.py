"""Entry-time condition features from 1-min bars (bars strictly BEFORE the entry minute; no lookahead). Vectorized.
Locked block 2024-11-01..2025-02-28 filtered at load. Educational only - not financial advice."""
import json, os
import numpy as np, pandas as pd
SECT = json.load(open("/home/user/MCF/research/steady_1201/round4/out/sectormap.json"))["map"]
ETFS = ["XLK","XLY","XLC","XLV","XLF","XLP","XLE","XLI","XLB","XLU","XLRE"]
NM = 390

def _ds(ix):
    return ix.tz_localize(None).values.astype("datetime64[D]").astype(str)

def load(sym, dirs, lo=None, hi=None):
    fr = []
    for d in dirs:
        p = os.path.join(d, f"{sym}.parquet")
        if os.path.exists(p):
            x = pd.read_parquet(p, columns=["open","high","low","close","volume"])
            x.index = pd.DatetimeIndex(x.index).tz_convert("America/New_York")
            fr.append(x)
    if not fr: return None
    x = pd.concat(fr); x = x[~x.index.duplicated(keep="last")].sort_index()
    ds = _ds(x.index)
    keep = ~((ds >= "2024-11-01") & (ds <= "2025-02-28"))
    if lo: keep &= ds >= lo
    if hi: keep &= ds <= hi
    k = (x.index.hour * 60 + x.index.minute - 570).to_numpy()
    keep &= (k >= 0) & (k < NM)
    return x[keep]

def _ffill(a):
    m = np.isnan(a); idx = np.where(~m, np.arange(a.shape[1]), 0); np.maximum.accumulate(idx, axis=1, out=idx)
    out = a[np.arange(a.shape[0])[:, None], idx]; return out

def mats(x):
    ds = _ds(x.index); k = (x.index.hour * 60 + x.index.minute - 570).to_numpy()
    days, di = np.unique(ds, return_inverse=True)
    M = {"days": days}
    for c in ("open", "high", "low", "close", "volume"):
        a = np.full((len(days), NM), np.nan); a[di, k] = x[c].to_numpy(float); M[c] = a
    v = np.nan_to_num(M["volume"]); M["cumv"] = np.cumsum(v, 1)
    tp = (M["high"] + M["low"] + M["close"]) / 3
    M["cumpv"] = np.cumsum(np.nan_to_num(tp) * v, 1)
    M["cl"] = _ffill(M["close"])
    first = np.argmax(~np.isnan(M["open"]), 1); M["dopen"] = M["open"][np.arange(len(days)), first]
    last = NM - 1 - np.argmax(~np.isnan(M["close"][:, ::-1]), 1); dclose = M["close"][np.arange(len(days)), last]
    with np.errstate(all="ignore"):
        h = np.nan_to_num(M["high"], nan=-np.inf); l = np.nan_to_num(M["low"], nan=np.inf)
        rh = np.maximum.accumulate(h, 1); rl = np.minimum.accumulate(l, 1)
        J = np.broadcast_to(np.arange(NM), h.shape)
        M["ihod"] = np.maximum.accumulate(np.where(h >= rh, J, 0), 1); M["ilod"] = np.maximum.accumulate(np.where(l <= rl, J, 0), 1)
        M["rh"] = rh; M["rl"] = rl
        dh = rh[:, -1]; dl = rl[:, -1]
        pc = np.r_[np.nan, dclose[:-1]]
        tr = np.fmax(dh - dl, np.fmax(abs(dh - pc), abs(dl - pc)))
    dd = pd.to_datetime(pd.Series(days)); gap = dd.diff().dt.days.to_numpy()
    pc = np.where(gap > 5, np.nan, pc)
    M["pc"] = pc
    M["atr"] = pd.Series(tr).rolling(14, min_periods=5).mean().shift(1).to_numpy()
    cs = np.cumsum(np.vstack([np.zeros(NM), M["cumv"]]), 0)  # rows: sum of first i days
    i = np.arange(len(days)); lo = np.maximum(i - 10, 0); cnt = i - lo
    with np.errstate(all="ignore"):
        M["avgcv"] = (cs[i] - cs[lo]) / cnt[:, None]
    M["avgcv"][cnt < 5] = np.nan
    return M

def ret_vec(M, d, k):
    i = np.searchsorted(M["days"], d); ok = (i < len(M["days"])) & (k >= 1)
    i = np.minimum(i, len(M["days"]) - 1); ok &= M["days"][i] == d
    kk = np.clip(k - 1, 0, NM - 1)
    c = M["cl"][i, kk]; r = c / M["dopen"][i] - 1
    c30 = M["cl"][i, np.clip(k - 31, 0, NM - 1)]; r30 = np.where(k > 30, c / c30 - 1, np.nan)
    return np.where(ok, r, np.nan), np.where(ok, r30, np.nan)

COLS = ["gap","atrp","rvol","vwapd","mhod","mlod","dayret","spyret","spy30","secret","rng_pos","stockcov"]

def features(tr, dirs, lo=None, hi=None):
    """tr: DataFrame symbol, date, k (entry minute index from 09:30). Returns features aligned to tr.index."""
    out = pd.DataFrame(np.nan, index=tr.index, columns=COLS)
    ref = {}
    for e in ["SPY"] + ETFS:
        x = load(e, dirs, lo, hi); ref[e] = mats(x) if x is not None and len(x) else None
    d_all = tr.date.astype(str).to_numpy(); k_all = np.minimum(tr.k.to_numpy(int), NM)
    if ref["SPY"] is not None:
        a, b = ret_vec(ref["SPY"], d_all, k_all); out["spyret"] = a; out["spy30"] = b
    sec = tr.symbol.map(SECT)
    for e in ETFS:
        m = (sec == e).to_numpy()
        if m.any() and ref[e] is not None:
            out.loc[m, "secret"] = ret_vec(ref[e], d_all[m], k_all[m])[0]
    pos = pd.Series(np.arange(len(tr)), index=tr.index)
    for sym, g in tr.groupby("symbol"):
        x = load(sym, dirs, lo, hi)
        if x is None or not len(x): continue
        M = mats(x); p = pos[g.index].to_numpy()
        d = d_all[p]; k = k_all[p]
        i = np.searchsorted(M["days"], d); ok = (i < len(M["days"])) & (k >= 1)
        i = np.minimum(i, len(M["days"]) - 1); ok &= M["days"][i] == d
        kk = np.clip(k - 1, 0, NM - 1)
        with np.errstate(all="ignore"):
            c = M["cl"][i, kk]; o = M["dopen"][i]
            cv = M["cumv"][i, kk]
            res = {
              "stockcov": np.ones(len(i)),
              "gap": o / M["pc"][i] - 1, "atrp": M["atr"][i] / M["pc"][i],
              "rvol": cv / M["avgcv"][i, kk],
              "vwapd": np.where(cv > 0, c / (M["cumpv"][i, kk] / cv) - 1, np.nan),
              "mhod": kk - M["ihod"][i, kk], "mlod": kk - M["ilod"][i, kk],
              "rng_pos": np.where(M["rh"][i, kk] > M["rl"][i, kk], (c - M["rl"][i, kk]) / (M["rh"][i, kk] - M["rl"][i, kk]), 0.5),
              "dayret": c / o - 1}
        idx = g.index[ok]
        for kname, v in res.items():
            out.loc[idx, kname] = v[ok]
    return out
