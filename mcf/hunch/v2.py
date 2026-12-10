"""Hunch v2 (HUNCH-V2, owner 12-09 "make it happen"): the CMB2 next-bar guesser for Hunch's own guesses.

Research only: Hunch never places orders and nothing here is read by trading code. Educational only - not
financial advice.

Same target as v1 (M1: does the next 3-min RTH bar close above this bar's close; a tie = no). p_up is the logit mean of
two frozen models (research/hunch/v2_1209/REPORT.md):
  p13 (micro)  = mean(GBT, logistic) on 43 bar / microstructure inputs: lagged returns in sigma units, close location,
                 body / wicks, close vs the bar's own VWAP, volume surprise and signed flow, session-VWAP distance,
                 tick size / tie rate / cents digits, bar index, day of week, realised vol, the panel's same-bar
                 return and own residual, and the last 1-min bar inside the 3-min bar.
  C5 (context) = L2 logistic on the 26 v1 inputs + market context (equal-weight universe return, dispersion, breadth,
                 cross-sectional ranks, rolling 20-session beta / correlation vs SPY and the best-correlated peer ETF,
                 beta / peer residual returns, index and peer last-minute returns) + price level + a per-ticker
                 intercept and 5 time-of-day dummies.
HOLDOUT (2026-11-11..12-09, 2-year cache replay, scored once): hit 52.10% vs 51.60% always-down (+0.50 pp, day t
1.24); live v1 p_pooled 50.75%, p_own 51.33%. Top-40 per bar: 54.59% vs that subset's 53.32% (+1.26 pp, t 3.5).

Point in time: every input of the guess for bar b uses 1-min bars that closed at or before bar b's close, the same
bar of the other names (same close), and prior sessions (betas, peers, volume norms, tie rate). Scoring is numpy only;
the models are frozen in MODEL_PATH (refits are offline research work, research/hunch/v2_1209/scripts).
"""
from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from . import data as D

NAME = "v2-cmb2"
MODEL_PATH = D.ROOT / "research" / "hunch" / "v2_1209" / "model" / "hunch_v2.npz"
HISTORY_DAYS = 40   # calendar days of 1-min bars v2 needs (>= 21 prior sessions: 20-session betas)
MICRO_SESS = 14     # sessions the micro inputs are built on (13 prior: 10-session volume / tie norms + warm-up)
TOPK = 40           # abstention view: the 40 most confident names per bar (~20% of guesses)
NB = D.N_BUCKETS

MICRO = ["z0", "z1", "z2", "z3", "r0_bp", "r1_bp", "z10", "zopen", "clv0", "clv1", "body", "uwick", "lwick",
         "rng_sig", "cbv_bp", "cbv_z", "at_hi", "at_lo", "lv_tod", "lv_ew", "ldv", "flow5", "clvflow5", "vwap_z",
         "tick_bp", "tick_sig", "tie10", "d05", "d10", "d100", "on_round", "b", "dow", "sig_bp", "dayrng_sig",
         "rv10_sig", "xs_r0", "xs_r1", "resid0"]
M1MIN = ["m_last_z", "m_last_clv", "m_last_vsh", "m_n"]
MICRO_FEATURES = MICRO + M1MIN
SET_A = ["ew_r1", "ew_r3", "disp1", "breadth3", "ew_fo", "xs_rank1", "xs_rank3", "xs_rank_fo", "xs_rank_vol",
         "beta_spy", "corr_spy", "resid1", "resid3", "resid_fo", "xs_z_resid1", "peer_corr", "peer_r1", "peer_fo",
         "peer_resid1", "peer_r1_lag", "spy_r1_lag", "ew_r1_lag", "exp1", "lev_imb1", "lev_imb3", "lev_dv_rel"]
SET_B = ["spy_m1", "qqq_m1", "peer_m1", "own_m1", "m1_resid"]
SET_P = ["tick_atr", "log_price", "sym_id"]
CTX_FEATURES = D.ALL_FEATURES + SET_A + SET_B + SET_P
ETFS = ["SPY", "QQQ", "IWM", "SMH", "SOXX", "XLE", "XLF", "XLK", "XLV", "XLI", "XLP", "XLU", "XLY", "XLC", "IBIT",
        "GLD", "SLV", "TLT", "EWZ", "XBI", "KRE", "GDX", "IGV"]
