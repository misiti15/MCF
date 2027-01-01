"""I14 readings: Bollinger / mean-reversion bands and z-scores on Hunch's 3-min bars. Educational only - not financial advice.
Every reading at bar b uses bars <= b only (in-day windows restart each session; bb_z20d also uses the PRIOR 19 daily closes).
bb_feats(m, b3): m = one symbol's 1-min bars (tz-aware index), b3 = its Hunch panel rows (date, b, o, h, l, c, atr; every bar 0..129, sorted).
Returns one row per b3 row: the 13 own-stock readings + m1c (close of the bar's FIRST minute, for the bounce check)."""
import numpy as np, pandas as pd

OWN = ["bb_z20", "bb_z12", "bb_z60", "bb_z12_5m", "bb_out20", "bb_re20", "bb_width20", "bb_squeeze", "bb_wick20", "bb_walk20", "kc_z20", "bb_dz3", "bb_z20d"]
MKT = ["bb_xs20", "bb_spy20"]                  # built across names in build.py
BB = OWN + MKT                                 # THE 15 READINGS (T1 Holm family, T4)
BB_CAT = ["bb_out20", "bb_re20", "bb_wick20"]  # categories (-1, 0, +1)
NOZ = ["z10", "zopen"]                         # Hunch v2's own multi-bar stretch z-scores (T2: FULL over NOZ)


def _roll(c, dd, n, mp):
    g = c.groupby(dd)
    mu = g.rolling(n, min_periods=mp).mean().reset_index(level=0, drop=True).sort_index()
    sd = g.rolling(n, min_periods=mp).std(ddof=0).reset_index(level=0, drop=True).sort_index()
    return mu, sd.where(sd > 1e-9)


def z5m(m, close_min, tz):
    """the code's z12 form (mcf/research/arena/indicators.py: 12 five-minute closes, population sd), on in-day 5-min bars from 09:30.
    -> Series indexed (date, j) = z at the close of 5-min bar j (NaN until 12 bars exist)"""
    idx = m.index.tz_convert(tz); mi = np.asarray(idx.hour * 60 + idx.minute - 570); day = np.asarray(idx.strftime("%Y-%m-%d"))
    lim = {d: close_min(d) - 570 for d in np.unique(day)}; k = (mi >= 0) & (mi < np.array([lim[d] for d in day]))
    t = pd.DataFrame({"d": day[k], "j": mi[k] // 5, "c": m.close.to_numpy(float)[k]}); c5 = t.groupby(["d", "j"]).c.last()
    full = pd.MultiIndex.from_tuples([(d, j) for d in sorted(lim) for j in range(lim[d] // 5)], names=["d", "j"])
    c5 = c5.reindex(full); c5 = c5.groupby(level=0).ffill(); dd = pd.Series(c5.index.get_level_values(0), index=c5.index)
    g = c5.groupby(level=0); mu = g.rolling(12, min_periods=12).mean().droplevel(0); sd = g.rolling(12, min_periods=12).std(ddof=0).droplevel(0)
    return ((c5 - mu) / sd.where(sd > 1e-9)).clip(-8, 8)


def m1c(m, close_min, tz):
    idx = m.index.tz_convert(tz); mi = np.asarray(idx.hour * 60 + idx.minute - 570); day = np.asarray(idx.strftime("%Y-%m-%d"))
    lim = {d: close_min(d) - 570 for d in np.unique(day)}; k = (mi >= 0) & (mi < np.array([lim[d] for d in day])) & (mi % 3 == 0)
    return pd.Series(m.close.to_numpy(float)[k], index=pd.MultiIndex.from_arrays([day[k], mi[k] // 3]))


def bb_feats(m, b3, close_min, tz):
    d = b3.reset_index(drop=True); dd = d.date.astype(str); c, h, l = d.c.astype(float), d.h.astype(float), d.l.astype(float); b = d.b.astype(int)
    r = np.log(c / c.groupby(dd).shift(1)) * 1e4; sig = np.maximum(np.sqrt(r.pow(2).ewm(span=60, ignore_na=True, min_periods=5).mean()), 1)   # Hunch v2's bar sigma
    mu20, sd20 = _roll(c, dd, 20, 7); mu12, sd12 = _roll(c, dd, 12, 7); mu60, sd60 = _roll(c, dd, 60, 20)
    z20 = ((c - mu20) / sd20).clip(-8, 8); o = pd.DataFrame({"bb_z20": z20, "bb_z12": ((c - mu12) / sd12).clip(-8, 8), "bb_z60": ((c - mu60) / sd60).clip(-8, 8)})
    z5 = z5m(m, close_min, tz); j = (3 * (b + 1)) // 5 - 1                                        # last 5-min bar complete at this 3-min close
    o["bb_z12_5m"] = z5.reindex(pd.MultiIndex.from_arrays([dd, j])).to_numpy()
    nz = z20.isna(); o["bb_out20"] = np.where(nz, np.nan, np.where(z20 > 2, 1.0, np.where(z20 < -2, -1.0, 0.0)))
    pz = z20.groupby(dd).shift(1); o["bb_re20"] = np.where(nz | pz.isna(), np.nan, np.where((pz > 2) & (z20 <= 2), 1.0, np.where((pz < -2) & (z20 >= -2), -1.0, 0.0)))
    o["bb_width20"] = 4 * sd20 / c * 1e4 / sig
    o["bb_squeeze"] = np.log(sd20 / sd20.groupby(dd).expanding().mean().reset_index(level=0, drop=True).sort_index()).clip(-5, 5)
    U, L = mu20 + 2 * sd20, mu20 - 2 * sd20; up, dn = (h > U) & (c <= U), (l < L) & (c >= L)
    o["bb_wick20"] = np.where(nz, np.nan, np.where(up & ~dn, 1.0, np.where(dn & ~up, -1.0, 0.0)))
    s = np.where(z20 > 1, 1.0, np.where(z20 < -1, -1.0, 0.0)); s = pd.Series(s); ch = (s != s.groupby(dd).shift(1)); grp = ch.groupby(dd).cumsum(); run = grp.groupby([dd, grp]).cumcount() + 1
    o["bb_walk20"] = np.where(nz, np.nan, s * run)
    ema = c.groupby(dd).transform(lambda x: x.ewm(span=20, min_periods=7).mean()); o["kc_z20"] = ((c - ema) / d.atr.replace(0, np.nan)).clip(-20, 20)
    o["bb_dz3"] = z20 - z20.groupby(dd).shift(3)
    dc = d.groupby(dd).c.last(); S = dc.rolling(19, min_periods=19).sum().shift(1); Q = (dc ** 2).rolling(19, min_periods=19).sum().shift(1)   # prior 19 sessions only
    Sm, Qm = dd.map(S).astype(float), dd.map(Q).astype(float); mean = (Sm + c) / 20; var = ((Qm + c * c) / 20 - mean ** 2).clip(lower=0)
    o["bb_z20d"] = ((c - mean) / np.sqrt(var).where(var > 1e-12)).clip(-8, 8)
    o["m1c"] = m1c(m, close_min, tz).reindex(pd.MultiIndex.from_arrays([dd, b])).to_numpy()
    return o
