"""Round-3 setups: new angle 'large-move events' (rounds 1-2 showed costs of 4-10 bp/trade kill small edges, so target
situations where the expected move is many times the cost). Pre-registered in PREREG.md 'Addendum: round 3' before scoring."""
import numpy as np, pandas as pd
import engine as E
from setups import (M, EOD, masks, liquid, relvol, ret_from_open, build, first_cross_trades, atr_stop, rr_target,
                    idx, INDEX3, SECTORS, market_trades)

def hi20(P): return np.fmax.reduce(np.stack([E.shift(P.dhigh, k) for k in range(1, 21)]), axis=0)   # prior 20 sessions
def lo20(P): return np.fmin.reduce(np.stack([E.shift(P.dlow, k) for k in range(1, 21)]), axis=0)

def t01_event_day2(P, gap=0.05, drv=3.0):
    """Post-event day 2: yesterday |gap| >= 5%, yesterday's volume >= 3x its 20-day average, and it closed in the top (bottom)
    25% of its range in the gap direction. Today: long on the first 1-min close above both
    yesterday's close and the 09:30-10:00 high (10:00-12:00); stop = 30-min low; exit 15:55. Mirror short."""
    ok = liquid(P)
    yg, yv = E.shift(P.gap, 1), E.shift(P.dvol / P.advol, 1)
    ypos = E.shift((P.dclose - P.dlow) / (P.dhigh - P.dlow), 1)
    h30, l30 = P.h[:, :, :30].max(2), P.l[:, :, :30].min(2)
    rows = []
    for side in (1, -1):
        cand = ok & (side * yg >= gap) & (yv >= drv) & ((ypos >= 0.75) if side == 1 else (ypos <= 0.25))
        cond = (P.c > h30[:, :, None]) & (P.c > P.pclose[:, :, None]) if side == 1 else (P.c < l30[:, :, None]) & (P.c < P.pclose[:, :, None])
        st = l30 if side == 1 else h30
        rows.append(first_cross_trades(P, cond, 30, M(12, 0), side, lambda s, d, e: st[s, d], ok=cand))
    return pd.concat(rows, ignore_index=True)

def t02_inplay_trend(P, rv=3.0, k=1.0):
    """In-play trend continuation: at 11:00, relvol >= 3, move from the open >= k x ATR, above VWAP and in the top 20% of the
    day's range -> long 11:00 -> 15:55, stop = VWAP (at least 0.2 ATR away). Mirror short."""
    ok = liquid(P) & (relvol(P, M(11, 0)) >= rv); m = M(11, 0)
    px = P.c[:, :, m - 1]; vw = P.vwap[:, :, m - 1]; r = px - P.dopen
    hi, lo = P.h[:, :, :m].max(2), P.l[:, :, :m].min(2); pos = (px - lo) / (hi - lo)
    rows = []
    for side, msk in [(1, ok & (r >= k * P.atr) & (px > vw) & (pos >= 0.8)), (-1, ok & (r <= -k * P.atr) & (px < vw) & (pos <= 0.2))]:
        s, d = np.where(msk); e = np.full(len(s), m)
        stop = np.where(side == 1, np.fmin(vw[s, d], px[s, d] - 0.2 * P.atr[s, d]), np.fmax(vw[s, d], px[s, d] + 0.2 * P.atr[s, d]))
        rows.append(build(P, s, d, e, side, stop))
    return pd.concat(rows, ignore_index=True)

def t03_breakaway_gap(P, gap=0.02, rv=2.0):
    """Breakaway gap: open above the prior 20-day high with gap >= 2% and relvol(09:45) >= 2; at 09:45 long if the price is above
    the 15-min range midpoint; stop = 15-min low; exit 15:55. Mirror short below the 20-day low."""
    ok = liquid(P) & (relvol(P, 15) >= rv); H, L = hi20(P), lo20(P)
    h15, l15 = P.h[:, :, :15].max(2), P.l[:, :, :15].min(2); mid = (h15 + l15) / 2; px = P.c[:, :, 14]
    rows = []
    for side, msk, st in [(1, ok & (P.gap >= gap) & (P.dopen > H) & (px > mid), l15), (-1, ok & (P.gap <= -gap) & (P.dopen < L) & (px < mid), h15)]:
        s, d = np.where(msk); e = np.full(len(s), 15)
        rows.append(build(P, s, d, e, side, st[s, d]))
    return pd.concat(rows, ignore_index=True)