BULL, BEAR = ["TQQQ", "SOXL"], ["SQQQ", "SOXS"]
WIN = 20


# ------------------------------------------------------------------------------------------------ micro inputs


def _ewm(x: np.ndarray, span: int) -> np.ndarray:
    return pd.Series(x).ewm(span=span, ignore_na=True, min_periods=5).mean().to_numpy()


def symbol_micro(bars: pd.DataFrame, m1: pd.DataFrame | None = None) -> pd.DataFrame:
    """One symbol's 3-min bars (date, b, o, h, l, c, v, pv, filled; sorted) -> micro inputs, bars <= b only."""
    d = bars.reset_index(drop=True)
    o, h, l, c, v, pv = (d[k].to_numpy(float) for k in ("o", "h", "l", "c", "v", "pv"))
    date = d["date"].astype(str).to_numpy()
    b = d["b"].to_numpy(int)
    newday = np.r_[True, date[1:] != date[:-1]]
    dayid = np.cumsum(newday) - 1
    cprev = np.r_[np.nan, c[:-1]]
    with np.errstate(divide="ignore", invalid="ignore"):
        r = np.where(newday, np.nan, np.log(c / cprev) * 1e4)
    sig = np.maximum(np.sqrt(_ewm(r ** 2, 60)), 1.0)
    out = {}

    def lag(x, k):
        return np.where(np.r_[np.zeros(k, bool), dayid[k:] == dayid[:-k]], np.r_[np.full(k, np.nan), x[:-k]], np.nan)

    out["r0_bp"] = r
    out["r1_bp"] = lag(r, 1)
    for k in range(4):
        out[f"z{k}"] = (r if k == 0 else lag(r, k)) / sig
    c10 = lag(c, 10)
    s = pd.Series(o).groupby(dayid).transform("first").to_numpy()
    out["z10"] = np.where(np.isfinite(c10), np.log(c / c10), np.log(c / s)) * 1e4 / sig
    out["zopen"] = np.log(c / s) * 1e4 / sig
    rng = h - l
    with np.errstate(divide="ignore", invalid="ignore"):
        clv = np.where(rng > 0, ((c - l) - (h - c)) / rng, 0.0)
        out["clv0"] = clv
        out["clv1"] = lag(clv, 1)
        out["body"] = np.where(rng > 0, (c - o) / rng, 0.0)
        out["uwick"] = np.where(rng > 0, (h - np.maximum(o, c)) / rng, 0.0)
        out["lwick"] = np.where(rng > 0, (np.minimum(o, c) - l) / rng, 0.0)
        out["rng_sig"] = rng / c * 1e4 / sig
        bv = np.where(v > 0, pv / v, c)
        out["cbv_bp"] = (c - bv) / c * 1e4
        out["cbv_z"] = out["cbv_bp"] / sig
    out["at_hi"] = (c >= h).astype(float)
    out["at_lo"] = (c <= l).astype(float)
    vt = pd.DataFrame({"d": dayid, "b": b, "v": v}).pivot(index="d", columns="b", values="v")
    vt_prior = vt.rolling(10, min_periods=3).mean().shift(1)  # prior sessions only
    vtod = vt_prior.reindex(columns=range(NB)).to_numpy()[dayid, b]
    out["lv_tod"] = np.log1p(v) - np.log1p(vtod)
    vew = np.r_[np.nan, _ewm(v, 20)[:-1]]
    out["lv_ew"] = np.log1p(v) - np.log1p(vew)
    out["ldv"] = np.log1p(c * v)
    sgn = np.sign(c - o)
    g = pd.DataFrame({"d": dayid, "sv": sgn * v, "cv": clv * v, "v": v}).groupby("d")
    sv5 = g["sv"].rolling(5, min_periods=1).sum().to_numpy()
    cv5 = g["cv"].rolling(5, min_periods=1).sum().to_numpy()
    v5 = g["v"].rolling(5, min_periods=1).sum().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        out["flow5"] = np.where(v5 > 0, sv5 / v5, 0.0)
        out["clvflow5"] = np.where(v5 > 0, cv5 / v5, 0.0)
        cpv = pd.Series(pv).groupby(dayid).cumsum().to_numpy()
        cvv = pd.Series(v).groupby(dayid).cumsum().to_numpy()
        vw = np.where(cvv > 0, cpv / cvv, c)
    out["vwap_z"] = (c - vw) / c * 1e4 / sig
    out["tick_bp"] = 100.0 / c
    out["tick_sig"] = out["tick_bp"] / sig
    # tie rate of PRIOR sessions only (a session's ties are known once it is over)
    nxt_same = np.r_[dayid[1:] == dayid[:-1], False]
    tie = np.where(nxt_same, (np.r_[c[1:], np.nan] == c).astype(float), np.nan)
    tie = np.where((b >= D.GUESS_FIRST) & (b <= D.GUESS_LAST), tie, np.nan)
    tday = pd.Series(tie).groupby(dayid).mean()
    out["tie10"] = tday.rolling(10, min_periods=2).mean().shift(1).to_numpy()[dayid]
    cents = np.round(c * 100).astype(np.int64)
    m5, m10, m100 = cents % 5, cents % 10, cents % 100
    out["d05"] = np.minimum(m5, 5 - m5).astype(float)
    out["d10"] = np.minimum(m10, 10 - m10).astype(float)
    out["d100"] = np.minimum(m100, 100 - m100).astype(float)
    out["on_round"] = ((m100 == 0) | (m100 == 50)).astype(float)
    out["b"] = b.astype(float)
    out["dow"] = pd.to_datetime(pd.Series(date)).dt.dayofweek.to_numpy().astype(float)
    out["sig_bp"] = sig
    hi = pd.Series(h).groupby(dayid).cummax().to_numpy()
    lo = pd.Series(l).groupby(dayid).cummin().to_numpy()
    out["dayrng_sig"] = (hi - lo) / c * 1e4 / sig
    r2 = pd.Series(np.nan_to_num(r) ** 2).groupby(dayid).rolling(10, min_periods=1).mean().to_numpy()
    out["rv10_sig"] = np.sqrt(r2) / sig
    F = pd.DataFrame(out)
    if m1 is not None and len(m1):
        F = F.join(_m1_last(m1, d, sig))
    for k in M1MIN:
        if k not in F:
            F[k] = np.nan
    return F


