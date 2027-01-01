"""I11 data pack (market context): Hunch v1 / v2 inputs through the LIVE code (mcf.hunch.data / v2) exactly as I1's build
(../../ind-vwap/code/build.py), plus the 14 new market-context readings (mk_*), on every guessable 3-min bar of Hunch's 200 names.
2-year backtest bars, 2025-03-03 on (the locked block 2024-11-01..2025-02-28 is never read). Educational only - not financial advice.

usage: MCF_ROOT=/home/user/mcf-code OMP_NUM_THREADS=1 python build.py BARS1_DIR OUT_DIR [workers=3]
           env END=YYYY-MM-DD drops later sessions; ONLY_LAST=1 builds the last 3 sessions only (as I1)
       MCF_ROOT=/home/user/mcf-code python build.py --selftest BARS1_DIR [n_days=3]
           shape / range / NaN / point-in-time checks of the market readings on the last n sessions of whatever symbols are on disk
           (needs SPY, QQQ, IWM). Prints input against input only: never a label, a forward return or an R.
OUT:   meta.json (dates, symbols, base, mkt + its sub-lists, micro, ctx, g0; "vwap" is kept as an empty list for I1-script compatibility),
       <feature>.npy float16 (nd, 121, 200) for b = 6..126 (every Hunch input in BASE + the 14 mk_*), raw_<c,o,h,l,v,filled,atr,m1c>.npy float32 (nd, 130, 200),
       mkt_minute.npz: the 13 market-wide readings at 1-MINUTE resolution (nd, 390) + their legs and the compass mark table (nd, 25), float32.
       ielib.Pack(OUT_DIR) reads the pack unchanged (same grids and raw files as I1).

Point in time. A reading "at minute k" (k = 0 for the 09:30 bar .. 389) uses only 1-min bars that START at or before minute k (closed by 09:31 + k).
The pack's value at Hunch bar b (covers minutes 3b..3b+2, closes at 09:33 + 3b) is the reading at minute 3b + 2. No prior-session data is used by the
market-wide readings; mk_spy950_bs also uses Hunch v2's beta_spy (3-min returns of the PREVIOUS 20 sessions). T3 reads mkt_minute.npz at the last
minute complete at the signal time.

THE 14 NEW READINGS (PREREG.md has the same text; 13 are MARKET-WIDE = one value per bar for all 200 names; mk_spy950_bs differs by name)
 Legs. C_X[k] = index X's last 1-min close at or before minute k of the same session (X = SPY, QQQ, IWM). open_X = open of X's first 1-min bar of the day.
   P950_X = X's last 1-min close among the minutes 09:45..09:49 (the last one ends at 09:50:00; = close of the 09:45 5-min bar, mcf/report/daytype.py REF_BAR);
   since-09:50 readings exist from minute 09:50 (k >= 20) and only when those five minutes had a print.   r950_X[k] = 100 x (C_X[k] / P950_X - 1), in %.
 (a) Market Compass, rebuilt with the definitions of mcf/report/compass_live.py (compute / snap / breadth / base_votes / level / c30_at / gate1), read at
     the LATEST 15-min mark T (09:45, 10:00, .. 15:45; before the day's close) with T <= the bar's close. A mark uses bars that start before T.
     At mark T: fo_X = C_X / open_X - 1;  vw = SPY close / SPY session VWAP - 1 (VWAP of 1-min typical price (h+l+c)/3 x volume);
     bo = share of the 200 Hunch names with a bar so far whose close is above their open (0.5 at 09:45, the compass convention);
     v_fo = sign(fo_SPY); v_vwap = sign(vw); v_breadth = +1 / -1 / 0 for bo > / < / = 0.5; v_agree = v_fo if QQQ and IWM have the same fo sign, else 0;
     persist = v_fo if it is non-zero and the same at every mark of the last 60 minutes (T-45 .. T, as many as exist), else 0.
   mk_w60v   W60 signed vote count = v_fo + v_vwap + v_breadth + v_agree + persist (-5 .. +5).                                           category
   mk_w60c   W60 level ("confirmed flag x side"): +2 UP-confirmed (votes >= 4, persist = +1, >= 2 marks) / +1 leaning up (votes >= 2) / 0 mixed /
             -1 leaning down / -2 DOWN-confirmed (mirror).                                                                                category
   mk_c30    the 30-min GATE1 compass level (-2 .. +2) at the latest checkpoint cp in 10:00, 10:30, .. 15:30 with cp <= T, held between checkpoints:
             votes = v_fo + v_vwap + v_breadth + v_agree + persist2 (v_fo equal at cp and the checkpoint before), confirmed needs |votes| >= 4 and
             persist3 (three checkpoints in a row; 09:45 counts as a checkpoint for persistence only). Missing before 10:00.                  category
   mk_gate1  GATE1 state at that checkpoint: +1 UP (fo_SPY >= +0.15%, vw > 0, bo >= 0.5, QQQ or IWM above its open) / -1 DOWN (mirror) / 0 MIXED.
             Missing before 10:00.                                                                                                        category
   mk_chk    the 30-min checkpoint state at the latest checkpoint from 10:30 on: +1 UP (fo_SPY >= +0.30%) / -1 DOWN (<= -0.30%) / 0 UNCONFIRMED.
             Missing before 10:30.                                                                                                        category
 (b) SPY day type made point-in-time (the hindsight day type of daytype.py reads SPY to the CLOSE; here the same measure "so far")
   mk_spy950   r950_SPY at the bar's close, in %.
   mk_bkt      running bucket of mk_spy950 with daytype.py's thresholds: +1 if > +0.3, -1 if < -0.3, else 0.                               category
   mk_rngpos   SPY against its 09:30-09:50 range: (C_SPY - L20) / (H20 - L20) - 0.5, H20 / L20 = highest high / lowest low of SPY's 1-min bars of
               09:30..09:49; > +0.5 = above that range, < -0.5 = below; clipped at +-5; missing if H20 = L20.
   mk_bkt_held signed time the running bucket has held: mk_bkt x (number of consecutive minutes, ending at this one and counted from 09:50, with the
               same bucket). Up bucket > 0, down bucket < 0, flat bucket = 0 (a flat market has no direction to hold).
 (c) QQQ up / down
   mk_qqq950   r950_QQQ, in %.
   mk_qqq_sign sign of mk_qqq950: +1 up, -1 down, 0 unchanged.                                                                             category
   mk_qmS950   mk_qqq950 - mk_spy950 (QQQ leading or lagging SPY since 09:50), in % points.
   mk_agree950 +1 if SPY, QQQ and IWM are all above their own 09:50 reference, -1 if all three are below, else 0.                          category
 (x) the one interaction form (fixed now): how a market-wide reading is turned into a per-name direction
   mk_spy950_bs sign(beta_spy) x mk_spy950, beta_spy = Hunch v2's own input; missing when beta_spy is missing or 0. It flips the market's move for
               names that move against SPY (inverse ETFs: SOXS, SQQQ, PSQ, RWM, UVXY, and whatever else has a negative beta on the prior 20 sessions).
 Two of the 16 readings scored are Hunch's own inputs, already in BASE: spy_fo (SPY % from the open, the from-the-open form) and qqq_ret1 (QQQ's last 3-min bar)."""