def t04_20d_breakout(P, rv=2.0):
    """Intraday 20-day breakout: opened inside the prior 20-day range; first 1-min close above the 20-day high between 10:00 and
    14:30 with relvol >= 2 at 10:00 -> long, stop 0.5 ATR, exit 15:55. Mirror short at the 20-day low."""
    ok = liquid(P) & (relvol(P, 30) >= rv); H, L = hi20(P), lo20(P)
    rows = []
    for side, cand, cond in [(1, ok & (P.dopen < H), P.c > H[:, :, None]), (-1, ok & (P.dopen > L), P.c < L[:, :, None])]:
        rows.append(first_cross_trades(P, cond, M(10, 0), M(14, 30), side, lambda s, d, e: atr_stop(P, s, d, e, side, 0.5), ok=cand))
    return pd.concat(rows, ignore_index=True)

def t05_vxx_gap_fade(P, gap=0.05):
    """VXX gap-and-fade: VXX gaps up >= 5% and trades below its open at 10:30 -> short VXX 10:30 -> 15:55, stop = high of day."""
    v = P.s("VXX"); m = M(10, 30)
    dd = np.where(P.traded[v] & (P.gap[v] >= gap) & (P.c[v, :, m - 1] < P.dopen[v]))[0]
    s = np.full(len(dd), v); e = np.full(len(dd), m); stop = P.h[v, dd, :m].max(1)
    return build(P, s, dd, e, -1, stop)

def t06_big_gapdown_etf_bounce(P, gap=-0.015):
    """Big market gap-down bounce: index/sector ETF gaps <= -1.5%; at 10:00 long if the 10:00 price is above the 30-min range
    midpoint; stop = 30-min low; exit 15:55."""
    ii = idx(P, INDEX3 + SECTORS + ["SMH"]); sub = np.zeros(P.ns, bool); sub[ii] = True
    h30, l30 = P.h[:, :, :30].max(2), P.l[:, :, :30].min(2); px = P.c[:, :, 29]
    s, d = np.where(sub[:, None] & P.traded & (P.gap <= gap) & (px > (h30 + l30) / 2)); e = np.full(len(s), 30)
    return build(P, s, d, e, 1, l30[s, d])

def t07_event_gap_failure(P, gap=0.05, rv=5.0):
    """Event-gap failure: |gap| >= 5% with relvol(09:45) >= 5, but between 09:45 and 10:30 a 1-min close back through the day's
    open against the gap -> trade against the gap, stop = day extreme on the gap side, exit 15:55."""
    ok = liquid(P) & (np.abs(P.gap) >= gap) & (relvol(P, 15) >= rv)
    rows = []
    hod = np.maximum.accumulate(P.h, 2); lod = np.minimum.accumulate(P.l, 2)
    for side, cand, cond, ext in [(-1, ok & (P.gap > 0), P.c < P.dopen[:, :, None], hod), (1, ok & (P.gap < 0), P.c > P.dopen[:, :, None], lod)]:
        rows.append(first_cross_trades(P, cond, 15, M(10, 30), side, lambda s, d, e: ext[s, d, e - 1], ok=cand))
    return pd.concat(rows, ignore_index=True)

def t08_leaders_strong_tape(P, n=3, rv=2.0):
    """Leaders on a strong tape: at 10:30, if SPY is up >= 0.5% from its prior close and above VWAP, buy the n stocks with the
    largest return since the open (relvol >= 2, above VWAP); stop = VWAP (>= 0.2 ATR away); exit 15:55. Mirror short on a weak tape."""
    etf, stk, lev = masks(P); m = M(10, 30); spy = P.s("SPY")
    ok = liquid(P) & stk[:, None] & (relvol(P, m) >= rv)
    sr = P.c[spy, :, m - 1] / P.pclose[spy] - 1; sv = P.c[spy, :, m - 1] > P.vwap[spy, :, m - 1]
    r = ret_from_open(P, m); px = P.c[:, :, m - 1]; vw = P.vwap[:, :, m - 1]
    rows = []
    for side, tape in [(1, (sr >= 0.005) & sv), (-1, (sr <= -0.005) & ~sv)]:
        cand = ok & tape[None] & ((px > vw) if side == 1 else (px < vw))
        v = np.where(cand, side * r, -np.inf); rk = (-v).argsort(0).argsort(0)
        s, d = np.where(cand & (rk < n)); e = np.full(len(s), m)
        stop = np.where(side == 1, np.fmin(vw[s, d], px[s, d] - 0.2 * P.atr[s, d]), np.fmax(vw[s, d], px[s, d] + 0.2 * P.atr[s, d]))
        rows.append(build(P, s, d, e, side, stop))
    return pd.concat(rows, ignore_index=True)

