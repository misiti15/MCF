"""BLR-1222 signal pass: per symbol, the restored 1-minute cache (data/cache_hist/1Min) -> continuous RTH 5-minute bars
(mcf.data.bars.resample, the same bars build_frames.py feeds to the lab frames) -> the pre-registered entry rules of
PREREG.md section 3 -> one row per (symbol, date, tod, code) where a rule fires. Causal: every value at a bar uses only
that bar and earlier bars (daily items from prior sessions only). tod = bar END time HHMM, as in the lab frames.
VWAP, volumeRatio and daily ATR use the heat_frame definitions (mcf/research/heat.py).
Rules that need cross-sectional data (I30) are built in score.py. Educational only - not financial advice.
    python features.py OUTDIR [--workers 3]
"""
from __future__ import annotations

import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

ROOT = Path("/home/user/MCF")
sys.path.insert(0, str(ROOT))
from mcf.data.bars import resample  # noqa: E402
from mcf.data.store import BarStore  # noqa: E402

LOCK = ("2024-11-01", "2025-02-28")
ETFS = {"SPY", "QQQ", "IWM", "DIA"}
OR = pd.read_parquet(ROOT / "research/backlog_rerun_1222/data/opening_range.parquet")


# ------------------------------------------------------------------ continuous indicators (numba)
@njit(cache=True)
def psar(h, l, af0=0.02, afmax=0.2):
    n = len(h)
    trend = np.zeros(n, np.int8)
    if n < 3:
        return trend
    up = True
    sar = l[0]
    ep = h[0]
    af = af0
    trend[0] = 1
    for i in range(1, n):
        sar = sar + af * (ep - sar)
        if up:
            sar = min(sar, l[i - 1], l[i - 2] if i >= 2 else l[i - 1])
            if l[i] < sar:
                up = False
                sar = ep
                ep = l[i]
                af = af0
            elif h[i] > ep:
                ep = h[i]
                af = min(af + af0, afmax)
        else:
            sar = max(sar, h[i - 1], h[i - 2] if i >= 2 else h[i - 1])
            if h[i] > sar:
                up = True
                sar = ep
                ep = h[i]
                af = af0
            elif l[i] < ep:
                ep = l[i]
                af = min(af + af0, afmax)
        trend[i] = 1 if up else -1
    return trend


@njit(cache=True)
def supertrend(h, l, c, n=10, mult=3.0):
    m = len(c)
    tr = np.empty(m)
    tr[0] = h[0] - l[0]
    for i in range(1, m):
        tr[i] = max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
    atr = np.full(m, np.nan)
    s = 0.0
    for i in range(m):
        s += tr[i]
        if i >= n:
            s -= tr[i - n]
        if i >= n - 1:
            atr[i] = s / n
    trend = np.zeros(m, np.int8)
    fu = np.nan
    fl = np.nan
    t = 1
    for i in range(m):
        if np.isnan(atr[i]):
            continue
        mid = (h[i] + l[i]) / 2
        bu = mid + mult * atr[i]
        bl = mid - mult * atr[i]
        if np.isnan(fu):
            fu, fl = bu, bl
        else:
            fu = bu if (bu < fu or c[i - 1] > fu) else fu
            fl = bl if (bl > fl or c[i - 1] < fl) else fl
        if t == 1 and c[i] < fl:
            t = -1
        elif t == -1 and c[i] > fu:
            t = 1
        trend[i] = t
    return trend


@njit(cache=True)
def heikin(o, h, l, c):
    n = len(c)
    hc = (o + h + l + c) / 4
    ho = np.empty(n)
    ho[0] = (o[0] + c[0]) / 2
    for i in range(1, n):
        ho[i] = (ho[i - 1] + hc[i - 1]) / 2
    return ho, hc


