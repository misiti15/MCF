"""I9 data pack (slope / trend): Hunch v1 / v2 inputs through the LIVE code (mcf.hunch.data / v2) exactly as I1's build (../../ind-vwap/code/build.py), plus the PREREG's
slope readings (SL) and the lag1_lr6 control, on every guessable 3-min bar of Hunch's 200 names. 2-year backtest bars, 2025-03-03 on. Educational only - not financial advice.
usage: build_slope.py BARS1_DIR OUT_DIR [workers]     env END=YYYY-MM-DD drops later sessions; ONLY_LAST=1 builds the last 3 sessions only (as I1)
       build_slope.py --selftest                      made-up random bars only (no market data, no outcome): the pack path end to end, hand re-computation, no look-ahead
OUT: meta.json (dates, symbols, column lists), <feature>.npy float16 (nd, 121, 200) for b = 6..126, raw_*.npy float32 (nd, 130, 200). Load with ielib.Pack(OUT_DIR).
No label is stored: ielib.Pack derives them from the raw grids as in I1 (next-bar up = Pack.y, 2- / 3-bar = Pack.up[2], Pack.up[3], moves = Pack.ret[h], changed close = Pack.ret[1] != 0,
after-first-minute move = Pack.skip from raw_m1c, time bucket = Pack.tod, hindsight day type = ielib.daytype). ret1 is a BASE column.

Point in time: a reading at bar b's close uses 3-min bars <= b of the same name (and, for the rank, the same bar of the other names: same close), 1-min bars that closed by 09:50:00
for the anchor, and PRIOR sessions for the daily ATR. Each chunk is built with 24 earlier sessions of warm-up (3,120 bars: the carried EMAs have converged; SMA20 is exact).
Hunch back-fills the bars before a name's first trade of the day with that first trade's price. Those rows are NOT used here: every reading is missing until the first trade of the
day ("seen"), and the carried averages read the previous session's last close on such rows instead of the back-filled price.

Definitions (PREREG.md table; c = Hunch's 3-min close as the panel stores it (float32); ATR = the panel's Wilder 14-bar ATR of 3-min bars at bar b, missing if 0):
  EMA9, EMA21  c.ewm(span, adjust=False): alpha = 2 / (span + 1), carried across sessions          SMA20  mean of the last 20 closes, across sessions
  EMA9d        the same EMA9 restarted at the session's first traded bar                           datr   mean true range of the previous 14 sessions (>= 10), as I1's v_datr
  LR6          least-squares slope per bar through closes b-5..b of the same session (all six after the first trade), = (2.5(c0-c5) + 1.5(c1-c4) + 0.5(c2-c3)) / 17.5, c_k = c[b-k]
  P950         close of the last 1-min bar of the session that ended by 09:50:00 (minutes 09:30..09:49); missing if none; stored from b = 6 (raw_p950)
  1  ret3            (c[b] - c[b-3]) / ATR            Hunch's own column (BASE), unchanged          2  fo  (c[b] - session open) / ATR   Hunch's own column (BASE), unchanged
  3  s_ema9          (EMA9d[b] - EMA9d[b-3]) / ATR    b-3 in the same session after the first trade
  4  s_ema21         (EMA21[b] - EMA21[b-5]) / ATR
  5  s_sma20         (SMA20[b] / SMA20[b-5] - 1) x 100                                               clip +-10
  6  s_emadiff       (EMA9[b] - EMA21[b]) / EMA21[b] x 100                                           clip +-10
  7  s_pema21        (c[b] - EMA21[b]) / ATR
  8  s_stack         +1 if c > EMA9 > EMA21; -1 if c < EMA9 < EMA21; else 0                          category
  9  s_lr6           LR6[b] / ATR[b]
  10 s_fo_datr       (c[b] - session open) / datr     session open = Hunch's (the open of the day's first 3-min bar, as in fo)
  11 s_a950          (c[b] - P950) / ATR
  12 s_emadiff_chg3  s_emadiff[b] - s_emadiff[b-3] (before the +-10 clip)                             clip +-5
  13 s_turn          +1 if LR6[b] > 0 and LR6[b-3] <= 0; -1 if LR6[b] < 0 and LR6[b-3] >= 0; else 0; missing before b = 8   category
  14 s_xs_lr6        (average rank - 0.5) / n of s_lr6 among the names with a traded bar b (filled = 0) at the same close; missing on a bar without a trade
  15 u_lr6           abs(s_lr6)
  control lag1_lr6   LR6[b-1] / ATR[b-1] (closes b-6..b-1; nothing of bar b in it)
ATR-scaled readings and the control are clipped at +-20. Stored float16."""
import json, os, sys, time, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF"))
from mcf.hunch import data as D, v2 as V
from mcf.data.bars import close_min
warnings.simplefilter("ignore")
WARM, STEP, G0, G1 = 24, 32, D.GUESS_FIRST, D.GUESS_LAST
BASE = list(dict.fromkeys(D.ALL_FEATURES + V.MICRO_FEATURES + V.SET_A + V.SET_B + ["tick_atr", "log_price"]))
SL_OWN = ["ret3", "fo"]                                                    # readings 1, 2: Hunch v2's own inputs (already in BASE)
SL_NEW = ["s_ema9", "s_ema21", "s_sma20", "s_emadiff", "s_pema21", "s_stack", "s_lr6", "s_fo_datr", "s_a950", "s_emadiff_chg3", "s_turn", "s_xs_lr6", "u_lr6"]   # readings 3..15
SL = SL_OWN + SL_NEW                                                       # THE 15 READINGS (T1 Holm family, T4), in the PREREG's order
SL_CAT = ["s_stack", "s_turn"]                                             # categories (Bin1 cat=True)
SL_UNSIGNED = ["u_lr6"]
SL_REF = ["ret5", "z10", "zopen"]                                          # T1 reference rows, counted, outside Holm (already in BASE)
CTL = ["lag1_lr6"]                                                         # control, not a reading (ret1 is in BASE; the per-ticker rate is fitted in T1)
NO_SLOPE = ["ret3", "ret5", "fo", "z10", "zopen"]                          # T2 NOSLOPE = FULL minus these five
NO_SLOPE_W = NO_SLOPE + ["xs_rank3", "xs_rank_fo", "resid3", "resid_fo"]   # T2 NOSLOPE-W (described)
T2 = {"FULL": {}, "NOSLOPE": dict(minus=NO_SLOPE), "PLUS": dict(plus=SL_NEW), "PLACEBO": dict(plus=SL_NEW, scramble="whole sessions"), "NOSLOPE-W": dict(minus=NO_SLOPE_W)}
CLIP = {**{k: 20.0 for k in ("s_ema9", "s_ema21", "s_pema21", "s_lr6", "s_fo_datr", "s_a950", "u_lr6", "lag1_lr6")}, "s_sma20": 10.0, "s_emadiff": 10.0, "s_emadiff_chg3": 5.0}
RAW = ["c", "o", "h", "l", "v", "filled", "atr", "m1c", "vwap", "p950"]    # m1c = close of the FIRST minute of the bar (bounce check); c..vwap exactly as I1's pack; p950 only from b = 6
SYM, B1, OUT = None, None, None
f32 = lambda s: s.astype(np.float32).astype(float)