def t09_range_expansion_index(P, k=1.5):
    """Wide opening range on index ETFs: 09:30-10:00 range >= 1.5 x its 20-day average -> at 10:00 trade in the direction of the
    10:00 price vs the open, stop = 30-min range midpoint, exit 15:55. SPY, QQQ, IWM, SMH."""
    ii = idx(P, INDEX3 + ["SMH"]); sub = np.zeros(P.ns, bool); sub[ii] = True
    h30, l30 = P.h[:, :, :30].max(2), P.l[:, :, :30].min(2); rng = h30 - l30
    avg = E.shift(E.rolling_mean(rng, 20), 1); px = P.c[:, :, 29]
    s, d = np.where(sub[:, None] & P.traded & (rng >= k * avg) & (px != P.dopen)); side = np.sign(px[s, d] - P.dopen[s, d])
    e = np.full(len(s), 30)
    return build(P, s, d, e, side, ((h30 + l30) / 2)[s, d])

def t10_event_gap_vwap_pullback(P, gap=0.05, rv=5.0):
    """Event-gap VWAP pullback: |gap| >= 5% and relvol(09:45) >= 5; first touch of VWAP from the gap side between 10:00 and 13:00
    -> enter in the gap direction at the next bar, stop 0.5 ATR beyond VWAP, exit 15:55."""
    ok = liquid(P) & (np.abs(P.gap) >= gap) & (relvol(P, 15) >= rv)
    rows = []
    for side, cand, touch in [(1, ok & (P.gap > 0), P.l <= P.vwap), (-1, ok & (P.gap < 0), P.h >= P.vwap)]:
        rows.append(first_cross_trades(P, touch, M(10, 0), M(13, 0), side,
                                       lambda s, d, e: P.vwap[s, d, e - 1] - side * 0.5 * P.atr[s, d], ok=cand))
    return pd.concat(rows, ignore_index=True)

def t11_momentum_followthrough(P, k=2.0, gap=0.01):
    """Two-day momentum: yesterday's return >= 2 x ATR% and today gaps up >= 1% -> long on the first close above the 15-min high
    (09:45-11:00), stop = 15-min low, exit 15:55. Mirror short."""
    ok = liquid(P); yr = E.shift(P.dret / P.atrp, 1)
    h15, l15 = P.h[:, :, :15].max(2), P.l[:, :, :15].min(2)
    rows = []
    for side, cand, cond, st in [(1, ok & (yr >= k) & (P.gap >= gap), P.c > h15[:, :, None], l15),
                                 (-1, ok & (yr <= -k) & (P.gap <= -gap), P.c < l15[:, :, None], h15)]:
        rows.append(first_cross_trades(P, cond, 15, M(11, 0), side, lambda s, d, e: st[s, d], ok=cand))
    return pd.concat(rows, ignore_index=True)

def t12_event_gap_long_only(P, gap=0.05, rv=5.0):
    """Earnings-type gap-UP drift only (the long half of s51, with an extra trigger window): gap >= 5%, relvol(09:45) >= 5;
    first 1-min close above the 15-min high between 09:45 and 11:00 -> long, stop = 15-min low, exit 15:55."""
    ok = liquid(P) & (P.gap >= gap) & (relvol(P, 15) >= rv)
    h15, l15 = P.h[:, :, :15].max(2), P.l[:, :, :15].min(2)
    return first_cross_trades(P, P.c > h15[:, :, None], 15, M(11, 0), 1, lambda s, d, e: l15[s, d], ok=ok)

GRID = {
    "t01_event_day2": (t01_event_day2, [{}, {"gap": 0.03}]),
    "t02_inplay_trend": (t02_inplay_trend, [{}, {"rv": 2.0}]),
    "t03_breakaway_gap": (t03_breakaway_gap, [{}, {"gap": 0.04}]),
    "t04_20d_breakout": (t04_20d_breakout, [{}, {"rv": 3.0}]),
    "t05_vxx_gap_fade": (t05_vxx_gap_fade, [{}, {"gap": 0.03}]),
    "t06_big_gapdown_etf_bounce": (t06_big_gapdown_etf_bounce, [{}, {"gap": -0.01}]),
    "t07_event_gap_failure": (t07_event_gap_failure, [{}, {"rv": 3.0}]),
    "t08_leaders_strong_tape": (t08_leaders_strong_tape, [{}, {"n": 5}]),
    "t09_range_expansion_index": (t09_range_expansion_index, [{}, {"k": 2.0}]),
    "t10_event_gap_vwap_pullback": (t10_event_gap_vwap_pullback, [{}, {"rv": 3.0}]),
    "t11_momentum_followthrough": (t11_momentum_followthrough, [{}, {"k": 1.5}]),
    "t12_event_gap_long_only": (t12_event_gap_long_only, [{}, {"rv": 3.0}]),
}
