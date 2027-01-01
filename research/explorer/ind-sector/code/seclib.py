"""I13 sector / ETF leadership readings (pure functions, no outcome anywhere). Educational only - not financial advice.
THE one place the readings are computed: build.py (the pack) and Test 3 (readings at entry on any traded symbol) both call sec_feats.
    python seclib.py --selftest      made-up bars only: ranges, identities, plain-loop recomputation, cut-off (no look-ahead) test, map rule test

PRICES. Everything is built from 1-min bars of ONE session. C[b] = the last 1-min close at or before the close of Hunch's 3-min bar b
(bar b = minutes 3b .. 3b+2 after 09:30, closes at 09:33 + 3b; b = 0..129), i.e. Hunch's own 3-min close (a bar with no trade carries the last close).
Before a symbol's first print of the session C is missing (Hunch back-fills those bars; such rows are never guessable).
    P950  = the last 1-min close of the minutes 09:45..09:49 (the last one ends at 09:50:00) = the owner's ~09:50 anchor (I5's P950);
            missing all session if none of those five minutes printed.
    O     = the open of the session's first printed 1-min bar.
Moves, all simple returns in % inside the session (as Hunch's own sector_ret1 / sector_fo):
    m950[b] = 100 x (C[b] / P950 - 1), b >= 6 (the bar closing 09:51) only
    mk[b]   = 100 x (C[b] / C[b-k] - 1), k = 1, 3, 5 bars, needs b - k >= 0 and both prices
    mfo[b]  = 100 x (C[b] / O - 1)
POINT IN TIME: a value at bar b uses 1-min bars that closed by bar b's close, of the same session, of the symbol, its mapped ETF, SPY and the
17 sector funds. Nothing from a prior session enters a reading. (The map for symbols outside the hand table uses PRIOR sessions only: corr_pick.)

FUNDS. SPDR11 = XLK XLF XLE XLV XLI XLY XLP XLU XLB XLRE XLC (= mcf.report.compass_live.SECTORS).
       SECTOR17 = SPDR11 + SMH XBI KRE IGV IBIT GDX (industry funds; IBIT = the crypto group, as Hunch's own SECTOR map).
MAP (sector_map.csv, fixed by hand before any data; columns symbol, etf, sign, kind) for Hunch's 200 names:
    kind "stock" = single stock -> its sector fund E: the industry fund where the fixed list has one (semiconductors SMH, software IGV,
                   crypto-linked IBIT, small / mid biotech XBI, regional banks KRE, gold miners GDX), else its SPDR sector fund;
    kind "lev"   = leveraged / inverse fund -> the fund of its UNDERLYING, sign = -1 for an inverse fund (SOXS); no stock-vs-sector reading;
    kind "etf"   = one of the 17 funds itself (or a near copy: SOXX -> SMH, BITO -> IBIT): the sector readings are its fund's; no stock-vs-sector reading;
    kind "none"  = broad index, country, bond, commodity and volatility funds: no mapped sector; only the two market-wide readings exist.
  Any OTHER symbol (Test 3): corr_pick = the fund of SECTOR17 whose DAILY returns (RTH last close to last close) had the highest correlation with the
  symbol's over the 60 sessions before the first session of the trade's calendar month (>= 40 paired days; re-picked monthly; earlier data only);
  no fund reaches 0.30, or too little history -> "none". A leveraged / inverse fund listed in mcf.analytics.madj.ETF_BETA is kind "lev" with that sign
  (its returns are multiplied by the sign before the correlation).

THE 12 NEW READINGS (E = the mapped fund; sgn = the map's sign; all at bar b's close)
 (a) the sector against the market
   sec_rs950    sgn x (E's m950 - SPY's m950)        the sector's lead over SPY since 09:50, % points. HEADLINE
   sec_rs1      sgn x (E's m1 - SPY's m1)            the same over the last bar
   sec_rs3      sgn x (E's m3 - SPY's m3)            over the last 3 bars
   sec_rs5      sgn x (E's m5 - SPY's m5)            over the last 5 bars
   sec_rsfo     sgn x (E's mfo - SPY's mfo)          from the open: the form the code uses today (Hunch sector_fo - spy_fo, Compass sector_up)
 (b) the stock against its sector (kind "stock" only)
   stk_rs950    stock's m950 - E's m950              leader / laggard inside its sector since 09:50
   stk_rs1      stock's m1 - E's m1                  over the last bar
   stk_rs3      stock's m3 - E's m3                  over the last 3 bars
   stk_rsfo     stock's mfo - E's mfo                from the open: the form the SR- setups read (rs_sec)
 (c) leadership rank and breadth of leadership
   sec_rank950  E's place among SECTOR17 by m950: (funds below + half the ties) / (funds with a value - 1), 0 = weakest .. 1 = strongest;
                needs >= 12 of the 17; for sgn = -1 it is 1 - that
   sec_lead950  share of SPDR11 whose m950 is above SPY's m950 (breadth of leadership), 0 .. 1; needs >= 8 of 11. One number per bar for all names
   sec_disp950  standard deviation across SPDR11 of (m950 - SPY's m950), % points (how far apart the sectors are); needs >= 8. One number per bar
Fixed numbers (09:45..09:49 anchor, 1 / 3 / 5 bars, 17 and 11 funds, 12 and 8 minimum, 60 / 40 sessions, 0.30) were set before any outcome; no variant is scored."""
import csv, sys
from pathlib import Path
import numpy as np, pandas as pd