def _m1_last(m1: pd.DataFrame, d: pd.DataFrame, sig: np.ndarray) -> pd.DataFrame:
    """The last 1-min bar inside each 3-min bucket (the minute that ends at the bar close): return vs the previous
    1-min close (sigma units), close location, volume share, number of 1-min bars with trades."""
    idx = m1.index.tz_convert(D.TZ) if m1.index.tz is not None else m1.index.tz_localize(D.TZ)
    mins = (idx.hour * 60 + idx.minute) - 570
    keep = np.asarray((mins >= 0) & (mins < 390))
    m = m1[keep]
    mins = np.asarray(mins[keep])
    day = np.asarray(idx[keep].strftime("%Y-%m-%d"))
    cl = m["close"].to_numpy(float)
    prevc = np.r_[np.nan, cl[:-1]]
    sameday = np.r_[False, day[1:] == day[:-1]]
    with np.errstate(divide="ignore", invalid="ignore"):
        ret = np.where(sameday, np.log(cl / prevc) * 1e4, np.nan)
        hh, ll = m["high"].to_numpy(float), m["low"].to_numpy(float)
        clv = np.where(hh > ll, ((cl - ll) - (hh - cl)) / (hh - ll), 0.0)
    t = pd.DataFrame({"date": day, "b": mins // 3, "pos": mins % 3, "ret": ret, "clv": clv,
                      "v": m["volume"].to_numpy(float)})
    n = t.groupby(["date", "b"]).size().rename("m_n")
    vs = t.groupby(["date", "b"])["v"].sum().rename("vs")
    last = t[t["pos"] == 2].set_index(["date", "b"])[["ret", "clv", "v"]]
    j = pd.concat([n, vs], axis=1).join(last)
    j = j.reindex(pd.MultiIndex.from_arrays([d["date"].astype(str).to_numpy(), d["b"].to_numpy(int)]))
    res = pd.DataFrame(index=d.index)
    res["m_last_z"] = j["ret"].to_numpy() / sig
    res["m_last_clv"] = j["clv"].to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        res["m_last_vsh"] = np.where(j["vs"].to_numpy() > 0, j["v"].to_numpy() / j["vs"].to_numpy(), np.nan)
    res["m_n"] = j["m_n"].fillna(0).to_numpy()
    return res


