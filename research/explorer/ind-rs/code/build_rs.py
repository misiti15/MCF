"""I5 data pack: Hunch v1 / v2 inputs through the LIVE code (mcf.hunch.data / v2) exactly as I1's build (../../ind-vwap/code/build.py), plus the 13 new relative-strength
readings (rs_*), 6 controls (ctl_*) and the raw "legs" they are made of, on every guessable 3-min bar of Hunch's 200 names. 2-year backtest bars, 2025-03-03 on.
Educational only - not financial advice.
usage: build_rs.py BARS1_DIR OUT_DIR [workers]        env END=YYYY-MM-DD drops later sessions; ONLY_LAST=1 builds the last 3 sessions only (as I1)
       build_rs.py --selftest                         made-up random bars only (no market data, no outcome): the pack path end to end, identities, no look-ahead
       build_rs.py --parity RS_PACK I1_PACK [--addon] input-against-input comparison with I1's pack on the common sessions (no outcome); --addon copies the rs grids into I1_PACK
       from build_rs import wrongmkt                  T2 version PLUS-WRONGMKT: the 13 readings with another session's market leg (own leg kept)
PREREG plan: main pack = END=2026-12-24 (T1, T2, T4: 332 test sessions); forward pack = a second OUT_DIR built with ONLY_LAST=1 and END=<last complete session> (features of 12-28 on only).
OUT: meta.json (dates, symbols, column lists), <feature>.npy float16 (nd, 121, 200) for b = 6..126, raw_*.npy float32 (nd, 130, 200).

Point in time: a reading at bar b's close uses 1-min bars that closed at or before bar b's close, the same bar of the other names (same close), and PRIOR sessions
(beta, daily ATR). Each chunk is built with 24 earlier sessions of warm-up. Rows before a name's first trade of the day (Hunch back-fills them) carry no reading.

Definitions (PREREG.md table; C = Hunch's 3-min close as the panel stores it (float32), carried flat on a bar without a trade; all moves inside ONE session):
  P950        the stock's last 1-min close of the minutes 09:45..09:49 (the last one ends at 09:50:00), rounded to float32 like C; missing all day if none of those minutes traded
  own950      100 x ln(C[b] / P950), b >= 6 (the bar closing 09:51)                                   -> control ctl_own950
  fo%         100 x (C[b] / session open - 1), session open = open of the day's first 3-min bar (Hunch's own; the setups' fromOpen)   -> control ctl_fo
  lr_k        100 x ln(C[b] / C[b-k]), bar b-k in the same session (it may lie before 09:50)           -> controls ctl_lr1, ctl_lr5, ctl_lr10
  rs_spy950   own950 - SPY's own950                         rs_qqq950   own950 - QQQ's own950          (SPY's own950 alone -> control ctl_spy950)
  rs_b950     own950 - beta_spy x SPY's own950; beta_spy = Hunch v2's own input (3-min returns of the previous 20 sessions, >= 300 pairs); SPY's own row = rs_spy950 (beta 1, exactly 0)
  rs_datr950  rs_spy950 / (100 x daily ATR / P950), daily ATR = mean true range of the previous 14 sessions (>= 10), as I1's v_datr; clipped at +-20
  rs_rank950  rank of own950 among the names with a traded bar b, (rank - 0.5) / n in 0..1 (average rank on ties); missing on a bar without a trade. No market leg.
  rs_open_spy fo% - SPY's fo%  (the setups' rs_spy)       rs_open_univ  fo% - median fo% of the names with a traded bar b (the setups' rs_univ, on Hunch's 200 names)
  rs_spy1 / rs_spy5 / rs_spy10   lr_k - SPY's lr_k for k = 1, 5, 10 bars (3, 15, 30 minutes; rs_spy5 = the setups' rs_spy3, which is 3 five-minute bars)
  rs_accel    rs_spy5[b] - rs_spy5[b-5]  (the last 15 minutes' relative move minus the 15 minutes before; needs b >= 10)
  rs_hilo     category: the line rs_spy950 made a new high of the day (+1) or a new low (-1) at bar b, b-1 or b-2 (the latest such event), else 0.
              High / low of the day = max / min of 0 (the 09:50 start) and the line on bars 6..b-1. Events count from b = 9 (the bar closing 10:00, three earlier line bars); bars 6..8 are 0
  rs_div      category: +1 = stock up and SPY down since 09:50, -1 = stock down and SPY up, 0 = same direction or either unchanged
The 13 readings are computed by ONE function (rs_from_legs) from the float32 leg grids that the pack stores (raw_x_*), so wrongmkt() with the identity order reproduces the pack bit for bit."""
import json, os, sys, time, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF"))
from mcf.hunch import data as D, v2 as V
from mcf.data.bars import close_min
warnings.simplefilter("ignore")
WARM, STEP, G0, G1, HILO_FIRST = 24, 32, D.GUESS_FIRST, D.GUESS_LAST, 9
BASE = list(dict.fromkeys(D.ALL_FEATURES + V.MICRO_FEATURES + V.SET_A + V.SET_B + ["tick_atr", "log_price"]))
RS_NEW = ["rs_spy950", "rs_qqq950", "rs_b950", "rs_datr950", "rs_rank950", "rs_open_spy", "rs_open_univ", "rs_spy1", "rs_spy5", "rs_spy10", "rs_accel", "rs_hilo", "rs_div"]   # the 13 new readings
RS_OWN = ["resid_fo", "resid1"]                           # Hunch v2's own inputs inside the 15 readings (already in BASE)
RS = RS_NEW + RS_OWN                                      # THE 15 READINGS (T1 Holm family, T4)
RS_CAT = ["rs_hilo", "rs_div"]                            # categories (Bin1 cat=True)
RS_REF = ["resid3", "xs_z_resid1", "m1_resid", "resid0", "xs_rank_fo", "xs_rank1"]   # T1 reference rows, counted, outside Holm (already in BASE)
NO_RS = RS_OWN + ["resid3", "xs_z_resid1", "m1_resid", "resid0"]                     # T2 NO-RS = FULL minus these six
CTL = ["ctl_own950", "ctl_fo", "ctl_lr1", "ctl_lr5", "ctl_lr10", "ctl_spy950"]       # own legs, nothing subtracted, and SPY's move since 09:50 alone (controls, not readings)
OWN_LEG = {"rs_spy950": "ctl_own950", "rs_qqq950": "ctl_own950", "rs_b950": "ctl_own950", "rs_datr950": "ctl_own950", "rs_hilo": "ctl_own950", "rs_div": "ctl_own950",
           "rs_open_spy": "ctl_fo", "rs_open_univ": "ctl_fo", "resid_fo": "ctl_fo", "rs_spy1": "ctl_lr1", "rs_spy5": "ctl_lr5", "rs_accel": "ctl_lr5", "rs_spy10": "ctl_lr10"}   # T1 "relative or just strong?" tables (13); resid1 -> the over-ret1 table; rs_rank950 is the own move