TZ = "America/New_York"
SPDR11 = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC"]
SECTOR17 = SPDR11 + ["SMH", "XBI", "KRE", "IGV", "IBIT", "GDX"]
SEC_A = ["sec_rs950", "sec_rs1", "sec_rs3", "sec_rs5", "sec_rsfo"]
SEC_B = ["stk_rs950", "stk_rs1", "stk_rs3", "stk_rsfo"]
SEC_C = ["sec_rank950", "sec_lead950", "sec_disp950"]
SEC = SEC_A + SEC_B + SEC_C                                  # THE 12 NEW READINGS
SEC_MKT = ["sec_lead950", "sec_disp950"]                     # one number per bar for every name
NB, NMIN, G0, A0, A1 = 130, 390, 6, 15, 19                   # bars, minutes, first guess bar, anchor minutes 09:45..09:49
MIN17, MIN11, CORR_N, CORR_MIN_N, CORR_MIN = 12, 8, 60, 40, 0.30
LEGS = ["m950", "m1", "m3", "m5", "mfo"]

def load_map(path=None):
    """{symbol: (etf or "NONE", sign, kind)} for Hunch's 200 names (sector_map.csv next to this file)"""
    with open(path or Path(__file__).resolve().parent / "sector_map.csv") as f: return {r["symbol"]: (r["etf"], int(r["sign"]), r["kind"]) for r in csv.DictReader(f)}

def bar_at(minute_of_day):
    """the last Hunch bar that closed at or before a time (minutes since midnight ET, may be fractional); -1 = none yet"""
    return int(min(NB - 1, np.floor((minute_of_day - 573) / 3))) if minute_of_day >= 573 else -1