import json, os, sys, time, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF"))
from mcf.hunch import data as D, v2 as V
from mcf.data.bars import close_min
from mcf.report import compass_live as CL, daytype as DT
warnings.simplefilter("ignore")
SELFTEST = len(sys.argv) > 1 and sys.argv[1] == "--selftest"
B1 = Path(sys.argv[2 if SELFTEST else 1]); OUT = None if SELFTEST else Path(sys.argv[2])
SYM = V.load().symbols; SI = {s: i for i, s in enumerate(SYM)}
WARM, STEP, G0, G1 = 24, 32, D.GUESS_FIRST, D.GUESS_LAST
BASE = list(dict.fromkeys(D.ALL_FEATURES + V.MICRO_FEATURES + V.SET_A + V.SET_B + ["tick_atr", "log_price"]))
MK_A = ["mk_w60v", "mk_w60c", "mk_c30", "mk_gate1", "mk_chk"]                    # (a) Market Compass
MK_B = ["mk_spy950", "mk_bkt", "mk_rngpos", "mk_bkt_held"]                       # (b) SPY day type, point-in-time
MK_C = ["mk_qqq950", "mk_qqq_sign", "mk_qmS950", "mk_agree950"]                  # (c) QQQ up / down
MK_X = ["mk_spy950_bs"]                                                          # (x) per-name direction (beta sign)
MKW = MK_A + MK_B + MK_C                                                         # the 13 market-wide readings (one value per bar)
MK = MKW + MK_X                                                                  # THE 14 NEW READINGS (T2 PLUS = FULL + these)
MK_OWN = ["spy_fo", "qqq_ret1"]                                                  # Hunch's own inputs among the 16 readings (already in BASE)
MK16 = MK + MK_OWN                                                               # THE 16 READINGS (T1 Holm family, T4)
MK_CAT = ["mk_w60v", "mk_w60c", "mk_c30", "mk_gate1", "mk_chk", "mk_bkt", "mk_qqq_sign", "mk_agree950"]   # Bin1(cat=True)
NOMKT = ["spy_ret1", "spy_fo", "qqq_ret1", "qqq_fo", "sector_ret1", "sector_fo", "spy_r1_lag", "spy_m1", "qqq_m1"]     # T2 NOMKT = FULL minus these 9 (all in the context half)
NOMKT_WIDE = NOMKT + ["breadth_open", "breadth_ret1", "ew_r1", "ew_r3", "ew_fo", "ew_r1_lag", "disp1", "breadth3", "lev_imb1", "lev_imb3", "lev_dv_rel", "exp1", "xs_r0", "xs_r1"]   # described upper limit (23; xs_r0, xs_r1 are micro)
RAW = ["c", "o", "h", "l", "v", "filled", "atr", "m1c"]                          # m1c = close of the FIRST minute of the bar (bounce check)
IDX = ["SPY", "QQQ", "IWM"]; NM = 390; KM = np.array([T - 570 for T in CL.MARKS]); K950 = 20
assert all(f in BASE for f in MK_OWN + NOMKT_WIDE) and CL.MARKS[0] == 585 and len(KM) == 25 and DT.THRESH == 0.3 and CL.STRONG == 0.003