# ------------------------------------------------------------------ per-day state machines (numba)
@njit(cache=True)
def day_rules(o, h, l, c, v, vw, vr, atr, k, starts, orh15, orl15, orh20, orl20, out):
    """Pattern rules on bars inside each day. starts = index of each day's first bar (plus len). k = bar number in
    day (0 = 09:30-09:35). out[:, col] = 1 where a rule fires (codes in COLS order of the caller)."""
    nd = len(starts) - 1
    for d in range(nd):
        a, b = starts[d], starts[d + 1]
        # running state
        hod = -1e18
        lod = 1e18
        armL = np.zeros(2, np.bool_)
        armS = np.zeros(2, np.bool_)
        doneL = np.zeros(2, np.bool_)
        doneS = np.zeros(2, np.bool_)
        # I18 reclaim state per n (3, 6) and side
        cntB = 0
        minB = 0.0
        cntA = 0
        maxA = 0.0
        recL = np.zeros(2, np.bool_)
        recS = np.zeros(2, np.bool_)
        rng_sum = 0.0
        rx1 = False
        for j in range(a, b):
            at = atr[j]
            hod_prev, lod_prev = hod, lod
            jj = j - a
            ok = at > 0 and not np.isnan(at) and not np.isnan(vw[j])
            vd = (c[j] - vw[j]) / vw[j] * 100 if ok else np.nan
            if ok and jj >= 1:
                # I03 first pullback (k = 1%, 2%): arm on an earlier close beyond k, first touch decides the day
                for q in range(2):
                    kk = 1.0 if q == 0 else 2.0
                    if armL[q] and not doneL[q] and abs(vd) <= 0.1:
                        doneL[q] = True
                        if vr[j] < 1:
                            out[j, 0 + q] = 1
                    if armS[q] and not doneS[q] and abs(vd) <= 0.1:
                        doneS[q] = True
                        if vr[j] < 1:
                            out[j, 2 + q] = 1
                # I09 VCP (v 1.5 / 2.0)
                if jj >= 4:
                    mr = rng_sum / jj
                    p3 = ((h[j - 1] - l[j - 1]) + (h[j - 2] - l[j - 2]) + (h[j - 3] - l[j - 3])) / 3
                    if p3 < 0.5 * mr and vr[j - 1] < 1:
                        if c[j] > o[a] and hod_prev - c[j - 1] <= 0.05 * at and h[j] > hod_prev:
                            if vr[j] >= 1.5:
                                out[j, 4] = 1
                            if vr[j] >= 2.0:
                                out[j, 5] = 1
                        if c[j] < o[a] and c[j - 1] - lod_prev <= 0.05 * at and l[j] < lod_prev:
                            if vr[j] >= 1.5:
                                out[j, 6] = 1
                            if vr[j] >= 2.0:
                                out[j, 7] = 1
                # I17 failed ORB (k 15 / 20): a close beyond OR within the last 3 bars, this bar back inside
                for q in range(2):
                    oh = orh15 if q == 0 else orh20
                    ol = orl15 if q == 0 else orl20
                    if not np.isnan(oh[d]):
                        brk_u = False
                        brk_d = False
                        for m in range(max(a, j - 3), j):
                            if c[m] > oh[d] and h[m] >= oh[d] + 0.1 * at:
                                brk_u = True
                            if c[m] < ol[d] and l[m] <= ol[d] - 0.1 * at:
                                brk_d = True
                        if brk_u and c[j] < oh[d]:
                            out[j, 8 + q] = 1          # short
                        if brk_d and c[j] > ol[d]:
                            out[j, 10 + q] = 1         # long
                # I18 VWAP reclaim-hold (n 3 / 6)
                for q in range(2):
                    nn = 3 if q == 0 else 6
                    if recL[q]:
                        if l[j] <= vw[j] + 0.05 * at:
                            if c[j] > vw[j]:
                                out[j, 12 + q] = 1
                            recL[q] = False
                    if recS[q]:
                        if h[j] >= vw[j] - 0.05 * at:
                            if c[j] < vw[j]:
                                out[j, 14 + q] = 1
                            recS[q] = False
                    if c[j] > vw[j] and vr[j] >= 1 and cntB >= nn and minB >= -0.75:
                        recL[q] = True
                    if c[j] < vw[j] and vr[j] >= 1 and cntA >= nn and maxA <= 0.75:
                        recS[q] = True
                # I19 flag with pole (p 0.5 / 1.0)
                for f in range(2, 7):
                    p = j - f - 1                       # pole end; flag = p+1 .. j-1
                    if p - 1 < a:
                        break
                    fh = -1e18
                    fl = 1e18
                    fv = 0.0
                    for m in range(p + 1, j):
                        fh = max(fh, h[m])
                        fl = min(fl, l[m])
                        fv += v[m]
                    fv /= (j - p - 1)
                    for mlen in range(1, 4):
                        s = p - mlen
                        if s < a:
                            break
                        pv = 0.0
                        pr = 0.0
                        for m in range(s + 1, p + 1):
                            pv += v[m]
                            pr += vr[m]
                        pv /= mlen
                        pr /= mlen
                        if pr < 1.5 or fv >= pv:
                            continue
                        up = c[p] - c[s]
                        if up > 0 and c[j] > fh and fl >= c[p] - 0.5 * up:
                            if up >= 0.5 * at:
                                out[j, 16] = 1
                            if up >= 1.0 * at:
                                out[j, 17] = 1
                        dn = c[s] - c[p]
                        if dn > 0 and c[j] < fl and fh <= c[p] + 0.5 * dn:
                            if dn >= 0.5 * at:
                                out[j, 18] = 1
                            if dn >= 1.0 * at:
                                out[j, 19] = 1
                # I20 ABCD (a 0.75 / 1.0), long and mirror
                if jj >= 3:
                    ia = a
                    for m in range(a, j):
                        if l[m] < l[ia]:
                            ia = m
                    ib = -1
                    for m in range(ia + 1, j):
                        if ib < 0 or h[m] > h[ib]:
                            ib = m
                    if ib > 0 and ib < j - 1:
                        ic = ib + 1
                        for m in range(ib + 1, j):
                            if l[m] < l[ic]:
                                ic = m
                        ab = h[ib] - l[ia]
                        if ab > 0:
                            rt = (h[ib] - l[ic]) / ab
                            v1 = 0.0
                            for m in range(ia, ib + 1):
                                v1 += v[m]
                            v1 /= (ib - ia + 1)
                            v2 = 0.0
                            for m in range(ib + 1, ic + 1):
                                v2 += v[m]
                            v2 /= (ic - ib)
                            if 0.382 <= rt <= 0.786 and v2 < v1 and c[j] > h[ib]:
                                if ab >= 0.75 * at:
                                    out[j, 20] = 1
                                if ab >= 1.0 * at:
                                    out[j, 21] = 1
                    ia = a
                    for m in range(a, j):
                        if h[m] > h[ia]:
                            ia = m
                    ib = -1
                    for m in range(ia + 1, j):
                        if ib < 0 or l[m] < l[ib]:
                            ib = m
                    if ib > 0 and ib < j - 1:
                        ic = ib + 1
                        for m in range(ib + 1, j):
                            if h[m] > h[ic]:
                                ic = m
                        ab = h[ia] - l[ib]
                        if ab > 0:
                            rt = (h[ic] - l[ib]) / ab
                            v1 = 0.0
                            for m in range(ia, ib + 1):
                                v1 += v[m]
                            v1 /= (ib - ia + 1)
                            v2 = 0.0
                            for m in range(ib + 1, ic + 1):
                                v2 += v[m]
                            v2 /= (ic - ib)
                            if 0.382 <= rt <= 0.786 and v2 < v1 and c[j] < l[ib]:
                                if ab >= 0.75 * at:
                                    out[j, 22] = 1
                                if ab >= 1.0 * at:
                                    out[j, 23] = 1
                # I22 FVG retrace (formed in the last 12 bars; the first retrace decides that gap)
                for m in range(max(a + 2, j - 12), j):
                    if m - 21 < 0:
                        continue
                    mr = 0.0
                    for u in range(m - 21, m - 1):
                        mr += h[u] - l[u]
                    mr /= 20
                    if (h[m - 1] - l[m - 1]) < 1.5 * mr:
                        continue
                    if l[m] > h[m - 2]:                     # bullish gap
                        bot, mid = h[m - 2], (h[m - 2] + l[m]) / 2
                        first = True
                        for u in range(m + 1, j):
                            if l[u] <= mid:
                                first = False
                                break
                        if first and l[j] <= mid and c[j] > bot:
                            out[j, 24] = 1
                    if h[m] < l[m - 2]:                     # bearish gap
                        top, mid = l[m - 2], (l[m - 2] + h[m]) / 2
                        first = True
                        for u in range(m + 1, j):
                            if h[u] >= mid:
                                first = False
                                break
                        if first and h[j] >= mid and c[j] < top:
                            out[j, 25] = 1
                # I23 sweep of the prior 12-bar high / low (OR20 version in pandas)
                if jj >= 12:
                    mh = -1e18
                    ml = 1e18
                    for u in range(j - 12, j):
                        mh = max(mh, h[u])
                        ml = min(ml, l[u])
                    if h[j] >= mh + 0.05 * at and c[j] < mh:
                        out[j, 26] = 1
                    if l[j] <= ml - 0.05 * at and c[j] > ml:
                        out[j, 27] = 1
                # I24 W bottom / M top at VWAP
                for kk2 in range(max(a, j - 12), j):
                    for ii in range(max(a, kk2 - 12), kk2 - 2):
                        if np.isnan(vw[ii]) or np.isnan(vw[kk2]):
                            continue
                        hm = -1e18
                        lm = 1e18
                        for u in range(ii, kk2 + 1):
                            hm = max(hm, h[u])
                            lm = min(lm, l[u])
                        if abs(l[ii] - l[kk2]) <= 0.1 * at and abs(l[ii] - vw[ii]) <= 0.15 * at and \
                                abs(l[kk2] - vw[kk2]) <= 0.15 * at and c[j] > hm and c[j] > vw[j]:
                            out[j, 28] = 1
                        if abs(h[ii] - h[kk2]) <= 0.1 * at and abs(h[ii] - vw[ii]) <= 0.15 * at and \
                                abs(h[kk2] - vw[kk2]) <= 0.15 * at and c[j] < lm and c[j] < vw[j]:
                            out[j, 29] = 1
                # I29 RANGEX2: after the RANGEX1 trigger (10:00-13:00) the first pullback, still above the open
                if rx1 and c[j] > o[a] and (l[j] <= vw[j] or c[j] <= max(hod_prev, h[j]) - 0.5 * at):
                    out[j, 30] = 1
                    rx1 = False
            # update states AFTER the bar's decisions (state uses closes up to this bar for the next bar)
            if ok:
                for q in range(2):
                    kk = 1.0 if q == 0 else 2.0
                    if vd >= kk:
                        armL[q] = True
                    if vd <= -kk:
                        armS[q] = True
                dz = (c[j] - vw[j]) / at
                if c[j] < vw[j]:
                    if cntB == 0:
                        minB = dz
                    cntB += 1
                    minB = min(minB, dz)
                    cntA = 0
                elif c[j] > vw[j]:
                    if cntA == 0:
                        maxA = dz
                    cntA += 1
                    maxA = max(maxA, dz)
                    cntB = 0
            hod = max(hod, h[j])
            lod = min(lod, l[j])
            rng_sum += h[j] - l[j]
            tod = k[j]
            if ok and not rx1 and 6 <= k[j] <= 41 and (hod - lod) >= 1.25 * at and hod - c[j] <= 0.05 * at and c[j] > o[a]:
                rx1 = True                                     # bars ending 10:00..13:00 (k 5..41 -> end 10:00..13:00)
    return out


