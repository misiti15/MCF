"""Round-2 setups, built from the outside-source scout results (sources in SOURCES.md). Same conventions as setups.py.
Pre-registered in PREREG.md 'Addendum: round 2' before scoring."""
import numpy as np, pandas as pd
import engine as E
from setups import (M, EOD, masks, liquid, relvol, ret_from_open, build, first_cross_trades, atr_stop, rr_target,
                    resample5, idx, INDEX3, SECTORS, market_trades, FOMC)

MEGA_LETF = ["TSLA", "NVDA", "MSTR", "AMD", "AAPL", "AMZN", "META", "COIN", "PLTR", "MSFT", "GOOGL", "AVGO", "NFLX", "SMCI"]
INTL = ["EEM", "EFA", "EWZ", "FXI", "KWEB"]

def r01_eod_reversal_xs(P, q=0.2, src="open"):
    """Baltussen-Da-Soebhag end-of-day reversal: at 15:30 rank liquid stocks by return since the open (or prior close);
    long the bottom quintile, short the top quintile, 15:30 -> 15:59, stop 0.25 ATR."""
    etf, stk, lev = masks(P); ok = liquid(P) & stk[:, None]
    base = P.dopen if src == "open" else P.pclose
    r = np.where(ok, P.c[:, :, M(15, 30) - 1] / base - 1, np.nan)
    lo, hi = np.nanquantile(r, q, 0), np.nanquantile(r, 1 - q, 0)
    rows = []
    for side, msk in [(1, ok & (r <= lo[None])), (-1, ok & (r >= hi[None]))]:
        s, d = np.where(msk); e = np.full(len(s), M(15, 30))
        rows.append(build(P, s, d, e, side, atr_stop(P, s, d, e, side, 0.25), xm=np.full(len(s), 389)))
    return pd.concat(rows, ignore_index=True)

def r02_eod_loser_long(P, thr=-0.02):
    """Long-only end-of-day reversal: liquid stock down <= -2% from the open at 15:30 and below VWAP -> long 15:30 -> 15:59, stop 0.25 ATR."""
    etf, stk, lev = masks(P); ok = liquid(P) & stk[:, None]
    m = M(15, 30); r = P.c[:, :, m - 1] / P.dopen - 1
    s, d = np.where(ok & (r <= thr) & (P.c[:, :, m - 1] < P.vwap[:, :, m - 1])); e = np.full(len(s), m)
    return build(P, s, d, e, 1, atr_stop(P, s, d, e, 1, 0.25), xm=np.full(len(s), 389))

def r03_rod_momentum_gated(P, thr=0.0075, gate=True):
    """Baltussen-Da-Lammers-Martens rest-of-day momentum: |prior close -> 15:30| >= thr -> trade its sign 15:30 -> 15:59 on
    SPY/QQQ/IWM + sector SPDRs; gate (negative-gamma proxy): SPY below its 20-day average close OR SPY's 09:30-15:30 range
    > 1.5 x its 20-day average range. Stop 0.25 ATR."""
    spy = P.s("SPY"); m = M(15, 30)
    ma20 = E.shift(E.rolling_mean(P.dclose, 20), 1)[spy]
    rng = (np.nanmax(P.h[spy, :, :m], 1) - np.nanmin(P.l[spy, :, :m], 1))
    avgr = E.shift(E.rolling_mean((P.dhigh - P.dlow), 20), 1)[spy]
    g = (P.c[spy, :, m - 1] < ma20) | (rng > 1.5 * avgr) if gate else np.ones(P.nd, bool)
    out = []
    for n in INDEX3 + SECTORS:
        i = P.s(n); r = P.c[i, :, m - 1] / P.pclose[i] - 1
        out.append(market_trades(P, [n], g & (np.abs(r) >= thr), np.sign(r), m, 0.25, 389))
    return pd.concat(out, ignore_index=True)

def r04_vol_etp_close(P, up=0.08, dn=-0.06):
    """Volatility-ETP rebalancing into the close: VXX >= +8% vs prior close at 15:30 -> long VXX 15:30-15:59;
    <= -6% -> short VXX. Stop 0.25 ATR."""
    v = P.s("VXX"); m = M(15, 30); r = P.c[v, :, m - 1] / P.pclose[v] - 1
    sig = (r >= up) | (r <= dn)
    return market_trades(P, ["VXX"], sig, np.where(r >= up, 1, -1), m, 0.25, 389)

