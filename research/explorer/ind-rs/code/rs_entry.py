"""I5 / T3: the relative-strength reading AT ENTRY from 1-min bars (PREREG.md "T3. In setups"). Shared by the Live builder (t3_entry.py) and the 2-year screen
(t3_screen_build_frames.py / t3_screen_build_signals.py). No outcome is touched here: prices of bars that had ENDED by the signal time only.
Educational only - not financial advice.

For a signal at time q on one session (all in %, inside ONE session):
  C         close of the stock's last 1-min bar whose minute had ended by q (bar start + 60 s <= q)
  P950      last 1-min close of the minutes 09:45..09:49; no print there = no since-09:50 reading that day
  own950    100 x ln(C / P950), only for q >= 09:51:00 (earlier signals: missing, counted)
  fo        100 x (C / session open - 1), session open = open of the day's first 1-min bar from 09:30
  lr15      100 x ln(C / close of the last 1-min bar ended at or before q - 15 min), same session
  rs_spy950   = own950 - SPY's own950      (x1 = side x this)        rs_qqq950 = own950 - QQQ's own950
  rs_open_spy = fo - SPY's fo              (x2 = side x this)        rs_spy5   = lr15 - SPY's lr15
  rs_open_univ = fo - median fo of Hunch's 200 names that printed in the 3 clock minutes ended by q (univ_median; that
                 "traded bar" rule at 1-min resolution is this file's reading of the plan's 3-min "names with a traded bar")
SPY's and QQQ's legs are taken at the same q, by the same rule.
usage: rs_entry.py --selftest       made-up bars only: identities, exact zeros, anchor rules, no look-ahead"""
import numpy as np, pandas as pd
NY = "America/New_York"
READ = ["rs_spy950", "rs_open_spy", "rs_qqq950", "rs_spy5", "rs_open_univ"]; PRIM = READ[:2]      # the 5 T3 readings; the first two are primary
LEG = ["own950", "fo", "lr15"]
M1, M15 = np.timedelta64(60, "s"), np.timedelta64(15 * 60, "s")


def ns(t):
    """tz-aware timestamps (Series or index) -> naive UTC datetime64[ns] array"""
    t = pd.DatetimeIndex(t); return (t.tz_convert("UTC").tz_localize(None) if t.tz is not None else t).to_numpy(dtype="datetime64[ns]")


def day0(date):
    """09:30:00 New York of that session as naive UTC datetime64[ns]"""
    return ns([pd.Timestamp(f"{date} 09:30", tz=NY)])[0]


