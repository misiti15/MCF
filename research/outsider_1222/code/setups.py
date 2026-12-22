"""The 50 outsider setups. Each function(P, **params) -> trades DataFrame (engine.make_trades).
Minute index m = minutes after 09:30 ET (m=0 is the 09:30 bar, m=30 is 10:00, m=389 is 15:59).
Decisions use bars < entry_min only; entry at the OPEN of entry_min. GRID holds the pre-registered configs
(<= 3 per setup, first = the source's default). See PREREG.md."""
import numpy as np, pandas as pd
import engine as E

M = lambda hh, mm: (hh * 60 + mm) - 570          # ET clock -> minute index
EOD = M(15, 55)

# ---------------------------------------------------------------- helpers
def masks(P):
    etf = np.array([s in E.ETFS for s in P.syms]); lev = np.array([s in E.LEVINV for s in P.syms])
    return etf, ~etf, lev

def liquid(P, min_px=5.0, min_dv=20e6):
    """(S,D) liquid & tradable: prior close >= $5, 20-day avg $ volume >= $20M, traded today."""
    with np.errstate(invalid="ignore"):
        return (P.pclose >= min_px) & (P.advol * P.pclose >= min_dv) & P.traded & np.isfinite(P.atr)

def relvol(P, m):
    """relative cumulative volume through the bar m-1 (known at minute m)."""
    with np.errstate(all="ignore"):
        return P.cumv[:, :, m - 1] / P.avgcumv[:, :, m - 1]

def ret_from_open(P, m):  # return from 09:30 open to close of bar m-1
    return P.c[:, :, m - 1] / P.dopen - 1

def sel(*arrs, idx):
    return [a[idx] for a in arrs]

def build(P, s, d, em, side, stop, target=None, xm=None):
    n = len(s)
    target = np.full(n, np.nan) if target is None else target
    xm = np.full(n, EOD) if xm is None else np.broadcast_to(xm, (n,))
    return E.make_trades(s, d, em, np.broadcast_to(side, (n,)), stop, target, xm)

def first_cross_trades(P, cond, start, end, side, stopf, targetf=None, xm=EOD, ok=None):
    """first minute f in [start,end) where cond is true (decided at bar f close) -> enter at f+1."""
    f = E.first_true(cond, start, end)
    if ok is not None: f = np.where(ok, f, -1)
    s, d = np.where(f >= 0); em = f[s, d] + 1
    stop = stopf(s, d, em); tgt = None if targetf is None else targetf(s, d, em, stop)
    return build(P, s, d, em, side, stop, tgt, xm)

def atr_stop(P, s, d, em, side, k):
    ref = P.c[s, d, em - 1]
    return ref - side * k * P.atr[s, d]

def rr_target(P, s, d, em, stop, side, rr):
    ref = P.c[s, d, em - 1]
    return ref + side * rr * np.abs(ref - stop)

def resample5(P):
    if not hasattr(P, "_r5"):
        S, D, _ = P.c.shape
        P._r5 = dict(o=P.o[:, :, 0::5], c=P.c[:, :, 4::5], h=P.h.reshape(S, D, 78, 5).max(3),
                     l=P.l.reshape(S, D, 78, 5).min(3), v=P.v.reshape(S, D, 78, 5).sum(3))
    return P._r5

def rsi(x, n):
    """Wilder RSI along last axis, restarted each day (intraday only)."""
    d = np.diff(x, axis=-1, prepend=x[..., :1])
    up = np.clip(d, 0, None); dn = np.clip(-d, 0, None)
    au = np.zeros_like(x); ad = np.zeros_like(x)
    a = 1.0 / n
    for k in range(1, x.shape[-1]):
        au[..., k] = au[..., k - 1] * (1 - a) + up[..., k] * a
        ad[..., k] = ad[..., k - 1] * (1 - a) + dn[..., k] * a
    with np.errstate(all="ignore"):
        r = 100 - 100 / (1 + au / ad)
    r[..., :n] = np.nan
    return r

def ema(x, n):
    a = 2.0 / (n + 1); out = np.empty_like(x); out[..., 0] = x[..., 0]
    for k in range(1, x.shape[-1]):
        out[..., k] = out[..., k - 1] * (1 - a) + x[..., k] * a
    return out

def idx(P, names):
    return np.array([P.idx[n] for n in names if n in P.idx])

INDEX3 = ["SPY", "QQQ", "IWM"]
SECTORS = ["XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLB", "XLU", "XLRE", "XLC"]

def market_trades(P, syms, sig_day, side_day, em, stopk, xm, target_rr=None):
    """one trade per symbol on days with sig_day True. side_day (D,) +/-1; em int or (D,)."""
    ii = idx(P, syms); D = P.nd
    em = np.broadcast_to(em, (D,)); xm_ = np.broadcast_to(xm, (D,))
    rows = []
    for si in ii:
        dd = np.where(sig_day & P.traded[si])[0]
        if not len(dd): continue
        s = np.full(len(dd), si); e = em[dd]; sd = side_day[dd]
        stop = P.c[s, dd, e - 1] - sd * stopk * P.atr[s, dd]
        tgt = None if target_rr is None else P.c[s, dd, e - 1] + sd * target_rr * stopk * P.atr[s, dd]
        rows.append(E.make_trades(s, dd, e, sd, stop, np.full(len(dd), np.nan) if tgt is None else tgt, xm_[dd]))
    return pd.concat(rows, ignore_index=True) if rows else E.make_trades([], [], [], [], [], [], [])

# ================================================================ TIME-OF-DAY / MARKET LEVEL
def s01_intraday_momentum(P, syms=INDEX3, thr=0.0):
    """Gao-Han-Li-Zhou: return prior close -> 10:00 predicts 15:30 -> 16:00. Trade last 30 min in its sign."""
    out = []
    for si in idx(P, syms):
        r = P.c[si, :, M(10, 0) - 1] / P.pclose[si] - 1
        side = np.sign(r); ok = (np.abs(r) > thr) & P.traded[si] & np.isfinite(P.atr[si])
        dd = np.where(ok)[0]; e = M(15, 30); s = np.full(len(dd), si)
        stop = P.c[s, dd, e - 1] - side[dd] * 0.25 * P.atr[s, dd]
        out.append(E.make_trades(s, dd, np.full(len(dd), e), side[dd], stop, np.full(len(dd), np.nan), np.full(len(dd), 389)))
    return pd.concat(out, ignore_index=True)