def r05_lunch_short(P, cond=False):
    """Lunch clock, short leg: short SPY/QQQ/IWM 11:00 -> 12:00 (variant: only if 09:50 -> 11:00 return > 0). Stop 0.25 ATR."""
    out = []
    for n in INDEX3:
        i = P.s(n); r = P.c[i, :, M(11, 0) - 1] / P.c[i, :, M(9, 50) - 1] - 1
        sig = (r > 0) if cond else np.ones(P.nd, bool)
        out.append(market_trades(P, [n], sig, -np.ones(P.nd), M(11, 0), 0.25, M(12, 0) - 1))
    return pd.concat(out, ignore_index=True)

def r06_lunch_long(P, cond=False):
    """Lunch clock, long leg: long SPY/QQQ/IWM 12:00 -> 14:00 (variant: only if 11:00 -> 12:00 return < 0). Stop 0.3 ATR.
    FOMC days excluded (14:00 statement)."""
    out = []; fomc = np.isin(P.dates.normalize(), FOMC)
    for n in INDEX3:
        i = P.s(n); r = P.c[i, :, M(12, 0) - 1] / P.c[i, :, M(11, 0) - 1] - 1
        sig = ((r < 0) if cond else np.ones(P.nd, bool)) & ~fomc
        out.append(market_trades(P, [n], sig, np.ones(P.nd), M(12, 0), 0.3, M(14, 0) - 1))
    return pd.concat(out, ignore_index=True)

def r07_next_morning_letf_fade(P, c2c=0.02, lasthr=0.005):
    """Next-morning fade of a rebalancing-driven close: prior day |close-to-close| >= 2% and its 15:00 -> 16:00 move >= 0.5% in the
    same direction; today at 09:50, if price has not retraced >= 50% of that last hour, fade it: target = prior 15:00 price,
    stop = 09:30-09:50 extreme on the prior-day side, exit 15:55. Index + sector ETFs + LETF-heavy mega caps."""
    names = idx(P, INDEX3 + SECTORS + ["SMH"] + MEGA_LETF)
    pr = E.shift(P.dret, 1); p15 = E.shift(P.c[:, :, M(15, 0) - 1], 1); pcl = P.pclose
    lh = pcl / p15 - 1
    m = M(9, 50); px = P.c[:, :, m - 1]
    retraced = np.sign(lh) * (px - p15) < 0.5 * np.abs(pcl - p15)
    sub = np.zeros(P.ns, bool); sub[names] = True
    sig = sub[:, None] & P.traded & (np.abs(pr) >= c2c) & (np.sign(lh) == np.sign(pr)) & (np.abs(lh) >= lasthr) & ~retraced
    s, d = np.where(sig); side = -np.sign(pr[s, d]); e = np.full(len(s), m)
    hi, lo = P.h[s, d, :m].max(1), P.l[s, d, :m].min(1)
    stop = np.where(side < 0, hi, lo); tgt = p15[s, d]
    good = ((px[s, d] - stop) * side > 0) & ((tgt - px[s, d]) * side > 0)
    return build(P, s[good], d[good], e[good], side[good], stop[good], tgt[good])

def r08_single_letf_momentum(P, thr=0.03):
    """Single-stock leveraged-ETF rebalancing: mega caps with large 2x single-stock ETFs; |prior close -> 15:15| >= 3% ->
    follow 15:15 -> 15:59, stop 0.25 ATR."""
    m = M(15, 15); out = []
    for n in MEGA_LETF:
        if n not in P.idx: continue
        i = P.s(n); r = P.c[i, :, m - 1] / P.pclose[i] - 1
        out.append(market_trades(P, [n], np.abs(r) >= thr, np.sign(r), m, 0.25, 389))
    return pd.concat(out, ignore_index=True)

def r09_vwap_side_flip(P, syms=["QQQ", "SPY"], confirm=2):
    """Zarattini-Aziz VWAP trend-follow: from 09:50, long after `confirm` consecutive 1-min closes above VWAP, short after
    `confirm` below; each position closes at the bar where the opposite confirmation completes (or 15:55); a 0.5 ATR
    catastrophe stop defines R. Multiple trades per day."""
    rows = []
    for i in idx(P, syms):
        above = P.c[i] > P.vwap[i]; below = P.c[i] < P.vwap[i]
        ca, cb = above.copy(), below.copy()
        for k in range(1, confirm):
            ca[:, k:] &= above[:, :-k]; cb[:, k:] &= below[:, :-k]
        for d in np.where(P.traded[i] & np.isfinite(P.atr[i]))[0]:
            state = 0; ent = None
            for m in range(M(9, 50) - 1, EOD):
                new = 1 if ca[d, m] else (-1 if cb[d, m] else state)
                if new != state:
                    if state != 0 and ent is not None:
                        rows.append((i, d, ent, state, P.c[i, d, ent - 1] - state * 0.5 * P.atr[i, d], np.nan, m))
                    state, ent = new, m + 1
            if state != 0 and ent is not None and ent <= EOD:
                rows.append((i, d, ent, state, P.c[i, d, ent - 1] - state * 0.5 * P.atr[i, d], np.nan, EOD))
    a = np.array(rows, float).T
    return E.make_trades(*a)