def minute_grid(m1, dates, close_for=None):
    """1-min bars (tz-aware index, columns open / close) -> dict(c = last close at or before each minute (nd, 390), NaN before the first print;
    last = minute of that print (-1 = none yet); o = open of the first printed bar (nd,)). close_for(date) -> exchange close in minutes since midnight."""
    nd = len(dates); c = np.full((nd, NMIN), np.nan); op = np.full((nd, NMIN), np.nan)
    if m1 is not None and len(m1):
        idx = m1.index.tz_convert(TZ) if m1.index.tz is not None else m1.index.tz_localize(TZ)
        mi = np.asarray(idx.hour * 60 + idx.minute - 570); d = np.asarray(idx.strftime("%Y-%m-%d")); di = pd.Series(np.arange(nd), index=list(dates)).reindex(d).to_numpy()
        keep = (mi >= 0) & (mi < NMIN) & np.isfinite(di) & np.isfinite(m1["close"].to_numpy(float))
        if close_for is not None: lim = {x: int(close_for(x)) - 570 for x in dates}; keep &= mi < np.array([lim.get(x, NMIN) for x in d])
        c[di[keep].astype(int), mi[keep]] = m1["close"].to_numpy(float)[keep]; op[di[keep].astype(int), mi[keep]] = m1["open"].to_numpy(float)[keep]
    pr = np.isfinite(c); last = np.maximum.accumulate(np.where(pr, np.arange(NMIN)[None, :], -1), axis=1)
    cf = np.where(last >= 0, np.take_along_axis(c, np.maximum(last, 0), 1), np.nan); first = pr.argmax(1)
    return dict(c=cf, last=last, o=np.where(pr.any(1), op[np.arange(nd), first], np.nan))

def legs(G):
    """the five moves of one symbol at every bar close, each (nd, 130), in %"""
    with np.errstate(divide="ignore", invalid="ignore"):
        C = G["c"][:, 3 * np.arange(NB) + 2]; P = np.where(G["last"][:, A1] >= A0, G["c"][:, A1], np.nan)
        out = {"m950": (C / P[:, None] - 1) * 100, "mfo": (C / G["o"][:, None] - 1) * 100}; out["m950"][:, :G0] = np.nan
        for k in (1, 3, 5): r = np.full_like(C, np.nan); r[:, k:] = (C[:, k:] / C[:, :-k] - 1) * 100; out[f"m{k}"] = r
    return out

def market_part(Gspy, G17):
    """computed once per block of sessions: SPY's legs, the 17 funds' legs, the rank of each fund, and the two market-wide readings.
    G17 = list of 17 minute grids in SECTOR17 order (None for a fund with no bars)"""
    S = legs(Gspy); nd = S["m950"].shape[0]; E = {k: np.full((nd, NB, 17), np.nan) for k in LEGS}
    for j, g in enumerate(G17):
        if g is not None:
            L = legs(g)
            for k in LEGS: E[k][:, :, j] = L[k]
    r = E["m950"]; ok = np.isfinite(r); n = ok.sum(-1)
    with np.errstate(divide="ignore", invalid="ignore"):
        below = (ok[..., None, :] & ok[..., :, None] & (r[..., None, :] < r[..., :, None])).sum(-1); tie = (ok[..., None, :] & ok[..., :, None] & (r[..., None, :] == r[..., :, None])).sum(-1) - 1
        rank = np.where(ok & (n[..., None] >= MIN17), (below + 0.5 * tie) / (n[..., None] - 1), np.nan)
        rel = r[:, :, :11] - S["m950"][:, :, None]; k11 = np.isfinite(rel); n11 = k11.sum(-1); good = n11 >= MIN11
        lead = np.where(good, (k11 & (rel > 0)).sum(-1) / np.maximum(n11, 1), np.nan)
        mu = np.where(k11, rel, 0).sum(-1) / np.maximum(n11, 1); disp = np.where(good, np.sqrt(np.where(k11, (rel - mu[..., None]) ** 2, 0).sum(-1) / np.maximum(n11, 1)), np.nan)
    return dict(spy=S, e=E, rank=rank, lead=lead, disp=disp)