def ffill(a):
    """carry the last finite value forward along axis 1 (NaN before the first)"""
    sh = [1] * a.ndim; sh[1] = a.shape[1]; i = np.where(np.isfinite(a), np.arange(a.shape[1]).reshape(sh), -1); i = np.maximum.accumulate(i, 1)
    o = np.take_along_axis(a, np.maximum(i, 0), 1).astype(np.float64); o[i < 0] = np.nan; return o

def dense(m1, keep, cut=None):
    """1-min bars -> dense arrays on `keep` days: C (nd, 390, S) closes (NaN = no bar), O1 (nd, S) first bar's open, and h / l / v of SPY, QQQ, IWM.
    Bars at or after the day's exchange close are dropped (half days). `cut` = keep only minutes <= cut (the point-in-time self-test)."""
    di = {d: i for i, d in enumerate(keep)}; nd = len(keep); lim = np.array([close_min(d) - 570 for d in keep])
    C = np.full((nd, NM, len(SYM)), np.nan, np.float32); O1 = np.full((nd, len(SYM)), np.nan); X = {s: {f: np.full((nd, NM), np.nan) for f in "hlv"} for s in IDX}
    for s, m in m1.items():
        idx = m.index.tz_convert(D.TZ); assert idx.is_monotonic_increasing, s
        mi = np.asarray(idx.hour * 60 + idx.minute - 570); d = pd.Series(np.asarray(idx.strftime("%Y-%m-%d"))).map(di).fillna(-1).to_numpy(int)
        k = (d >= 0) & (mi >= 0) & (mi < NM); k[k] &= mi[k] < lim[d[k]]
        if cut is not None: k &= mi <= cut
        d, mi = d[k], mi[k]; C[d, mi, SI[s]] = m.close.to_numpy(np.float32)[k]; u, f = np.unique(d, return_index=True); O1[u, SI[s]] = m.open.to_numpy(float)[k][f]
        if s in X:
            for f, c in (("h", "high"), ("l", "low"), ("v", "volume")): X[s][f][d, mi] = m[c].to_numpy(float)[k]
    return dict(C=C, O1=O1, X=X, lim=lim)