def s02_noise_area(P, syms=["SPY", "QQQ"], lookback=14, vm=1.0):
    """Zarattini-Aziz-Barbon 'Beat the market': noise band = open x (1 +/- mean |move from open| at that minute over
    14 days); first close outside the band at a :00/:30 check from 10:00 -> enter with it; stop = band/VWAP side; exit 15:59."""
    out = []
    for si in idx(P, syms):
        mv = np.abs(P.c[si] / P.dopen[si][:, None] - 1)              # (D,M)
        cs = np.cumsum(np.vstack([np.zeros((1, 390)), np.nan_to_num(mv)]), 0)
        sig = np.full_like(mv, np.nan); sig[lookback:] = (cs[lookback:-1] - cs[:-lookback - 1]) / lookback
        up = np.fmax(P.dopen[si], P.pclose[si])[:, None] * (1 + vm * sig)
        dn = np.fmin(P.dopen[si], P.pclose[si])[:, None] * (1 - vm * sig)
        for d in np.where(P.traded[si] & np.isfinite(sig[:, 0]))[0]:
            for m in range(30, 361, 30):
                px = P.c[si, d, m - 1]
                if px > up[d, m - 1]:
                    st = min(up[d, m - 1], P.vwap[si, d, m - 1]); side = 1
                elif px < dn[d, m - 1]:
                    st = max(dn[d, m - 1], P.vwap[si, d, m - 1]); side = -1
                else: continue
                if (px - st) * side <= 0: st = px - side * 0.002 * px
                out.append((si, d, m, side, st, np.nan, 389)); break
    a = np.array(out, dtype=object).T if out else [[]] * 7
    return E.make_trades(*[np.array(x, dtype=float) for x in a])

def s03_letf_rebalance(P, syms=INDEX3, thr=0.01):
    """Leveraged-ETF end-of-day rebalancing (Cheng-Madhavan; Bogousslavsky-Muravyev): SPY open->15:00 move > thr ->
    trade the index ETFs in that direction 15:00 -> 15:59."""
    spy = P.s("SPY"); r = P.c[spy, :, M(15, 0) - 1] / P.dopen[spy] - 1
    return market_trades(P, syms, np.abs(r) > thr, np.sign(r), M(15, 0), 0.25, 389)

def s04_opening_drive(P, syms=INDEX3, k=0.25):
    """Opening drive: first 15 min move > k x ATR from the open -> follow from 09:45 to 11:00."""
    out = []
    for si in idx(P, syms):
        r = P.c[si, :, 14] - P.dopen[si]; ok = np.abs(r) > k * P.atr[si]
        side = np.sign(r)
        out.append(market_trades(P, [P.syms[si]], ok, side, 15, 0.25, M(11, 0)))
    return pd.concat(out, ignore_index=True)

def s05_index_gap_fade(P, syms=INDEX3, lo=0.002, hi=0.006):
    """Small index-ETF gaps tend to fill: |gap| in [lo,hi] -> fade at 09:35, target prior close, stop 1 gap beyond, exit 12:00."""
    rows = []
    for si in idx(P, syms):
        g = P.gap[si]; dd = np.where((np.abs(g) >= lo) & (np.abs(g) <= hi) & P.traded[si])[0]
        e = M(9, 35); side = -np.sign(g[dd]); s = np.full(len(dd), si); ref = P.c[s, dd, e - 1]
        gapsz = np.abs(P.dopen[si, dd] - P.pclose[si, dd])
        stop = ref - side * gapsz; tgt = P.pclose[si, dd]
        okk = (tgt - ref) * side > 0
        rows.append(E.make_trades(s[okk], dd[okk], np.full(okk.sum(), e), side[okk], stop[okk], tgt[okk], np.full(okk.sum(), M(12, 0))))
    return pd.concat(rows, ignore_index=True)

def s06_lunch_fade(P, syms=INDEX3 + SECTORS, k=0.6):
    """Lunch-lull reversal: move open->11:30 > k x ATR -> fade 11:30 -> 13:30 (stop 0.3 ATR)."""
    out = []
    for si in idx(P, syms):
        r = P.c[si, :, M(11, 30) - 1] - P.dopen[si]; ok = np.abs(r) > k * P.atr[si]
        out.append(market_trades(P, [P.syms[si]], ok, -np.sign(r), M(11, 30), 0.3, M(13, 30)))
    return pd.concat(out, ignore_index=True)

def s07_power_hour_hod(P, rv=1.5):
    """Power-hour breakout: liquid stock makes a new high of day after 15:00 with relvol >= rv -> long to 15:59, stop 0.3 ATR."""
    etf, stk, lev = masks(P); ok = liquid(P) & stk[:, None] & (relvol(P, M(15, 0)) >= rv)
    hod = np.maximum.accumulate(P.h, 2); prevhod = np.concatenate([P.h[:, :, :1], hod[:, :, :-1]], 2)
    cond = P.c > prevhod
    return first_cross_trades(P, cond, M(15, 0), M(15, 45), 1, lambda s, d, e: atr_stop(P, s, d, e, 1, 0.3), xm=389, ok=ok)

def s08_first_hour_overreaction(P, k=1.0):
    """First-hour overreaction: liquid stock down/up > k x ATR by 10:30 with no gap (|gap| < 1%) -> fade to close, stop 0.5 ATR."""
    etf, stk, lev = masks(P); ok = liquid(P) & stk[:, None] & (np.abs(P.gap) < 0.01)
    r = P.c[:, :, M(10, 30) - 1] - P.dopen; big = ok & (np.abs(r) > k * P.atr)
    s, d = np.where(big); side = -np.sign(r[s, d]); e = np.full(len(s), M(10, 30))
    stop = P.c[s, d, e - 1] - side * 0.5 * P.atr[s, d]
    return build(P, s, d, e, side, stop)

# ================================================================ OPENING RANGE
def s09_orb5_in_play(P, topn=20, stopk=0.10):
    """Zarattini-Aziz 5-minute ORB on 'stocks in play': top-N stocks by first-5-min relative volume (rv>1, ATR>$0.5, px>$5);
    first 5-min candle direction; stop order at OR high (green) / OR low (red); stop = 10% ATR; exit 15:59."""
    etf, stk, lev = masks(P)
    rv = relvol(P, 5); ok = liquid(P) & stk[:, None] & (rv > 1) & (P.atr > 0.5)
    rvm = np.where(ok, rv, -np.inf); rank = (-rvm).argsort(0).argsort(0)
    inplay = ok & (rank < topn)
    c5 = P.c[:, :, 4]; o0 = P.dopen; side = np.sign(c5 - o0)
    orh = P.h[:, :, :5].max(2); orl = P.l[:, :, :5].min(2)
    lvl = np.where(side > 0, orh, orl)
    cond = np.where(side[:, :, None] > 0, P.h > lvl[:, :, None], P.l < lvl[:, :, None])
    f = E.first_true(cond, 5, M(15, 0)); f = np.where(inplay & (side != 0), f, -1)
    s, d = np.where(f >= 0); sd = side[s, d]
    # stop-order fill: assume fill at the level (or open if gapped through) -> model as entry at bar f open
    # conservative: enter at the OPEN of the bar AFTER the break (no intrabar stop-entry fills)
    em = f[s, d] + 1; ref = P.c[s, d, em - 1]
    stop = ref - sd * stopk * P.atr[s, d]
    return build(P, s, d, em, sd, stop, xm=389)

def s10_orb15_relvol(P, rv=2.0, rr=2.0):
    """15-min ORB with relative volume >= rv at 09:45: close beyond OR -> enter, stop other side of OR, target rr x risk, exit 15:55."""
    etf, stk, lev = masks(P); ok = liquid(P) & (relvol(P, 15) >= rv)
    orh = P.h[:, :, :15].max(2); orl = P.l[:, :, :15].min(2)
    up = E.first_true(P.c > orh[:, :, None], 15, M(12, 0)); dn = E.first_true(P.c < orl[:, :, None], 15, M(12, 0))
    up = np.where(ok, up, -1); dn = np.where(ok, dn, -1)
    first_up = (up >= 0) & ((dn < 0) | (up < dn)); first_dn = (dn >= 0) & ((up < 0) | (dn < up))
    rows = []
    for msk, f, sd, st in [(first_up, up, 1, orl), (first_dn, dn, -1, orh)]:
        s, d = np.where(msk); em = f[s, d] + 1; stop = st[s, d]
        rows.append(build(P, s, d, em, sd, stop, rr_target(P, s, d, em, stop, sd, rr)))
    return pd.concat(rows, ignore_index=True)

