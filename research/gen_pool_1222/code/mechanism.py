"""GEN-POOL-1222: a stated mechanism for every generated spec (C3 guardrail: no GEN output without a mechanism).

Each layer of a spec is read as evidence about what price/flow just did:
  direction  +1 = the stock has been going up / buyers in control, -1 = down / sellers, 0 = neutral (volume, range,
             volatility, regime-type filters that say HOW the tape is moving, not which way)
  speed      trigger (fast, the last few bars) or state (slow: the day so far, the trend, the stretch)
The mechanism class follows from the side vs the fast and slow directions:
  pullback in trend      fast against the side, slow with it        (buy the dip in an up-day / sell the rip in a down-day)
  snap-back / reversion  fast against the side, slow neutral or against (overextension unwinds)
  continuation           fast with the side, slow with it or neutral  (momentum keeps going)
  turn / reversal        fast with the side, slow against it          (the day's move is turning; early confirmation)
  state-only             no directional trigger: the slow state decides (fade of an extended day, or drift with it)
plus the market context (tailwind / headwind / flush) and the neutral modifiers (volume spike, quiet tape, choppy tape).
Quality: "coherent" when the directional layers tell one story; "weak" when two layers of the same speed point opposite
ways (the rule then has no single story) - weak ones are kept in the pool but flagged. This is a rule-based reading of
the conditions, not evidence that the mechanism is the cause. Educational only - not financial advice.
"""
from __future__ import annotations

# indicator -> (direction when HIGH, phrase when high, phrase when low); direction when low = -dir_hi
D = {
    "ret1": (1, "a sharp 5-min pop", "a sharp 5-min drop"),
    "ret3": (1, "a 15-min run-up", "a 15-min selloff"),
    "ret3_atr": (1, "a 15-min run-up (in ATRs)", "a 15-min selloff (in ATRs)"),
    "rsi2": (1, "RSI2 overbought", "RSI2 oversold"),
    "rsi5": (1, "RSI5 overbought", "RSI5 oversold"),
    "rsi7": (1, "RSI7 overbought", "RSI7 oversold"),
    "z12": (1, "price stretched above its 1-hour mean", "price stretched below its 1-hour mean"),
    "bb_pctb12": (1, "price at the top of its Bollinger band", "price at the bottom of its Bollinger band"),
    "flow3": (1, "heavy buying in the last 3 bars", "heavy selling in the last 3 bars"),
    "flow_shift": (1, "flow just flipped to buying", "flow just flipped to selling"),
    "macd_hist": (1, "short-term momentum strongly up", "short-term momentum strongly down"),
    "emaDiff_chg3": (1, "fast trend accelerating up", "fast trend accelerating down"),
    "rsiSlope": (1, "RSI rising fast", "RSI falling fast"),
    "rsi": (1, "RSI14 high (extended up)", "RSI14 low (extended down)"),
    "fromOpen_atr": (1, "a big up-move since the open", "a big down-move since the open"),
    "fromOpen": (1, "a big up-move since the open", "a big down-move since the open"),
    "from_pc_atr": (1, "well above yesterday's close", "well below yesterday's close"),
    "ret_since950_atr": (1, "rising since 09:50", "falling since 09:50"),
    "day_pos": (1, "near the high of the day", "near the low of the day"),
    "gap": (1, "a gap up", "a gap down"),
    "vwap_atr": (1, "well above VWAP", "well below VWAP"),
    "vwap_side_bars": (1, "holding above VWAP for a while", "stuck below VWAP for a while"),
    "sma20_dist_pct": (1, "above its 20-bar average", "below its 20-bar average"),
    "sma50_dist_pct": (1, "above its 50-bar average", "below its 50-bar average"),
    "emaDiff": (1, "an established uptrend (EMA spread)", "an established downtrend (EMA spread)"),
    "sma20_slope_pct": (1, "a rising 20-bar average", "a falling 20-bar average"),
    "slope6_atr": (1, "a steep 30-min up-slope", "a steep 30-min down-slope"),
    "buyPressure": (1, "buyers dominating the bar", "sellers dominating the bar"),
    "or_high_dist_atr": (1, "far above the opening-range high", "below the opening-range high"),
    "or_low_dist_atr": (1, "far above the opening-range low", "near/below the opening-range low"),
    "dist_pdh_atr": (-1, "far below yesterday's high", "at/above yesterday's high"),
    "dist_pdl_atr": (1, "far above yesterday's low", "at/below yesterday's low"),
    "bars_since_hod": (-1, "a stale high of day", "a fresh high of day"),
    "bars_since_lod": (1, "a stale low of day", "a fresh low of day"),
}
BIN = {"new_hod": (1, "a new high of day"), "new_lod": (-1, "a new low of day"),
       "orb_fail_up": (-1, "a failed breakout above the opening range"),
       "orb_fail_dn": (1, "a failed breakdown below the opening range"),
       "bear_div": (-1, "a bearish RSI divergence"), "bull_div": (1, "a bullish RSI divergence")}
