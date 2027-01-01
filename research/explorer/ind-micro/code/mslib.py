"""I12 bar micro-structure readings (pure functions, no I/O, no outcome). Educational only - not financial advice.
Used by build.py (the pack) and meant to be imported unchanged by T3 (readings at entry on any symbol's 3-min bars).

ms_feats(date, o, h, l, c, atr) -> DataFrame, row for row. Input = ONE symbol's Hunch 3-min bars in time order (every bar of each session,
as mcf.hunch.data.bars3 / build_panel give them: a bar with no trade carries the last close in o = h = l = c), `date` = session label per row,
`atr` = Hunch v1's Wilder ATR(14) of the 3-min bars at that bar (build_panel's "atr"; used only by ms_pin's size rule).
POINT IN TIME: every value at row t uses rows <= t of the SAME session only (atr: as Hunch computes it, rows <= t).
Nothing from a prior session enters: at the session's first bar "previous bar" does not exist (lags are missing, runs start at 0).

Per bar:  rng = h - l;  clv = ((c - l) - (h - c)) / rng;  uw = h - max(o, c);  lw = min(o, c) - l  (clv = 0 when rng = 0, as Hunch v2's clv0).
          d = sign(c - previous close)  (first bar of the session: sign(c - o)).
 (b) the last 3 bars (t-2, t-1, t); H3 / L3 = highest high / lowest low of the three; missing before the session's third bar
   ms_clv3    mean of the three bars' clv.                                                                          -1 .. +1
   ms_body3   (c[t] - o[t-2]) / (H3 - L3): the 3-bar body as a share of the 3-bar range; 0 if H3 = L3.                -1 .. +1
   ms_pos3    ((c[t] - L3) - (H3 - c[t])) / (H3 - L3): close location inside the 3-bar range; 0 if H3 = L3.           -1 .. +1
   ms_wick3   (sum of the three lw - sum of the three uw) / (sum of the three rng): net lower-wick share
              (> 0 = more rejection of lows than of highs); 0 if the three ranges sum to 0.                           -1 .. +1
 (c) streaks (all counted inside the session, ending at bar t)
   ms_streak  signed count of consecutive closes in one direction: +n if the last n values of d are all +1, -n if all -1,
              0 if the last close did not change. Clipped at +-8.                                                    category
   ms_hhll    (consecutive bars ending now with h > previous h) - (consecutive bars ending now with l < previous l).
              An outside bar extends both runs. Clipped at +-8.                                                      category
   ms_updn5   sum of d over the last 5 bars (up closes minus down closes), -5 .. +5 (fewer bars early in the session). category
 (d) bar patterns against the previous bar (missing at the session's first bar)
   ms_inout   +2 outside bar (h > previous h and l < previous l) that closed up (c > o), -2 outside bar that closed down,
              +1 inside bar (h <= previous h and l >= previous l) that closed up, -1 inside bar that closed down,
              0 neither, or c = o.                                                                                   category
   ms_engulf  +1 bullish engulfing: previous bar down (its c < its o), this bar up (c > o), o <= previous c and c > previous o;
              -1 bearish engulfing (mirror: previous up, this down, o >= previous c and c < previous o); 0 otherwise. category
   ms_pin     wick rejection (pin bar): +1 if lw / rng >= 2/3 (hammer), -1 if uw / rng >= 2/3 (shooting star), only when
              rng >= 0.5 x atr (so a one-cent bar is not a pattern); 0 otherwise; missing when atr is missing.        category
Fixed numbers (2/3, 0.5 x ATR, 3 bars, 5 bars, clip 8) are the usual textbook forms, set before any outcome was seen; no variant is scored."""
import numpy as np, pandas as pd

MS_B = ["ms_clv3", "ms_body3", "ms_pos3", "ms_wick3"]
MS_C = ["ms_streak", "ms_hhll", "ms_updn5"]
MS_D = ["ms_inout", "ms_engulf", "ms_pin"]
MS = MS_B + MS_C + MS_D                                   # THE 10 NEW READINGS
MS_CAT = MS_C + MS_D                                      # Bin1(cat=True)
CLIP_RUN, PIN_WICK, PIN_ATR = 8, 2.0 / 3.0, 0.5

def _run(cond, t, start):
    """consecutive True count ending at each row, reset at the session's first row (start = row index of the session's first bar)"""
    brk = np.maximum.accumulate(np.where(~cond, t, -1)); return np.where(cond, t - np.maximum(brk, start - 1), 0).astype(float)