def s11_orb30_index(P, syms=INDEX3 + ["TQQQ", "SOXL"], mid=True):
    """Classic 30-min ORB on index ETFs: first close beyond the 09:30-10:00 range -> enter, stop at OR midpoint, exit 15:55."""
    ii = idx(P, syms); sub = np.zeros(P.ns, bool); sub[ii] = True
    orh = P.h[:, :, :30].max(2); orl = P.l[:, :, :30].min(2); mid_ = (orh + orl) / 2
    ok = sub[:, None] & P.traded
    up = np.where(ok, E.first_true(P.c > orh[:, :, None], 30, M(14, 0)), -1)
    dn = np.where(ok, E.first_true(P.c < orl[:, :, None], 30, M(14, 0)), -1)
    rows = []
    for f, g, sd, st in [(up, dn, 1, mid_ if mid else orl), (dn, up, -1, mid_ if mid else orh)]:
        msk = (f >= 0) & ((g < 0) | (f < g)); s, d = np.where(msk)
        rows.append(build(P, s, d, f[s, d] + 1, sd, st[s, d]))
    return pd.concat(rows, ignore_index=True)

def s12_orb_failure_fade(P, rv=1.5):
    """Failed ORB: price breaks the 15-min OR high before 10:30, then closes back below the OR midpoint -> short,
    stop = day high so far, exit 15:55 (mirror for the low side)."""
    ok = liquid(P) & (relvol(P, 15) >= rv)
    orh = P.h[:, :, :15].max(2); orl = P.l[:, :, :15].min(2); mid = (orh + orl) / 2
    rows = []
    for sd, brk, back, extreme in [(-1, P.h > orh[:, :, None], P.c < mid[:, :, None], np.maximum.accumulate(P.h, 2)),
                                   (1, P.l < orl[:, :, None], P.c > mid[:, :, None], np.minimum.accumulate(P.l, 2))]:
        b = E.first_true(brk, 15, M(10, 30)); b = np.where(ok, b, -1)
        mins = np.arange(390)[None, None, :]
        cond = back & (mins > b[:, :, None]) & (b[:, :, None] >= 0)
        f = E.first_true(cond, 16, M(12, 0)); s, d = np.where(f >= 0); em = f[s, d] + 1
        stop = extreme[s, d, em - 1]
        rows.append(build(P, s, d, em, sd, stop))
    return pd.concat(rows, ignore_index=True)

# ================================================================ VWAP
def s13_vwap_reclaim_gapdown(P, gap=-0.01, hold=3):
    """Gap-down (<= -1%) liquid stock that closes above VWAP for `hold` consecutive minutes after 10:00 -> long,
    stop = low of day so far, target 2R, exit 15:55."""
    ok = liquid(P) & (P.gap <= gap)
    above = P.c > P.vwap
    run = above.copy()
    for k in range(1, hold): run[:, :, k:] &= above[:, :, :-k]
    lod = np.minimum.accumulate(P.l, 2)
    return first_cross_trades(P, run, M(10, 0), M(14, 0), 1, lambda s, d, e: lod[s, d, e - 1],
                              lambda s, d, e, st: rr_target(P, s, d, e, st, 1, 2.0), ok=ok)

def s14_vwap_reject_gapup(P, gap=0.01, hold=3):
    """Gap-up (>= +1%) liquid stock that closes below VWAP for `hold` minutes after 10:00 -> short, stop HOD, target 2R."""
    ok = liquid(P) & (P.gap >= gap)
    below = P.c < P.vwap; run = below.copy()
    for k in range(1, hold): run[:, :, k:] &= below[:, :, :-k]
    hod = np.maximum.accumulate(P.h, 2)
    return first_cross_trades(P, run, M(10, 0), M(14, 0), -1, lambda s, d, e: hod[s, d, e - 1],
                              lambda s, d, e, st: rr_target(P, s, d, e, st, -1, 2.0), ok=ok)

def s15_vwap_band_revert(P, syms=INDEX3 + SECTORS, z=2.5):
    """VWAP band mean reversion on ETFs: price more than z running std devs (of close-VWAP) from VWAP between 10:30 and 15:00
    -> fade, target VWAP, stop 1.5x the distance, exit 15:55."""
    ii = idx(P, syms); sub = np.zeros(P.ns, bool); sub[ii] = True
    dev = P.c - P.vwap
    n = np.arange(1, 391)[None, None, :]
    sd = np.sqrt(np.cumsum(dev ** 2, 2) / n)
    rows = []
    for side, cond in [(-1, dev > z * sd), (1, dev < -z * sd)]:
        f = np.where(sub[:, None] & P.traded, E.first_true(cond, M(10, 30), M(15, 0)), -1)
        s, d = np.where(f >= 0); em = f[s, d] + 1; ref = P.c[s, d, em - 1]; vw = P.vwap[s, d, em - 1]
        stop = ref - side * 1.5 * np.abs(ref - vw)
        rows.append(build(P, s, d, em, side, stop, vw))
    return pd.concat(rows, ignore_index=True)

def s16_vwap_trend_pullback(P, k=1.0):
    """Trend-day VWAP pullback: stock up > k x ATR from the open at 11:00 and above VWAP the whole 10:00-11:00 hour;
    first touch of VWAP (low <= VWAP) 11:00-14:30 -> long at next bar, stop 0.4 ATR below VWAP, exit 15:55. Mirror short."""
    ok = liquid(P)
    w = slice(M(10, 0), M(11, 0))
    r = P.c[:, :, M(11, 0) - 1] - P.dopen
    rows = []
    for side in (1, -1):
        trend = ok & (side * r > k * P.atr) & np.all(side * (P.c[:, :, w] - P.vwap[:, :, w]) > 0, 2)
        touch = (P.l <= P.vwap) if side == 1 else (P.h >= P.vwap)
        rows.append(first_cross_trades(P, touch, M(11, 0), M(14, 30), side,
                                       lambda s, d, e: P.vwap[s, d, e - 1] - side * 0.4 * P.atr[s, d], ok=trend))
    return pd.concat(rows, ignore_index=True)

# ================================================================ GAPS
def s17_gap_and_go(P, gap=0.03, rv=3.0):
    """Gap-and-go: gap >= 3% and first-5-min relvol >= 3 -> long on a break of the first 5-min high before 10:30,
    stop = first 5-min low, exit 15:55."""
    ok = liquid(P) & (P.gap >= gap) & (relvol(P, 5) >= rv)
    h5 = P.h[:, :, :5].max(2); l5 = P.l[:, :, :5].min(2)
    return first_cross_trades(P, P.c > h5[:, :, None], 5, M(10, 30), 1, lambda s, d, e: l5[s, d], ok=ok)