WICK = {"upper_wick": (-1, "a long upper wick (sellers rejected the high)"),
        "lower_wick": (1, "a long lower wick (buyers rejected the low)")}
NEUTRAL = {   # (phrase high, phrase low)
    "volumeRatio": ("a volume spike", "light volume"),
    "range_exp": ("a range-expansion bar", "a narrow bar"),
    "bar_range_atr": ("a big bar (in ATRs)", "a small bar"),
    "adx7": ("a strongly trending tape (ADX)", "a trendless tape (ADX)"),
    "eff6": ("an efficient one-way move", "a choppy, inefficient tape"),
    "atr_d_pct": ("a high-volatility name", "a low-volatility name"),
    "day_vs_prev_range": ("a wide day vs yesterday", "a narrow day vs yesterday"),
    "compress6_atr": ("a wide 30-min range", "a tight 30-min coil"),
    "rvol_day": ("heavy relative volume today", "light relative volume today"),
    "vwap_cross_n": ("many VWAP crosses (chop)", "few VWAP crosses (one-sided day)"),
}
CTXW = {"spy_fo": "SPY", "qqq_fo": "QQQ", "breadth": "breadth (share above VWAP)",
        "breadth_open": "breadth (share above the open)"}


def _layer(name, op, v):
    lo = op in ("<", "<=")
    if name in BIN:
        return BIN[name]
    if name in WICK:
        return WICK[name]
    if name == "vwapReclaim":
        return (1, "a VWAP reclaim") if v > 0 else (-1, "a VWAP loss")
    if name in D:
        d, hi_p, lo_p = D[name]
        return (-d, lo_p) if lo else (d, hi_p)
    if name in NEUTRAL:
        hi_p, lo_p = NEUTRAL[name]
        return (0, lo_p if lo else hi_p)
    return (0, name)


def _ctx(name, op, v):
    up = op in (">", ">=")
    if name in ("spy_fo", "qqq_fo"):
        return (1 if up else -1), f"{CTXW[name]} {'up' if up else 'down'} on the day"
    mid = 0.5
    d = 1 if (up and v >= mid) else (-1 if (not up and v <= mid) else 0)
    return d, f"{CTXW[name]} {'strong' if d > 0 else 'weak' if d < 0 else 'mixed'}"


def mechanism(spec, ind_role: dict, context_names) -> dict:
    """spec: generator Spec; ind_role: name -> 'trigger'|'state'. Returns {class, quality, text, ctx}."""
    side = 1 if spec.side == "long" else -1
    fast, slow, neut, ctx = [], [], [], None
    for n, op, v in spec.conds:
        if n in context_names:
            ctx = _ctx(n, op, v)
            continue
        d, p = _layer(n, op, v)
        if d == 0:
            neut.append(p)
        elif ind_role.get(n) == "trigger":
            fast.append((d, p))
        else:
            slow.append((d, p))
    fd = {d for d, _ in fast}
    sd = {d for d, _ in slow}
    weak = len(fd) > 1 or len(sd) > 1
    f = next(iter(fd)) if len(fd) == 1 else 0
    s = next(iter(sd)) if len(sd) == 1 else 0
    act = "buy" if side > 0 else "short"
    if f == -side:
        cls = "pullback in trend" if s == side else "snap-back / mean reversion"
        why = (f"{act} a short-term move against the day's direction, expecting the {'up' if side > 0 else 'down'}"
               f" move to resume" if s == side else
               f"{act} into an overextended short-term move, expecting it to unwind")
    elif f == side:
        if s == -side:
            cls, why = "turn / reversal", f"{act} as fresh {'buying' if side > 0 else 'selling'} turns a stock that was going the other way"
        else:
            cls, why = "continuation", f"{act} with fresh momentum, expecting it to carry"
    else:
        if s == -side:
            cls, why = "fade of an extended day", f"{act} against an extended day, expecting a partial give-back"
        elif s == side:
            cls, why = "drift with the day", f"{act} a stock already moving {'up' if side > 0 else 'down'}, expecting the drift to continue"
        else:
            cls, why = "volatility/flow event", f"{act} on a neutral volume/range event; direction comes from the context filter"
            weak = True
    parts = [p for _, p in fast] + [p for _, p in slow] + neut
    if ctx:
        cd, cp = ctx
        if cd == side:
            ctx_s = f"with a market tailwind ({cp})"
        elif cd == -side:
            ctx_s = (f"against the market ({cp}): relative {'strength' if side > 0 else 'weakness'} / "
                     f"{'flush rebound' if side > 0 and f == -side else 'stock-specific move'}")
        else:
            ctx_s = f"in a {cp} market"
    else:
        ctx_s = ""
    text = f"{cls}: {why}. Evidence: " + "; ".join(parts) + (f"; {ctx_s}" if ctx_s else "") + "."
    return {"class": cls, "quality": "weak" if weak else "coherent", "text": text}