def r10_buy_on_gap(P, n=10, short=False):
    """Chan buy-on-gap: liquid stocks whose open is below the prior LOW by more than 1 x sd(90-day close-to-close returns) and
    whose open is above the 20-day average close; buy the n most negative at 09:50, exit 15:55, stop 1 ATR.
    short=True is the mirror (open above prior HIGH by > 1 sd, open below the 20-day average)."""
    etf, stk, lev = masks(P); ok = liquid(P) & stk[:, None]
    r = P.dret; mu = E.rolling_mean(r, 90); sd = np.sqrt(np.maximum(E.rolling_mean(r ** 2, 90) - mu ** 2, 0)); sd = E.shift(sd, 1)
    ma20 = E.shift(E.rolling_mean(P.dclose, 20), 1)
    if not short:
        sc = P.dopen / E.shift(P.dlow, 1) - 1; cand = ok & (sc < -sd) & (P.dopen > ma20); side = 1; v = np.where(cand, sc, np.inf)
    else:
        sc = P.dopen / E.shift(P.dhigh, 1) - 1; cand = ok & (sc > sd) & (P.dopen < ma20); side = -1; v = np.where(cand, -sc, np.inf)
    rk = v.argsort(0).argsort(0)
    s, d = np.where(cand & (rk < n)); e = np.full(len(s), M(9, 50))
    return build(P, s, d, e, side, atr_stop(P, s, d, e, side, 1.0))

def r11_ibs_next_day(P, lo=0.1):
    """Internal bar strength: yesterday's IBS = (close-low)/(high-low) < 0.10 -> long 09:50 -> 15:55 today; > 0.90 -> short.
    Index, sector and international ETFs. Stop 0.5 ATR."""
    ibs = E.shift((P.dclose - P.dlow) / (P.dhigh - P.dlow), 1); out = []
    for n in INDEX3 + SECTORS + INTL:
        i = P.s(n); b = ibs[i]
        sig = (b < lo) | (b > 1 - lo)
        out.append(market_trades(P, [n], sig, np.where(b < lo, 1, -1), M(9, 50), 0.5, EOD))
    return pd.concat(out, ignore_index=True)

def r12_session_extreme_reversal(P, syms=INDEX3 + SECTORS + ["SMH", "TLT", "GLD"]):
    """Session-low reversal bar: after 10:00, a 5-min bar that makes a new session low and closes in its upper half -> long at
    the next bar, stop = session low, target = VWAP (if above) else 2R, exit 15:55. Mirror for new session highs."""
    r = resample5(P); ii = idx(P, syms); rows = []
    lo5, hi5, c5 = r["l"][ii], r["h"][ii], r["c"][ii]
    prevlow = np.minimum.accumulate(lo5, 2); prevlow = np.concatenate([np.full(lo5[:, :, :1].shape, np.inf), prevlow[:, :, :-1]], 2)
    prevhi = np.maximum.accumulate(hi5, 2); prevhi = np.concatenate([np.full(hi5[:, :, :1].shape, -np.inf), prevhi[:, :, :-1]], 2)
    mid = (lo5 + hi5) / 2
    for side, cond, ext in [(1, (lo5 < prevlow) & (c5 > mid), lo5), (-1, (hi5 > prevhi) & (c5 < mid), hi5)]:
        cm = np.zeros((len(ii), P.nd, 390), bool); cm[:, :, 4::5] = cond & P.traded[ii][:, :, None]
        em_ = np.full((len(ii), P.nd, 390), np.nan, np.float32); em_[:, :, 4::5] = ext
        f = E.first_true(cm, M(10, 0), M(15, 0)); s_, d = np.where(f >= 0); s = ii[s_]; em = f[s_, d] + 1
        stop = em_[s_, d, em - 1]; ref = P.c[s, d, em - 1]; vw = P.vwap[s, d, em - 1]
        tgt = np.where((vw - ref) * side > 0, vw, ref + side * 2 * np.abs(ref - stop))
        good = (ref - stop) * side > 0
        rows.append(build(P, s[good], d[good], em[good], side, stop[good], tgt[good]))
    return pd.concat(rows, ignore_index=True)