def s18_gap_fill_fade(P, lo=0.01, hi=0.03, rvmax=1.5):
    """Quiet gap fade: liquid stock gaps up 1-3% on low relvol (< 1.5 at 09:35, a 'no news' proxy) -> short at 09:35,
    target prior close, stop = open + 1 x gap, exit 12:00. Mirror for gap downs."""
    ok = liquid(P) & (relvol(P, 5) < rvmax)
    rows = []
    for side in (-1, 1):
        g = -side * P.gap
        s, d = np.where(ok & (g >= lo) & (g <= hi)); e = np.full(len(s), 5)
        ref = P.c[s, d, 4]; gsz = np.abs(P.dopen[s, d] - P.pclose[s, d])
        stop = P.dopen[s, d] - side * gsz; tgt = P.pclose[s, d]
        good = ((tgt - ref) * side > 0) & ((ref - stop) * side > 0)
        rows.append(build(P, s[good], d[good], e[good], side, stop[good], tgt[good], M(12, 0)))
    return pd.concat(rows, ignore_index=True)

def s19_gapdown_reversal(P, gap=-0.03):
    """Gap-down reversal: gap <= -3%, first 15-min bar closes green (close > open) -> long at 09:45, stop LOD, exit 15:55."""
    ok = liquid(P) & (P.gap <= gap) & (P.c[:, :, 14] > P.dopen)
    s, d = np.where(ok); e = np.full(len(s), 15)
    stop = P.l[s, d, :15].min(1)
    return build(P, s, d, e, 1, stop)

def s20_gapup_first_red(P, gap=0.05):
    """Big gap-up fade: gap >= 5%; after 10:00 the first 5-min bar that closes below the prior 5-min bar's low -> short,
    stop = HOD, target prior close, exit 15:55."""
    ok = liquid(P) & (P.gap >= gap)
    r = resample5(P); cond5 = r["c"][:, :, 1:] < r["l"][:, :, :-1]       # 5-min bar k+1 closes below bar k low
    cond = np.zeros_like(P.c, bool); cond[:, :, (np.arange(1, 78) * 5 + 4)] = cond5
    hod = np.maximum.accumulate(P.h, 2)
    return first_cross_trades(P, cond, M(10, 0), M(14, 0), -1, lambda s, d, e: hod[s, d, e - 1],
                              lambda s, d, e, st: P.pclose[s, d], ok=ok)

def s21_overnight_reversal_xs(P, q=0.1):
    """Cross-sectional overnight->intraday reversal (tug of war): each day at 09:45 short the top-decile gap stocks and
    buy the bottom decile, exit 15:55; stop 1 ATR."""
    etf, stk, lev = masks(P); ok = liquid(P) & stk[:, None]
    g = np.where(ok, P.gap, np.nan)
    hi = np.nanquantile(g, 1 - q, axis=0); lo = np.nanquantile(g, q, axis=0)
    rows = []
    for side, msk in [(-1, ok & (g >= hi[None])), (1, ok & (g <= lo[None]))]:
        s, d = np.where(msk); e = np.full(len(s), 15)
        rows.append(build(P, s, d, e, side, atr_stop(P, s, d, e, side, 1.0)))
    return pd.concat(rows, ignore_index=True)

# ================================================================ CROSS-SECTIONAL / TIME-SERIES MOMENTUM
def s22_xs_morning_momentum(P, n=5, at=M(10, 30)):
    """Cross-sectional intraday momentum: at 10:30 rank liquid stocks by (return since open / ATR%); long top n,
    short bottom n, exit 15:55, stop 0.75 ATR."""
    etf, stk, lev = masks(P); ok = liquid(P) & stk[:, None]
    sc = np.where(ok, ret_from_open(P, at) / P.atrp, np.nan)
    rows = []
    for side in (1, -1):
        v = np.where(np.isfinite(sc), side * sc, -np.inf); rk = (-v).argsort(0).argsort(0)
        s, d = np.where((rk < n) & np.isfinite(sc)); e = np.full(len(s), at)
        rows.append(build(P, s, d, e, side, atr_stop(P, s, d, e, side, 0.75)))
    return pd.concat(rows, ignore_index=True)

def s23_halfhour_periodicity(P, n=5, lags=(1, 2, 3, 4, 5)):
    """Heston-Korajczyk-Sadka periodicity: a stock's return in a half-hour slot on prior days predicts the same slot today.
    For slots 10:00..15:00, long the top-n / short bottom-n by mean same-slot return over the last 5 days; hold 30 min."""
    etf, stk, lev = masks(P); ok = liquid(P) & stk[:, None]
    rows = []
    for k in range(1, 11):                      # slots starting 10:00 .. 14:30
        a, b = 30 * k, 30 * k + 29
        rs = P.c[:, :, b] / P.c[:, :, a - 1] - 1
        sig = np.nanmean(np.stack([E.shift(rs, L) for L in lags]), 0)
        sig = np.where(ok, sig, np.nan)
        for side in (1, -1):
            v = np.where(np.isfinite(sig), side * sig, -np.inf); rk = (-v).argsort(0).argsort(0)
            s, d = np.where((rk < n) & np.isfinite(sig)); e = np.full(len(s), a)
            rows.append(build(P, s, d, e, side, atr_stop(P, s, d, e, side, 0.3), xm=np.full(len(s), b)))
    return pd.concat(rows, ignore_index=True)

def s24_stock_last_halfhour(P, thr=0.5):
    """Stock-level intraday momentum: liquid stock whose prior-close->10:00 return exceeds thr x ATR% -> trade 15:30-15:59
    in that direction, stop 0.25 ATR."""
    ok = liquid(P)
    r = P.c[:, :, 29] / P.pclose - 1
    msk = ok & (np.abs(r) > thr * P.atrp)
    s, d = np.where(msk); side = np.sign(r[s, d]); e = np.full(len(s), M(15, 30))
    return build(P, s, d, e, side, atr_stop(P, s, d, e, side, 0.25), xm=np.full(len(s), 389))

def s25_prior_day_loser_bounce(P, q=0.05):
    """Short-term reversal: buy the prior day's bottom-5% liquid stocks (by return / ATR%) at 10:00 if they open
    above yesterday's low; exit 15:55, stop 0.75 ATR."""
    etf, stk, lev = masks(P); ok = liquid(P) & stk[:, None]
    pr = E.shift(P.dret / P.atrp, 1); pr = np.where(ok, pr, np.nan)
    lo = np.nanquantile(pr, q, axis=0)
    pl = E.shift(P.dlow, 1)
    msk = ok & (pr <= lo[None]) & (P.dopen > pl)
    s, d = np.where(msk); e = np.full(len(s), 30)
    return build(P, s, d, e, 1, atr_stop(P, s, d, e, 1, 0.75))