def sec_feats(Gs, etf, sign, kind, M):
    """THE 12 readings of one symbol, dict name -> (nd, 130). Gs = the symbol's minute grid (needed for kind "stock" only, may be None otherwise),
    (etf, sign, kind) = its map entry, M = market_part(...) of the same sessions."""
    nd = M["lead"].shape[0]; out = {f: np.full((nd, NB), np.nan) for f in SEC}; out["sec_lead950"] = M["lead"].copy(); out["sec_disp950"] = M["disp"].copy()
    if kind == "none" or etf not in SECTOR17: return out
    j = SECTOR17.index(etf)
    for nm, k in (("sec_rs950", "m950"), ("sec_rs1", "m1"), ("sec_rs3", "m3"), ("sec_rs5", "m5"), ("sec_rsfo", "mfo")): out[nm] = sign * (M["e"][k][:, :, j] - M["spy"][k])
    out["sec_rank950"] = M["rank"][:, :, j] if sign > 0 else 1 - M["rank"][:, :, j]
    if kind == "stock":
        L = legs(Gs)
        for nm, k in (("stk_rs950", "m950"), ("stk_rs1", "m1"), ("stk_rs3", "m3"), ("stk_rsfo", "mfo")): out[nm] = L[k] - M["e"][k][:, :, j]
    return out

def daily_close(G): return G["c"][:, -1]        # RTH last close of each session (for corr_pick)

def corr_pick(sym_close, fund_close, day, sign=1, self_name=None):
    """map rule for a symbol outside the hand table. sym_close = Series date -> RTH last close; fund_close = DataFrame date x SECTOR17 (its index is the
    session calendar); day = the trade's session. Uses ONLY sessions before the first session of day's calendar month. -> (fund or "NONE", correlation)"""
    cal = sorted(fund_close.index); m0 = next((d for d in cal if d[:7] == day[:7]), day); prior = [d for d in cal if d < m0][-(CORR_N + 1):]
    if len(prior) < CORR_MIN_N + 1: return "NONE", np.nan
    x = sign * sym_close.reindex(prior).astype(float).pct_change(fill_method=None); F = fund_close.reindex(prior).astype(float).pct_change(fill_method=None); best, bc = "NONE", np.nan
    for e in SECTOR17:
        if e == self_name or e not in F: continue
        ok = np.isfinite(x.to_numpy()) & np.isfinite(F[e].to_numpy())
        if ok.sum() < CORR_MIN_N or x[ok].std() == 0 or F[e][ok].std() == 0: continue
        cc = float(np.corrcoef(x[ok], F[e][ok])[0, 1])
        if np.isfinite(cc) and (not np.isfinite(bc) or cc > bc): best, bc = e, cc
    return (best, bc) if np.isfinite(bc) and bc >= CORR_MIN else ("NONE", bc)

def map_entry(symbol, day=None, sym_close=None, fund_close=None, hand=None, lev=None):
    """(etf, sign, kind, source): the hand table for Hunch's 200 names, corr_pick for any other symbol. lev = {symbol: signed leverage} (madj.ETF_BETA)"""
    hand = load_map() if hand is None else hand
    if symbol in hand: return (*hand[symbol], "hand")
    sg = -1 if (lev or {}).get(symbol, 1) < 0 else 1; e, _ = corr_pick(sym_close, fund_close, day, sg, symbol) if sym_close is not None else ("NONE", np.nan)
    return (e, sg, "none" if e == "NONE" else ("lev" if symbol in (lev or {}) else "stock"), "corr60")