def r13_flash_drop_rebound(P, syms=INDEX3, z=4.0, hold=20):
    """Push-response asymmetry: a 3-min return <= -z x (20-day std of 3-min returns) between 09:50 and 15:30 -> long at the next
    bar, stop = push low - 0.5 x push size, exit after 20 min (cap 15:55). One per symbol-day."""
    rows = []
    for i in idx(P, syms):
        c = P.c[i]; r3 = np.full_like(c, np.nan); r3[:, 3:] = c[:, 3:] / c[:, :-3] - 1
        dsd = np.sqrt(np.nanmean(r3 ** 2, 1)); sd = E.shift(E.rolling_mean(dsd[None] ** 2, 20), 1)[0] ** 0.5
        cond = r3 <= -z * sd[:, None]
        f = E.first_true(cond[None], M(9, 50), M(15, 30))[0]
        for d in np.where((f >= 0) & P.traded[i])[0]:
            m = f[d]; push = c[d, m - 3] - c[d, m]; plow = P.l[i, d, m - 3:m + 1].min()
            rows.append((i, d, m + 1, 1, plow - 0.5 * push, np.nan, min(m + hold, EOD)))
    a = np.array(rows, float).T if rows else [[]] * 7
    return E.make_trades(*a)

def r14_gapdown_velocity_short(P, z=-2.0):
    """Gap-down velocity continuation: gap <= -0.5% and the 09:30 -> 10:00 return (in units of its 60-day std) <= z -> short at
    10:00, stop = 09:30-10:00 high, exit 15:55. Index/sector ETFs and mega caps."""
    names = idx(P, INDEX3 + SECTORS + ["SMH"] + MEGA_LETF); sub = np.zeros(P.ns, bool); sub[names] = True
    r = P.c[:, :, 29] / P.dopen - 1
    sd = np.sqrt(E.shift(E.rolling_mean(r ** 2, 60), 1))
    sig = sub[:, None] & P.traded & (P.gap <= -0.005) & (r / sd <= z)
    s, d = np.where(sig); e = np.full(len(s), 30); stop = P.h[s, d, :30].max(1)
    return build(P, s, d, e, -1, stop)

def r15_attention_gap_fade(P, rv=1.5):
    """Attention gap-up fade: gap > max(3%, 2 x 20-day mean |overnight return|) and relvol at 09:50 > rv; from 09:50 short the
    first 5-min close below min(open, 09:30-09:50 low); stop = 09:30-09:50 high + 0.1 ATR; target prior close; exit 15:55."""
    on = np.abs(P.gap); avg_on = E.shift(E.rolling_mean(np.nan_to_num(on), 20), 1)
    ok = liquid(P) & (P.gap > np.fmax(0.03, 2 * avg_on)) & (relvol(P, 20) > rv)
    lvl = np.fmin(P.dopen, P.l[:, :, :20].min(2)); hi = P.h[:, :, :20].max(2)
    r = resample5(P); cm = np.zeros(P.c.shape, bool); cm[:, :, 4::5] = r["c"] < lvl[:, :, None]
    return first_cross_trades(P, cm, M(9, 50), M(14, 0), -1, lambda s, d, e: hi[s, d] + 0.1 * P.atr[s, d],
                              lambda s, d, e, st: P.pclose[s, d], ok=ok)

def r16_sector_tom_momentum(P):
    """Sector turn-of-month cycle: on the last session of the month rank the 9 original SPDRs by 252-day return; next session
    long top-3 / short bottom-3 at 09:50; sessions 2-3 of the month reversed (long bottom-3 / short top-3). Exit 15:55, stop 0.5 ATR."""
    sec = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]; ii = idx(P, sec)
    r252 = P.dclose[ii] / E.shift(P.dclose[ii], 252) - 1
    dt = P.dates; mo = dt.to_period("M"); pos = pd.Series(np.arange(len(dt))).groupby(mo.values).rank().values.astype(int)
    last = np.where(np.r_[mo[1:] != mo[:-1], False])[0]
    rows = []
    for L in last:
        if not np.isfinite(r252[:, L]).all(): continue
        order = np.argsort(r252[:, L]); top, bot = ii[order[-3:]], ii[order[:3]]
        for k, flip in [(1, 1), (2, -1), (3, -1)]:
            d = L + k
            if d >= P.nd or pos[d] != k: continue
            for grp, sd in [(top, flip), (bot, -flip)]:
                for s in grp:
                    if not P.traded[s, d]: continue
                    e = M(9, 50); st = P.c[s, d, e - 1] - sd * 0.5 * P.atr[s, d]
                    rows.append((s, d, e, sd, st, np.nan, EOD))
    a = np.array(rows, float).T
    return E.make_trades(*a)