def micro_features(b3: pd.DataFrame, m1_by_symbol: dict | None = None) -> pd.DataFrame:
    """Panel of 3-min bars (symbol, date, b, o, h, l, c, v, pv, filled) -> symbol, date, b, filled + MICRO_FEATURES.
    The panel mean (xs_r0 / xs_r1 / resid0) uses the other names' bars at the same close and the bar before."""
    out = []
    for sym, g in b3.groupby("symbol", sort=False):
        g = g.sort_values(["date", "b"]).reset_index(drop=True)
        F = symbol_micro(g, (m1_by_symbol or {}).get(sym))
        F.insert(0, "symbol", sym)
        F.insert(1, "date", g["date"].astype(str).to_numpy())
        F["filled"] = g["filled"].to_numpy()
        out.append(F)
    F = pd.concat(out, ignore_index=True)
    ok = F["filled"] == 0
    r = F.loc[ok, ["date", "b", "r0_bp"]].copy()
    r["r0_bp"] = r["r0_bp"].clip(-200, 200)
    mean = r.groupby(["date", "b"])["r0_bp"].mean()
    F["xs_r0"] = mean.reindex(pd.MultiIndex.from_arrays([F["date"], F["b"].astype(int)])).to_numpy()
    F["xs_r1"] = mean.reindex(pd.MultiIndex.from_arrays([F["date"], F["b"].astype(int) - 1])).to_numpy()
    F["resid0"] = F["r0_bp"] - F["xs_r0"]
    return F


# ------------------------------------------------------------------------------------------------ context inputs


def _grid(v, d, b, s, nd, ns):
    g = np.full((nd, NB, ns), np.nan, np.float32)
    g[d, b, s] = v
    return g


def _xs_rank(G):
    x = np.where(np.isfinite(G), G, np.inf)
    o = np.argsort(x, axis=-1, kind="stable")
    r = np.empty_like(o)
    np.put_along_axis(r, o, np.broadcast_to(np.arange(G.shape[-1]), G.shape).copy(), axis=-1)
    n = np.isfinite(G).sum(-1, keepdims=True)
    return np.where(np.isfinite(G), (r + 0.5) / np.maximum(n, 1), np.nan).astype(np.float32)


def _roll_prior(A, w=WIN):
    """sum over the previous w sessions (axis 0), excluding the current one."""
    c = np.concatenate([np.zeros_like(A[:1]), np.cumsum(np.nan_to_num(A), axis=0)], 0)
    lo = np.maximum(np.arange(A.shape[0]) - w, 0)
    return c[np.arange(A.shape[0])] - c[lo]