# ================================================================ LEAD-LAG / LEADING INDICATORS
def s26_semis_lead_qqq(P, thr=0.003, look=15, hold=30):
    """Semis lead: when SMH's last-15-min return beats QQQ's by > thr (10:00-15:00, :00/:15/:30/:45 checks) -> trade QQQ
    in SMH's direction for 30 minutes, stop 0.2 ATR; one trade per day."""
    smh, q = P.s("SMH"), P.s("QQQ"); out = []
    for d in np.where(P.traded[smh] & P.traded[q] & np.isfinite(P.atr[q]))[0]:
        for m in range(30, M(15, 0), 15):
            rs = P.c[smh, d, m - 1] / P.c[smh, d, m - 1 - look] - 1; rq = P.c[q, d, m - 1] / P.c[q, d, m - 1 - look] - 1
            if abs(rs - rq) > thr and np.sign(rs) != 0 and abs(rs) > abs(rq):
                side = np.sign(rs); st = P.c[q, d, m - 1] - side * 0.2 * P.atr[q, d]
                out.append((q, d, m, side, st, np.nan, m + hold - 1)); break
    a = np.array(out, float).T
    return E.make_trades(*a)

def s27_vxx_spike_fade(P, thr=0.08):
    """VXX spike fade: VXX up >= thr from prior close by 11:00 and below its HOD -> short VXX at 11:00, stop at HOD, exit 15:55."""
    v = P.s("VXX"); r = P.c[v, :, M(11, 0) - 1] / P.pclose[v] - 1
    dd = np.where((r >= thr) & P.traded[v])[0]; s = np.full(len(dd), v); e = np.full(len(dd), M(11, 0))
    stop = np.maximum.accumulate(P.h[v, dd, :M(11, 0)], 1)[:, -1]
    return build(P, s, dd, e, -1, stop)

def s28_vxx_riskoff_follow(P, thr=0.04):
    """Risk-off follow: VXX up >= thr vs prior close and SPY below VWAP at 11:00 -> short SPY/QQQ/IWM to 15:55, stop 0.35 ATR."""
    v, spy = P.s("VXX"), P.s("SPY"); m = M(11, 0)
    sig = (P.c[v, :, m - 1] / P.pclose[v] - 1 >= thr) & (P.c[spy, :, m - 1] < P.vwap[spy, :, m - 1])
    return market_trades(P, INDEX3, sig, -np.ones(P.nd), m, 0.35, EOD)

def s29_credit_lead(P, thr=0.002):
    """Credit leads equity: HYG down > thr vs prior close and below VWAP at 11:00 while SPY is within +/-0.3% of its
    prior close -> short SPY to 15:55 (mirror long when HYG up). Stop 0.35 ATR."""
    h, spy = P.s("HYG"), P.s("SPY"); m = M(11, 0)
    rh = P.c[h, :, m - 1] / P.pclose[h] - 1; rs = P.c[spy, :, m - 1] / P.pclose[spy] - 1
    dn = (rh < -thr) & (P.c[h, :, m - 1] < P.vwap[h, :, m - 1]) & (np.abs(rs) < 0.003)
    up = (rh > thr) & (P.c[h, :, m - 1] > P.vwap[h, :, m - 1]) & (np.abs(rs) < 0.003)
    side = np.where(dn, -1, 1)
    return market_trades(P, ["SPY"], dn | up, side, m, 0.35, EOD)

def breadth(P, m):
    etf, stk, lev = masks(P); ok = P.traded & stk[:, None]
    above = (P.c[:, :, m - 1] > P.vwap[:, :, m - 1]) & ok
    return above.sum(0) / np.maximum(ok.sum(0), 1)

def s30_breadth_vwap(P, hi=0.8, at=M(10, 30)):
    """Breadth thrust proxy: share of universe stocks above their VWAP at 10:30 >= hi -> long SPY/QQQ/IWM to 15:55;
    <= 1-hi -> short. Stop 0.35 ATR."""
    b = breadth(P, at); sig = (b >= hi) | (b <= 1 - hi); side = np.where(b >= hi, 1, -1)
    return market_trades(P, INDEX3, sig, side, at, 0.35, EOD)

def s31_risk_on_pairs(P, thr=0.004):
    """Risk appetite: XLY-XLP and IWM-SPY returns since the open at 10:30 both > thr -> long IWM/QQQ; both < -thr -> short.
    Exit 15:55, stop 0.35 ATR."""
    m = M(10, 30); r = lambda n: P.c[P.s(n), :, m - 1] / P.dopen[P.s(n)] - 1
    a = r("XLY") - r("XLP"); b = r("IWM") - r("SPY")
    sig = ((a > thr) & (b > thr)) | ((a < -thr) & (b < -thr)); side = np.sign(a)
    return market_trades(P, ["IWM", "QQQ"], sig, side, m, 0.35, EOD)

def s32_oil_energy_catchup(P, thr=0.01):
    """Oil leads energy equities: USO move since open at 10:00 > thr while XLE has moved < 40% of it -> trade XLE/XOP/OIH
    in oil's direction to 15:55, stop 0.35 ATR."""
    m = 30; u = P.s("USO"); ru = P.c[u, :, m - 1] / P.dopen[u] - 1; out = []
    for n in ["XLE", "XOP", "OIH"]:
        if n not in P.idx: continue
        i = P.s(n); re_ = P.c[i, :, m - 1] / P.dopen[i] - 1
        sig = (np.abs(ru) > thr) & (np.sign(re_) * np.sign(ru) * np.abs(re_) < 0.4 * np.abs(ru))
        out.append(market_trades(P, [n], sig, np.sign(ru), m, 0.35, EOD))
    return pd.concat(out, ignore_index=True)

def s33_sector_rs_momentum(P, at=M(10, 30)):
    """Sector relative strength: at 10:30 long the strongest sector SPDR and short the weakest (return since open), exit 15:55, stop 0.5 ATR."""
    ii = idx(P, SECTORS); r = P.c[ii, :, at - 1] / P.dopen[ii] - 1; r = np.where(P.traded[ii], r, np.nan)
    ok = np.isfinite(r).sum(0) >= 8; rows = []
    for side, f in [(1, np.nanargmax), (-1, np.nanargmin)]:
        dd = np.where(ok)[0]; k = f(r[:, dd], 0); s = ii[k]; e = np.full(len(dd), at)
        rows.append(build(P, s, dd, e, side, atr_stop(P, s, dd, e, side, 0.5)))
    return pd.concat(rows, ignore_index=True)

def s34_sector_eod_reversal(P, at=M(15, 0)):
    """Late-day sector mean reversion: at 15:00 short the strongest sector SPDR (since open), buy the weakest, exit 15:59, stop 0.25 ATR."""
    ii = idx(P, SECTORS); r = P.c[ii, :, at - 1] / P.dopen[ii] - 1; r = np.where(P.traded[ii], r, np.nan)
    ok = np.isfinite(r).sum(0) >= 8; rows = []
    for side, f in [(-1, np.nanargmax), (1, np.nanargmin)]:
        dd = np.where(ok)[0]; k = f(r[:, dd], 0); s = ii[k]; e = np.full(len(dd), at)
        rows.append(build(P, s, dd, e, side, atr_stop(P, s, dd, e, side, 0.25), xm=np.full(len(dd), 389)))
    return pd.concat(rows, ignore_index=True)

# ================================================================ CALENDAR
FOMC = pd.to_datetime("""2021-01-27 2021-03-17 2021-04-28 2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15
2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14 2023-02-01 2023-03-22 2023-05-03
2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13 2024-01-31 2024-03-20 2024-05-01 2024-06-12 2024-07-31 2024-09-18
2025-03-19 2025-05-07 2025-06-18 2025-07-30 2025-09-17 2025-10-29 2025-12-10 2026-01-28 2026-03-18 2026-04-29 2026-06-17
2026-07-29 2026-09-16 2026-10-28 2026-12-09""".split())