def r17_iwm_spy_spread(P, z=2.5):
    """IWM/SPY intraday spread reversion: spread = IWM return from 09:50 - SPY return from 09:50; sigma = 20-day std of the
    09:50 -> 15:55 spread scaled by sqrt(elapsed/365 min). First |z| > 2.5 between 10:00 and 15:00 -> long the laggard and
    short the leader (two trades), exit 15:55, stop 0.35 ATR each."""
    i, j = P.s("IWM"), P.s("SPY"); a = M(9, 50)
    ri = P.c[i] / P.c[i, :, a - 1][:, None] - 1; rj = P.c[j] / P.c[j, :, a - 1][:, None] - 1; sp = ri - rj
    eod = sp[:, EOD]; sd = np.sqrt(E.shift(E.rolling_mean((eod ** 2)[None], 20), 1)[0])
    el = np.clip(np.arange(390) - (a - 1), 1, None)
    zz = sp / (sd[:, None] * np.sqrt(el / (EOD - a + 1))[None, :])
    f = E.first_true((np.abs(zz) > z)[None], M(10, 0), M(15, 0))[0]
    rows = []
    for d in np.where((f >= 0) & P.traded[i] & P.traded[j])[0]:
        m = f[d]; up = zz[d, m] > 0   # IWM led up -> short IWM, long SPY
        for s, sd_ in [(i, -1 if up else 1), (j, 1 if up else -1)]:
            rows.append((s, d, m + 1, sd_, P.c[s, d, m] - sd_ * 0.35 * P.atr[s, d], np.nan, EOD))
    arr = np.array(rows, float).T
    return E.make_trades(*arr)

def r18_real_relative_strength(P, n=3):
    """Real relative strength (r/RealDayTrading): at 10:00, RRS = (stock return 09:30->10:00 - SPY return x stock ATR%/SPY ATR%)
    / stock ATR%. If SPY is above VWAP: long the top-n RRS stocks that are above VWAP and above the 09:30-09:50 high; if SPY is
    below VWAP: short the bottom-n below VWAP and below the 09:30-09:50 low. Stop 0.3 ATR, exit 15:55."""
    etf, stk, lev = masks(P); ok = liquid(P) & stk[:, None]; spy = P.s("SPY"); m = 30
    rs = ret_from_open(P, m); rspy = rs[spy]
    rrs = (rs - rspy[None] * P.atrp / P.atrp[spy][None]) / P.atrp
    spy_up = P.c[spy, :, m - 1] > P.vwap[spy, :, m - 1]
    px = P.c[:, :, m - 1]; vw = P.vwap[:, :, m - 1]; h20 = P.h[:, :, :20].max(2); l20 = P.l[:, :, :20].min(2)
    rows = []
    for side, cand in [(1, ok & spy_up[None] & (px > vw) & (px > h20)), (-1, ok & ~spy_up[None] & (px < vw) & (px < l20))]:
        v = np.where(cand & np.isfinite(rrs), side * rrs, -np.inf); rk = (-v).argsort(0).argsort(0)
        s, d = np.where(cand & (rk < n) & np.isfinite(rrs)); e = np.full(len(s), m)
        rows.append(build(P, s, d, e, side, atr_stop(P, s, d, e, side, 0.3)))
    return pd.concat(rows, ignore_index=True)