# ---------------------------------------------------------------------------------------------------------------- plain loops + self-test
def _slow(bars, sym, dates, etf, sign, kind):
    """the same definitions as plain loops straight from the 1-min frames (independent code)"""
    R = {f: np.full((len(dates), NB), np.nan) for f in SEC}
    def px(s, d):
        m = bars.get(s); c, op = [None] * NMIN, {}
        if m is None: return c, None, []
        for t, row in zip(m.index.tz_convert(TZ), m.itertuples()):
            k = t.hour * 60 + t.minute - 570
            if t.strftime("%Y-%m-%d") == d and 0 <= k < NMIN: c[k] = row.close; op[k] = row.open
        pr = sorted(op); o = op[pr[0]] if pr else None; last = None
        for k in range(NMIN):
            if c[k] is None: c[k] = last
            else: last = c[k]
        return c, o, pr
    for di, d in enumerate(dates):
        P = {s: px(s, d) for s in set(SECTOR17 + ["SPY", sym])}
        def mv(s, b, what):
            c, o, pr = P[s]; C = c[3 * b + 2]
            if C is None: return np.nan
            if what == "m950": return (C / c[A1] - 1) * 100 if (b >= G0 and any(A0 <= k <= A1 for k in pr)) else np.nan
            if what == "mfo": return (C / o - 1) * 100
            k = int(what[1:]); return (C / c[3 * (b - k) + 2] - 1) * 100 if (b - k >= 0 and c[3 * (b - k) + 2] is not None) else np.nan
        for b in range(NB):
            rel = [mv(e, b, "m950") - mv("SPY", b, "m950") for e in SPDR11]; rel = [x for x in rel if np.isfinite(x)]
            if len(rel) >= MIN11: R["sec_lead950"][di, b] = sum(x > 0 for x in rel) / len(rel); R["sec_disp950"][di, b] = float(np.std(rel))
            if kind == "none": continue
            for nm, k in (("sec_rs950", "m950"), ("sec_rs1", "m1"), ("sec_rs3", "m3"), ("sec_rs5", "m5"), ("sec_rsfo", "mfo")): R[nm][di, b] = sign * (mv(etf, b, k) - mv("SPY", b, k))
            v = [mv(e, b, "m950") for e in SECTOR17]; me = mv(etf, b, "m950"); ok = [x for x in v if np.isfinite(x)]
            if np.isfinite(me) and len(ok) >= MIN17:
                rk = (sum(x < me for x in ok) + 0.5 * (sum(x == me for x in ok) - 1)) / (len(ok) - 1); R["sec_rank950"][di, b] = rk if sign > 0 else 1 - rk
            if kind == "stock":
                for nm, k in (("stk_rs950", "m950"), ("stk_rs1", "m1"), ("stk_rs3", "m3"), ("stk_rsfo", "mfo")): R[nm][di, b] = mv(sym, b, k) - mv(etf, b, k)
    return R

def _fake(seed=0, nd=4):
    """made-up 1-min bars: SPY, the 17 funds and 4 test names, with gaps; no real price anywhere"""
    rng = np.random.default_rng(seed); dates = [str(d.date()) for d in pd.bdate_range("2026-06-01", periods=nd)]; bars = {}
    names = {"SPY": 0.0, **{e: 0.0 for e in SECTOR17}, "AAA": 0.35, "BBB": 0.6, "INV": 0.0, "LATE": 0.5}
    for s, miss in names.items():
        rows, p = [], 50 + 100 * rng.random()
        for d in dates:
            t0 = pd.Timestamp(d + " 09:30", tz=TZ); p *= 1 + 0.01 * rng.standard_normal()
            for k in range(-3, NMIN + 4):                                            # a few pre / post-market minutes that must be ignored
                o = p; p = round(p * (1 + 0.0008 * rng.standard_normal()), 2); keep = rng.random() >= miss
                if s == "XLRE": keep = rng.random() >= 0.5
                if s == "BBB" and d == dates[1] and A0 <= k <= A1: keep = False       # no print in 09:45..09:49 -> no since-09:50 reading that day
                if s == "LATE" and k < 35: keep = False                              # first trade at 10:05
                if s == "GDX" and d == dates[2]: keep = False                        # a fund with no bars for a whole session
                if keep: rows.append((t0 + pd.Timedelta(minutes=k), o, max(o, p), min(o, p), p, 100.0))
        bars[s] = pd.DataFrame([r[1:] for r in rows], index=pd.DatetimeIndex([r[0] for r in rows], name="t"), columns=["open", "high", "low", "close", "volume"])
    return dates, bars

def _all(bars, dates, sym, entry):
    M = market_part(minute_grid(bars.get("SPY"), dates), [minute_grid(bars[e], dates) if e in bars else None for e in SECTOR17]); return sec_feats(minute_grid(bars.get(sym), dates), *entry, M), M