def legs(t, o, c, date):
    """one symbol-day of 1-min bars (start times t, any order; open o, close c) -> the pieces at_() needs. RTH bars 09:30..15:59 only."""
    t = ns(t); k = np.argsort(t, kind="stable"); t, o, c = t[k], np.asarray(o, float)[k], np.asarray(c, float)[k]
    mi = ((t - day0(date)) // M1).astype(int); k = (mi >= 0) & (mi < 390); t, o, c, mi = t[k], o[k], c[k], mi[k]
    if not len(t): return None
    a = c[(mi >= 15) & (mi <= 19)]
    return dict(end=t + M1, c=c, open=o[0], p950=a[-1] if len(a) else np.nan, t951=day0(date) + 21 * M1)


def at(L, q):
    """legs of one symbol-day at signal times q (naive UTC datetime64[ns]) -> DataFrame own950, fo, lr15, stale_s (age of the last close), nbars, c (that last close)"""
    q = np.asarray(q, dtype="datetime64[ns]"); n = len(q); nan = np.full(n, np.nan)
    if L is None: return pd.DataFrame(dict(own950=nan, fo=nan, lr15=nan, stale_s=nan, nbars=np.zeros(n), c=nan))
    i = np.searchsorted(L["end"], q, side="right") - 1; j = np.searchsorted(L["end"], q - M15, side="right") - 1; ok = i >= 0
    C = np.where(ok, L["c"][np.maximum(i, 0)], np.nan)
    with np.errstate(all="ignore"):
        own = np.where(q >= L["t951"], 100 * np.log(C / L["p950"]), np.nan); fo = 100 * (C / L["open"] - 1)
        lr = np.where(j >= 0, 100 * np.log(C / L["c"][np.maximum(j, 0)]), np.nan)
    return pd.DataFrame(dict(own950=own, fo=fo, lr15=lr, stale_s=np.where(ok, (q - L["end"][np.maximum(i, 0)]) / np.timedelta64(1, "s"), np.nan), nbars=(i + 1).astype(float), c=C))


def clock_min(q, date):
    """index (0 = 09:30) of the last clock minute that had ended by q; -1 before 09:31:00"""
    return ((np.asarray(q, dtype="datetime64[ns]") - day0(date)) // M1).astype(int) - 1


def combine(own, spy, qqq, med=None):
    """own / SPY / QQQ leg frames (same rows) + the universe median of fo (array or None) -> the 5 readings, unsigned"""
    o = pd.DataFrame(index=own.index)
    o["rs_spy950"] = own.own950.to_numpy() - spy.own950.to_numpy(); o["rs_open_spy"] = own.fo.to_numpy() - spy.fo.to_numpy(); o["rs_qqq950"] = own.own950.to_numpy() - qqq.own950.to_numpy()
    o["rs_spy5"] = own.lr15.to_numpy() - spy.lr15.to_numpy(); o["rs_open_univ"] = own.fo.to_numpy() - (np.nan if med is None else np.asarray(med, float))
    return o


def univ_median(day_bars, date):
    """{symbol: (t, o, c)} 1-min bars of Hunch's names on one session -> (medfo[390], n[390]): per clock minute m (ended at 09:31 + m), the median % from the open of the
    names with a print in minutes m-2..m, each at its last close by the end of minute m."""
    F, T = [], []
    for s, (t, o, c) in day_bars.items():
        t = ns(t); k = np.argsort(t, kind="stable"); mi = ((t[k] - day0(date)) // M1).astype(int); ok = (mi >= 0) & (mi < 390)
        if not ok.any(): continue
        mi, cc, o0 = mi[ok], np.asarray(c, float)[k][ok], float(np.asarray(o, float)[k][ok][0]); x = np.full(390, np.nan); x[mi] = cc; tr = np.isfinite(x)
        ff = pd.Series(x).ffill().to_numpy(); r3 = tr | np.r_[False, tr[:-1]] | np.r_[False, False, tr[:-2]]; F.append(np.where(r3, 100 * (ff / o0 - 1), np.nan))
    if not F: return np.full(390, np.nan), np.zeros(390, int)
    F = np.array(F); n = np.isfinite(F).sum(0)
    with np.errstate(all="ignore"): med = np.where(n > 0, np.nanmedian(np.where(n > 0, F, 0.0), 0), np.nan)
    return med, n


def univ_table(bars1, dates, syms):
    """Hunch's 200 names from BARS1 (one parquet per symbol, index = tz-aware minute, columns open..close) -> DataFrame date, mi, medfo, n for the given sessions"""
    from pathlib import Path
    D = {d: {} for d in dates}; lo = pd.Timestamp(min(dates), tz=NY); hi = pd.Timestamp(max(dates), tz=NY) + pd.Timedelta(days=1); assert not (min(dates) <= "2025-02-28" and max(dates) >= "2024-11-01"), "locked block"
    for s in syms:
        f = Path(bars1) / f"{s}.parquet"
        if not f.exists(): continue
        x = pd.read_parquet(f, columns=["open", "close"]); x = x[(x.index >= lo) & (x.index < hi)]
        if not len(x): continue
        dd = x.index.tz_convert(NY).strftime("%Y-%m-%d")
        for d, g in x.groupby(dd):
            if d in D: D[d][s] = (g.index, g.open.to_numpy(), g.close.to_numpy())
    out = []
    for d in dates:
        med, n = univ_median(D[d], d); out.append(pd.DataFrame(dict(date=d, mi=np.arange(390), medfo=med.astype(np.float32), n=n.astype(np.int16))))
    return pd.concat(out, ignore_index=True)


def selftest():
    rng = np.random.default_rng(0); d = "2026-03-02"; T = pd.date_range(f"{d} 09:30", periods=390, freq="1min", tz=NY)
    def mk(keep, flat=None):
        c = 100 * np.exp(np.cumsum(rng.normal(0, 5e-4, 390)));
        if flat: c[flat[0]:flat[1]] = 55.25
        o = np.r_[c[0] * 1.001, c[:-1]]; return T[keep], o[keep], c[keep]
    al = np.ones(390, bool); B = dict(SPY=mk(al), QQQ=mk(al), AAA=mk(rng.random(390) > .05), FLT=mk(al, (12, 60)), LATE=mk(np.arange(390) >= 45), STALE=mk((np.arange(390) < 12) | (np.arange(390) > 25)))
    L = {s: legs(*v, d) for s, v in B.items()}; sec = lambda h, m, s=0: ns([pd.Timestamp(f"{d} {h:02d}:{m:02d}:{s:02d}", tz=NY)])[0]
    q = np.array([sec(9, 30, 30), sec(9, 50, 24), sec(9, 51), sec(9, 55, 28), sec(10, 0, 0), sec(10, 5, 31), sec(12, 0, 5), sec(15, 0, 29)]); R = {s: at(L[s], q) for s in B}
    X = {s: combine(R[s], R["SPY"], R["QQQ"]) for s in B}
    # anchors and exact identities
    assert not np.isfinite(R["AAA"].own950[:2]).any() and np.isfinite(R["SPY"].own950[2:]).all(), "since-09:50 readings only from 09:51:00"
    assert R["SPY"].nbars[0] == 0 and not np.isfinite(R["SPY"].fo[0]) and R["SPY"].nbars[1] == 20 and R["SPY"].stale_s[1] == 24
    assert (X["SPY"][["rs_spy950", "rs_open_spy", "rs_spy5"]].dropna() == 0).all().all() and (X["QQQ"].rs_qqq950.dropna() == 0).all()
    assert (R["FLT"].own950[2:6] == 0).all(), "an unchanged price is exactly 0"; assert not np.isfinite(R["STALE"].own950).any() and not np.isfinite(R["LATE"].own950).any() and np.isfinite(R["LATE"].fo[6:]).all() and not np.isfinite(R["LATE"].fo[:6]).any()
    t, o, c = B["SPY"]; assert abs(R["SPY"].own950[3] - 100 * np.log(c[24] / c[19])) < 1e-12 and abs(R["SPY"].fo[3] - 100 * (c[24] / o[0] - 1)) < 1e-12 and abs(R["SPY"].lr15[3] - 100 * np.log(c[24] / c[9])) < 1e-12 and not np.isfinite(R["SPY"].lr15[0])
    assert abs(R["SPY"].own950[4] - 100 * np.log(c[29] / c[19])) < 1e-12, "a signal exactly at 10:00:00 uses the 09:59 bar"
    # no look-ahead: drop every bar that had not ended by q -> the same legs
    n = 0
    for k, qq in enumerate(q):
        for s, (t, o, c) in B.items():
            m = ns(t) + M1 <= qq; a = at(legs(t[m], o[m], c[m], d), [qq]) if m.any() else at(None, [qq])
            for f in LEG: assert (a[f][0] == R[s][f][k]) or (np.isnan(a[f][0]) and np.isnan(R[s][f][k])), (s, f, k); n += 1
    # universe median: brute force, and no look-ahead
    med, cnt = univ_median(B, d)
    for m in (0, 1, 19, 24, 50, 200, 389):
        v = []
        for s, (t, o, c) in B.items():
            mi = ((ns(t) - day0(d)) // M1).astype(int); k = mi <= m
            if ((mi >= m - 2) & k).any(): v.append(100 * (c[k][-1] / o[0] - 1))
        assert cnt[m] == len(v) and abs(med[m] - np.median(v)) < 1e-9, m
        cut = {s: (t[: (ns(t) + M1 <= day0(d) + (m + 1) * M1).sum()],) * 1 + (o, c) for s, (t, o, c) in B.items()}; cut = {s: (t, o[:len(t)], c[:len(t)]) for s, (t, o, c) in cut.items() if len(t)}
        m2, _ = univ_median(cut, d); assert abs(m2[m] - med[m]) < 1e-12; n += 1
    assert (clock_min(q, d) == np.array([-1, 19, 20, 24, 29, 34, 149, 329])).all()
    print(f"rs_entry selftest ok: identities, exact zeros, anchor rules, universe median, no look-ahead ({n} comparisons) on made-up bars")


if __name__ == "__main__":
    import sys
    if "--selftest" in sys.argv: selftest()