def level(v, p, ok):
    """compass_live.level, vectorised: confirmed needs |votes| >= 4 AND persistence (AND ok)"""
    return np.select([(v >= 4) & (p == 1) & ok, v >= 2, (v <= -4) & (p == -1) & ok, v <= -2], [2., 1., -2., -1.], 0.)

def market_minute(dn):
    """dense arrays -> {name: (nd, 390)} the 13 market-wide readings at 1-min resolution, + legs ("x_*") and the compass mark table ("m_*", (nd, 25))"""
    C, O1, lim = dn["C"], dn["O1"], dn["lim"]; nd = C.shape[0]; sg = lambda x: np.where(np.isfinite(x), np.sign(x), 0.0); j3 = [SI[s] for s in IDX]
    Cf = {s: ffill(C[:, :, SI[s]]) for s in IDX}
    # ---- (a) compass marks: state at mark j uses minutes < KM[j]
    px = np.stack([ffill(C[:, :, s])[:, KM - 1] for s in range(C.shape[2])], -1)                 # (nd, 25, S) last close before each mark
    fo = px / O1[:, None, :] - 1; has = np.isfinite(fo); up = np.where(has, fo > 0, False).sum(-1); n = has.sum(-1)
    bo = np.where(n > 0, up / np.maximum(n, 1), np.nan); bo[:, 0] = 0.5                           # no breadth row at 09:45 (GATE1 / COMP15 convention)
    c, h, l, v = C[:, :, SI["SPY"]].astype(np.float64), dn["X"]["SPY"]["h"], dn["X"]["SPY"]["l"], np.nan_to_num(dn["X"]["SPY"]["v"])
    pv = np.cumsum(np.nan_to_num((h + l + c) / 3) * v, 1); cv = np.cumsum(v, 1)
    fs, fq, fw = (fo[:, :, j] for j in j3); vw = np.where(cv[:, KM - 1] > 0, px[:, :, j3[0]] / (pv[:, KM - 1] / np.where(cv[:, KM - 1] > 0, cv[:, KM - 1], 1)) - 1, np.nan)
    ex = np.isfinite(fs) & ((KM + 570)[None, :] < (lim + 570)[:, None])                           # the mark exists: SPY has a bar and T is before the close
    s = sg(fs); v_ag = np.where(np.isfinite(fq) & np.isfinite(fw) & (sg(fq) == s) & (sg(fw) == s), s, 0.0)
    v_br = np.where(np.isfinite(bo), np.where(bo > 0.5, 1.0, np.where(bo < 0.5, -1.0, 0.0)), 0.0); v_vw = sg(vw); s0 = np.where(ex, s, 0.0)
    nm = len(KM); pw = np.zeros((nd, nm)); w60 = np.zeros((nd, nm))
    for j in range(nm):
        a = max(0, j - 3); pw[:, j] = np.where((s0[:, j] != 0) & (s0[:, a:j + 1] == s0[:, j:j + 1]).all(1), s0[:, j], 0.0)
    votes = s + v_vw + v_br + v_ag + pw; w60 = level(votes, pw, (np.arange(nm) >= 1)[None, :])
    cpj = [0] + [int((T - 585) // 15) for T in CL.CPS[1:]]; c30 = np.full((nd, nm), np.nan); g1 = np.full((nd, nm), np.nan); chk = np.full((nd, nm), np.nan)
    for i in range(1, len(cpj)):                                                                  # values AT each checkpoint >= 10:00
        w = cpj[max(0, i - 2):i + 1]; j = cpj[i]; ok = ex[:, w].all(1); sw = s[:, w]
        p2 = np.where(sw[:, -1] == sw[:, -2], sw[:, -1], 0.0); p3 = np.where((sw == sw[:, -1:]).all(1), sw[:, -1], 0.0) if len(w) >= 3 else np.zeros(nd)
        c30[:, j] = np.where(ok, level(s[:, j] + v_vw[:, j] + v_br[:, j] + v_ag[:, j] + p2, p3, True), np.nan)
        with np.errstate(invalid="ignore"):
            U = (fs[:, j] >= 0.0015) & (vw[:, j] > 0) & (bo[:, j] >= 0.5) & ((fq[:, j] > 0) | (fw[:, j] > 0)); Dn = (fs[:, j] <= -0.0015) & (vw[:, j] < 0) & (bo[:, j] <= 0.5) & ((fq[:, j] < 0) | (fw[:, j] < 0))
            g1[:, j] = np.where(ex[:, j], np.where(U, 1.0, np.where(Dn, -1.0, 0.0)), np.nan)
            if CL.CPS[i] >= 630: chk[:, j] = np.where(ex[:, j], np.where(fs[:, j] >= CL.STRONG, 1.0, np.where(fs[:, j] <= -CL.STRONG, -1.0, 0.0)), np.nan)
    cp_of = np.array([max([cpj[i] for i in range(1, len(cpj)) if cpj[i] <= j], default=-1) for j in range(nm)])             # latest checkpoint >= 10:00 at mark j
    kc_of = np.array([max([cpj[i] for i in range(1, len(cpj)) if cpj[i] <= j and CL.CPS[i] >= 630], default=-1) for j in range(nm)])
    hold = lambda a, m: np.where((m >= 0)[None, :] & ex, a[:, np.maximum(m, 0)], np.nan)          # held between checkpoints; a row exists only when its own mark exists (as compute)
    M = dict(mk_w60v=np.where(ex, votes, np.nan), mk_w60c=np.where(ex, w60, np.nan), mk_c30=hold(c30, cp_of), mk_gate1=hold(g1, cp_of), mk_chk=hold(chk, kc_of))
    k = np.arange(NM); jm = (k + 1) // 15 - 1                                                     # latest mark with T <= the minute's end
    last = ((lim[:, None] - 1) // 15 - 1); J = np.minimum(jm[None, :], np.minimum(last, nm - 1)) * np.ones((nd, 1), int); okm = (J >= 0) & (k[None, :] < lim[:, None])
    o = {n_: np.where(okm, np.take_along_axis(a, np.maximum(J, 0), 1), np.nan) for n_, a in M.items()}
    # ---- (b), (c): since the 09:50 reference
    live = (k[None, :] >= K950) & (k[None, :] < lim[:, None]); r = {}
    for s_ in IDX:
        p = ffill(C[:, K950 - 5:K950, SI[s_]])[:, -1]; r[s_] = np.where(live, 100 * (Cf[s_] / p[:, None] - 1), np.nan); o["x_p950_" + s_.lower()] = p; o["x_c_" + s_.lower()] = Cf[s_]
    sp, qq, iw = r["SPY"], r["QQQ"], r["IWM"]; nanok = lambda a, b: np.where(np.isfinite(a), b, np.nan)
    bk = nanok(sp, np.where(sp > DT.THRESH, 1.0, np.where(sp < -DT.THRESH, -1.0, 0.0))); run = np.zeros((nd, NM))
    for i in range(K950, NM): run[:, i] = np.where(np.isfinite(bk[:, i]), np.where((bk[:, i] == bk[:, i - 1]) & (i > K950), run[:, i - 1] + 1, 1), 0)
    H20 = np.nanmax(np.where(np.isfinite(h[:, :K950]), h[:, :K950], -np.inf), 1); L20 = np.nanmin(np.where(np.isfinite(l[:, :K950]), l[:, :K950], np.inf), 1); w = H20 - L20
    with np.errstate(all="ignore"):
        o.update(mk_spy950=sp, mk_bkt=bk, mk_rngpos=np.where(live & (w > 0)[:, None] & np.isfinite(w)[:, None], np.clip((Cf["SPY"] - L20[:, None]) / w[:, None] - 0.5, -5, 5), np.nan), mk_bkt_held=nanok(sp, bk * run),
                 mk_qqq950=qq, mk_qqq_sign=nanok(qq, np.sign(qq)), mk_qmS950=qq - sp)
        o["mk_agree950"] = np.where(np.isfinite(sp) & np.isfinite(qq) & np.isfinite(iw), np.where((sp > 0) & (qq > 0) & (iw > 0), 1.0, np.where((sp < 0) & (qq < 0) & (iw < 0), -1.0, 0.0)), np.nan)
    o.update(x_h20=H20, x_l20=L20, m_exists=ex.astype(float), m_votes=votes, m_v_fo=s, m_v_vwap=v_vw, m_v_breadth=v_br, m_v_agree=v_ag, m_persist=pw, m_w60=w60, m_c30=c30, m_gate1=g1, m_chk=chk, m_bo=bo, m_spy_fo=fs, m_qqq_fo=fq, m_iwm_fo=fw, m_spy_vw=vw)
    return {n_: np.asarray(a, np.float32) for n_, a in o.items()}

def load(days):
    lo = pd.Timestamp(days[0], tz=D.TZ); hi = pd.Timestamp(days[-1], tz=D.TZ) + pd.Timedelta(days=1); m1 = {}
    for s in SYM:
        x = pd.read_parquet(B1 / f"{s}.parquet", filters=[("t", ">=", lo), ("t", "<", hi)]) if (B1 / f"{s}.parquet").exists() else None
        if x is not None and len(x): m1[s] = x.astype(float)
    return m1

def chunk(a):
    k, days, keep = a; t0 = time.time(); m1 = load(days)
    p = D.build_panel(list(m1), loader=lambda s: m1.get(s), close_for=close_min); p["date"] = p.date.astype(str)
    b3 = V.panel_bars3(m1, close_min); F = V.micro_features(b3, m1).drop(columns=["filled"]); F["b"] = F.b.astype(int)
    assert len(F) == len(p) and (F.symbol.to_numpy() == p.symbol.to_numpy()).all() and (F.date.to_numpy() == p.date.to_numpy()).all()
    X = pd.concat([p.reset_index(drop=True), F.drop(columns=["symbol", "date", "b"]).reset_index(drop=True)], axis=1); X = X.loc[:, ~X.columns.duplicated()]
    X = X[X.date.isin(keep)].reset_index(drop=True); di = {d: i for i, d in enumerate(keep)}; dn = dense(m1, keep); mm = market_minute(dn)
    xd, xb, xs = X.date.map(di).to_numpy(), X.b.to_numpy(int), X.symbol.map(SI).to_numpy()
    for f in MKW: X[f] = mm[f][xd, 3 * xb + 2]                                                    # the reading at the bar's last minute (closed by the bar's close)
    X["m1c"] = dn["C"][xd, 3 * xb, xs]
    gb = (X.b >= G0) & (X.b <= G1); R = X[gb].reset_index(drop=True)
    ctx = V.context_features(b3, m1, R[["symbol", "date", "b", "ret1", "ret3", "fo", "vol20", "atr_pct"]], SYM); ctx = ctx.drop(columns=["sym_id"])
    sb = np.sign(ctx["beta_spy"].to_numpy(float)); R["mk_spy950_bs"] = np.where(np.isfinite(sb) & (sb != 0), sb * R.mk_spy950.to_numpy(float), np.nan)
    ix = (R.date.map(di).to_numpy(), R.b.to_numpy(int) - G0, R.symbol.map(SI).to_numpy()); out = {}
    for f in BASE + MK:
        g = np.full((len(keep), G1 - G0 + 1, len(SYM)), np.nan, np.float16); g[ix] = np.clip((ctx[f] if f in ctx else R[f]).to_numpy(np.float64), -6e4, 6e4); out[f] = g
    for f in RAW:
        g = np.full((len(keep), 130, len(SYM)), np.nan, np.float32); g[(xd, xb, xs)] = X[f].to_numpy(np.float64); out["raw_" + f] = g
    np.savez(OUT / f"chunk{k:02d}.npz", **out); np.savez(OUT / f"mkmin{k:02d}.npz", **mm); print(k, keep[0], keep[-1], len(X), round(time.time() - t0), "s", flush=True); return k

def selftest(n):
    """no outcome anywhere: shapes, ranges, NaN shares, the live compass code on the same bars, and a truncation (no look-ahead) test"""
    assert all((B1 / f"{s}.parquet").exists() for s in IDX), "SPY, QQQ, IWM needed"
    days = sorted(set(pd.read_parquet(B1 / "SPY.parquet").index.strftime("%Y-%m-%d"))); assert days[0] > "2025-02-28"; keep = days[-n:]; m1 = load(keep)
    print("symbols on disk:", len(m1), "days:", keep); dn = dense(m1, keep); mm = market_minute(dn)
    for f in MKW:
        a = mm[f][:, 3 * np.arange(G0, G1 + 1) + 2]; ok = np.isfinite(a); u = np.unique(a[ok])
        print(f"{f:12s} grid {a.shape} NaN {1 - ok.mean():.3f} min {np.nanmin(a):+.3f} max {np.nanmax(a):+.3f}" + (f" values {u.tolist()}" if f in MK_CAT else ""))
    # 1. the LIVE compass code (mcf.report.compass_live.compute) on the same bars, mark by mark
    names = [s for s in SYM if s in m1]; nb = 0; code = {v: k for k, v in CL.NAMES.items()}; st = {"UP": 1, "DOWN": -1, "MIXED": 0, "UNCONFIRMED": 0}
    for i, d in enumerate(keep):
        bars = {s: m[m.index.strftime("%Y-%m-%d") == d] for s, m in m1.items()}; lim = close_min(d); bars = {s: b[(b.index.hour * 60 + b.index.minute) < lim] for s, b in bars.items()}
        rows = CL.compute(bars, d, pd.Timestamp(d, tz=CL.NY) + pd.Timedelta(days=1), names=names); assert len(rows) == int(mm["m_exists"][i].sum()), (d, len(rows))
        for r in rows:
            h_, m_ = map(int, r["T"].split(":")); j = (h_ * 60 + m_ - 585) // 15; k = KM[j] - 1
            mine = [mm["mk_w60v"][i, k], mm["mk_w60c"][i, k], mm["mk_c30"][i, k], mm["mk_gate1"][i, k], mm["mk_chk"][i, k]]
            live = [r["votes"], code[r["w60"]], code[r["c30"]] if r["c30"] else np.nan, st[r["gate1_state"]] if r["gate1_state"] else np.nan, st[r["checkpoint"]] if r["checkpoint"] else np.nan]
            bad = [a for a, b in zip(MK_A, zip(mine, live)) if not (b[0] == b[1] or (np.isnan(b[0]) and np.isnan(b[1])))]; nb += len(bad)
            if bad: print("  MISMATCH", d, r["T"], bad, mine, live)
    print("compass vs mcf.report.compass_live.compute:", "IDENTICAL on every mark" if nb == 0 else f"{nb} mismatches", f"({int(mm['m_exists'].sum())} marks, {len(names)} names)")
    # 2. no look-ahead: drop every 1-min bar after minute k0 and rebuild; readings up to k0 must not change
    for k0 in (22, 61, 200, 331):
        m2 = market_minute(dense(m1, keep, cut=k0)); bad = [f for f in MKW if not np.array_equal(mm[f][:, :k0 + 1], m2[f][:, :k0 + 1], equal_nan=True)]
        print(f"truncate after minute {k0}: readings up to it", "unchanged" if not bad else f"CHANGED {bad}")
    # 3. identities (input against input)
    a = mm["mk_spy950"]; b = mm["mk_bkt"]; ok = np.isfinite(a); assert np.isnan(a[:, :K950]).all() and ((b[ok] == 1) == (a[ok] > 0.3)).all() and ((b[ok] == -1) == (a[ok] < -0.3)).all()
    assert (np.sign(mm["mk_bkt_held"][ok]) == b[ok]).all() and np.nanmax(np.abs(mm["mk_bkt_held"])) <= NM - K950 and np.nanmax(np.abs(mm["mk_w60v"])) <= 5
    print("identities ok; first minutes of day 0 (minute, spy950, bkt, held, rngpos, w60v):", [(int(k), *(round(float(mm[f][0, k]), 3) for f in ("mk_spy950", "mk_bkt", "mk_bkt_held", "mk_rngpos", "mk_w60v"))) for k in (19, 20, 23, 29, 30)])

if __name__ == "__main__":
    if SELFTEST: selftest(int(sys.argv[3]) if len(sys.argv) > 3 else 3); sys.exit(0)
    OUT.mkdir(exist_ok=True, parents=True)
    days = sorted(set(pd.read_parquet(B1 / "SPY.parquet").index.strftime("%Y-%m-%d"))); assert days[0] > "2025-02-28"
    if os.environ.get("END"): days = [d for d in days if d <= os.environ["END"]]
    if os.environ.get("ONLY_LAST"): days = days[-(WARM + 3):]
    J = [(k, days[max(0, i - WARM):i + STEP], days[i:i + STEP]) for k, i in enumerate(range(WARM, len(days), STEP))]
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 3, maxtasksperchild=1) as P: list(P.imap_unordered(chunk, J))
    use = days[WARM:]
    for pre, name in (("chunk", None), ("mkmin", "mkt_minute.npz")):
        Z = [np.load(OUT / f"{pre}{k:02d}.npz") for k, _, _ in J]; cat = {f: np.concatenate([z[f] for z in Z]) for f in Z[0].files}
        if name: np.savez(OUT / name, dates=np.array(use), **cat)
        else:
            for f, a in cat.items(): np.save(OUT / f"{f}.npy", a)
        for k, _, _ in J: os.remove(OUT / f"{pre}{k:02d}.npz")
    json.dump(dict(dates=use, symbols=SYM, base=BASE, vwap=[], mkt=MK, mkt_wide=MKW, mkt_a=MK_A, mkt_b=MK_B, mkt_c=MK_C, mkt_x=MK_X, mkt_own=MK_OWN, mkt16=MK16, mkt_cat=MK_CAT, nomkt=NOMKT, nomkt_wide=NOMKT_WIDE,
                   micro=V.MICRO_FEATURES, ctx=[c for c in V.CTX_FEATURES if c != "sym_id"], g0=G0), open(OUT / "meta.json", "w")); print("DONE", len(use))