def selftest():
    dates, bars = _fake(); T = {"AAA": ("XLK", 1, "stock"), "BBB": ("SMH", 1, "stock"), "INV": ("SMH", -1, "lev"), "LATE": ("XLRE", 1, "stock"), "SPY": ("NONE", 1, "none"), "XLE": ("XLE", 1, "etf")}
    F = {s: _all(bars, dates, s, e)[0] for s, e in T.items()}; M = _all(bars, dates, "AAA", T["AAA"])[1]
    print("made-up bars:", len(dates), "sessions,", len(bars), "symbols; readings per name:", len(SEC))
    for f in SEC: a = F["AAA"][f][:, G0:127]; print(f"  AAA {f:12s} NaN {1 - np.isfinite(a).mean():.3f} min {np.nanmin(a):+.3f} max {np.nanmax(a):+.3f}")
    # 1. ranges, missing rules, identities
    for s in F:
        for f in ("sec_rank950", "sec_lead950"): a = F[s][f][np.isfinite(F[s][f])]; assert not len(a) or (a.min() >= 0 and a.max() <= 1), (s, f)
        for f in SEC:
            if f.endswith("950"): assert not np.isfinite(F[s][f][:, :G0]).any(), (s, f)
    assert all(not np.isfinite(F["SPY"][f]).any() for f in SEC if f not in SEC_MKT) and np.isfinite(F["SPY"]["sec_lead950"][:, G0:]).all()
    assert all(not np.isfinite(F[s][f]).any() for s in ("INV", "XLE") for f in SEC_B) and np.isfinite(F["INV"]["sec_rs950"][:, G0:]).all()
    assert not np.isfinite(F["BBB"]["stk_rs950"][1]).any() and np.isfinite(F["BBB"]["stk_rsfo"][1, G0:]).any() and np.isfinite(F["BBB"]["stk_rs950"][0, G0:]).all()
    assert not np.isfinite(F["LATE"]["stk_rs950"]).any() and not np.isfinite(F["LATE"]["stk_rsfo"][:, :11]).any()          # first trade 10:05: no anchor, nothing before its first print
    assert np.allclose(F["INV"]["sec_rs950"], -F["BBB"]["sec_rs950"], equal_nan=True) and np.allclose(F["INV"]["sec_rank950"], 1 - F["BBB"]["sec_rank950"], equal_nan=True)
    Ls, Lspy = legs(minute_grid(bars["AAA"], dates)), M["spy"]
    for a, b, k in (("stk_rs950", "sec_rs950", "m950"), ("stk_rs1", "sec_rs1", "m1"), ("stk_rs3", "sec_rs3", "m3"), ("stk_rsfo", "sec_rsfo", "mfo")):
        assert np.allclose(F["AAA"][a] + F["AAA"][b], Ls[k] - Lspy[k], atol=1e-9, equal_nan=True)                           # stock vs sector + sector vs SPY = stock vs SPY
    j = SECTOR17.index("XLE"); assert np.allclose(F["XLE"]["sec_rs950"], M["e"]["m950"][:, :, j] - Lspy["m950"], equal_nan=True)
    assert np.isnan(M["rank"][2, :, SECTOR17.index("GDX")]).all() and np.isfinite(F["AAA"]["sec_rank950"][2, G0:]).all()   # a missing fund is left out, the rank still exists (16 >= 12)
    print("identities ok: ranges 0..1, nothing since-09:50 before bar 6, no anchor without a 09:45..09:49 print, nothing before the first print, kind rules, inverse sign, stock-vs-sector + sector-vs-SPY = stock-vs-SPY")
    # 2. plain loops
    for s in ("AAA", "BBB", "INV", "LATE", "SPY"):
        S = _slow(bars, s, dates, *T[s]); bad = [int((~np.isclose(S[f], F[s][f], atol=1e-9, equal_nan=True)).sum()) for f in SEC]; print(f"plain loops vs sec_feats, {s}: cells that differ per reading {bad}"); assert sum(bad) == 0
    # 3. no look-ahead: delete every 1-min bar after minute k0 of session 2 (and every later session) and recompute; bars up to that minute must not change
    d0 = dates[1]
    for k0 in (19, 23, 62, 200, 332):
        cut = pd.Timestamp(d0 + " 09:30", tz=TZ) + pd.Timedelta(minutes=k0 + 1); b2 = {s: m[m.index < cut] for s, m in bars.items()}; bmax = (k0 + 1) // 3 - 1; n = 0
        for s, e in T.items():
            F2 = _all(b2, dates, s, e)[0]
            for f in SEC: a, b = F[s][f][:2].copy(), F2[f][:2].copy(); a[1, bmax + 1:] = b[1, bmax + 1:] = np.nan; assert np.allclose(a, b, atol=1e-12, equal_nan=True), (s, f, k0); n += int(np.isfinite(a).sum())
        # and changing LATER bars must not change earlier readings either
        b3 = {s: pd.concat([m[m.index < cut], m[m.index >= cut] * 1.07]) for s, m in bars.items()}
        for s, e in T.items():
            F3 = _all(b3, dates, s, e)[0]
            for f in SEC: assert np.allclose(F[s][f][1, :bmax + 1], F3[f][1, :bmax + 1], atol=1e-12, equal_nan=True) and np.allclose(F[s][f][0], F3[f][0], atol=1e-12, equal_nan=True), (s, f, k0)
        print(f"cut after minute {k0} of {d0} (last whole bar {bmax}): {n} reading values up to it UNCHANGED (bars deleted, and later bars changed by 7%)")
    # 4. bar_at
    assert [bar_at(x) for x in (572.9, 573, 575.99, 576, 591, 951, 960)] == [-1, 0, 0, 1, 6, 126, 129]
    # 5. the map rule: hand table first; corr_pick finds a planted fund, uses only sessions before the month, and never the month itself
    hand = load_map(); assert len(hand) == 200 and hand["NVDA"] == ("SMH", 1, "stock") and hand["SOXS"] == ("SMH", -1, "lev") and hand["SPY"][2] == "none"
    assert all(e in SECTOR17 or (e == "NONE" and k == "none") for e, _, k in hand.values()) and sum(k == "stock" for _, _, k in hand.values()) == 155
    rng = np.random.default_rng(1); cal = [str(d.date()) for d in pd.bdate_range("2026-03-02", periods=110)]; R = rng.standard_normal((110, 17)) * 0.01
    fund = pd.DataFrame(100 * np.cumprod(1 + R, 0), index=cal, columns=SECTOR17); x = pd.Series(50 * np.cumprod(1 + 0.8 * R[:, SECTOR17.index("KRE")] + 0.004 * rng.standard_normal(110)), index=cal)
    day = cal[-5]; e, c = corr_pick(x, fund, day); assert e == "KRE" and c > 0.5; e2, _ = corr_pick(x, fund, day, sign=-1); assert e2 != "KRE"
    m0 = next(d for d in cal if d[:7] == day[:7]); x2, f2 = x.copy(), fund.copy(); x2[x2.index >= m0] = 1.0; f2.loc[f2.index >= m0] = rng.random((int((f2.index >= m0).sum()), 17)) + 1
    assert corr_pick(x2, f2, day) == (e, c) and corr_pick(x, fund, cal[30])[0] == "NONE" and corr_pick(pd.Series(50 + rng.random(110), index=cal), fund, day)[0] == "NONE"
    assert map_entry("ZZZ", day, x, fund, hand) == ("KRE", 1, "stock", "corr60") and map_entry("NVDA", day, x, fund, hand) == ("SMH", 1, "stock", "hand") and map_entry("ZZI", day, x, fund, hand, {"ZZI": -2.0})[1:3] == (-1, "none")
    print("map ok: 200 hand entries (155 stocks), corr_pick finds the planted fund from the 60 sessions before the month, ignores the month itself, returns NONE on short history or weak correlation")
    print("SELFTEST PASSED (made-up bars only; no outcome, label or R anywhere)")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest": selftest()
    else: print(__doc__)