def r19_post_fomc_continuation(P, thr=0.003):
    """Post-FOMC continuation: FOMC days, return 13:59 -> 14:25 >= 0.3% in size -> follow at 14:26, stop = opposite extreme of
    the 14:00-14:25 range, exit 15:55. SPY, QQQ, TLT, GLD, XLF."""
    fomc = np.isin(P.dates.normalize(), FOMC); rows = []
    for i in idx(P, ["SPY", "QQQ", "TLT", "GLD", "XLF"]):
        a, b = M(14, 0), M(14, 26)
        for d in np.where(fomc & P.traded[i])[0]:
            r = P.c[i, d, b - 1] / P.c[i, d, a - 1] - 1
            if abs(r) < thr: continue
            sd = np.sign(r); st = P.l[i, d, a:b].min() if sd > 0 else P.h[i, d, a:b].max()
            rows.append((i, d, b, sd, st, np.nan, EOD))
    arr = np.array(rows, float).T if rows else [[]] * 7
    return E.make_trades(*arr)

def r20_lead_lag_laggard(P, z=2.5, frac=0.3):
    """Large-to-small lead-lag: every 5 min 09:50-15:30, if SPY's 5-min return exceeds z x its 20-day 5-min std, buy (sell) the
    sector SPDRs / IWM that moved < 30% of their beta-implied move (beta proxy = ATR% ratio) at the next bar, exit 15 min later,
    stop 0.25 ATR. One trade per ETF-day."""
    spy = P.s("SPY"); c = P.c[spy]; r5 = np.full_like(c, np.nan); r5[:, 5:] = c[:, 5:] / c[:, :-5] - 1
    dsd = np.sqrt(np.nanmean(r5[:, ::5] ** 2, 1)); sd = np.sqrt(E.shift(E.rolling_mean((dsd ** 2)[None], 20), 1)[0])
    names = idx(P, SECTORS + ["IWM", "SMH"]); rows = []; used = set()
    for m in range(M(9, 50), M(15, 30), 5):
        rr = r5[:, m - 1]; big = np.abs(rr) > z * sd
        for d in np.where(big)[0]:
            for i in names:
                if (i, d) in used or not P.traded[i, d]: continue
                ri = P.c[i, d, m - 1] / P.c[i, d, m - 6] - 1; beta = P.atrp[i, d] / P.atrp[spy, d]
                if not np.isfinite(beta): continue
                if np.sign(ri) * np.sign(rr[d]) * abs(ri) < frac * beta * abs(rr[d]):
                    sdn = np.sign(rr[d]); used.add((i, d))
                    rows.append((i, d, m, sdn, P.c[i, d, m - 1] - sdn * 0.25 * P.atr[i, d], np.nan, min(m + 14, EOD)))
    arr = np.array(rows, float).T
    return E.make_trades(*arr)

GRID = {
    "r01_eod_reversal_xs": (r01_eod_reversal_xs, [{}, {"src": "close"}]),
    "r02_eod_loser_long": (r02_eod_loser_long, [{}, {"thr": -0.03}]),
    "r03_rod_momentum_gated": (r03_rod_momentum_gated, [{}, {"gate": False}, {"thr": 0.01}]),
    "r04_vol_etp_close": (r04_vol_etp_close, [{}, {"up": 0.05, "dn": -0.05}]),
    "r05_lunch_short": (r05_lunch_short, [{}, {"cond": True}]),
    "r06_lunch_long": (r06_lunch_long, [{}, {"cond": True}]),
    "r07_next_morning_letf_fade": (r07_next_morning_letf_fade, [{}]),
    "r08_single_letf_momentum": (r08_single_letf_momentum, [{}, {"thr": 0.05}]),
    "r09_vwap_side_flip": (r09_vwap_side_flip, [{}, {"confirm": 5}]),
    "r10_buy_on_gap": (r10_buy_on_gap, [{}]),
    "r10b_sell_on_gap": (r10_buy_on_gap, [{"short": True}]),
    "r11_ibs_next_day": (r11_ibs_next_day, [{}, {"lo": 0.05}]),
    "r12_session_extreme_reversal": (r12_session_extreme_reversal, [{}]),
    "r13_flash_drop_rebound": (r13_flash_drop_rebound, [{}, {"z": 3.0}]),
    "r14_gapdown_velocity_short": (r14_gapdown_velocity_short, [{}, {"z": -1.5}]),
    "r15_attention_gap_fade": (r15_attention_gap_fade, [{}]),
    "r16_sector_tom_momentum": (r16_sector_tom_momentum, [{}]),
    "r17_iwm_spy_spread": (r17_iwm_spy_spread, [{}, {"z": 2.0}]),
    "r18_real_relative_strength": (r18_real_relative_strength, [{}]),
    "r19_post_fomc_continuation": (r19_post_fomc_continuation, [{}]),
    "r20_lead_lag_laggard": (r20_lead_lag_laggard, [{}]),
}