T2 = {"NO-RS": dict(minus=NO_RS), "NO-RS-PAIR": dict(minus=NO_RS + ["exp1", "xs_r0"]), "NO-RS-RANK": dict(minus=NO_RS + ["xs_rank1", "xs_rank3", "xs_rank_fo"]),
      "PLUS": dict(plus=RS_NEW), "PLACEBO": dict(plus=RS_NEW, scramble="whole sessions"), "PLUS-WRONGMKT": dict(plus=RS_NEW, scramble="market leg of another session (wrongmkt)"), "OWN950": dict(plus=["ctl_own950"]),
      "L-950": dict(plus=RS_NEW[:5]), "L-open": dict(plus=RS_NEW[5:7]), "L-recent": dict(plus=RS_NEW[7:11]), "L-event": dict(plus=RS_NEW[11:])}
LEGS = ["own950", "fo", "lr1", "lr5", "lr10", "datr", "beta"]                        # stored as raw_x_<leg>.npy
RAW = ["c", "o", "h", "l", "v", "filled", "atr", "m1c", "vwap", "p950"]   # m1c = close of the FIRST minute of the bar (bounce check); c..vwap exactly as I1's pack; p950 only from b = 6
SYM, B1, OUT = None, None, None
f32 = lambda s: s.astype(np.float32).astype(float)