def s35_turn_of_month(P, syms=INDEX3):
    """Turn of month: long index ETFs 09:45 -> 15:55 on the last trading day of the month and the first 3 of the next. Stop 0.5 ATR."""
    dt = P.dates; mo = dt.to_period("M"); pos = pd.Series(np.arange(len(dt))).groupby(mo.values).rank().values
    last = np.r_[mo[1:] != mo[:-1], True]
    sig = last | (pos <= 3)
    return market_trades(P, syms, sig, np.ones(P.nd), 15, 0.5, EOD)

def s36_pre_fomc(P, syms=INDEX3):
    """Pre-FOMC drift (Lucca-Moench): long index ETFs 09:45 -> 13:55 on FOMC announcement days (before the 14:00 statement). Stop 0.4 ATR."""
    sig = np.isin(P.dates.normalize(), FOMC)
    return market_trades(P, syms, sig, np.ones(P.nd), 15, 0.4, M(13, 55))

def s37_pre_holiday(P, syms=INDEX3):
    """Pre-holiday effect: long index ETFs 09:45 -> 15:55 on the last full session before a market holiday (gap of
    > 1 weekday to the next session, or next session missing a weekday). Stop 0.5 ATR."""
    dt = P.dates; nxt = np.r_[dt[1:], dt[-1] + pd.Timedelta(days=1)]
    bd = np.array([np.busday_count(a.date(), b.date()) for a, b in zip(dt, pd.DatetimeIndex(nxt))])
    sig = bd > 1
    # sessions adjacent to the locked block / half days dropped from the calendar are not holidays
    lock = (dt >= pd.Timestamp("2024-10-25")) & (dt <= pd.Timestamp("2025-03-07"))
    return market_trades(P, syms, sig & ~lock, np.ones(P.nd), 15, 0.5, EOD)

def s38_opex_pin(P, syms=["SPY", "QQQ"], k=0.5):
    """Monthly opex pinning: on the 3rd Friday, if the ETF is > k x ATR from its open at 13:00, fade toward the open
    (target = open) until 15:59. Stop 0.3 ATR."""
    dt = P.dates; third_fri = (dt.weekday == 4) & (dt.day >= 15) & (dt.day <= 21)
    out = []
    for n in syms:
        i = P.s(n); r = P.c[i, :, M(13, 0) - 1] - P.dopen[i]
        sig = third_fri & (np.abs(r) > k * P.atr[i])
        out.append(market_trades(P, [n], sig, -np.sign(r), M(13, 0), 0.3, 389))
    t = pd.concat(out, ignore_index=True)
    t["target"] = P.dopen[t.sym.values, t.day.values]
    return t

# ================================================================ TECHNICAL CLASSICS (5-min)
def s39_rsi2_5min(P, syms=INDEX3 + SECTORS, lo=5):
    """Connors-style RSI(2) on 5-min bars: RSI2 < lo while the close is above the session VWAP (trend filter) between
    10:00 and 15:00 -> long, time exit 30 min later (cap 15:55); stop 0.3 ATR. Mirror short for RSI2 > 100-lo below VWAP."""
    r = resample5(P); ii = idx(P, syms)
    c5 = r["c"][ii]; R2 = rsi(c5, 2); vw5 = P.vwap[ii][:, :, 4::5]
    rows = []
    for side, cond in [(1, (R2 < lo) & (c5 > vw5)), (-1, (R2 > 100 - lo) & (c5 < vw5))]:
        cm = np.zeros((len(ii), P.nd, 390), bool); cm[:, :, 4::5] = cond
        cm &= P.traded[ii][:, :, None]
        f = E.first_true(cm, M(10, 0), M(15, 0)); s_, d = np.where(f >= 0); s = ii[s_]; em = f[s_, d] + 1
        rows.append(build(P, s, d, em, side, atr_stop(P, s, d, em, side, 0.3), xm=np.minimum(em + 29, EOD)))
    return pd.concat(rows, ignore_index=True)

def s40_bb_squeeze(P, n=20, look=50):
    """Bollinger squeeze breakout on 5-min bars (liquid stocks, relvol >= 1.5): BB(20,2) width at its lowest of the last
    50 bars, then a close outside the band between 10:30 and 14:30 -> follow, stop = BB middle, exit 15:55."""
    ok = liquid(P) & (relvol(P, M(10, 30)) >= 1.5)
    r = resample5(P); c5 = r["c"]
    # rolling over the concatenated sessions (bars from the prior day count toward the 20/50-bar windows)
    S, D, K = c5.shape; flat = c5.reshape(S, D * K).astype(np.float64)
    def rmean(x, w):
        cs = np.cumsum(np.nan_to_num(x), 1); cs = np.concatenate([np.zeros((S, 1)), cs], 1)
        out = np.full_like(x, np.nan); out[:, w - 1:] = (cs[:, w:] - cs[:, :-w]) / w; return out
    def rmin(x, w):
        out = x.copy()
        for k in range(1, w): out[:, k:] = np.fmin(out[:, k:], x[:, :-k])
        out[:, :w - 1] = np.nan; return out
    mid = rmean(flat, n); sd = np.sqrt(np.maximum(rmean(flat ** 2, n) - mid ** 2, 0))
    width = (4 * sd / mid); minw = rmin(width, look)
    sq = np.concatenate([np.zeros((S, 1), bool), (width <= minw * 1.0001)[:, :-1]], 1)   # squeeze on the prior bar
    up = sq & (flat > mid + 2 * sd); dn = sq & (flat < mid - 2 * sd)
    rows = []
    for side, cond in [(1, up), (-1, dn)]:
        cm = np.zeros((S, D, 390), bool); cm[:, :, 4::5] = cond.reshape(S, D, K)
        midm = np.full((S, D, 390), np.nan, np.float32); midm[:, :, 4::5] = mid.reshape(S, D, K)
        f = E.first_true(cm, M(10, 30), M(14, 30)); f = np.where(ok, f, -1)
        s, d = np.where(f >= 0); em = f[s, d] + 1; st = midm[s, d, em - 1]
        good = (P.c[s, d, em - 1] - st) * side > 0
        rows.append(build(P, s[good], d[good], em[good], side, st[good]))
    return pd.concat(rows, ignore_index=True)

def s41_inside_open(P, rv=1.5):
    """Opening inside bar: the second 15-min bar (09:45-10:00) is inside the first; a close beyond the first bar's
    range before 11:30 -> follow, stop = the other side of the inside bar, target 2R, exit 15:55."""
    ok = liquid(P) & (relvol(P, 30) >= rv)
    h1, l1 = P.h[:, :, :15].max(2), P.l[:, :, :15].min(2); h2, l2 = P.h[:, :, 15:30].max(2), P.l[:, :, 15:30].min(2)
    ins = ok & (h2 <= h1) & (l2 >= l1)
    up = np.where(ins, E.first_true(P.c > h1[:, :, None], 30, M(11, 30)), -1)
    dn = np.where(ins, E.first_true(P.c < l1[:, :, None], 30, M(11, 30)), -1)
    rows = []
    for f, g, side, st in [(up, dn, 1, l2), (dn, up, -1, h2)]:
        s, d = np.where((f >= 0) & ((g < 0) | (f < g))); em = f[s, d] + 1; stop = st[s, d]
        rows.append(build(P, s, d, em, side, stop, rr_target(P, s, d, em, stop, side, 2.0)))
    return pd.concat(rows, ignore_index=True)

