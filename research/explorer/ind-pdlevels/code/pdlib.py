"""I16 readings: prior-day high / low / close and round-number distance on Hunch's 3-min bars. Educational only - not financial advice.
Every reading at bar b uses bars <= b of the session plus values of EARLIER sessions only (prior session's RTH high / low / close,
daily ATR = mean true range of the 14 sessions before today, as mcf.features.atr / mcf.data.priors read it, here from RTH bars).
pd_feats(m, b3, close_min, tz): m = one symbol's 1-min bars (tz-aware index), b3 = its Hunch panel rows (date, b, o, h, l, c, atr;
every bar of every session, sorted). Returns one row per b3 row: the 9 new readings + m1c (close of the bar's FIRST minute, bounce check)
+ the levels used (PDH, PDL, PDC, DATR; for checks, not stored in the pack).
pd_loops(b3): the same 9 readings with plain Python loops (slow; selftest only)."""
import numpy as np, pandas as pd

PD = ["pd_pos", "pdc_atr", "pd_near", "pd_zone", "pd_break", "pd_touch", "rn_atr", "rn_side", "rn_cross"]   # the 9 NEW readings
PD_OWN = ["pdh", "pdl", "d05", "d10", "d100", "on_round"]            # Hunch's own level inputs (pdh, pdl: v1 / context half; the rest: v2 micro half)
PD15 = PD_OWN + PD                                                   # THE 15 READINGS (T1 Holm family, T4)
PD_CAT = ["d05", "d10", "on_round", "pd_zone", "pd_break", "pd_touch", "rn_cross"]   # scored as categories in Bin1 (few distinct values)
NOLEV = PD_OWN                                                       # inputs removed in T2's NOLEV version
LEV = ["PDH", "PDL", "PDC", "DATR"]


def levels(d):
    """session table -> PDH, PDL, PDC (prior session's RTH high / low / last close) and DATR (mean true range of the 14 sessions before)"""
    dd = d.date.astype(str); s = d.groupby(dd).agg(hi=("h", "max"), lo=("l", "min"), cl=("c", "last")).astype(float); pc = s.cl.shift(1)
    tr = pd.concat([s.hi - s.lo, (s.hi - pc).abs(), (s.lo - pc).abs()], axis=1).max(axis=1)          # mcf.features.atr's true range
    return pd.DataFrame({"PDH": s.hi.shift(1), "PDL": s.lo.shift(1), "PDC": pc, "DATR": tr.rolling(14, min_periods=14).mean().shift(1)})