COLS = ["I03_k1_L", "I03_k2_L", "I03_k1_S", "I03_k2_S", "I09_v15_L", "I09_v20_L", "I09_v15_S", "I09_v20_S",
        "I17_or15_S", "I17_or20_S", "I17_or15_L", "I17_or20_L", "I18_n3_L", "I18_n6_L", "I18_n3_S", "I18_n6_S",
        "I19_p05_L", "I19_p10_L", "I19_p05_S", "I19_p10_S", "I20_a075_L", "I20_a10_L", "I20_a075_S", "I20_a10_S",
        "I22_full_L", "I22_full_S", "I23_b12_S", "I23_b12_L", "I24_w_L", "I24_m_S", "I29_rx2_L"]


def symbol_signals(sym: str, store: BarStore) -> pd.DataFrame:
    m1 = store.load(sym)
    if m1.empty or len(m1) < 3000:
        return pd.DataFrame()
    d5 = resample(m1, "5min")
    d5 = d5[(d5.index.hour * 60 + d5.index.minute >= 570) & (d5.index.hour * 60 + d5.index.minute < 960)]
    idx = d5.index
    date = pd.Series(idx.date, index=idx)
    ds = date.astype(str)
    assert not ds.between(*LOCK).any(), "locked block bar present"
    o, h, l, c, v = (d5[x].to_numpy(float) for x in ("open", "high", "low", "close", "volume"))
    cs, hs, ls, vs = d5["close"], d5["high"], d5["low"], d5["volume"]
    typ = (hs + ls + cs) / 3
    vw = ((typ * vs).groupby(date).cumsum() / vs.groupby(date).cumsum().replace(0, np.nan)).to_numpy(float)
    vr = (vs / vs.rolling(20).mean().replace(0, np.nan)).to_numpy(float)
    daily = d5.groupby(idx.date).agg(open=("open", "first"), high=("high", "max"), low=("low", "min"),
                                     close=("close", "last"), volume=("volume", "sum"))
    pc = daily["close"].shift(1)
    dtr = pd.concat([daily.high - daily.low, (daily.high - pc).abs(), (daily.low - pc).abs()], axis=1).max(axis=1)
    atr_day = dtr.rolling(14, min_periods=10).mean().shift(1)
    atr = date.map(atr_day).to_numpy(float)
    mins = idx.hour * 60 + idx.minute
    kbar = ((mins - 570) // 5).to_numpy(np.int64)
    end = idx + pd.Timedelta(minutes=5)
    tod = (end.hour * 100 + end.minute).to_numpy()
    days = daily.index
    starts = np.r_[np.flatnonzero(np.r_[True, ds.to_numpy()[1:] != ds.to_numpy()[:-1]]), len(d5)]
    orr = OR[OR.symbol == sym].set_index("date").reindex([str(x) for x in days])
    out = np.zeros((len(d5), len(COLS)), np.int8)
    day_rules(o, h, l, c, v, vw, vr, atr, kbar, starts,
              orr["or15_h"].to_numpy(float), orr["or15_l"].to_numpy(float),
              orr["or20_h"].to_numpy(float), orr["or20_l"].to_numpy(float), out)
    S = pd.DataFrame(out.astype(bool), index=idx, columns=COLS)

    # ---------------- vectorised rules
    day_open = d5["open"].groupby(date).transform("first")
    gap = (day_open / date.map(pc) - 1) * 100
    fo = (cs / day_open - 1) * 100
    hod = hs.groupby(date).cummax()
    lod = ls.groupby(date).cummin()
    hod_prev = hod.groupby(date).shift(1)
    lod_prev = lod.groupby(date).shift(1)
    A = pd.Series(atr, index=idx)
    VW = pd.Series(vw, index=idx)
    VR = pd.Series(vr, index=idx)
    pdh, pdl, pcl = date.map(daily.high.shift(1)), date.map(daily.low.shift(1)), date.map(pc)
    rng = daily.high - daily.low
    nr7 = date.map((rng < rng.rolling(7).min().shift(1)).shift(1))   # prior session is NR7 vs the 6 before it
    nr4 = date.map((rng < rng.rolling(4).min().shift(1)).shift(1))
    orr_i = orr.reindex(ds.to_numpy())
    orr_i.index = idx
    prevc = cs.groupby(date).shift(1)
    # I01 NR7 / NR4 ORB, 09:50-11:30
    for nm, flag in (("nr7", nr7), ("nr4", nr4)):
        f = flag.fillna(False).astype(bool)
        S[f"I01_{nm}_L"] = f & (cs > orr_i.or20_h)
        S[f"I01_{nm}_S"] = f & (cs < orr_i.or20_l)
    # I02 Raschke 80-20
    pos = (pcl - pdl) / (pdh - pdl).replace(0, np.nan)
    S["I02_S"] = (pos >= 0.8) & (day_open > pdh) & (cs < pdh)
    S["I02_L"] = (pos <= 0.2) & (day_open < pdl) & (cs > pdl)
    # I04 red-to-green
    for g in (1, 2):
        S[f"I04_g{g}_L"] = (gap <= -g) & (cs > pcl) & (prevc <= pcl) & (VR >= 1.5)
        S[f"I04_g{g}_S"] = (gap >= g) & (cs < pcl) & (prevc >= pcl) & (VR >= 1.5)
    # I05 VWAP trend, index ETFs
    vd = (cs - VW) / VW * 100
    vdp = vd.groupby(date).shift(1)
    for b in (0.1, 0.2):
        t = f"{int(b * 10):02d}"
        S[f"I05_b{t}_L"] = (sym in ETFS) & (vd > b) & (vdp <= b)
        S[f"I05_b{t}_S"] = (sym in ETFS) & (vd < -b) & (vdp >= -b)
    # I06 lunch reversal (rsi = MarcoFlow simple RSI14 as heat)
    d_ = cs.diff()
    g_ = d_.clip(lower=0).rolling(14).sum() / 14
    l_ = (-d_.clip(upper=0)).rolling(14).sum() / 14
    rsi = (100 - 100 / (1 + g_ / l_.replace(0, np.nan))).where(l_ != 0, 100.0)
    for x in (2, 3):
        S[f"I06_x{x}_L"] = (fo <= -x) & (rsi <= 30) & (VR < 1)
        S[f"I06_x{x}_S"] = (fo >= x) & (rsi >= 70) & (VR < 1)
    # I07 Williams volatility breakout
    for kk in (0.5, 0.8):
        t = f"{int(kk * 10):02d}"
        S[f"I07_k{t}_L"] = ((cs - day_open) >= kk * A) & (VR >= 1)
        S[f"I07_k{t}_S"] = ((day_open - cs) >= kk * A) & (VR >= 1)
    # I08 overreaction fade
    srng = hod - lod
    for r in (1.5, 2.0):
        t = f"{int(r * 10)}"
        base = (srng >= r * A) & ((cs - day_open).abs() <= 0.25 * srng)
        S[f"I08_r{t}_S"] = base & (hod - cs <= 0.1 * A)
        S[f"I08_r{t}_L"] = base & (cs - lod <= 0.1 * A)
    # I10 EMA cross control
    e9, e21 = cs.ewm(span=9, adjust=False).mean(), cs.ewm(span=21, adjust=False).mean()
    ed = (e9 - e21) / e21
    edp = ed.shift(1)
    S["I10_L"] = (ed > 0) & (edp <= 0) & (cs > VW)
    S["I10_S"] = (ed < 0) & (edp >= 0) & (cs < VW)
    # I11 squeeze breakout (BB width quantile of the prior bar over the last 100 bars)
    sma, sd = cs.rolling(20).mean(), cs.rolling(20).std()
    wid = 4 * sd / sma
    wq = wid.rolling(100).rank(pct=True).shift(1)
    for q in (0.1, 0.2):
        t = f"{int(q * 10):02d}"
        S[f"I11_q{t}_L"] = (wq <= q) & (cs > sma + 2 * sd) & (VR >= 1.5)
        S[f"I11_q{t}_S"] = (wq <= q) & (cs < sma - 2 * sd) & (VR >= 1.5)
    # I12 Ichimoku cloud break
    ten = (hs.rolling(9).max() + ls.rolling(9).min()) / 2
    kij = (hs.rolling(26).max() + ls.rolling(26).min()) / 2
    spa = ((ten + kij) / 2).shift(26)
    spb = ((hs.rolling(52).max() + ls.rolling(52).min()) / 2).shift(26)
    top, bot = np.maximum(spa, spb), np.minimum(spa, spb)
    S["I12_L"] = (cs > top) & (cs.shift(1) <= top.shift(1)) & (cs > VW)
    S["I12_S"] = (cs < bot) & (cs.shift(1) >= bot.shift(1)) & (cs < VW)
    # I13 PSAR flip
    ps = pd.Series(psar(h, l), index=idx)
    S["I13_L"] = (ps == 1) & (ps.shift(1) == -1) & (cs > VW)
    S["I13_S"] = (ps == -1) & (ps.shift(1) == 1) & (cs < VW)
    # I14 prior-session volume profile value area (central 70% of 1-minute volume by typical price)
    tp1 = (m1.high + m1.low + m1.close) / 3
    vv = m1.volume
    dd = pd.Series(m1.index.date, index=m1.index)
    va = {}
    for dday, gi in tp1.groupby(dd):
        p = gi.to_numpy(); w = vv.loc[gi.index].to_numpy()
        if w.sum() <= 0:
            continue
        o_ = np.argsort(p); cw = np.cumsum(w[o_]) / w.sum()
        va[dday] = (p[o_][np.searchsorted(cw, 0.15)], p[o_][min(len(p) - 1, np.searchsorted(cw, 0.85))])
    vas = pd.DataFrame(va, index=["val", "vah"]).T.shift(1)
    val, vah = date.map(vas["val"]), date.map(vas["vah"])
    S["I14_L"] = (ls <= val + 0.05 * A) & (cs > val) & (prevc > val)
    S["I14_S"] = (hs >= vah - 0.05 * A) & (cs < vah) & (prevc < vah)
    # I15 prior-day fib levels
    for fz in (0.382, 0.618):
        t = f"{int(fz * 1000)}"
        L = pdl + fz * (pdh - pdl)
        S[f"I15_f{t}_L"] = (prevc > L) & (ls <= L + 0.05 * A) & (cs > L)
        S[f"I15_f{t}_S"] = (prevc < L) & (hs >= L - 0.05 * A) & (cs < L)
    # I16 SuperTrend flip + EOM sign
    st = pd.Series(supertrend(h, l, c), index=idx)
    mid = (hs + ls) / 2
    eom = ((mid - mid.shift(1)) * (hs - ls) / vs.replace(0, np.nan)).rolling(14).mean()
    S["I16_L"] = (st == 1) & (st.shift(1) == -1) & (eom > 0)
    S["I16_S"] = (st == -1) & (st.shift(1) == 1) & (eom < 0)
    # I21 break-retest (PDH/PDL and OR20)
    for nm, up, dn in (("pd", pdh, pdl), ("or20", orr_i.or20_h, orr_i.or20_l)):
        above = (cs > up).astype(float).groupby(date).transform(lambda s: s.shift(1).rolling(24, min_periods=1).max())
        below = (cs < dn).astype(float).groupby(date).transform(lambda s: s.shift(1).rolling(24, min_periods=1).max())
        S[f"I21_{nm}_L"] = (above > 0) & (ls <= up + 0.05 * A) & (cs > up)
        S[f"I21_{nm}_S"] = (below > 0) & (hs >= dn - 0.05 * A) & (cs < dn)
    # I22 silver-bullet windows (10:00-11:00, 14:00-15:00 bar ends)
    sb = ((tod > 1000) & (tod <= 1100)) | ((tod > 1400) & (tod <= 1500))
    S["I22_sb_L"] = S["I22_full_L"] & sb
    S["I22_sb_S"] = S["I22_full_S"] & sb
    # I23 OR20 sweep
    S["I23_or20_S"] = (hs >= orr_i.or20_h + 0.05 * A) & (cs < orr_i.or20_h)
    S["I23_or20_L"] = (ls <= orr_i.or20_l - 0.05 * A) & (cs > orr_i.or20_l)
    # I25 Heikin-Ashi flip on the VWAP side
    ho, hc = heikin(o, h, l, c)
    ho, hc = pd.Series(ho, index=idx), pd.Series(hc, index=idx)
    grn = hc > ho
    red = hc < ho
    S["I25_L"] = grn & (ho <= ls) & red.shift(1, fill_value=False) & red.shift(2, fill_value=False) & (cs > VW)
    S["I25_S"] = red & (ho >= hs) & grn.shift(1, fill_value=False) & grn.shift(2, fill_value=False) & (cs < VW)
    # I26 PM drift continuation
    for x in (1, 2):
        S[f"I26_x{x}_L"] = (fo >= x) & (hod - cs <= 0.25 * A)
        S[f"I26_x{x}_S"] = (fo <= -x) & (cs - lod <= 0.25 * A)
    # I27 gap-up midday new low
    for g in (2, 4):
        S[f"I27_g{g}_L"] = (gap >= g) & (ls < lod_prev)
    # I28 TURN1
    adv_sh = date.map(daily.volume.rolling(20, min_periods=5).mean().shift(1))
    el = (mins.to_numpy() + 5 - 570).astype(float)
    turn = vs.groupby(date).cumsum() / (adv_sh * el / 390)
    dip = (cs - day_open <= -0.75 * A) & (cs < VW)
    S["I28_low_L"] = dip & (turn < 1.0)
    S["I28_high_L"] = dip & (turn >= 2.0)

    # windows (bar-end tod), per PREREG
    T = pd.Series(tod, index=idx)
    W = {"I01": (950, 1130), "I02": (950, 1200), "I03": (1000, 1400), "I04": (950, 1200), "I06": (1200, 1330),
         "I07": (950, 1400), "I08": (1030, 1500), "I09": (1000, 1500), "I11": (950, 1200), "I17": (950, 1130),
         "I26": (1430, 1500), "I27": (1100, 1330), "I28": (950, 1130), "I29": (1000, 1500)}
    for col in S.columns:
        lo, hi = W.get(col[:3], (950, 1500))
        S[col] = S[col].fillna(False).astype(bool) & (T >= lo) & (T <= hi) & (A > 0)
    S = S.loc[:, sorted(S.columns)]
    m = S.to_numpy()
    r, cidx = np.nonzero(m)
    if not len(r):
        return pd.DataFrame()
    return pd.DataFrame({"symbol": sym, "date": ds.to_numpy()[r], "tod": tod[r].astype(np.int16),
                         "code": np.array(S.columns)[cidx]})


def run_chunk(args):
    k, syms, outdir = args
    store = BarStore(ROOT / "data" / "cache_hist")
    parts = []
    for s in syms:
        try:
            x = symbol_signals(s, store)
        except Exception as e:  # noqa: BLE001
            print("ERR", s, repr(e), flush=True)
            continue
        if len(x):
            parts.append(x)
    if parts:
        pd.concat(parts).to_parquet(Path(outdir) / f"sig-{k:03d}.parquet", index=False)
    return k, sum(len(p) for p in parts)


if __name__ == "__main__":
    outdir = Path(sys.argv[1]); outdir.mkdir(parents=True, exist_ok=True)
    w = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[2] == "--workers" else 3
    syms = BarStore(ROOT / "data" / "cache_hist").symbols()
    if len(sys.argv) > 2 and sys.argv[2] == "--only":
        syms = sys.argv[3].split(",")
        w = 1
    jobs = [(i // 25, syms[i:i + 25], str(outdir)) for i in range(0, len(syms), 25)]
    with Pool(w) as pool:
        for k, n in pool.imap_unordered(run_chunk, jobs):
            print(f"chunk {k}: {n} signal rows", flush=True)
