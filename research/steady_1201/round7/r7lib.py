"""STEADY_1201 ROUND 7 indicator library: ~58 point-in-time indicators on one continuous OHLCV series (any timeframe).
Every value at index i uses bars <= i only (rolling / ewm / recursive loops over the past). Scale-free: prices are
expressed in ATR units or %, oscillators in their native range. Implemented here (numpy / pandas / numba) rather than
pandas-ta so that the definitions are fixed in this file and fast on 190k-bar series.
Educational only - not financial advice."""
import numpy as np
import pandas as pd
from numba import njit


def _s(x):
    return pd.Series(np.asarray(x, float))


def ema(x, n):
    return _s(x).ewm(span=n, adjust=False).mean().to_numpy().copy()


def wilder(x, n):
    return _s(x).ewm(alpha=1.0 / n, adjust=False).mean().to_numpy().copy()


def sma(x, n, mp=None):
    return _s(x).rolling(n, min_periods=mp or n).mean().to_numpy()


def rstd(x, n):
    return _s(x).rolling(n, min_periods=n).std(ddof=0).to_numpy()


def rmax(x, n):
    return _s(x).rolling(n, min_periods=n).max().to_numpy()


def rmin(x, n):
    return _s(x).rolling(n, min_periods=n).min().to_numpy()


def rsum(x, n):
    return _s(x).rolling(n, min_periods=n).sum().to_numpy()


def shift(x, k):
    y = np.full(len(x), np.nan)
    if k < len(x):
        y[k:] = x[:-k]
    return y


def rsi(c, n):
    d = np.diff(c, prepend=c[0])
    up = wilder(np.maximum(d, 0), n); dn = wilder(np.maximum(-d, 0), n)
    with np.errstate(divide="ignore", invalid="ignore"):
        r = 100 - 100 / (1 + up / dn)
    r[(dn == 0) & (up > 0)] = 100.0
    r[(dn == 0) & (up == 0)] = 50.0
    return r


@njit(cache=True)
def _psar(h, l, af0=0.02, afm=0.2):
    n = len(h); out = np.full(n, np.nan); d = np.zeros(n)
    if n < 3:
        return out, d
    up = True; sar = l[0]; ep = h[0]; af = af0
    for i in range(1, n):
        sar = sar + af * (ep - sar)
        if up:
            sar = min(sar, l[i - 1], l[i - 2] if i >= 2 else l[i - 1])
            if l[i] < sar:
                up = False; sar = ep; ep = l[i]; af = af0
            elif h[i] > ep:
                ep = h[i]; af = min(af + af0, afm)
        else:
            sar = max(sar, h[i - 1], h[i - 2] if i >= 2 else h[i - 1])
            if h[i] > sar:
                up = True; sar = ep; ep = h[i]; af = af0
            elif l[i] < ep:
                ep = l[i]; af = min(af + af0, afm)
        out[i] = sar; d[i] = 1.0 if up else -1.0
    return out, d


@njit(cache=True)
def _supertrend(h, l, c, atr, m):
    n = len(c); d = np.zeros(n); fu = np.nan; fl = np.nan; up = True
    for i in range(n):
        if not (atr[i] == atr[i]):
            continue
        mid = (h[i] + l[i]) / 2
        bu = mid + m * atr[i]; bl = mid - m * atr[i]
        if fu != fu:
            fu, fl = bu, bl
        else:
            fu = bu if (bu < fu or c[i - 1] > fu) else fu
            fl = bl if (bl > fl or c[i - 1] < fl) else fl
        if up and c[i] < fl:
            up = False
        elif (not up) and c[i] > fu:
            up = True
        d[i] = 1.0 if up else -1.0
    return d


@njit(cache=True)
def _kama(c, n, fast, slow):
    out = np.full(len(c), np.nan)
    fs = 2.0 / (fast + 1); ss = 2.0 / (slow + 1)
    for i in range(len(c)):
        if i < n:
            out[i] = c[i]
            continue
        ch = abs(c[i] - c[i - n]); vol = 0.0
        for j in range(i - n + 1, i + 1):
            vol += abs(c[j] - c[j - 1])
        er = ch / vol if vol > 0 else 0.0
        sc = (er * (fs - ss) + ss) ** 2
        out[i] = out[i - 1] + sc * (c[i] - out[i - 1])
    return out