def ms_feats(date, o, h, l, c, atr):
    date = np.asarray(date).astype(str); o, h, l, c, atr = (np.asarray(x, float) for x in (o, h, l, c, atr)); n = len(c); t = np.arange(n)
    new = np.r_[True, date[1:] != date[:-1]]; start = np.maximum.accumulate(np.where(new, t, -1)); pos = t - start          # bar count inside the session
    def lag(x, k): return np.where(pos >= k, np.r_[np.full(k, np.nan), x[:-k]] if k else x, np.nan)
    rng = h - l; uw = h - np.maximum(o, c); lw = np.minimum(o, c) - l
    with np.errstate(divide="ignore", invalid="ignore"):
        clv = np.where(rng > 0, ((c - l) - (h - c)) / rng, 0.0)
        out = {"ms_clv3": (clv + lag(clv, 1) + lag(clv, 2)) / 3}
        H3 = np.maximum(h, np.maximum(lag(h, 1), lag(h, 2))); L3 = np.minimum(l, np.minimum(lag(l, 1), lag(l, 2))); w3 = H3 - L3; ok3 = pos >= 2
        out["ms_body3"] = np.where(ok3, np.where(w3 > 0, (c - lag(o, 2)) / w3, 0.0), np.nan)
        out["ms_pos3"] = np.where(ok3, np.where(w3 > 0, ((c - L3) - (H3 - c)) / w3, 0.0), np.nan)
        s3 = rng + lag(rng, 1) + lag(rng, 2)
        out["ms_wick3"] = np.where(ok3, np.where(s3 > 0, (lw + lag(lw, 1) + lag(lw, 2) - uw - lag(uw, 1) - lag(uw, 2)) / s3, 0.0), np.nan)
        pc, po, ph, pl = lag(c, 1), lag(o, 1), lag(h, 1), lag(l, 1); d = np.sign(np.where(new, c - o, c - pc))
        out["ms_streak"] = np.clip(_run(d > 0, t, start) - _run(d < 0, t, start), -CLIP_RUN, CLIP_RUN)
        out["ms_hhll"] = np.clip(_run(h > ph, t, start) - _run(l < pl, t, start), -CLIP_RUN, CLIP_RUN)
        cs = np.cumsum(d); out["ms_updn5"] = cs - np.where(pos >= 5, np.r_[np.zeros(5), cs[:-5]], np.where(start > 0, cs[np.maximum(start - 1, 0)], 0.0))
        col = np.sign(c - o); outside = (h > ph) & (l < pl); inside = (h <= ph) & (l >= pl)
        out["ms_inout"] = np.where(new, np.nan, np.where(outside, 2.0 * col, np.where(inside, col, 0.0)))
        bull = (pc < po) & (c > o) & (o <= pc) & (c > po); bear = (pc > po) & (c < o) & (o >= pc) & (c < po)
        out["ms_engulf"] = np.where(new, np.nan, np.where(bull, 1.0, np.where(bear, -1.0, 0.0)))
        big = (rng > 0) & (rng >= PIN_ATR * atr)
        out["ms_pin"] = np.where(np.isfinite(atr), np.where(big & (lw >= PIN_WICK * rng), 1.0, np.where(big & (uw >= PIN_WICK * rng), -1.0, 0.0)), np.nan)
    return pd.DataFrame(out)[MS]

def ms_feats_slow(date, o, h, l, c, atr):
    """the same definitions as plain loops (independent code for the self-test and the pack audit)"""
    date = [str(x) for x in date]; n = len(c); R = {k: np.full(n, np.nan) for k in MS}; s = 0; up = dn = hh = ll = 0; ds = []
    f = lambda i: (float(o[i]), float(h[i]), float(l[i]), float(c[i]))
    def parts(i):
        o_, h_, l_, c_ = f(i); r = h_ - l_; return r, (((c_ - l_) - (h_ - c_)) / r if r > 0 else 0.0), h_ - max(o_, c_), min(o_, c_) - l_
    for i in range(n):
        if i == 0 or date[i] != date[i - 1]: s = i; up = dn = hh = ll = 0; ds = []
        o_, h_, l_, c_ = f(i); r, clv, uw, lw = parts(i); first = i == s
        d = np.sign(c_ - o_) if first else np.sign(c_ - float(c[i - 1])); ds.append(d)
        up = up + 1 if d > 0 else 0; dn = dn + 1 if d < 0 else 0; R["ms_streak"][i] = max(-8, min(8, up - dn))
        hh = hh + 1 if (not first and h_ > float(h[i - 1])) else 0; ll = ll + 1 if (not first and l_ < float(l[i - 1])) else 0; R["ms_hhll"][i] = max(-8, min(8, hh - ll))
        R["ms_updn5"][i] = sum(ds[-5:])
        if i - s >= 2:
            P = [parts(j) for j in (i - 2, i - 1, i)]; H3 = max(float(h[j]) for j in (i - 2, i - 1, i)); L3 = min(float(l[j]) for j in (i - 2, i - 1, i)); w = H3 - L3
            R["ms_clv3"][i] = (P[0][1] + P[1][1] + P[2][1]) / 3; R["ms_body3"][i] = (c_ - float(o[i - 2])) / w if w > 0 else 0.0; R["ms_pos3"][i] = ((c_ - L3) - (H3 - c_)) / w if w > 0 else 0.0
            sr = sum(p[0] for p in P); R["ms_wick3"][i] = (sum(p[3] for p in P) - sum(p[2] for p in P)) / sr if sr > 0 else 0.0
        if not first:
            po, ph, pl, pc = f(i - 1); col = np.sign(c_ - o_)
            R["ms_inout"][i] = 2 * col if (h_ > ph and l_ < pl) else (col if (h_ <= ph and l_ >= pl) else 0.0)
            R["ms_engulf"][i] = 1.0 if (pc < po and c_ > o_ and o_ <= pc and c_ > po) else (-1.0 if (pc > po and c_ < o_ and o_ >= pc and c_ < po) else 0.0)
        a = float(atr[i])
        if np.isfinite(a): big = r > 0 and r >= 0.5 * a; R["ms_pin"][i] = 1.0 if (big and lw >= 2.0 / 3.0 * r) else (-1.0 if (big and uw >= 2.0 / 3.0 * r) else 0.0)
    return pd.DataFrame(R)[MS]