def _hod_break(P, side, rv, start):
    ok = liquid(P) & (relvol(P, start) >= rv)
    if side == 1:
        ext = np.maximum.accumulate(P.h, 2); cond = P.c[:, :, 1:] > ext[:, :, :-1]
    else:
        ext = np.minimum.accumulate(P.l, 2); cond = P.c[:, :, 1:] < ext[:, :, :-1]
    cond = np.concatenate([np.zeros_like(cond[:, :, :1]), cond], 2)
    return first_cross_trades(P, cond, start, M(15, 0), side, lambda s, d, e: atr_stop(P, s, d, e, side, 0.3), ok=ok)

def s42_hod_break_midday(P, rv=2.0):
    """Midday high-of-day break: liquid stock with relvol >= 2 at 11:00 closes above its HOD after 11:00 -> long, stop 0.3 ATR, exit 15:55."""
    return _hod_break(P, 1, rv, M(11, 0))

def s43_lod_break_midday(P, rv=2.0):
    """Midday low-of-day break short (mirror of s42)."""
    return _hod_break(P, -1, rv, M(11, 0))

def s44_red_to_green(P, gap=-0.01, rv=1.5):
    """Red-to-green: gap-down (<= -1%) liquid stock crosses above the prior close between 09:45 and 12:00 with relvol >= 1.5
    -> long, stop LOD, target 2R, exit 15:55."""
    ok = liquid(P) & (P.gap <= gap) & (relvol(P, 15) >= rv)
    lod = np.minimum.accumulate(P.l, 2)
    return first_cross_trades(P, P.c > P.pclose[:, :, None], 15, M(12, 0), 1, lambda s, d, e: lod[s, d, e - 1],
                              lambda s, d, e, st: rr_target(P, s, d, e, st, 1, 2.0), ok=ok)

def s45_open_exhaustion(P, k=0.6):
    """Opening exhaustion: first-5-min range > k x ATR on a gap in the same direction (|gap| > 1%) -> fade at 09:35,
    stop = the first-5-min extreme, time exit 10:30."""
    ok = liquid(P) & (np.abs(P.gap) > 0.01)
    h5, l5 = P.h[:, :, :5].max(2), P.l[:, :, :5].min(2); rng = h5 - l5
    mv = P.c[:, :, 4] - P.dopen
    msk = ok & (rng > k * P.atr) & (np.sign(mv) == np.sign(P.gap))
    s, d = np.where(msk); side = -np.sign(mv[s, d]); e = np.full(len(s), 5)
    stop = np.where(side < 0, h5[s, d], l5[s, d])
    return build(P, s, d, e, side, stop, xm=np.full(len(s), M(10, 30)))

def s46_ema_pullback_inplay(P, rv=2.0):
    """EMA(9/20) 5-min pullback in stocks in play: relvol >= 2 at 10:00, EMA9 > EMA20 and price above VWAP; a 5-min bar
    whose low touches EMA20 and closes above EMA9 (10:00-14:00) -> long, stop 0.3 ATR below EMA20, target 2R. Mirror short."""
    ok = liquid(P) & (relvol(P, 30) >= rv)
    r = resample5(P); c5, h5, l5 = r["c"], r["h"], r["l"]
    e9, e20 = ema(c5.astype(np.float64), 9), ema(c5.astype(np.float64), 20)
    vw5 = P.vwap[:, :, 4::5]
    rows = []
    for side in (1, -1):
        if side == 1: cond = (e9 > e20) & (c5 > vw5) & (l5 <= e20) & (c5 > e9)
        else: cond = (e9 < e20) & (c5 < vw5) & (h5 >= e20) & (c5 < e9)
        cm = np.zeros(P.c.shape, bool); cm[:, :, 4::5] = cond
        e20m = np.full(P.c.shape, np.nan, np.float32); e20m[:, :, 4::5] = e20
        f = np.where(ok, E.first_true(cm, M(10, 0), M(14, 0)), -1)
        s, d = np.where(f >= 0); em = f[s, d] + 1
        stop = e20m[s, d, em - 1] - side * 0.3 * P.atr[s, d]
        rows.append(build(P, s, d, em, side, stop, rr_target(P, s, d, em, stop, side, 2.0)))
    return pd.concat(rows, ignore_index=True)

def s47_late_trend_moc(P, k=1.0):
    """Late-day trend into the close (MOC-imbalance proxy): liquid stock whose 14:00->15:30 move exceeds 0.5 x k x ATR
    and closes within 10% of that window's high (low) -> follow 15:30 -> 15:59, stop 0.2 ATR."""
    ok = liquid(P)
    a, b = M(14, 0), M(15, 30)
    mv = P.c[:, :, b - 1] - P.c[:, :, a - 1]
    hi = P.h[:, :, a:b].max(2); lo = P.l[:, :, a:b].min(2)
    up = ok & (mv > 0.5 * k * P.atr) & (P.c[:, :, b - 1] >= hi - 0.1 * (hi - lo))
    dn = ok & (mv < -0.5 * k * P.atr) & (P.c[:, :, b - 1] <= lo + 0.1 * (hi - lo))
    rows = []
    for side, msk in [(1, up), (-1, dn)]:
        s, d = np.where(msk); e = np.full(len(s), b)
        rows.append(build(P, s, d, e, side, atr_stop(P, s, d, e, side, 0.2), xm=np.full(len(s), 389)))
    return pd.concat(rows, ignore_index=True)

def s48_volume_climax_fade(P, vmult=8.0, mv=0.01):
    """Volume climax reversal: after 10:00, a 1-min bar with volume >= 8x the average 1-min volume (20-day) and a move >= 1%
    over the last 5 minutes -> fade at the next bar, stop = the climax bar's extreme, exit 30 min later (cap 15:55)."""
    ok = liquid(P)
    avg1 = (P.advol / 390.0)[:, :, None]
    r5 = np.full(P.c.shape, np.nan, np.float32); r5[:, :, 5:] = P.c[:, :, 5:] / P.c[:, :, :-5] - 1
    rows = []
    for side, cond in [(-1, (P.v >= vmult * avg1) & (r5 >= mv)), (1, (P.v >= vmult * avg1) & (r5 <= -mv))]:
        f = np.where(ok, E.first_true(cond, M(10, 0), M(15, 15)), -1)
        s, d = np.where(f >= 0); em = f[s, d] + 1
        stop = np.where(side < 0, P.h[s, d, em - 1], P.l[s, d, em - 1])
        good = (P.c[s, d, em - 1] - stop) * side > 0
        rows.append(build(P, s[good], d[good], em[good], side, stop[good], xm=np.minimum(em[good] + 29, EOD)))
    return pd.concat(rows, ignore_index=True)