def lr6(c0, c1, c2, c3, c4, c5):
    """least-squares slope per bar through six equally spaced closes, c0 the newest. Differences first, so six equal closes give exactly 0."""
    return (2.5 * (c0 - c5) + 1.5 * (c1 - c4) + 0.5 * (c2 - c3)) / 17.5


def slope_feats(m, b3, close_for=close_min):
    """one symbol: 1-min bars m + its panel rows b3 (date, b, o, h, l, c, atr, filled; sorted) -> the single-name readings, one row per b3 row. m1c and vwap are I1's, unchanged."""
    idx = m.index.tz_convert(D.TZ); mi = np.asarray(idx.hour * 60 + idx.minute - 570); day = np.asarray(idx.strftime("%Y-%m-%d"))
    lim = {d: close_for(d) - 570 for d in np.unique(day)}; k = (mi >= 0) & (mi < np.array([lim[d] for d in day])); m, mi, day = m[k], mi[k], day[k]
    tp = (m.high.to_numpy(float) + m.low.to_numpy(float) + m.close.to_numpy(float)) / 3; v = m.volume.to_numpy(float)
    t = pd.DataFrame({"d": day, "b": mi // 3, "pos": mi % 3, "mi": mi, "v": v, "tp": tp, "c": m.close.to_numpy(float)}); ref = t.groupby("d").tp.transform("first"); x = t.tp - ref
    g = t.assign(a=v * x).groupby("d")[["v", "a"]].cumsum(); t["vw"] = ref + g.a / g.v
    last = t.groupby(["d", "b"])[["vw"]].last(); fm = t[t.pos == 0].set_index(["d", "b"]).c.rename("m1c")
    p950 = t[t.mi <= 19].groupby("d").c.last()                                     # the last 1-min bar that ended by 09:50:00
    d = b3.reset_index(drop=True); dd = d.date.astype(str); key = pd.MultiIndex.from_arrays([dd, d.b.astype(int)]); bb = d.b.astype(int)
    vw = last.reindex(key).vw.reset_index(drop=True).groupby(dd).ffill(); c = f32(d.c)
    s = d.groupby(dd).agg(h=("h", "max"), l=("l", "min"), c=("c", "last")); pc = s.c.shift(); tr = pd.concat([s.h - s.l, (s.h - pc).abs(), (s.l - pc).abs()], axis=1).max(axis=1)
    datr = dd.map(tr.rolling(14, min_periods=10).mean().shift(1)).astype(float); datr = datr.where(datr > 0)    # PRIOR sessions only (shift 1)
    seen = (d.filled == 0).groupby(dd).cummax().astype(bool)                       # False on Hunch's back-filled rows before the name's first trade of the day
    cs = c.where(seen); cp = cs.ffill()                                            # cs: this session's closes after the first trade; cp: + the previous session's last close before it
    atr = d.atr.astype(float); a = atr.where(atr > 0); so = f32(d.o).groupby(dd).transform("first"); p9 = f32(dd.map(p950).astype(float))
    e9 = cp.ewm(span=9, adjust=False).mean(); e21 = cp.ewm(span=21, adjust=False).mean(); sma = cp.rolling(20, min_periods=20).mean()
    e9d = cs.groupby(dd).transform(lambda x: x.ewm(span=9, adjust=False).mean())   # restarted at the session's first traded bar
    sh = lambda x, k: x.groupby(dd).shift(k)                                       # earlier bar of the SAME session
    lr = lr6(cs, sh(cs, 1), sh(cs, 2), sh(cs, 3), sh(cs, 4), sh(cs, 5)); l3 = sh(lr, 3); ed = (e9 - e21) / e21 * 100
    o = pd.DataFrame({"m1c": fm.reindex(key).to_numpy(), "vwap": vw.to_numpy(float), "p950": np.where(bb >= G0, p9, np.nan)})
    with np.errstate(all="ignore"):
        o["s_ema9"] = (e9d - sh(e9d, 3)) / a
        o["s_ema21"] = (e21 - e21.shift(5)) / a
        o["s_sma20"] = (sma / sma.shift(5) - 1) * 100
        o["s_emadiff"] = ed
        o["s_pema21"] = (c - e21) / a
        o["s_stack"] = np.where((c > e9) & (e9 > e21), 1.0, np.where((c < e9) & (e9 < e21), -1.0, 0.0)); o.loc[e21.isna().to_numpy(), "s_stack"] = np.nan
        o["s_lr6"] = lr / a
        o["s_fo_datr"] = (c - so) / datr
        o["s_a950"] = np.where(bb >= G0, (c - p9) / a, np.nan)
        o["s_emadiff_chg3"] = ed - ed.shift(3)
        o["s_turn"] = np.where((lr > 0) & (l3 <= 0), 1.0, np.where((lr < 0) & (l3 >= 0), -1.0, 0.0)); o.loc[(lr.isna() | l3.isna()).to_numpy(), "s_turn"] = np.nan
        o["lag1_lr6"] = sh(lr / a, 1)
    for k, lim_ in CLIP.items():
        if k in o: o[k] = o[k].clip(-lim_, lim_)
    o["u_lr6"] = o.s_lr6.abs()
    own = [k for k in SL_NEW + CTL if k != "s_xs_lr6"]; o.loc[~seen.to_numpy(), own] = np.nan   # nothing before the first trade of the day
    return o


def assemble(m1, keep, sym, close_for=close_min):
    """1-min bars {symbol: frame} of the warm-up + kept sessions -> every grid of the pack for the kept sessions. The ONLY path that makes the pack (the self-test runs it too)."""
    si = {s: i for i, s in enumerate(sym)}
    p = D.build_panel(list(m1), loader=lambda s: m1.get(s), close_for=close_for); p["date"] = p.date.astype(str)
    b3 = V.panel_bars3(m1, close_for); F = V.micro_features(b3, m1).drop(columns=["filled"]); F["b"] = F.b.astype(int)
    assert len(F) == len(p) and (F.symbol.to_numpy() == p.symbol.to_numpy()).all() and (F.date.to_numpy() == p.date.to_numpy()).all()
    vf = pd.concat([slope_feats(m1[s], g, close_for) for s, g in p.groupby("symbol", sort=False)], ignore_index=True)
    X = pd.concat([p.reset_index(drop=True), F.drop(columns=["symbol", "date", "b"]).reset_index(drop=True), vf], axis=1); X = X.loc[:, ~X.columns.duplicated()]; X["b"] = X.b.astype(int)
    X = X[X.date.isin(keep)].reset_index(drop=True); live = X.filled == 0
    # reading 14: the cross-section of the names with a traded bar b at the SAME close (point in time)
    v = X.s_lr6.where(live); gk = [X.date, X.b]; X["s_xs_lr6"] = (v.groupby(gk).rank(method="average") - 0.5) / v.groupby(gk).transform("count")
    gb = (X.b >= G0) & (X.b <= G1); R = X[gb].reset_index(drop=True)
    ctx = V.context_features(b3, m1, R[["symbol", "date", "b", "ret1", "ret3", "fo", "vol20", "atr_pct"]], sym); ctx = ctx.drop(columns=["sym_id"])
    di = {d: i for i, d in enumerate(keep)}; rx = (R.date.map(di).to_numpy(), R.b.to_numpy(int) - G0, R.symbol.map(si).to_numpy()); out = {}
    for f in BASE + SL_NEW + CTL:
        g = np.full((len(keep), G1 - G0 + 1, len(sym)), np.nan, np.float16); g[rx] = np.clip((ctx[f] if f in ctx else R[f]).to_numpy(np.float64), -6e4, 6e4); out[f] = g
    ix = (X.date.map(di).to_numpy(), X.b.to_numpy(int), X.symbol.map(si).to_numpy())
    for f in RAW:
        g = np.full((len(keep), 130, len(sym)), np.nan, np.float32); g[ix] = X[f].to_numpy(np.float64); out["raw_" + f] = g
    return out


def chunk(a):
    k, days, keep = a; t0 = time.time(); lo = pd.Timestamp(days[0], tz=D.TZ); hi = pd.Timestamp(days[-1], tz=D.TZ) + pd.Timedelta(days=1); m1 = {}
    for s in SYM:
        x = pd.read_parquet(B1 / f"{s}.parquet", filters=[("t", ">=", lo), ("t", "<", hi)]) if (B1 / f"{s}.parquet").exists() else None
        if x is not None and len(x): m1[s] = x.astype(float)
    assert "SPY" in m1 and "QQQ" in m1
    out = assemble(m1, keep, SYM); np.savez(OUT / f"chunk{k:02d}.npz", **out)
    import resource; print(k, keep[0], keep[-1], round(time.time() - t0), "s", "peak RSS MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, flush=True); return k


def write_meta(d, dates, sym):
    json.dump(dict(dates=dates, symbols=sym, base=BASE, sl=SL, sl_new=SL_NEW, sl_own=SL_OWN, sl_cat=SL_CAT, sl_unsigned=SL_UNSIGNED, sl_ref=SL_REF, sl_ctl=CTL, no_slope=NO_SLOPE, no_slope_w=NO_SLOPE_W,
                   t2=T2, clip=CLIP, micro=V.MICRO_FEATURES, ctx=[c for c in V.CTX_FEATURES if c != "sym_id"], g0=G0), open(Path(d) / "meta.json", "w"))


def selftest():
    """made-up random-walk bars (no market data, no outcome) through assemble(), the path that builds the pack. Checks: every reading re-computed by hand (plain loops, numpy polyfit)
    from the stored raw grids / Hunch's own 3-min bars; flat prices give exactly 0; a name whose first trade comes after 09:50 and a name with a stale 09:50 anchor;
    and that removing every 1-min bar after bar b's close leaves every reading and control up to b unchanged."""
    rng = np.random.default_rng(0); days = [str(x.date()) for x in pd.bdate_range("2026-03-02", periods=WARM + 3)]; keep = days[WARM:]; cf = lambda d: 960
    names = ["SPY", "QQQ", "AAA", "BBB", "CCC", "FLT", "FLU", "LATE", "STALE"]; si = {s: i for i, s in enumerate(names)}

    def bars(s, j):
        out = []
        for d in days:
            n = 390; mi = np.arange(n); keepm = np.ones(n, bool) if s in ("SPY", "QQQ", "FLT", "FLU") else rng.random(n) > (0.25 if s == "CCC" else 0.03)
            c = 50 * (1 + j) * np.exp(np.cumsum(rng.normal(0, 4e-4 * (1 + j), n)))
            if s in ("FLT", "FLU"): c[10:51] = 37.13 if s == "FLT" else 211.07                 # price truly unchanged 09:40..10:20 (3-min closes of bars 3..16)
            if s == "LATE": keepm &= mi >= 45                                                   # first trade 10:15 (bar 15)
            if s == "STALE": keepm &= (mi < 12) | (mi > 25)                                     # no print 09:42..09:55: the anchor is the 09:41 close
            o = np.r_[c[0], c[:-1]]; h, l = np.maximum(o, c) * 1.0002, np.minimum(o, c) * 0.9998
            if s in ("FLT", "FLU"): h[11:51] = l[11:51] = c[11:51]
            ix = pd.date_range(f"{d} 09:30", periods=n, freq="1min", tz=D.TZ)[keepm]
            o, h, l, c = (x.astype(np.float32).astype(float) for x in (o, h, l, c))             # prices as the real files hold them (float32)
            out.append(pd.DataFrame({"open": o[keepm], "high": h[keepm], "low": l[keepm], "close": c[keepm], "volume": rng.integers(100, 9000, n)[keepm].astype(float)}, index=ix))
        return pd.concat(out)

    M = {s: bars(s, j) for j, s in enumerate(names)}; P = assemble(M, keep, names, cf); mine = SL_NEW + CTL; fin = lambda a: a[np.isfinite(a)]; col = lambda k, s: P[k][:, :, si[s]].astype(float)
    assert len(SL) == 15 and len(SL_NEW) == 13 and len(set(SL)) == 15 and set(SL_OWN + SL_REF + NO_SLOPE_W + ["ret1"]) <= set(BASE) and not set(SL_NEW + CTL) & set(BASE) and set(SL_CAT + SL_UNSIGNED) <= set(SL)
    assert all(P[k].shape == (3, 121, len(names)) and P[k].dtype == np.float16 for k in BASE + mine) and all(P["raw_" + k].shape == (3, 130, len(names)) for k in RAW)
    # 1. hand re-computation, name by name, from Hunch's own 3-min bars (D.bars3) and the stored ATR: plain loops, np.polyfit, no pandas ewm / rolling
    nchk, worst = 0, 0.0
    def close_(a, b, k, tol=2e-3):
        nonlocal nchk, worst; assert np.isnan(a) == np.isnan(b), (k, a, b)                 # a = the pack's float16 cell, b = the hand value
        if np.isfinite(a): e = abs(a - b) / max(1e-3, abs(a)); worst = max(worst, e); assert e < tol, (k, a, b); nchk += 1
    for s in names:
        g = D.bars3(M[s], cf); g["date"] = g.date.astype(str); C = g.c.to_numpy(np.float32).astype(float); FL = g.filled.to_numpy(); DT = g.date.to_numpy(); BB = g.b.to_numpy(int); n = len(g)
        seen = np.zeros(n, bool); cp = np.full(n, np.nan); e9 = np.full(n, np.nan); e21 = np.full(n, np.nan); e9d = np.full(n, np.nan); sma = np.full(n, np.nan)
        for i in range(n):
            seen[i] = (FL[i] == 0) or (i > 0 and DT[i - 1] == DT[i] and seen[i - 1]); cp[i] = C[i] if seen[i] else (cp[i - 1] if i else np.nan)
            if np.isfinite(cp[i]):
                e9[i] = cp[i] if not (i and np.isfinite(e9[i - 1])) else 0.2 * cp[i] + 0.8 * e9[i - 1]; e21[i] = cp[i] if not (i and np.isfinite(e21[i - 1])) else cp[i] / 11 + e21[i - 1] * 10 / 11
            if seen[i]: e9d[i] = C[i] if not (i and DT[i - 1] == DT[i] and seen[i - 1]) else 0.2 * C[i] + 0.8 * e9d[i - 1]
            if i >= 19 and np.isfinite(cp[i - 19]): sma[i] = cp[i - 19:i + 1].mean()
        dayix = {d: np.flatnonzero(DT == d) for d in days}; trs = []
        for q, d in enumerate(days):
            j = dayix[d]; hi_, lo_ = g.h.to_numpy(float)[j].max(), g.l.to_numpy(float)[j].min(); pc = C[dayix[days[q - 1]][-1]] if q else np.nan
            trs.append(max(hi_ - lo_, abs(hi_ - pc), abs(lo_ - pc)) if q else hi_ - lo_)
        m = M[s]; mm = np.asarray(m.index.hour * 60 + m.index.minute - 570); md = np.asarray(m.index.strftime("%Y-%m-%d"))
        for q, d in enumerate(keep):
            j0 = dayix[d][0]; datr = np.mean(trs[WARM + q - 14:WARM + q]); so = float(np.float32(g.o.to_numpy()[j0])); k9 = (md == d) & (mm <= 19); p9 = float(np.float32(m.close.to_numpy()[k9][-1])) if k9.any() else np.nan
            lrv = lambda i: (np.polyfit(np.arange(6.0), C[i - 5:i + 1], 1)[0] if (BB[i] >= 5 and seen[i - 5]) else np.nan)
            for b in list(range(G0, 30)) + [60, 99, 126]:
                i = j0 + b; A = float(P["raw_atr"][q, b, si[s]]); A = A if A > 0 else np.nan; ok = seen[i]; V_ = lambda k: float(P[k][q, b - G0, si[s]]); N = lambda x: x if ok else np.nan
                assert P["raw_c"][q, b, si[s]] == np.float32(C[i]) and abs(P["raw_p950"][q, b, si[s]] - p9) < 1e-9 or (np.isnan(p9) and np.isnan(P["raw_p950"][q, b, si[s]]))
                close_(V_("ret3"), np.clip((C[i] - C[i - 3]) / A, -20, 20), "ret3"); close_(V_("fo"), np.clip((C[i] - so) / A, -20, 20), "fo")
                close_(V_("s_ema9"), N(np.clip((e9d[i] - e9d[i - 3]) / A, -20, 20) if seen[i - 3] else np.nan), "s_ema9"); close_(V_("s_ema21"), N(np.clip((e21[i] - e21[i - 5]) / A, -20, 20)), "s_ema21")
                close_(V_("s_sma20"), N(np.clip((sma[i] / sma[i - 5] - 1) * 100, -10, 10)), "s_sma20", 2e-2); ed = lambda i: (e9[i] - e21[i]) / e21[i] * 100
                close_(V_("s_emadiff"), N(np.clip(ed(i), -10, 10)), "s_emadiff"); close_(V_("s_pema21"), N(np.clip((C[i] - e21[i]) / A, -20, 20)), "s_pema21")
                close_(V_("s_stack"), N(1.0 if C[i] > e9[i] > e21[i] else -1.0 if C[i] < e9[i] < e21[i] else 0.0), "s_stack")
                L0 = lrv(i); L3 = lrv(i - 3) if b >= 8 else np.nan; close_(V_("s_lr6"), N(np.clip(L0 / A, -20, 20)), "s_lr6", 5e-3); close_(V_("u_lr6"), N(abs(np.clip(L0 / A, -20, 20))), "u_lr6", 5e-3)
                close_(V_("s_fo_datr"), N(np.clip((C[i] - so) / datr, -20, 20)), "s_fo_datr"); close_(V_("s_a950"), N(np.clip((C[i] - p9) / A, -20, 20)), "s_a950")
                close_(V_("s_emadiff_chg3"), N(np.clip(ed(i) - ed(i - 3), -5, 5)), "s_emadiff_chg3", 2e-2)
                if np.isfinite(L0) and np.isfinite(L3) and min(abs(L0), abs(L3)) > 1e-9: close_(V_("s_turn"), N(1.0 if (L0 > 0 and L3 <= 0) else -1.0 if (L0 < 0 and L3 >= 0) else 0.0), "s_turn")
                elif not (np.isfinite(L0) and np.isfinite(L3)): assert np.isnan(V_("s_turn"))
                Ap = float(P["raw_atr"][q, b - 1, si[s]]); close_(V_("lag1_lr6"), N(np.clip(lrv(i - 1) / (Ap if Ap > 0 else np.nan), -20, 20)), "lag1_lr6", 5e-3)
    # 2. identities on the stored grids
    assert np.array_equal(P["u_lr6"], np.abs(P["s_lr6"]), equal_nan=True) and all(set(np.unique(fin(P[k].astype(float)))) <= {-1., 0., 1.} for k in SL_CAT) and all((np.unique(fin(P[k].astype(float))).size == 3) for k in SL_CAT)
    a, b = P["lag1_lr6"][:, 1:].astype(float), P["s_lr6"][:, :-1].astype(float); k = np.isfinite(a) & np.isfinite(b); assert k.mean() > 0.8 and (a[k] == b[k]).all(), "lag1_lr6[b] = s_lr6[b-1]"
    live = P["raw_filled"][:, G0:G1 + 1] == 0; r = P["s_xs_lr6"].astype(float); assert fin(r).min() > 0 and fin(r).max() < 1 and not np.isfinite(r[~live]).any() and np.array_equal(np.isfinite(r), live & np.isfinite(P["s_lr6"]))
    x = np.where(np.isfinite(r), P["s_lr6"].astype(float), np.nan); o1 = np.argsort(np.argsort(np.nan_to_num(x[0, 30], nan=99)))[np.isfinite(x[0, 30])]; o2 = np.argsort(np.argsort(np.nan_to_num(r[0, 30], nan=99)))[np.isfinite(r[0, 30])]; assert (o1 == o2).all()
    assert abs(np.nanmean(r) - 0.5) < 1e-3, "ranks average 0.5"
    # 3. flat prices: exactly 0 slope, no turn, equal (tied) ranks; bars 8..16 have six equal closes (3..16 flat)
    fl = slice(8 - G0, 16 - G0 + 1)
    for s in ("FLT", "FLU"): assert (col("s_lr6", s)[:, fl] == 0).all() and (col("u_lr6", s)[:, fl] == 0).all() and (col("lag1_lr6", s)[:, 9 - G0:17 - G0] == 0).all() and (col("s_turn", s)[:, 11 - G0:17 - G0] == 0).all()
    assert (col("s_xs_lr6", "FLT")[:, fl] == col("s_xs_lr6", "FLU")[:, fl]).all()
    # 4. first trade after 09:50 (LATE, bar 15): nothing before it, no anchor all day, the fitted line from bar 20, the turn from bar 23; STALE keeps the 09:41 close as its anchor
    L = lambda k: col(k, "LATE"); assert all(not np.isfinite(L(k)[:, :15 - G0]).any() for k in mine) and not np.isfinite(L("s_a950")).any() and not np.isfinite(P["raw_p950"][:, :, si["LATE"]]).any()
    assert not np.isfinite(L("s_lr6")[:, :20 - G0]).any() and np.isfinite(L("s_lr6")[:, 20 - G0:]).all() and not np.isfinite(L("s_turn")[:, :23 - G0]).any() and np.isfinite(L("s_turn")[:, 23 - G0:]).all()
    assert not np.isfinite(L("s_ema9")[:, :18 - G0]).any() and np.isfinite(L("s_ema9")[:, 18 - G0:]).all() and np.isfinite(L("s_ema21")[:, 15 - G0:]).all() and np.isfinite(L("lag1_lr6")[:, 21 - G0:]).all() and not np.isfinite(L("lag1_lr6")[:, :21 - G0]).any()
    assert np.isfinite(col("s_a950", "STALE")).all() and not np.isfinite(P["raw_p950"][:, :G0]).any() and np.isfinite(P["raw_p950"][:, G0:, si["AAA"]]).all()
    assert not np.isfinite(P["s_turn"][:, :2]).any() and np.isfinite(col("s_turn", "SPY")[:, 2:]).all() and all(np.isfinite(col(k, "SPY")).all() for k in mine if k != "s_turn")
    # 5. no look-ahead through the pack path: cut every name's 1-min bars after bar bb's close on the last session (bb = 14: LATE has not traded yet)
    n = 0; cmp = mine + ["raw_p950", "raw_c", "raw_atr", "raw_m1c", "raw_vwap"]; base_diff = set()
    for bb in (6, 7, 8, 9, 14, 15, 20, 40, 126):
        cut = pd.Timestamp(f"{days[-1]} 09:30", tz=D.TZ) + pd.Timedelta(minutes=3 * (bb + 1)); Q = assemble({s: m[m.index < cut] for s, m in M.items()}, keep, names, cf)
        for k in cmp + BASE:
            a, b = P[k], Q[k]; hi = bb + 1 if k.startswith("raw_") else bb - G0 + 1
            if k in ("raw_c", "raw_atr", "raw_m1c", "raw_vwap") or k in BASE:      # Hunch's own grids: its back-fill before a first trade is not this build's; compared on the other names
                j = [si[s] for s in names if s != "LATE"]; same = np.array_equal(a[:2][:, :, j], b[:2][:, :, j], equal_nan=True) and np.array_equal(a[2, :hi][:, j], b[2, :hi][:, j], equal_nan=True)
                if k in BASE:
                    if not same: base_diff.add(k)
                    continue
            else: same = np.array_equal(a[:2], b[:2], equal_nan=True) and np.array_equal(a[2, :hi], b[2, :hi], equal_nan=True)
            assert same, (k, bb); n += 1
    print(f"selftest ok: {len(names)} made-up names, {len(days)} sessions through assemble(); hand re-computation of the 15 readings + control ({nchk} cells, worst relative gap {worst:.1e} = float16 rounding), "
          f"identities, flat price = exactly 0, first-trade / anchor rules and no-look-ahead ({n} grid comparisons, 9 cut points) passed.")
    print("Hunch's own inputs that changed at bars <= b when later bars were removed (not this build's columns; names with a late first trade left out):", sorted(base_diff) or "none")
    print("share of guessable cells with a value (made-up bars):"); print(pd.Series({k: np.isfinite(P[k]).mean() for k in SL + CTL}).round(3).to_string())


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest": selftest(); sys.exit()
    B1, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(exist_ok=True, parents=True); SYM = V.load().symbols; t00 = time.time()
    days = sorted(set(pd.read_parquet(B1 / "SPY.parquet").index.strftime("%Y-%m-%d"))); assert days[0] > "2025-02-28", "locked block"
    if os.environ.get("END"): days = [d for d in days if d <= os.environ["END"]]
    if os.environ.get("ONLY_LAST"): days = days[-(WARM + 3):]
    J = [(k, days[max(0, i - WARM):i + STEP], days[i:i + STEP]) for k, i in enumerate(range(WARM, len(days), STEP))]
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 3, maxtasksperchild=1) as P: list(P.imap_unordered(chunk, J))
    use = days[WARM:]; Z = [np.load(OUT / f"chunk{k:02d}.npz") for k, _, _ in J]
    for f in Z[0].files: np.save(OUT / f"{f}.npy", np.concatenate([z[f] for z in Z]))
    for k, _, _ in J: os.remove(OUT / f"chunk{k:02d}.npz")
    write_meta(OUT, use, SYM); print("DONE", len(use), "sessions", use[0], use[-1], "| readings", len(SL), "| build", round(time.time() - t00), "s | share of name-days without a 09:50 anchor:",
                                     round(float(1 - np.isfinite(np.load(OUT / "raw_p950.npy", mmap_mode="r")[:, G0]).mean()), 4))