def context_features(b3: pd.DataFrame, m1_by_symbol: dict, rows: pd.DataFrame, symbols: list) -> pd.DataFrame:
    """Context inputs (SET_A + SET_B + SET_P) for `rows` (symbol, date, b + ret1, ret3, fo, vol20, atr_pct: the v1
    inputs of the guessable bars). b3: 3-min bars of `symbols` over >= 21 sessions up to the rows' sessions."""
    si = {s: i for i, s in enumerate(symbols)}
    S = len(symbols)
    b3 = b3[b3["symbol"].isin(si)]
    dates = np.sort(b3["date"].astype(str).unique())
    di = {d: i for i, d in enumerate(dates)}
    nd = len(dates)
    bd = b3["date"].astype(str).map(di).to_numpy()
    bs = b3["symbol"].map(si).to_numpy()
    bb = b3["b"].to_numpy().astype(int)

    def G(col):
        return _grid(b3[col].to_numpy(np.float64), bd, bb, bs, nd, S)

    C, O, V, Fl = G("c"), G("o"), G("v"), G("filled")
    with np.errstate(all="ignore"):
        R = np.log(C / np.concatenate([O[:, :1], C[:, :-1]], 1))
        R[~np.isfinite(R)] = np.nan
        Rx = np.where(Fl == 1, np.nan, R)
        R0 = np.nan_to_num(R)
        R3 = R0 + np.concatenate([np.zeros_like(R0[:, :1]), R0[:, :-1]], 1) + \
            np.concatenate([np.zeros_like(R0[:, :2]), R0[:, :-2]], 1)
        FOL = np.log(C / O[:, :1, :])
    rows = rows.reset_index(drop=True)
    known = rows["symbol"].isin(si).to_numpy() & rows["date"].astype(str).isin(di).to_numpy()
    rk = rows[known]
    ld = rk["date"].astype(str).map(di).to_numpy()
    ls = rk["symbol"].map(si).to_numpy()
    lb = rk["b"].to_numpy().astype(int)
    fh = {f: _grid(rk[f].to_numpy(np.float64), ld, lb, ls, nd, S) for f in ("ret1", "ret3", "fo", "vol20", "atr_pct")}
    out: dict[str, np.ndarray] = {}

    def take(g):
        return g[ld if g.shape[0] > 1 else 0, lb if g.shape[1] > 1 else 0, ls if g.shape[2] > 1 else 0]

    def put(k, v):
        v = np.asarray(v, np.float64)
        out[k] = np.where(np.isfinite(v), v, np.nan)

    with np.errstate(all="ignore"):
        atrf = fh["atr_pct"] / 100.0
        put("ew_r1", take(np.nanmean(Rx, -1, keepdims=True) * 1e4))
        put("ew_r3", take(np.nanmean(np.where(np.isfinite(Rx), R3, np.nan), -1, keepdims=True) * 1e4))
        put("disp1", take(np.nanstd(fh["ret1"], -1, keepdims=True)))
        up3 = np.where(np.isfinite(Rx), (R3 > 0).astype(np.float32), np.nan)
        put("breadth3", take(np.nanmean(up3, -1, keepdims=True)))
        put("ew_fo", take(np.nanmean(np.where(np.isfinite(Rx), FOL, np.nan), -1, keepdims=True) * 100))
        for nm, f in [("xs_rank1", "ret1"), ("xs_rank3", "ret3"), ("xs_rank_fo", "fo"), ("xs_rank_vol", "vol20")]:
            put(nm, take(_xs_rank(fh[f])))
        # rolling beta / correlation vs SPY and the peer ETFs: PRIOR sessions only
        Rb = Rx.copy()
        Rb[:, 0, :] = np.nan
        etf_idx = [si[e] for e in ETFS if e in si]
        K = len(etf_idx)
        corr = np.full((nd, S, K), np.nan)
        beta = np.full((nd, S, K), np.nan)
        for k in range(K):
            e = Rb[:, :, etf_idx[k]:etf_idx[k] + 1]
            ok = np.isfinite(Rb) & np.isfinite(e)
            x = np.where(ok, Rb, 0.0)
            y = np.where(ok, e, 0.0)
            n = _roll_prior(ok.sum(1).astype(float))
            sx, sy = _roll_prior(x.sum(1)), _roll_prior(y.sum(1))
            sxy, sxx, syy = _roll_prior((x * y).sum(1)), _roll_prior((x * x).sum(1)), _roll_prior((y * y).sum(1))
            cov = sxy - sx * sy / n
            vx = sxx - sx * sx / n
            vy = syy - sy * sy / n
            good = n >= 300
            corr[:, :, k] = np.where(good, cov / np.sqrt(vx * vy), np.nan)
            beta[:, :, k] = np.where(good, cov / vy, np.nan)
        spy = si["SPY"]
        kspy = etf_idx.index(spy)
        bspy = beta[:, :, kspy][:, None, :]
        put("beta_spy", take(bspy))
        put("corr_spy", take(corr[:, :, kspy][:, None, :]))
        cp = corr.copy()
        for k, ix in enumerate(etf_idx):
            cp[:, ix, k] = np.nan  # never the symbol itself
        pk = np.where(np.isfinite(cp), cp, -9).argmax(-1)
        has_peer = np.isfinite(cp).any(-1)
        peer_corr = np.where(has_peer, np.take_along_axis(cp, pk[..., None], -1)[..., 0], np.nan)
        peer_beta = np.where(has_peer, np.take_along_axis(beta, pk[..., None], -1)[..., 0], np.nan)
        ps = np.array(etf_idx)[pk][:, None, :]
        rs, rs3, fos = R0[:, :, spy:spy + 1], R3[:, :, spy:spy + 1], FOL[:, :, spy:spy + 1]
        put("resid1", take((R0 - bspy * rs) / atrf))
        put("resid3", take((R3 - bspy * rs3) / atrf))
        put("resid_fo", take((FOL - bspy * fos) / atrf))
        res1 = (Rx - bspy * rs) / atrf
        mu, sd = np.nanmean(res1, -1, keepdims=True), np.nanstd(res1, -1, keepdims=True)
        put("xs_z_resid1", take((res1 - mu) / np.where(sd > 0, sd, np.nan)))
        dd, bbg = np.arange(nd)[:, None, None], np.arange(NB)[None, :, None]
        pr1 = R0[dd, bbg, ps]
        put("peer_corr", take(peer_corr[:, None, :]))
        put("peer_r1", take(pr1 * 1e4))
        put("peer_fo", take(FOL[dd, bbg, ps] * 100))
        put("peer_resid1", take((R0 - peer_beta[:, None, :] * pr1) / atrf))
        put("peer_r1_lag", take(np.concatenate([np.full_like(pr1[:, :1], np.nan), pr1[:, :-1]], 1) * 1e4))
        put("spy_r1_lag", take(np.concatenate([np.full_like(rs[:, :1], np.nan), rs[:, :-1]], 1) * 1e4))
        ew1 = np.nanmean(Rx, -1, keepdims=True)
        put("ew_r1_lag", take(np.concatenate([np.full_like(ew1[:, :1], np.nan), ew1[:, :-1]], 1) * 1e4))
        put("exp1", take(bspy * rs / atrf))
        DV = np.nan_to_num(C * V)
        bull = DV[:, :, [si[s] for s in BULL if s in si]].sum(-1)
        bear = DV[:, :, [si[s] for s in BEAR if s in si]].sum(-1)
        tot = bull + bear

        def sh(a, k):
            return np.concatenate([np.zeros_like(a[:, :k]), a[:, :-k]], 1)

        b3s, e3s = bull + sh(bull, 1) + sh(bull, 2), bear + sh(bear, 1) + sh(bear, 2)
        prev = pd.Series(tot.reshape(-1)).rolling(20, min_periods=10).mean().shift(1).to_numpy().reshape(tot.shape)
        for nm, a in [("lev_imb1", (bull - bear) / tot), ("lev_imb3", (b3s - e3s) / (b3s + e3s)),
                      ("lev_dv_rel", tot / prev)]:
            put(nm, take(a[:, :, None]))
        # last 1-min bar of bar b (the minute ending at the bar close); no trade in that minute = 0
        M1 = np.full((nd, NB, S), np.nan, np.float32)
        for s, m in (m1_by_symbol or {}).items():
            if s not in si or m is None or not len(m):
                continue
            idx = m.index.tz_convert(D.TZ) if m.index.tz is not None else m.index.tz_localize(D.TZ)
            mins = (idx.hour * 60 + idx.minute - 570).to_numpy()
            dstr = np.asarray(idx.strftime("%Y-%m-%d"))
            c = m["close"].to_numpy(float)
            prev_ok = np.r_[False, (dstr[1:] == dstr[:-1]) & (mins[1:] == mins[:-1] + 1)]
            r = np.r_[np.nan, np.log(c[1:] / c[:-1])]
            sel = (mins >= 0) & (mins < 390) & (mins % 3 == 2) & prev_ok
            dix = pd.Series(dstr[sel]).map(di).to_numpy()
            okd = ~pd.isna(dix)
            M1[dix[okd].astype(int), (mins[sel] // 3)[okd], si[s]] = r[sel][okd]
        M10 = np.nan_to_num(M1)
        qqq = si.get("QQQ", spy)
        put("spy_m1", take(M10[:, :, spy:spy + 1] * 1e4))
        put("qqq_m1", take(M10[:, :, qqq:qqq + 1] * 1e4))
        put("peer_m1", take(M10[dd, bbg, ps] * 1e4))
        put("own_m1", take(M10 / atrf))
        put("m1_resid", take((M10 - bspy * M10[:, :, spy:spy + 1]) / atrf))
        put("tick_atr", take(0.01 / (atrf * C)))
        put("log_price", take(np.log(C)))
        put("sym_id", ls.astype(np.float64))
    res = pd.DataFrame(np.nan, index=rows.index, columns=SET_A + SET_B + SET_P)
    for k, v in out.items():
        res.loc[known, k] = v
    return res


# ------------------------------------------------------------------------------------------------ model


def _tod_dummies(tod: np.ndarray) -> np.ndarray:
    k = np.searchsorted(np.array([60, 150, 270, 330]), tod, side="left")
    o = np.zeros((len(tod), 5))
    ok = np.isfinite(tod)
    o[np.arange(len(tod))[ok], k[ok]] = 1
    return o


def _logit(p):
    p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


class Model:
    """The frozen CMB2 model (numpy only): p13 GBT trees + p13 logistic + C5 logistic."""

    def __init__(self, path: str | Path = MODEL_PATH):
        z = np.load(path, allow_pickle=False)
        self.z = {k: z[k] for k in z.files}
        self.name = str(self.z["name"])
        self.symbols = [str(s) for s in self.z["symbols"]]
        assert [str(f) for f in self.z["micro_features"]] == MICRO_FEATURES
        assert [str(f) for f in self.z["c_features"]] == CTX_FEATURES

    # p13 trees (sklearn HistGradientBoosting exported to arrays)
    def _gbt_raw(self, X):
        z = self.z
        n = len(X)
        out = np.full(n, float(z["g_base"]))
        rows = np.arange(n)
        off, feat, thr, left, right = z["g_off"], z["g_feat"], z["g_thr"], z["g_left"], z["g_right"]
        leaf, miss_left, value = z["g_leaf"], z["g_miss_left"], z["g_value"]
        for t in range(len(off) - 1):
            o = off[t]
            node = np.zeros(n, np.int64)
            while True:
                g = node + o
                lf = leaf[g]
                if lf.all():
                    break
                act = ~lf
                ga = g[act]
                x = X[rows[act], feat[ga]]
                go_left = np.where(np.isnan(x), miss_left[ga], x <= thr[ga])
                node[act] = np.where(go_left, left[ga], right[ga])
            out += value[node + o]
        return out

    def p_micro(self, Xm: np.ndarray) -> np.ndarray:
        Xm = np.asarray(Xm, np.float64)
        z = self.z
        d = np.clip(np.nan_to_num((Xm.astype(np.float32) - z["l_med"]) / z["l_iqr"]), -5, 5).astype(np.float64)
        p_lr = 1 / (1 + np.exp(-(d @ z["l_coef"] + float(z["l_icpt"]))))
        p_gbt = 1 / (1 + np.exp(-self._gbt_raw(Xm)))
        return 0.5 * (p_gbt + p_lr)

    def p_ctx(self, Xc: np.ndarray) -> np.ndarray:
        z = self.z
        Xc = np.asarray(Xc, np.float32)
        j = CTX_FEATURES.index("sym_id")
        Z = np.nan_to_num(np.clip((Xc - z["c_mu"]) / z["c_sd"], -5, 5)).astype(np.float64)
        Z[:, j] = 0
        nf = len(CTX_FEATURES)
        coef = z["c_coef"]
        lg = Z @ coef[:nf] + _tod_dummies(Xc[:, CTX_FEATURES.index("tod")].astype(float)) @ coef[nf:nf + 5]
        sid = Xc[:, j]
        ok = np.isfinite(sid) & (sid >= 0) & (sid < len(coef) - nf - 5)
        lg[ok] += coef[nf + 5 + sid[ok].astype(int)]
        return 1 / (1 + np.exp(-(lg + float(z["c_icpt"]))))

    def proba(self, Xm: np.ndarray, Xc: np.ndarray) -> np.ndarray:
        return 1 / (1 + np.exp(-(_logit(self.p_micro(Xm)) + _logit(self.p_ctx(Xc))) / 2))


def load(path: str | Path = MODEL_PATH) -> Model | None:
    return Model(path) if Path(path).exists() else None


def predict(model: Model, b3: pd.DataFrame, m1_by_symbol: dict, rows: pd.DataFrame) -> np.ndarray:
    """p_up for `rows` (symbol, date, b + the 26 v1 inputs, i.e. rows of data.build_panel). b3 = 3-min bars of the
    panel (symbol, date, b, o, h, l, c, v, pv, filled) for >= 21 sessions up to the rows' session."""
    rows = rows.reset_index(drop=True)
    if not len(rows):
        return np.zeros(0)
    b3 = b3[b3["symbol"].isin(set(model.symbols))]
    days = np.sort(b3["date"].astype(str).unique())
    d0 = days[max(0, len(days) - MICRO_SESS)] if len(days) else ""
    recent = b3[b3["date"].astype(str) >= d0]
    t0 = pd.Timestamp(d0, tz=D.TZ) if d0 else None
    m1_recent = {s: (m[m.index >= t0] if t0 is not None and m is not None and len(m) else m)
                 for s, m in (m1_by_symbol or {}).items()}
    F = micro_features(recent, m1_recent)
    key = pd.MultiIndex.from_arrays([rows["symbol"].astype(str), rows["date"].astype(str), rows["b"].astype(int)])
    Fm = F.set_index([F["symbol"].astype(str), F["date"].astype(str), F["b"].astype(int)])
    Fm = Fm[~Fm.index.duplicated()].reindex(key)
    Xm = Fm[MICRO_FEATURES].to_numpy(np.float64)
    with warnings.catch_warnings():  # all-NaN cross-sections (e.g. bar 0) are expected
        warnings.simplefilter("ignore", RuntimeWarning)
        ctx = context_features(b3, m1_by_symbol, rows, model.symbols)
    Xc = np.column_stack([rows[D.ALL_FEATURES].to_numpy(np.float64), ctx.to_numpy(np.float64)])
    return model.proba(Xm, Xc)


def panel_bars3(m1_by_symbol: dict, close_for=None) -> pd.DataFrame:
    """3-min bars (with pv and filled) for every symbol of `m1_by_symbol`."""
    out = []
    for s, m in m1_by_symbol.items():
        if m is None or not len(m):
            continue
        b = D.bars3(m, close_for)
        b.insert(0, "symbol", s)
        b["date"] = b["date"].astype(str)
        out.append(b)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame(
        columns=["symbol", "date", "b", "o", "h", "l", "c", "v", "pv", "filled"])


def topk_mask(p: np.ndarray, bar_key: np.ndarray, k: int = TOPK) -> np.ndarray:
    """True for the k most confident rows (|p - 0.5|) within each bar (the abstention view; NaN p never counts)."""
    p = np.asarray(p, float)
    bar_key = np.asarray(bar_key)
    conf = np.where(np.isfinite(p), np.abs(p - 0.5), -1.0)
    o = np.lexsort((-conf, bar_key))
    bk = bar_key[o]
    first = np.r_[0, np.flatnonzero(bk[1:] != bk[:-1]) + 1] if len(o) else np.zeros(0, int)
    rank = np.arange(len(o)) - np.repeat(first, np.diff(np.r_[first, len(o)]))
    m = np.zeros(len(p), bool)
    m[o[(rank < k) & (conf[o] >= 0)]] = True
    return m