def linreg(c, n):
    """rolling OLS slope (per bar) and R^2 of close on time over n bars."""
    x = np.arange(n, dtype=float); xm = x.mean(); sxx = ((x - xm) ** 2).sum()
    s = _s(c)
    # slope = cov(x, c)/var(x) via rolling sums of c and i*c
    idx = np.arange(len(c), dtype=float)
    sc = s.rolling(n).sum().to_numpy(); sic = _s(idx * c).rolling(n).sum().to_numpy()
    # sum over window of (i - i0 - xm) * c = sic - (i0 + xm) * sc, i0 = i - n + 1
    i0 = idx - n + 1
    cov = sic - (i0 + xm) * sc
    slope = cov / sxx
    var_c = s.rolling(n).var(ddof=0).to_numpy() * n
    with np.errstate(divide="ignore", invalid="ignore"):
        r2 = np.clip(cov ** 2 / (sxx * var_c), 0, 1)
    return slope, r2


def indicators(o, h, l, c, v):
    """dict name -> array over the series."""
    o, h, l, c, v = (np.asarray(a, float) for a in (o, h, l, c, v))
    F = {}
    pc = shift(c, 1); pc[0] = c[0]
    tr = np.maximum(h, pc) - np.minimum(l, pc)
    atr = wilder(tr, 14).copy()
    atr[:14] = np.nan
    a = np.where(atr > 0, atr, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        F["rsi2"] = rsi(c, 2); F["rsi7"] = rsi(c, 7); r14 = rsi(c, 14); F["rsi14"] = r14
        F["rsi14_sl3"] = r14 - shift(r14, 3)
        ll14, hh14 = rmin(l, 14), rmax(h, 14)
        k = 100 * (c - ll14) / (hh14 - ll14)
        F["stoch_k"] = k; F["stoch_kd"] = k - sma(k, 3)
        rl, rh = rmin(r14, 14), rmax(r14, 14)
        F["stochrsi"] = (r14 - rl) / (rh - rl)
        e12, e26 = ema(c, 12), ema(c, 26)
        macd = e12 - e26; sig = ema(macd, 9)
        F["macd_h"] = (macd - sig) / a; F["macd"] = macd / a; F["ppo"] = macd / e26 * 100
        F["macd_h_sl"] = F["macd_h"] - shift(F["macd_h"], 1)
        up = h - shift(h, 1); dn = shift(l, 1) - l
        pdm = np.where((up > dn) & (up > 0), up, 0.0); ndm = np.where((dn > up) & (dn > 0), dn, 0.0)
        atrw = wilder(tr, 14)
        pdi = 100 * wilder(pdm, 14) / atrw; ndi = 100 * wilder(ndm, 14) / atrw
        dx = 100 * np.abs(pdi - ndi) / (pdi + ndi)
        F["adx"] = wilder(np.nan_to_num(dx), 14); F["di_diff"] = pdi - ndi
        n = 25
        hi_age = _s(h).rolling(n + 1).apply(np.argmax, raw=True).to_numpy()
        lo_age = _s(l).rolling(n + 1).apply(np.argmin, raw=True).to_numpy()
        F["aroon"] = 100 * (hi_age - lo_age) / n
        tp = (h + l + c) / 3
        md = _s(tp).rolling(20).apply(lambda x: np.abs(x - x.mean()).mean(), raw=True).to_numpy()
        F["cci"] = (tp - sma(tp, 20)) / (0.015 * md)
        F["willr"] = -100 * (hh14 - c) / (hh14 - ll14)
        rmf = tp * v; tpd = np.diff(tp, prepend=tp[0])
        pmf = rsum(np.where(tpd > 0, rmf, 0.0), 14); nmf = rsum(np.where(tpd < 0, rmf, 0.0), 14)
        F["mfi"] = 100 * pmf / (pmf + nmf)
        obv = np.cumsum(np.sign(np.diff(c, prepend=c[0])) * v)
        F["obv_z"] = (obv - sma(obv, 20)) / rstd(obv, 20)
        clv = np.where(h > l, ((c - l) - (h - c)) / (h - l), 0.0)
        F["cmf"] = rsum(clv * v, 20) / rsum(v, 20)
        ad = np.cumsum(clv * v)
        F["ad_sl"] = (ad - shift(ad, 10)) / rsum(v, 10)
        e20 = ema(c, 20)
        F["kelt_pos"] = (c - e20) / (2 * a)
        F["donch20"] = (c - rmin(l, 20)) / (rmax(h, 20) - rmin(l, 20))
        F["donch55"] = (c - rmin(l, 55)) / (rmax(h, 55) - rmin(l, 55))
        m20, s20 = sma(c, 20), rstd(c, 20)
        F["bb_pctb"] = (c - (m20 - 2 * s20)) / (4 * s20)
        bbw = 4 * s20 / m20
        F["bb_wrel"] = bbw / sma(bbw, 100, 50)
        tk = (rmax(h, 9) + rmin(l, 9)) / 2; kj = (rmax(h, 26) + rmin(l, 26)) / 2
        sa = shift((tk + kj) / 2, 26); sb = shift((rmax(h, 52) + rmin(l, 52)) / 2, 26)
        F["ichi_tk"] = (tk - kj) / a; F["ichi_kj"] = (c - kj) / a
        F["ichi_cloud"] = (c - (sa + sb) / 2) / a
        F["supertrend"] = _supertrend(h, l, c, atr, 3.0)
        ps, pd_ = _psar(h, l)
        F["psar"] = (c - ps) / a; F["psar_dir"] = pd_
        km = _kama(c, 10, 2, 30)
        F["kama_dist"] = (c - km) / a; F["kama_sl"] = (km - shift(km, 5)) / a
        t1 = ema(ema(ema(c, 15), 15), 15)
        F["trix"] = (t1 / shift(t1, 1) - 1) * 1e4
        vp = rsum(np.abs(h - shift(l, 1)), 14); vm = rsum(np.abs(l - shift(h, 1)), 14); trs = rsum(tr, 14)
        F["vortex"] = (vp - vm) / trs
        bp = c - np.minimum(l, pc)
        av7 = rsum(bp, 7) / rsum(tr, 7); av14 = rsum(bp, 14) / rsum(tr, 14); av28 = rsum(bp, 28) / rsum(tr, 28)
        F["uo"] = 100 * (4 * av7 + 2 * av14 + av28) / 7
        e13 = ema(c, 13)
        F["elder_bull"] = (h - e13) / a; F["elder_bear"] = (l - e13) / a
        F["chop"] = 100 * np.log10(rsum(tr, 14) / (rmax(h, 14) - rmin(l, 14))) / np.log10(14)
        r1 = np.diff(np.log(c), prepend=np.log(c[0]))
        r8 = np.log(c) - np.log(shift(c, 8))
        F["hurst"] = 0.5 + np.log(rstd(r8, 64) / (rstd(r1, 64) * np.sqrt(8))) / np.log(8)
        upf = sma((r1 > 0).astype(float), 20)
        p = np.clip(upf, 1e-6, 1 - 1e-6)
        F["entropy"] = -(p * np.log2(p) + (1 - p) * np.log2(1 - p))
        F["upfrac"] = upf
        F["z20"] = (c - m20) / s20
        lv = np.log1p(v)
        F["vz20"] = (lv - sma(lv, 20)) / rstd(lv, 20)
        F["vrel"] = v / sma(v, 20)
        F["ret1"] = (c - pc) / a; F["ret5"] = (c - shift(c, 5)) / a; F["ret20"] = (c - shift(c, 20)) / a
        F["ema9_21"] = (ema(c, 9) - ema(c, 21)) / a
        F["sma50"] = (c - sma(c, 50)) / a
        F["atr_rel"] = atr / sma(tr, 100, 50)
        F["atr_pct"] = atr / c * 100
        F["skew30"] = _s(r1).rolling(30).skew().to_numpy()
        F["kurt30"] = _s(r1).rolling(30).kurt().to_numpy()
        F["ac1"] = _s(r1).rolling(30).corr(_s(shift(r1, 1))).to_numpy()
        sl, r2 = linreg(c, 20)
        F["lr_slope"] = sl / a; F["lr_r2"] = r2
        dd = np.diff(c, prepend=c[0])
        su = rsum(np.maximum(dd, 0), 14); sd_ = rsum(np.maximum(-dd, 0), 14)
        F["cmo"] = 100 * (su - sd_) / (su + sd_)
        F["roc10"] = (c / shift(c, 10) - 1) * 100
        F["dpo"] = (c - shift(sma(c, 20), 11)) / a
        mp = (h + l) / 2
        F["ao"] = (sma(mp, 5) - sma(mp, 34)) / a
        hh, lw = rmax(mp, 10), rmin(mp, 10)
        x = np.clip(2 * ((mp - lw) / (hh - lw) - 0.5), -0.999, 0.999)
        x = ema(np.nan_to_num(x), 5)
        x = np.clip(x, -0.999, 0.999)
        F["fisher"] = 0.5 * np.log((1 + x) / (1 - x))
        F["clv"] = clv
        F["body"] = (c - o) / a
    for kk in F:
        F[kk] = np.where(np.isfinite(F[kk]), F[kk], np.nan)
    return F


NAMES = list(indicators(*(np.random.default_rng(0).random((5, 300)) + 10)).keys())