def m1c(m, close_min, tz):
    idx = m.index.tz_convert(tz); mi = np.asarray(idx.hour * 60 + idx.minute - 570); day = np.asarray(idx.strftime("%Y-%m-%d"))
    lim = {d: close_min(d) - 570 for d in np.unique(day)}; k = (mi >= 0) & (mi < np.array([lim[d] for d in day])) & (mi % 3 == 0)
    return pd.Series(m.close.to_numpy(float)[k], index=pd.MultiIndex.from_arrays([day[k], mi[k] // 3]))


def pd_feats(m, b3, close_min=None, tz=None):
    d = b3.reset_index(drop=True); dd = d.date.astype(str); c, h, l = d.c.astype(float), d.h.astype(float), d.l.astype(float); b = d.b.astype(int)
    a = d.atr.astype(float).replace(0, np.nan); L = levels(d); H, Lo, C, DA = (dd.map(L[k]).astype(float) for k in LEV)
    ok = (H.notna() & Lo.notna()).to_numpy(); rng = (H - Lo).where((H - Lo) > 0); o = pd.DataFrame(index=d.index)
    o["pd_pos"] = ((c - Lo) / rng).clip(-5, 6)
    o["pdc_atr"] = ((c - C) / a).clip(-20, 20)
    o["pd_near"] = (np.minimum((c - H).abs(), (c - Lo).abs()) / a).clip(0, 20)
    st = np.where(c > H, 1.0, np.where(c < Lo, -1.0, 0.0))                                           # close beyond PDH (+1) / PDL (-1) / inside (0)
    o["pd_zone"] = np.where(~ok, np.nan, np.where(st != 0, 2 * st, np.where(c >= (H + Lo) / 2, 1.0, -1.0)))
    s = pd.Series(np.where(ok, st, np.nan)); g = s.groupby(dd); s1, s2, s3 = g.shift(1), g.shift(2), g.shift(3)
    fresh_up = (s == 1) & ((s1 != 1) | (s2 != 1) | (s3 != 1)); fresh_dn = (s == -1) & ((s1 != -1) | (s2 != -1) | (s3 != -1))
    back = np.where(s1 != 0, s1, s2)                                                                 # the most recent close beyond within the 2 bars before
    o["pd_break"] = np.where(s.isna() | s3.isna(), np.nan, np.where(fresh_up, 1.0, np.where(fresh_dn, -1.0, np.where(s == 0, 2.0 * back, 0.0))))
    up, dn = (h >= H) & (c < H), (l <= Lo) & (c > Lo)
    o["pd_touch"] = np.where(~ok, np.nan, np.where(up & ~dn, 1.0, np.where(dn & ~up, -1.0, 0.0)))
    step = np.where(c >= 100, 5.0, np.where(c >= 20, 1.0, 0.5))                                      # mcf/research/setup_lab.py extra_features
    o["rn_atr"] = ((c - np.round(c / step) * step).abs() / DA.where(DA > 0)).clip(0, 5)
    cents = np.round(c.to_numpy() * 100).astype(np.int64); m100 = cents % 100
    o["rn_side"] = np.where(m100 <= 50, m100, m100 - 100).astype(float)
    dol = pd.Series((cents // 100).astype(float)); pdol = dol.groupby(dd).shift(1)
    o["rn_cross"] = np.where(pdol.isna(), np.nan, np.where(dol > pdol, 1.0, np.where(dol < pdol, -1.0, 0.0)))
    if m is not None: o["m1c"] = m1c(m, close_min, tz).reindex(pd.MultiIndex.from_arrays([dd, b])).to_numpy()
    for k, v in zip(LEV, (H, Lo, C, DA)): o[k] = v.to_numpy()
    return o


def pd_loops(b3):
    """plain-loop recomputation of the 9 readings (no pandas arithmetic); rows aligned with b3"""
    nan = float("nan"); d = b3.reset_index(drop=True); days = []; rows = {}
    for i, (dt, c, h, l, a) in enumerate(zip(d.date.astype(str), d.c, d.h, d.l, d.atr)):
        if dt not in rows: rows[dt] = []; days.append(dt)
        rows[dt].append((i, float(c), float(h), float(l), float(a)))
    out = [None] * len(d); hist = []                                   # hist = (high, low, close, true range) of finished sessions
    clip = lambda x, lo, hi: x if x != x else max(lo, min(hi, x))
    for dt in days:
        R = rows[dt]
        if hist: H, Lo, C = hist[-1][0], hist[-1][1], hist[-1][2]
        else: H = Lo = C = nan
        DA = sum(x[3] for x in hist[-14:]) / 14 if len(hist) >= 14 else nan
        st = []; pcents = None
        for k, (i, c, h, l, a) in enumerate(R):
            r = dict.fromkeys(PD, nan); have = H == H and Lo == Lo
            if a != a or a == 0: a = nan
            if have:
                if H - Lo > 0: r["pd_pos"] = clip((c - Lo) / (H - Lo), -5, 6)
                r["pdc_atr"] = clip((c - C) / a, -20, 20); r["pd_near"] = clip(min(abs(c - H), abs(c - Lo)) / a, 0, 20)
                s = 1 if c > H else (-1 if c < Lo else 0); st.append(s)
                r["pd_zone"] = 2.0 * s if s != 0 else (1.0 if c >= (H + Lo) / 2 else -1.0)
                if k >= 3:
                    p3 = st[k - 3:k]; v = 0.0
                    if s == 1 and any(x != 1 for x in p3): v = 1.0
                    elif s == -1 and any(x != -1 for x in p3): v = -1.0
                    elif s == 0: v = 2.0 * (st[k - 1] if st[k - 1] != 0 else st[k - 2])
                    r["pd_break"] = v
                up = h >= H and c < H; dn = l <= Lo and c > Lo; r["pd_touch"] = 1.0 if (up and not dn) else (-1.0 if (dn and not up) else 0.0)
            step = 5.0 if c >= 100 else (1.0 if c >= 20 else 0.5)
            if DA == DA and DA > 0: r["rn_atr"] = clip(abs(c - round(c / step) * step) / DA, 0, 5)     # round() = half to even, as numpy
            cents = round(c * 100); m100 = cents % 100; r["rn_side"] = float(m100 if m100 <= 50 else m100 - 100)
            if pcents is not None: r["rn_cross"] = 1.0 if cents // 100 > pcents // 100 else (-1.0 if cents // 100 < pcents // 100 else 0.0)
            pcents = cents; out[i] = r
        hi, lo, cl = max(x[2] for x in R), min(x[3] for x in R), R[-1][1]
        tr = hi - lo if C != C else max(hi - lo, abs(hi - C), abs(lo - C)); hist.append((hi, lo, cl, tr))
    return pd.DataFrame(out, index=d.index)[PD]