def s49_uvxy_decay(P):
    """Volatility-ETP decay: short UVXY at 10:30 when SPY is above its VWAP and up on the day; exit 15:55, stop 0.5 ATR."""
    spy = P.s("SPY"); m = M(10, 30)
    sig = (P.c[spy, :, m - 1] > P.vwap[spy, :, m - 1]) & (P.c[spy, :, m - 1] > P.dopen[spy])
    return market_trades(P, ["UVXY"], sig, -np.ones(P.nd), m, 0.5, EOD)

def s50_safe_haven(P, thr=0.01):
    """Safe-haven rotation: SPY down >= 1% from its prior close at 11:00 -> long TLT and GLD to 15:55, stop 0.5 ATR."""
    spy = P.s("SPY"); m = M(11, 0)
    sig = P.c[spy, :, m - 1] / P.pclose[spy] - 1 <= -thr
    return market_trades(P, ["TLT", "GLD"], sig, np.ones(P.nd), m, 0.5, EOD)

def s51_earnings_gap_drift(P, gap=0.05, rv=5.0):
    """Earnings-type gap drift: |gap| >= 5% with first-15-min relvol >= 5 (an earnings/news proxy) -> at 10:00 trade in
    the gap direction if price is beyond the 15-min OR in that direction, stop = other side of the 30-min range, exit 15:55."""
    ok = liquid(P) & (np.abs(P.gap) >= gap) & (relvol(P, 15) >= rv)
    orh, orl = P.h[:, :, :15].max(2), P.l[:, :, :15].min(2); c = P.c[:, :, 29]
    h30, l30 = P.h[:, :, :30].max(2), P.l[:, :, :30].min(2)
    rows = []
    for side, msk, st in [(1, ok & (P.gap > 0) & (c > orh), l30), (-1, ok & (P.gap < 0) & (c < orl), h30)]:
        s, d = np.where(msk); e = np.full(len(s), 30)
        rows.append(build(P, s, d, e, side, st[s, d]))
    return pd.concat(rows, ignore_index=True)

# ---------------------------------------------------------------- registry: name -> (fn, [configs]) ; first = default
GRID = {
    "s01_intraday_momentum": (s01_intraday_momentum, [{}, {"thr": 0.005}]),
    "s02_noise_area": (s02_noise_area, [{}, {"vm": 1.5}]),
    "s03_letf_rebalance": (s03_letf_rebalance, [{}, {"thr": 0.005}, {"thr": 0.015}]),
    "s04_opening_drive": (s04_opening_drive, [{}, {"k": 0.4}]),
    "s05_index_gap_fade": (s05_index_gap_fade, [{}, {"lo": 0.001, "hi": 0.004}]),
    "s06_lunch_fade": (s06_lunch_fade, [{}, {"k": 1.0}]),
    "s07_power_hour_hod": (s07_power_hour_hod, [{}, {"rv": 2.5}]),
    "s08_first_hour_overreaction": (s08_first_hour_overreaction, [{}, {"k": 1.5}]),
    "s09_orb5_in_play": (s09_orb5_in_play, [{}, {"stopk": 0.2}]),
    "s10_orb15_relvol": (s10_orb15_relvol, [{}, {"rr": 99.0}]),
    "s11_orb30_index": (s11_orb30_index, [{}, {"mid": False}]),
    "s12_orb_failure_fade": (s12_orb_failure_fade, [{}, {"rv": 1.0}]),
    "s13_vwap_reclaim_gapdown": (s13_vwap_reclaim_gapdown, [{}, {"gap": -0.02}]),
    "s14_vwap_reject_gapup": (s14_vwap_reject_gapup, [{}, {"gap": 0.02}]),
    "s15_vwap_band_revert": (s15_vwap_band_revert, [{}, {"z": 3.0}]),
    "s16_vwap_trend_pullback": (s16_vwap_trend_pullback, [{}, {"k": 0.6}]),
    "s17_gap_and_go": (s17_gap_and_go, [{}, {"gap": 0.05, "rv": 5.0}]),
    "s18_gap_fill_fade": (s18_gap_fill_fade, [{}, {"lo": 0.005, "hi": 0.02}]),
    "s19_gapdown_reversal": (s19_gapdown_reversal, [{}, {"gap": -0.05}]),
    "s20_gapup_first_red": (s20_gapup_first_red, [{}, {"gap": 0.08}]),
    "s21_overnight_reversal_xs": (s21_overnight_reversal_xs, [{}, {"q": 0.05}]),
    "s22_xs_morning_momentum": (s22_xs_morning_momentum, [{}, {"at": M(10, 0)}]),
    "s23_halfhour_periodicity": (s23_halfhour_periodicity, [{}]),
    "s24_stock_last_halfhour": (s24_stock_last_halfhour, [{}, {"thr": 1.0}]),
    "s25_prior_day_loser_bounce": (s25_prior_day_loser_bounce, [{}, {"q": 0.02}]),
    "s26_semis_lead_qqq": (s26_semis_lead_qqq, [{}, {"thr": 0.005}]),
    "s27_vxx_spike_fade": (s27_vxx_spike_fade, [{}, {"thr": 0.05}]),
    "s28_vxx_riskoff_follow": (s28_vxx_riskoff_follow, [{}, {"thr": 0.06}]),
    "s29_credit_lead": (s29_credit_lead, [{}, {"thr": 0.003}]),
    "s30_breadth_vwap": (s30_breadth_vwap, [{}, {"hi": 0.7}]),
    "s31_risk_on_pairs": (s31_risk_on_pairs, [{}, {"thr": 0.002}]),
    "s32_oil_energy_catchup": (s32_oil_energy_catchup, [{}, {"thr": 0.015}]),
    "s33_sector_rs_momentum": (s33_sector_rs_momentum, [{}, {"at": M(10, 0)}]),
    "s34_sector_eod_reversal": (s34_sector_eod_reversal, [{}]),
    "s35_turn_of_month": (s35_turn_of_month, [{}]),
    "s36_pre_fomc": (s36_pre_fomc, [{}]),
    "s37_pre_holiday": (s37_pre_holiday, [{}]),
    "s38_opex_pin": (s38_opex_pin, [{}, {"k": 0.3}]),
    "s39_rsi2_5min": (s39_rsi2_5min, [{}, {"lo": 10}]),
    "s40_bb_squeeze": (s40_bb_squeeze, [{}]),
    "s41_inside_open": (s41_inside_open, [{}, {"rv": 1.0}]),
    "s42_hod_break_midday": (s42_hod_break_midday, [{}, {"rv": 3.0}]),
    "s43_lod_break_midday": (s43_lod_break_midday, [{}, {"rv": 3.0}]),
    "s44_red_to_green": (s44_red_to_green, [{}, {"gap": -0.02}]),
    "s45_open_exhaustion": (s45_open_exhaustion, [{}, {"k": 0.9}]),
    "s46_ema_pullback_inplay": (s46_ema_pullback_inplay, [{}, {"rv": 3.0}]),
    "s47_late_trend_moc": (s47_late_trend_moc, [{}, {"k": 1.5}]),
    "s48_volume_climax_fade": (s48_volume_climax_fade, [{}, {"vmult": 15.0}]),
    "s49_uvxy_decay": (s49_uvxy_decay, [{}]),
    "s50_safe_haven": (s50_safe_haven, [{}, {"thr": 0.015}]),
    "s51_earnings_gap_drift": (s51_earnings_gap_drift, [{}, {"rv": 3.0}]),
}