def own_feats(m, b3, close_for=close_min):
    """one symbol: 1-min bars m + its panel rows b3 (date, b, o, h, l, c, filled; sorted) -> the single-name pieces, one row per b3 row. m1c and vwap are I1's, unchanged."""
    idx = m.index.tz_convert(D.TZ); mi = np.asarray(idx.hour * 60 + idx.minute - 570); day = np.asarray(idx.strftime("%Y-%m-%d"))
    lim = {d: close_for(d) - 570 for d in np.unique(day)}; k = (mi >= 0) & (mi < np.array([lim[d] for d in day])); m, mi, day = m[k], mi[k], day[k]
    tp = (m.high.to_numpy(float) + m.low.to_numpy(float) + m.close.to_numpy(float)) / 3; v = m.volume.to_numpy(float)
    t = pd.DataFrame({"d": day, "b": mi // 3, "pos": mi % 3, "mi": mi, "v": v, "tp": tp, "c": m.close.to_numpy(float)}); ref = t.groupby("d").tp.transform("first"); x = t.tp - ref
    g = t.assign(a=v * x).groupby("d")[["v", "a"]].cumsum(); t["vw"] = ref + g.a / g.v
    last = t.groupby(["d", "b"])[["vw"]].last(); fm = t[t.pos == 0].set_index(["d", "b"]).c.rename("m1c")
    p950 = t[(t.mi >= 15) & (t.mi <= 19)].groupby("d").c.last()                    # last 1-min close of 09:45..09:49 = the 09:50 state (never older than 5 minutes)
    d = b3.reset_index(drop=True); dd = d.date.astype(str); key = pd.MultiIndex.from_arrays([dd, d.b.astype(int)])
    vw = last.reindex(key).vw.reset_index(drop=True).groupby(dd).ffill(); c = f32(d.c); bb = d.b.astype(int)
    s = d.groupby(dd).agg(h=("h", "max"), l=("l", "min"), c=("c", "last")); pc = s.c.shift(); tr = pd.concat([s.h - s.l, (s.h - pc).abs(), (s.l - pc).abs()], axis=1).max(axis=1)
    datr = dd.map(tr.rolling(14, min_periods=10).mean().shift(1)).astype(float)    # PRIOR sessions only (shift 1)
    p9 = f32(dd.map(p950).astype(float)); so = f32(d.o).groupby(dd).transform("first")      # float32 like the panel's close: an unchanged price gives exactly 0
    seen = (d.filled == 0).groupby(dd).cummax().to_numpy(bool)                     # False on the back-filled rows before the name's first trade of the day
    o = pd.DataFrame({"m1c": fm.reindex(key).to_numpy(), "vwap": vw.to_numpy(float), "p950": np.where(bb >= G0, p9, np.nan)})
    with np.errstate(all="ignore"):
        o["x_own950"] = np.where((bb >= G0) & seen, 100 * np.log(c / p9), np.nan); o["x_fo"] = np.where(seen, 100 * (c / so - 1), np.nan)
        for k in (1, 5, 10): o[f"x_lr{k}"] = np.where(seen, 100 * np.log(c / c.groupby(dd).shift(k)), np.nan)
        o["x_datr"] = (100 * datr / p9).to_numpy()
    return o


def market(L, js, jq):
    """the market legs (days, 130) from the leg grids: SPY's and QQQ's own columns and the median % from the open of the names with a traded bar"""
    with np.errstate(all="ignore"):
        return dict(spy950=L["own950"][:, :, js], qqq950=L["own950"][:, :, jq], spyfo=L["fo"][:, :, js], spy1=L["lr1"][:, :, js], spy5=L["lr5"][:, :, js], spy10=L["lr10"][:, :, js],
                    medfo=np.nanmedian(np.where(L["live"], np.asarray(L["fo"], np.float64), np.nan), -1))


def rs_from_legs(L, M, js):
    """leg grids L (days, 130 bars, names: own950, fo, lr1, lr5, lr10, datr, beta, live) + market legs M (days, 130) -> the 13 rs_ readings (days, 130, names).
    Same-bar values and earlier bars of the same session only. js = SPY's column."""
    A = lambda k: np.asarray(L[k], np.float64); m = lambda k: np.asarray(M[k], np.float64)[:, :, None]; own = A("own950"); nd, nb, ns = own.shape; o = {}
    with np.errstate(all="ignore"):
        ln = own - m("spy950"); o["rs_spy950"] = ln; o["rs_qqq950"] = own - m("qqq950")
        o["rs_b950"] = own - A("beta") * m("spy950"); o["rs_b950"][:, :, js] = np.where(np.isfinite(o["rs_b950"][:, :, js]), ln[:, :, js], np.nan)     # SPY: beta is 1 by definition
        da = A("datr"); o["rs_datr950"] = np.clip(ln / np.where(da > 0, da, np.nan), -20, 20)
        v = pd.DataFrame(np.where(L["live"], own, np.nan).reshape(-1, ns)); o["rs_rank950"] = ((v.rank(axis=1, method="average").to_numpy() - 0.5) / v.notna().sum(1).to_numpy()[:, None]).reshape(own.shape)
        o["rs_open_spy"] = A("fo") - m("spyfo"); o["rs_open_univ"] = A("fo") - m("medfo")
        for k in (1, 5, 10): o[f"rs_spy{k}"] = A(f"lr{k}") - m(f"spy{k}")
        sh = lambda a, k: np.concatenate([np.full((nd, k, ns), np.nan), a[:, :-k]], 1); o["rs_accel"] = o["rs_spy5"] - sh(o["rs_spy5"], 5)
        hi = np.maximum(np.nan_to_num(sh(np.fmax.accumulate(ln, 1), 1)), 0); lo = np.minimum(np.nan_to_num(sh(np.fmin.accumulate(ln, 1), 1)), 0)        # highest / lowest of 0 and the line on EARLIER bars
        ev = np.where(ln > hi, 1.0, np.where(ln < lo, -1.0, 0.0)); ev[:, :HILO_FIRST] = 0; x = ev.copy()
        for k in (1, 2): x = np.where(x != 0, x, np.nan_to_num(sh(ev, k)))         # the latest event of bars b, b-1, b-2
        o["rs_hilo"] = np.where(np.isfinite(ln), x, np.nan); s = m("spy950") + 0 * own
        o["rs_div"] = np.where(np.isfinite(own) & np.isfinite(s), ((own > 0) & (s < 0)).astype(float) - ((own < 0) & (s > 0)), np.nan)
    return o


def wrongmkt(pack, perm, block=48):
    """PLUS-WRONGMKT: the 13 readings of every session i recomputed with the SPY / QQQ / median legs of session perm[i] (own legs, beta, daily ATR kept).
    perm = the placebo's session order (perm[i] == i leaves a session as it is). Returns {reading: float16 (nd, 121, names)}. rs_rank950 has no market leg and does not change.
    A source session that is a half day leaves the afternoon missing."""
    pack = Path(pack); meta = json.load(open(pack / "meta.json")); js, jq = meta["symbols"].index("SPY"), meta["symbols"].index("QQQ"); perm = np.asarray(perm); nd = len(meta["dates"]); assert len(perm) == nd
    R = {k: np.load(pack / f"raw_x_{k}.npy", mmap_mode="r") for k in LEGS}; fl = np.load(pack / "raw_filled.npy", mmap_mode="r"); out = {r: np.empty((nd, G1 - G0 + 1, len(meta["symbols"])), np.float16) for r in RS_NEW}
    get = lambda ix: {**{k: np.asarray(R[k][ix], np.float64) for k in LEGS}, "live": np.asarray(fl[ix]) == 0}
    for a in range(0, nd, block):
        ix = np.arange(a, min(a + block, nd)); L = get(ix); src = perm[ix]; u, inv = np.unique(src, return_inverse=True); Mu = market(get(u), js, jq); o = rs_from_legs(L, {k: x[inv] for k, x in Mu.items()}, js)
        for r in RS_NEW: out[r][ix] = np.clip(o[r][:, G0:G1 + 1], -6e4, 6e4)
    return out


def assemble(m1, keep, sym, close_for=close_min):
    """1-min bars {symbol: frame} of the warm-up + kept sessions -> every grid of the pack for the kept sessions. The ONLY path that makes the pack (the self-test runs it too)."""
    si = {s: i for i, s in enumerate(sym)}; js, jq = si["SPY"], si["QQQ"]
    p = D.build_panel(list(m1), loader=lambda s: m1.get(s), close_for=close_for); p["date"] = p.date.astype(str)
    b3 = V.panel_bars3(m1, close_for); F = V.micro_features(b3, m1).drop(columns=["filled"]); F["b"] = F.b.astype(int)
    assert len(F) == len(p) and (F.symbol.to_numpy() == p.symbol.to_numpy()).all() and (F.date.to_numpy() == p.date.to_numpy()).all()
    vf = pd.concat([own_feats(m1[s], g, close_for) for s, g in p.groupby("symbol", sort=False)], ignore_index=True)
    X = pd.concat([p.reset_index(drop=True), F.drop(columns=["symbol", "date", "b"]).reset_index(drop=True), vf], axis=1); X = X.loc[:, ~X.columns.duplicated()]; X["b"] = X.b.astype(int)
    X = X[X.date.isin(keep)].reset_index(drop=True); gb = (X.b >= G0) & (X.b <= G1); R = X[gb].reset_index(drop=True)
    ctx = V.context_features(b3, m1, R[["symbol", "date", "b", "ret1", "ret3", "fo", "vol20", "atr_pct"]], sym); ctx = ctx.drop(columns=["sym_id"])
    di = {d: i for i, d in enumerate(keep)}; shp = (len(keep), 130, len(sym)); ix = (X.date.map(di).to_numpy(), X.b.to_numpy(int), X.symbol.map(si).to_numpy()); out = {}
    for f in RAW:
        g = np.full(shp, np.nan, np.float32); g[ix] = X[f].to_numpy(np.float64); out["raw_" + f] = g
    L = {}
    for f in LEGS[:-1]:
        g = np.full(shp, np.nan, np.float32); g[ix] = X["x_" + f].to_numpy(np.float64); L[f] = g
    rx = (R.date.map(di).to_numpy(), R.b.to_numpy(int), R.symbol.map(si).to_numpy()); g = np.full(shp, np.nan, np.float32); g[rx] = ctx["beta_spy"].to_numpy(np.float64); L["beta"] = np.where(np.isfinite(L["fo"]), g, np.nan).astype(np.float32)   # v2's own beta: PRIOR 20 sessions only; none before the first trade
    for f in LEGS: out["raw_x_" + f] = L[f]
    L["live"] = out["raw_filled"] == 0; M = market(L, js, jq); new = rs_from_legs(L, M, js)
    new.update(ctl_own950=L["own950"], ctl_fo=L["fo"], ctl_lr1=L["lr1"], ctl_lr5=L["lr5"], ctl_lr10=L["lr10"], ctl_spy950=np.where(np.isfinite(L["own950"]), M["spy950"][:, :, None], np.nan))
    rx = (rx[0], rx[1] - G0, rx[2])
    for f in BASE:
        g = np.full((len(keep), G1 - G0 + 1, len(sym)), np.nan, np.float16); g[rx] = np.clip((ctx[f] if f in ctx else R[f]).to_numpy(np.float64), -6e4, 6e4); out[f] = g
    for f in RS_NEW + CTL: out[f] = np.clip(np.asarray(new[f], np.float64)[:, G0:G1 + 1], -6e4, 6e4).astype(np.float16)
    return out


def chunk(a):
    k, days, keep = a; t0 = time.time(); lo = pd.Timestamp(days[0], tz=D.TZ); hi = pd.Timestamp(days[-1], tz=D.TZ) + pd.Timedelta(days=1); m1 = {}
    for s in SYM:
        x = pd.read_parquet(B1 / f"{s}.parquet", filters=[("t", ">=", lo), ("t", "<", hi)]) if (B1 / f"{s}.parquet").exists() else None
        if x is not None and len(x): m1[s] = x.astype(float)
    assert "SPY" in m1 and "QQQ" in m1
    out = assemble(m1, keep, SYM); np.savez(OUT / f"chunk{k:02d}.npz", **out); print(k, keep[0], keep[-1], round(time.time() - t0), "s", flush=True); return k


def write_meta(d, dates, sym):
    json.dump(dict(dates=dates, symbols=sym, base=BASE, rs=RS, rs_new=RS_NEW, rs_own=RS_OWN, rs_cat=RS_CAT, rs_ref=RS_REF, no_rs=NO_RS, rs_ctl=CTL, own_leg=OWN_LEG, t2=T2, legs=LEGS, hilo_first=HILO_FIRST,
                   micro=V.MICRO_FEATURES, ctx=[c for c in V.CTX_FEATURES if c != "sym_id"], g0=G0), open(Path(d) / "meta.json", "w"))


def parity(a, b, addon=False):
    """input against input, no outcome: every BASE grid and I1's raw grids of pack a against I1's pack b on the sessions both hold. Prints cells that differ and the largest gap."""
    a, b = Path(a), Path(b); ma, mb = json.load(open(a / "meta.json")), json.load(open(b / "meta.json")); assert ma["symbols"] == mb["symbols"]
    com = sorted(set(ma["dates"]) & set(mb["dates"])); ia = [ma["dates"].index(d) for d in com]; ib = [mb["dates"].index(d) for d in com]; bad = 0
    print(f"common sessions {len(com)} ({com[0]}..{com[-1]}); only in {a.name}: {len(ma['dates']) - len(com)}; only in {b.name}: {len(mb['dates']) - len(com)}")
    for f in BASE + ["raw_c", "raw_filled", "raw_m1c", "raw_vwap"]:
        x, y = np.load(a / f"{f}.npy", mmap_mode="r")[ia].astype(np.float64), np.load(b / f"{f}.npy", mmap_mode="r")[ib].astype(np.float64); ne = ~((x == y) | (np.isnan(x) & np.isnan(y))); bad += int(ne.sum())
        if ne.any(): print(f"{f:16s} differing cells {int(ne.sum()):>9d} of {ne.size}  max |gap| {np.nanmax(np.abs(np.where(ne, x - y, np.nan))):.6g}  one side missing {int((ne & (np.isnan(x) ^ np.isnan(y))).sum())}")
    print("PARITY", "identical" if bad == 0 else f"{bad} cells differ")
    if addon:
        assert com == mb["dates"], "I1's sessions must all be in the rs pack"
        for f in RS_NEW + CTL + ["raw_x_" + k for k in LEGS] + ["raw_p950"]: np.save(b / f"{f}.npy", np.load(a / f"{f}.npy", mmap_mode="r")[ia])
        mb.update({k: ma[k] for k in ("rs", "rs_new", "rs_own", "rs_cat", "rs_ref", "no_rs", "rs_ctl", "own_leg", "t2", "legs", "hilo_first")}); json.dump(mb, open(b / "meta.json", "w")); print("add-on written to", b)
    return bad


def selftest():
    """made-up random-walk bars (no market data, no outcome) through assemble(), the path that builds the pack. Checks the identities, the float32 "unchanged = exactly 0" case,
    a stale 09:50 anchor, a name whose first trade comes after 09:50, SPY's own rows, the wrong-market rebuild, and that removing every 1-min bar after bar b's close
    leaves every reading, control and leg up to b unchanged."""
    import tempfile
    rng = np.random.default_rng(0); days = [str(x.date()) for x in pd.bdate_range("2026-03-02", periods=WARM + 3)]; keep = days[WARM:]; cf = lambda d: 960
    names = ["SPY", "QQQ", "AAA", "BBB", "CCC", "FLT", "FLU", "LATE", "STALE"]; si = {s: i for i, s in enumerate(names)}; js = 0

    def bars(s, j):
        out = []
        for d in days:
            n = 390; mi = np.arange(n); keepm = np.ones(n, bool) if s in ("SPY", "QQQ", "FLT", "FLU") else rng.random(n) > (0.25 if s == "CCC" else 0.03)
            c = 50 * (1 + j) * np.exp(np.cumsum(rng.normal(0, 4e-4 * (1 + j), n)))
            if s in ("FLT", "FLU"): c[10:51] = 37.13 if s == "FLT" else 211.07                 # price truly unchanged 09:40..10:20 (bars 6..16)
            if s == "LATE": keepm &= mi >= 45                                                   # first trade 10:15 (bar 15)
            if s == "STALE": keepm &= (mi < 12) | (mi > 25)                                     # no print 09:42..09:55: no valid 09:50 anchor
            o = np.r_[c[0], c[:-1]]; h, l = np.maximum(o, c) * 1.0002, np.minimum(o, c) * 0.9998
            if s in ("FLT", "FLU"): h[11:51] = l[11:51] = c[11:51]
            ix = pd.date_range(f"{d} 09:30", periods=n, freq="1min", tz=D.TZ)[keepm]
            out.append(pd.DataFrame({"open": o[keepm], "high": h[keepm], "low": l[keepm], "close": c[keepm], "volume": rng.integers(100, 9000, n)[keepm].astype(float)}, index=ix))
        return pd.concat(out)

    M = {s: bars(s, j) for j, s in enumerate(names)}; P = assemble(M, keep, names, cf); mine = RS_NEW + CTL; f = lambda a: a[np.isfinite(a)]; col = lambda k, s: P[k][:, :, si[s]].astype(float)
    assert len(RS_NEW) == 13 and len(RS) == 15 and set(RS_CAT) <= set(RS) and set(RS_OWN + RS_REF + NO_RS) <= set(BASE) and set(OWN_LEG) | {"resid1", "rs_rank950"} == set(RS) and set(OWN_LEG.values()) <= set(CTL)
    assert all(set(v.get("minus", []) ) <= set(BASE) and set(v.get("plus", [])) <= set(RS_NEW + CTL) for v in T2.values()) and sum(len(T2[k]["plus"]) for k in ("L-950", "L-open", "L-recent", "L-event")) == 13
    assert all(P[k].shape == (3, 121, len(names)) and P[k].dtype == np.float16 for k in BASE + mine) and all(P["raw_" + k].shape == (3, 130, len(names)) for k in RAW)
    # 1. float32: an unchanged price is exactly 0, no divergence, tied ranks (critic 1, defect 1)
    fl = slice(0, 11); assert (col("ctl_own950", "FLT")[:, fl] == 0).all() and (col("ctl_own950", "FLU")[:, fl] == 0).all() and (col("rs_div", "FLT")[:, fl] == 0).all()
    assert (col("rs_rank950", "FLT")[:, fl] == col("rs_rank950", "FLU")[:, fl]).all() and (col("rs_spy950", "FLT")[:, fl] == -col("ctl_spy950", "FLT")[:, fl]).all()
    # 2. SPY's own rows: exactly 0 in the SPY readings, rs_b950 included; QQQ's in rs_qqq950
    for k in ("rs_spy950", "rs_b950", "rs_datr950", "rs_open_spy", "rs_spy1", "rs_spy5", "rs_spy10", "rs_accel", "rs_hilo", "rs_div"): assert len(f(col(k, "SPY"))) and (f(col(k, "SPY")) == 0).all(), k
    assert (f(col("rs_qqq950", "QQQ")) == 0).all() and np.isfinite(col("rs_b950", "AAA")).mean() > 0.9
    # 3. the anchor: none for a name without a print in 09:45..09:49 or with its first trade after 09:50; raw_p950 never before bar 6; nothing on rows before the first trade
    for s in ("LATE", "STALE"):
        for k in ("rs_spy950", "rs_qqq950", "rs_b950", "rs_datr950", "rs_rank950", "rs_hilo", "rs_div", "ctl_own950", "ctl_spy950"): assert not np.isfinite(col(k, s)).any(), (s, k)
        assert not np.isfinite(P["raw_p950"][:, :, si[s]]).any()
    assert not np.isfinite(P["raw_p950"][:, :G0]).any() and np.isfinite(P["raw_p950"][:, G0:, si["AAA"]]).all()
    assert not np.isfinite(P["raw_x_fo"][:, :15, si["LATE"]]).any() and np.isfinite(P["raw_x_fo"][:, 15:, si["LATE"]]).all() and np.isfinite(col("rs_open_spy", "LATE")[:, 9:]).all() and np.isfinite(col("rs_open_spy", "STALE")).all()
    # 4. shapes of the readings
    assert not np.isfinite(P["rs_accel"][:, :4]).any() and not np.isfinite(P["rs_spy10"][:, :4]).any() and np.isfinite(P["rs_accel"][:, 4:, si["AAA"]]).all()
    assert all(set(np.unique(f(P[k].astype(float)))) <= {-1., 0., 1.} for k in RS_CAT) and (f(P["rs_hilo"][:, :HILO_FIRST - G0].astype(float)) == 0).all() and (P["rs_hilo"][:, HILO_FIRST - G0:] != 0).any()
    r = f(P["rs_rank950"].astype(float)); assert r.min() > 0 and r.max() < 1 and not np.isfinite(P["rs_rank950"][P["raw_filled"][:, G0:G1 + 1] != 0]).any()
    X = lambda k: P["raw_x_" + k].astype(float); ln = X("own950") - X("own950")[:, :, [js]]; e = ln[:, 5:] - ln[:, :-5] - (X("lr5") - X("lr5")[:, :, [js]])[:, 5:]; assert np.nanmax(np.abs(e[:, G0:])) < 1e-4, "since-09:50 line now minus 5 bars ago = the 5-bar reading"
    assert np.isfinite(X("datr")[:, G0:, si["AAA"]]).all() and np.isfinite(X("beta")[:, G0:G1 + 1, si["AAA"]]).all()
    # 5. wrong-market rebuild: the identity order reproduces the pack bit for bit; another order changes the market readings and leaves the rank alone
    with tempfile.TemporaryDirectory() as t:
        for k, v in P.items(): np.save(Path(t) / f"{k}.npy", v)
        write_meta(t, keep, names); W = wrongmkt(t, [0, 1, 2], block=2); bad = [k for k in RS_NEW if not np.array_equal(W[k], P[k], equal_nan=True)]; assert not bad, ("wrongmkt(identity) != pack", bad)
        W = wrongmkt(t, [1, 2, 0], block=2); assert np.array_equal(W["rs_rank950"], P["rs_rank950"], equal_nan=True) and all((W[k] != P[k]).mean() > 0.5 for k in ("rs_spy950", "rs_qqq950", "rs_b950", "rs_open_spy", "rs_open_univ", "rs_spy5"))
        assert np.array_equal(np.isfinite(W["rs_spy950"]), np.isfinite(P["rs_spy950"])); assert parity(t, t) == 0
        m = json.load(open(Path(t) / "meta.json")); assert m["rs"] == RS and len(m["rs"]) == 15 and all(k in m for k in ("micro", "ctx", "base", "dates", "symbols", "g0"))
    # 6. no look-ahead through the pack path: cut every name's 1-min bars after bar bb's close on the last session (bb = 14: LATE has not traded yet)
    n = 0; cmp = mine + ["raw_x_" + k for k in LEGS] + ["raw_p950"]
    for bb in (6, 8, 9, 14, 15, 40, 126):
        cut = pd.Timestamp(f"{days[-1]} 09:30", tz=D.TZ) + pd.Timedelta(minutes=3 * (bb + 1)); Q = assemble({s: m[m.index < cut] for s, m in M.items()}, keep, names, cf)
        for k in cmp:
            a, b = P[k], Q[k]; hi = bb + 1 if k.startswith("raw_") else bb - G0 + 1
            assert np.array_equal(a[:2], b[:2], equal_nan=True) and np.array_equal(a[2, :hi], b[2, :hi], equal_nan=True), (k, bb); n += 1
    print(f"selftest ok: {len(names)} made-up names, {len(days)} sessions through assemble(); identities, float32 zero, anchor rules, wrong-market rebuild and no-look-ahead ({n} grid comparisons) passed. Share of guessable cells with a value:")
    print(pd.Series({k: np.isfinite(P[k]).mean() for k in mine}).round(3).to_string())


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest": selftest(); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == "--parity": parity(sys.argv[2], sys.argv[3], addon="--addon" in sys.argv); sys.exit()
    B1, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(exist_ok=True, parents=True); SYM = V.load().symbols
    days = sorted(set(pd.read_parquet(B1 / "SPY.parquet").index.strftime("%Y-%m-%d"))); assert days[0] > "2025-02-28", "locked block"
    if os.environ.get("END"): days = [d for d in days if d <= os.environ["END"]]
    if os.environ.get("ONLY_LAST"): days = days[-(WARM + 3):]
    J = [(k, days[max(0, i - WARM):i + STEP], days[i:i + STEP]) for k, i in enumerate(range(WARM, len(days), STEP))]
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 3, maxtasksperchild=1) as P: list(P.imap_unordered(chunk, J))
    use = days[WARM:]; Z = [np.load(OUT / f"chunk{k:02d}.npz") for k, _, _ in J]
    for f in Z[0].files: np.save(OUT / f"{f}.npy", np.concatenate([z[f] for z in Z]))
    for k, _, _ in J: os.remove(OUT / f"chunk{k:02d}.npz")
    write_meta(OUT, use, SYM); print("DONE", len(use), "sessions", use[0], use[-1], "| readings", len(RS), "| share of name-days without a 09:50 anchor:",
                                     round(float(1 - np.isfinite(np.load(OUT / "raw_p950.npy", mmap_mode="r")[:, G0]).mean()), 4))
