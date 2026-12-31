# Educational only — not financial advice
"""Educational only — not financial advice

KH-09 data builder, ASSEMBLE (PREREG.md sections 4, 5, 8).  Research only.  No request.  Prints COUNTS only:
no mean of a move, no realised / implied ratio, no recall, no P&L is computed into a printed number here.

Inputs (scratch): base09.parquet (KH-04 universe + ranker "B"), r09/<day>.npz (stock minute facts),
opt/pick, opt/bars, opt/exits (Alpaca option bars, parsed), opt/probe (weekly-capable names).

Outputs (scratch; each as full + *_dev + *_holdout):
  opt09        one row per candidate name-session (weekly-capable name in E950(s), plus SPY / QQQ anchor rows):
               the 09:50 straddle, quality flags, implied move (R1, R2, VWAP legs), stale control, salvage straddle
  universe09   one row per eligible name-session E950(s): KH-04 facts known at 09:50, rank / flag, option facts
  outcomes09   SEPARATE: catalogue target y and realised moves (holdout rows only in *_holdout / full)
  controls09   matched control pairs (matcher = main / alt / trade / salvage)
  trades09     straddle trade legs, costs (options_1206 code path), returns

Engine label of the trade columns: "KH-09 option-bar straddle event study with the options_1206 cost model".
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy.special import ndtr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import opt_kh09 as O  # noqa: E402

ROOT = O.ROOT
ET = O.ET
R_RATE = 0.04
YEAR = 252.0
TAU_TODAY = 0.75 * 370.0 / 390.0             # 09:50 -> 16:00 in session units (R1)
T_TODAY_R2 = 370.0 * 60.0 / (365.0 * 86400.0)
WIN = (10, 19)                               # option bars starting 09:40..09:49
FRESH = 15                                   # last print at or after 09:45
SIG_LO, SIG_HI = 0.01, 10.0
EARN_CAL = os.path.join(ROOT, "research", "earnings_cal_1222", "earnings_calendar.csv")
EARN_FROM = "2026-05-13"
AFTER_LAST = ["2026-12-24", "2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31"]   # trading days after the last
ASSUMED_GOOD = ["2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31"]               # pack opened (12-24 half-day)


def log(m: str) -> None:
    O.log(m)


# ----------------------------------------------------------------------------------------------------------
# Black-Scholes straddle (options_1201 optdata.bs_price / implied_vol logic, vectorised; r = 0.04, no dividend)
# ----------------------------------------------------------------------------------------------------------
def bs_straddle(S, K, T, sig):
    S, K, T, sig = (np.asarray(x, float) for x in (S, K, T, sig))
    with np.errstate(all="ignore"):
        st = sig * np.sqrt(T)
        d1 = (np.log(S / K) + (R_RATE + sig * sig / 2) * T) / st
        d2 = d1 - st
        disc = K * np.exp(-R_RATE * T)
        call = S * ndtr(d1) - disc * ndtr(d2)
        put = disc * ndtr(-d2) - S * ndtr(-d1)
    return call + put


def solve_sigma(P, S, K, T):
    """Bisection (80 halvings, like optdata.implied_vol) for the one volatility with call + put = P.
    NaN when P is outside the straddle values at sigma 0.01 .. 10."""
    P, S, K, T = (np.asarray(x, float) for x in (P, S, K, T))
    lo = np.full(P.shape, SIG_LO)
    hi = np.full(P.shape, SIG_HI)
    with np.errstate(all="ignore"):
        ok = np.isfinite(P) & np.isfinite(S) & np.isfinite(K) & (T > 0) & (P > 0)
        ok &= (bs_straddle(S, K, T, lo) <= P) & (bs_straddle(S, K, T, hi) >= P)
        for _ in range(80):
            mid = (lo + hi) / 2
            below = bs_straddle(S, K, T, mid) < P
            lo = np.where(below, mid, lo)
            hi = np.where(below, hi, mid)
    return np.where(ok, (lo + hi) / 2, np.nan)


def implied_move(S, sig, T):
    """Value of an at-the-money straddle struck at S, divided by S."""
    with np.errstate(all="ignore"):
        return bs_straddle(S, S, T, sig) / np.asarray(S, float)


# ----------------------------------------------------------------------------------------------------------
# calendars
# ----------------------------------------------------------------------------------------------------------
class Cal:
    def __init__(self, out: str):
        st = pd.read_csv(os.path.join(out, "sessions.csv"))
        self.st = st
        self.good = st[st.good].session.tolist()
        self.gidx = dict(zip(st[st.good].session, st[st.good].gidx.astype(int)))
        self.good_ext = np.array(sorted(self.good + ASSUMED_GOOD))
        self.trd_ext = np.array(sorted(st.session.tolist() + AFTER_LAST))
        self.block = dict(zip(st.session, st.block))
        self.dev_part = dict(zip(st.session, st.dev_part.fillna("")))
        self.tier = dict(zip(st.session, st.tier))
        self.pull = [s for s in self.good if O.FIRST_OPT <= s <= O.LAST_SESSION]

    def n_after(self, arr: np.ndarray, s: str, e: np.ndarray) -> np.ndarray:
        """Number of days of arr in (s, e]."""
        return np.searchsorted(arr, e, side="right") - np.searchsorted(arr, s, side="right")

    def prev_trd(self, s: str) -> str:
        i = np.searchsorted(self.trd_ext, s)
        return str(self.trd_ext[i - 1])


# ----------------------------------------------------------------------------------------------------------
# option leg statistics
# ----------------------------------------------------------------------------------------------------------
def leg_stats(b: pd.DataFrame, a: int, z: int) -> pd.DataFrame:
    """Per contract over bars starting in minutes a..z: last bar (minute, close, vw), trades, volume, VWAP."""
    w = b[(b.m >= a) & (b.m <= z)].sort_values(["osym", "m"])
    if not len(w):
        return pd.DataFrame(columns=["m_last", "c_last", "vw_last", "n_sum", "v_sum", "vwap", "nb"])
    g = w.groupby("osym", sort=False)
    last = g.tail(1).set_index("osym")
    pv = (w.vw * w.v).groupby(w.osym, sort=False).sum()
    v = g.v.sum()
    out = pd.DataFrame({"m_last": last.m, "c_last": last.c, "vw_last": last.vw, "n_sum": g.n.sum(), "v_sum": v,
                        "nb": g.size()})
    out["vwap"] = (pv / v.where(v > 0)).reindex(out.index)
    return out


def add_legs(x: pd.DataFrame, ls: pd.DataFrame, pre: str = "") -> None:
    for leg, col in (("c", "call_sym"), ("p", "put_sym")):
        for k in ("m_last", "c_last", "n_sum", "v_sum", "vwap", "nb"):
            v = x[col].map(ls[k]) if len(ls) else pd.Series(np.nan, index=x.index)
            x[f"{pre}{leg}_{k}"] = v.to_numpy(float)


def straddle_block(x: pd.DataFrame, S: np.ndarray, tau_today, D: np.ndarray, T_r2: np.ndarray, T_today_r2,
                   pre: str = "", fresh_from: int = FRESH) -> None:
    """PREREG section 4 rules 3-8 for rows of x that already carry leg stats (prefix pre).  Writes flags, P,
    parity terms, sigma, implied moves (R1, R2, VWAP legs)."""
    K = x.strike.to_numpy(float)
    c, p = x[f"{pre}c_c_last"].to_numpy(float), x[f"{pre}p_c_last"].to_numpy(float)
    cm, pm = x[f"{pre}c_m_last"].to_numpy(float), x[f"{pre}p_m_last"].to_numpy(float)
    cn, pn = x[f"{pre}c_n_sum"].to_numpy(float), x[f"{pre}p_n_sum"].to_numpy(float)
    with np.errstate(all="ignore"):
        f_bar = np.isfinite(c) & np.isfinite(p)
        f_fresh = f_bar & (cm >= fresh_from) & (pm >= fresh_from)
        f_n = f_bar & (cn >= 2) & (pn >= 2)
        f_px = f_bar & (c >= 0.05) & (p >= 0.05)
        P = c + p
        par = K + c - p - S
        f_par = f_bar & np.isfinite(S) & (np.abs(par) <= 0.25 * P)
        f_atm = f_bar & np.isfinite(S) & (np.abs(S - K) <= 0.35 * P)
        basis = f_bar & np.isfinite(S) & (np.abs(par) > 0.20 * S)
    legs_ok = f_fresh & f_n & f_px
    T1 = (tau_today + D) / YEAR
    okp = legs_ok & f_par & f_atm
    sig = solve_sigma(np.where(okp, P, np.nan), S, K, T1)
    sig2 = solve_sigma(np.where(okp, P, np.nan), S, K, T_r2)
    x[f"{pre}f_bar"], x[f"{pre}f_fresh"], x[f"{pre}f_n"], x[f"{pre}f_px"] = f_bar, f_fresh, f_n, f_px
    x[f"{pre}f_par"], x[f"{pre}f_atm"], x[f"{pre}basis_mismatch"] = f_par, f_atm, basis
    x[f"{pre}call_px"], x[f"{pre}put_px"], x[f"{pre}P"], x[f"{pre}par_miss"] = c, p, P, par
    x[f"{pre}sig"] = sig
    x[f"{pre}IM"] = implied_move(S, sig, tau_today / YEAR)
    x[f"{pre}sig_r2"] = sig2
    x[f"{pre}IM_r2"] = implied_move(S, sig2, T_today_r2)
    # VWAP legs (sensitivity): each leg's volume-weighted price over the window, same leg rules, parity on these
    cv, pv = x[f"{pre}c_vwap"].to_numpy(float), x[f"{pre}p_vwap"].to_numpy(float)
    with np.errstate(all="ignore"):
        Pv = cv + pv
        okv = legs_ok & (cv >= 0.05) & (pv >= 0.05) & np.isfinite(S) & (np.abs(K + cv - pv - S) <= 0.25 * Pv) & \
            (np.abs(S - K) <= 0.35 * Pv)
    sv = solve_sigma(np.where(okv, Pv, np.nan), S, K, T1)
    x[f"{pre}P_vw"], x[f"{pre}sig_vw"] = Pv, sv
    x[f"{pre}IM_vw"] = implied_move(S, sv, tau_today / YEAR)
    x[f"{pre}valid_vw"] = okv & np.isfinite(sv)


def salvage_rows(x: pd.DataFrame, b: pd.DataFrame, sym_ix: dict, Ca: np.ndarray, D: np.ndarray, cal_T) -> pd.DataFrame:
    """DA16: rows of x (no valid 09:50 straddle, a contract pair exists).  First minute t in 09:50..10:29 at
    which both legs have a last print within the 3 minutes up to t, one of them at t, and every 09:50 rule holds
    with the stock bar that STARTS at t (price >= 0.05, >= 2 trades a leg since 09:50, parity, at the money).
    The straddle is decided at the END of bar t (t + 1); horizon from the stock close of bar t."""
    w = b[(b.m >= 20) & (b.m <= 59)]
    by = {k: g for k, g in w.groupby("osym")}
    res = []
    for i, r in enumerate(x.itertuples(index=False)):
        gc, gp = by.get(r.call_sym), by.get(r.put_sym)
        j = sym_ix.get(r.symbol)
        if gc is None or gp is None or j is None:
            continue
        mc, mp = gc.m.to_numpy(), gp.m.to_numpy()
        for t in sorted(set(mc) | set(mp)):
            ic, ip = np.searchsorted(mc, t, side="right") - 1, np.searchsorted(mp, t, side="right") - 1
            if ic < 0 or ip < 0 or mc[ic] < t - 3 or mp[ip] < t - 3:
                continue
            S = Ca[j, t - 10]
            c, p = gc.c.to_numpy()[ic], gp.c.to_numpy()[ip]
            nc, npp = gc.n.to_numpy()[:ic + 1].sum(), gp.n.to_numpy()[:ip + 1].sum()
            P = c + p
            if not (np.isfinite(S) and c >= 0.05 and p >= 0.05 and nc >= 2 and npp >= 2
                    and abs(r.strike + c - p - S) <= 0.25 * P and abs(S - r.strike) <= 0.35 * P):
                continue
            res.append((r.symbol, int(t), float(S), float(c), float(p), int(mc[ic]), int(mp[ip]), int(nc + npp), i))
            break
    s = pd.DataFrame(res, columns=["symbol", "sv_m", "sv_S", "sv_call_px", "sv_put_px", "sv_m_call", "sv_m_put",
                                   "sv_optn", "_i"])
    if len(s):
        tau = 0.75 * (389 - s.sv_m.to_numpy()) / 390.0
        Dx = D[s._i.to_numpy()]
        K = x.strike.to_numpy(float)[s._i.to_numpy()]
        sig = solve_sigma(s.sv_call_px + s.sv_put_px, s.sv_S, K, (tau + Dx) / YEAR)
        s["sv_tau_today"] = tau
        s["sv_sig"] = sig
        s["sv_IM"] = implied_move(s.sv_S.to_numpy(), sig, tau / YEAR)
        s = s[np.isfinite(s.sv_sig)]
    return s.drop(columns="_i")


# ----------------------------------------------------------------------------------------------------------
# costs: the options_1206 code path (idlib.half_spread x stress, FEE per contract per side)
# ----------------------------------------------------------------------------------------------------------
def load_cost_lib(out: str):
    os.environ.setdefault("OIDATA", os.path.join(out, "oidata"))
    sys.path.insert(0, os.path.join(ROOT, "research", "options_1206", "code"))
    import idlib
    t = pd.read_csv(O.SPREAD_TABLE)
    idlib.SPREAD.clear()
    for r in t.itertuples(index=False):                    # same key shape as idlib.load_spreads
        idlib.SPREAD[(str(r.under), str(r.eb), f"{float(r.db):.1f}")] = float(r.spr)
    liq = pd.read_csv(O.LIQ)
    lst = dict(zip(liq.under.astype(str), liq["list"].astype(str).str[0]))
    return idlib, lst


def parity_fill(known: np.ndarray, known_is_call: bool, S: np.ndarray, K: np.ndarray, T: np.ndarray) -> np.ndarray:
    """Silent leg from the printing leg and the stock: C - P = S - K exp(-rT); floor $0.01."""
    fwd = S - K * np.exp(-R_RATE * T)
    return np.maximum(0.01, known - fwd if known_is_call else known + fwd)


def exit_block(t: pd.DataFrame, ex: pd.DataFrame, a: int, z: int, tag: str, Sm: np.ndarray, Tm: np.ndarray,
               intrinsic_S: np.ndarray | None) -> None:
    """Exit legs = vw of each leg's last bar starting in a..z.  One leg silent -> parity from the other leg and
    the stock's last close of that leg's minute (Sm: rows x minutes a..z, forward-filled inside the window).
    Both silent: intrinsic (same-day expiry, tag 'x' only) else no exit."""
    ls = leg_stats(ex, a, z)
    n = len(t)
    K = t.strike.to_numpy(float)
    get = lambda col, k: t[col].map(ls[k]).to_numpy(float) if len(ls) else np.full(n, np.nan)  # noqa: E731
    cv, cm = get("call_sym", "vw_last"), get("call_sym", "m_last")
    pv, pm = get("put_sym", "vw_last"), get("put_sym", "m_last")
    hc, hp = np.isfinite(cv), np.isfinite(pv)
    kind = np.where(hc & hp, "print", np.where(hc, "parity_put", np.where(hp, "parity_call", "none")))
    rows = np.arange(n)
    with np.errstate(all="ignore"):
        s_c = Sm[rows, np.clip(np.nan_to_num(cm, nan=a).astype(int) - a, 0, z - a)]
        s_p = Sm[rows, np.clip(np.nan_to_num(pm, nan=a).astype(int) - a, 0, z - a)]
        pv2 = np.where(hc & ~hp, parity_fill(cv, True, s_c, K, Tm), pv)
        cv2 = np.where(hp & ~hc, parity_fill(pv, False, s_p, K, Tm), cv)
    if intrinsic_S is not None:
        both = ~hc & ~hp & (t.D.to_numpy() == 0) & np.isfinite(intrinsic_S)
        cv2 = np.where(both, np.maximum(intrinsic_S - K, 0.0), cv2)
        pv2 = np.where(both, np.maximum(K - intrinsic_S, 0.0), pv2)
        kind = np.where(both, "intrinsic", kind)
    ok = np.isfinite(cv2) & np.isfinite(pv2)
    kind = np.where(ok, kind, "none")
    t[f"{tag}_call"], t[f"{tag}_put"] = np.where(ok, cv2, np.nan), np.where(ok, pv2, np.nan)
    t[f"{tag}_m_call"], t[f"{tag}_m_put"] = cm, pm
    t[f"{tag}_kind"] = kind


def add_returns(t: pd.DataFrame, idlib, tag: str) -> None:
    """% of premium.  Costs every leg, each side: price x half_spread(name, 'W', '0.5', stress) + FEE."""
    e = t.e_call.to_numpy(float) + t.e_put.to_numpy(float)
    xv = t[f"{tag}_call"].to_numpy(float) + t[f"{tag}_put"].to_numpy(float)
    ok = t.entry_ok.to_numpy() & np.isfinite(xv) & (e > 0)
    for name, stress in (("cm", 1.5), ("tight", 0.5)):
        hs = np.array([idlib.half_spread(u, "W", "0.5", stress=stress) for u in t.symbol])
        cost = (e + xv) * hs + 4 * idlib.FEE
        t[f"{tag}_cost_{name}"] = np.where(ok, cost, np.nan)
        with np.errstate(all="ignore"):
            t[f"{tag}_ret_{name}"] = np.where(ok, 100.0 * (xv - e - cost) / e, np.nan)
    with np.errstate(all="ignore"):
        t[f"{tag}_ret_gross"] = np.where(ok, 100.0 * (xv - e) / e, np.nan)
    t[f"{tag}_ok"] = ok


# ----------------------------------------------------------------------------------------------------------
# one session
# ----------------------------------------------------------------------------------------------------------
def r2_years(s: str, expiry: np.ndarray, minute: int = 20) -> np.ndarray:
    """Calendar-clock years from minute `minute` after 09:30 ET on s to 16:00 ET on the expiry (options_1206
    t_years with a 365-day year; floor 10 minutes)."""
    t0 = pd.Timestamp(f"{s} 09:30", tz=ET) + pd.Timedelta(minutes=minute)
    out = np.full(len(expiry), np.nan)
    for e in set(expiry):
        if e:
            sec = (pd.Timestamp(f"{e} 16:00", tz=ET) - t0).total_seconds()
            out[expiry == e] = max(sec, 600) / (365.0 * 86400)
    return out


def session_rows(out: str, s: str, cal: Cal, trad: set, idlib, lists: dict, truncate: bool = False,
                 r09_dir: str | None = None):
    """truncate=True (seam check): option bars starting at or after 09:50 are removed first."""
    pk = pd.read_parquet(os.path.join(out, "opt", "pick", f"{s}.parquet"))
    b = pd.read_parquet(os.path.join(out, "opt", "bars", f"{s}.parquet"))
    assert b.m.between(O.M_A, O.M_B).all()
    if truncate:
        b = b[b.m < 20]
    z = np.load(os.path.join(r09_dir or os.path.join(out, "r09"), f"{s}.npz"))
    syms = z["syms"].astype(str)
    six = {k: i for i, k in enumerate(syms)}
    ix = pk.symbol.map(six)
    assert ix.notna().all(), f"{s}: a candidate has no reduced stock row"
    ix = ix.to_numpy(int)
    pk = pk.assign(s0=z["s0"][ix], has_contract=pk.call_sym != "")
    ls = leg_stats(b, *WIN)
    fr = {}
    for which in ("main", "next"):
        x = pk[pk.which == which].reset_index(drop=True)
        e = x.expiry.to_numpy().astype(str)
        D = np.where(x.has_contract, cal.n_after(cal.good_ext, s, e), -1)
        x["D"] = D
        x["D_trd"] = np.where(x.has_contract, cal.n_after(cal.trd_ext, s, e), -1)
        add_legs(x, ls)
        straddle_block(x, x.s0.to_numpy(float), TAU_TODAY, D.astype(float), r2_years(s, e), T_TODAY_R2)
        fr[which] = x
    m = fr["main"]
    # ---- salvage (post-09:50 by design; never a 09:50 fact) ----
    legs_valid = (m.f_fresh & m.f_n & m.f_px & m.f_par & m.f_atm & np.isfinite(m.sig) & np.isfinite(m.s0)).to_numpy()
    if truncate:
        sv = pd.DataFrame(columns=["symbol"])
    else:
        cand = m[m.has_contract & ~legs_valid]
        sv = salvage_rows(cand, b, six, z["Ca"], cand.D.to_numpy(float), None)
    # ---- trade legs (post-09:50) ----
    t = None
    xp = os.path.join(out, "opt", "exits", f"{s}.parquet")
    if not truncate and os.path.exists(xp):
        t = O.entry_legs(m[m.symbol.isin(trad)][["session", "symbol", "which", "expiry", "strike", "call_sym",
                                                 "put_sym", "D"]], b)
        ex = pd.read_parquet(xp)
        j = t.symbol.map(six).to_numpy(int)
        Tm = r2_years(s, t.expiry.to_numpy().astype(str))                   # carry term of the parity fill only
        for tag, key, (a, zz) in (("x", "Cx", O.EXIT_WINS[1]), ("c", "Cc", O.EXIT_WINS[0])):
            Sm = pd.DataFrame(z[key][j]).ffill(axis=1).to_numpy()
            intr = None
            if tag == "x":
                c59 = z["c1559"][j]
                intr = np.where(np.isfinite(c59), c59, z["s_close"][j])
                t["intrinsic_from_1559"] = np.isfinite(c59)
            exit_block(t, ex, a, zz, tag, Sm, Tm, intr)
            add_returns(t, idlib, tag)
        t["list"] = t.symbol.map(lists).fillna("")
        t["half_spread_cm"] = [idlib.half_spread(u, "W", "0.5", stress=1.5) for u in t.symbol]
        t["half_spread_tight"] = [idlib.half_spread(u, "W", "0.5", stress=0.5) for u in t.symbol]
    # ---- stock outcomes of the session (kept apart from the features by the caller) ----
    oc = pd.DataFrame({"session": s, "symbol": syms, "s0_out": z["s0"], "s_close": z["s_close"],
                       "m_close": z["m_close"], "hmax": z["hmax"], "lmin": z["lmin"]})
    return m, fr["next"], sv, t, oc


# ----------------------------------------------------------------------------------------------------------
# matching
# ----------------------------------------------------------------------------------------------------------
def t3(v: pd.Series) -> pd.Series:
    """Per-group tercile 0 / 1 / 2 from the percentile rank (KH-04 pct_rank; missing -> 0.5 -> 1)."""
    n = v.notna().sum()
    pr = ((v.rank(method="average") - 0.5) / max(n, 1)).fillna(0.5)
    return np.minimum((pr * 3).astype(int), 2)


def match_pairs(d: pd.DataFrame, ev: np.ndarray, pool: np.ndarray, cell_cols: list[str], dist_col: str,
                k: int = 3, matcher: str = "main") -> pd.DataFrame:
    """PREREG section 4 matched control.  d: one row per name-session (already restricted to the rows that may
    take part).  For each event row: pool rows of the same cell, the k nearest by |dist_col difference| (ties
    A-Z; fewer than k -> all; none -> no pair).  A row is never its own control."""
    sym = d.symbol.to_numpy().astype(str)
    v = d[dist_col].to_numpy(float)
    cell = d[cell_cols].astype(str).agg("|".join, axis=1).to_numpy()
    rows = []
    for _, ix in pd.Series(np.arange(len(d))).groupby(cell).indices.items():
        e, p = ix[ev[ix]], ix[pool[ix]]
        if not len(e) or not len(p):
            continue
        p = p[np.argsort(sym[p], kind="stable")]
        Dm = np.abs(v[e][:, None] - v[p][None, :])
        Dm[e[:, None] == p[None, :]] = np.inf
        Dm[~np.isfinite(Dm)] = np.inf
        order = np.argsort(Dm, axis=1, kind="stable")[:, :k]
        dd = np.take_along_axis(Dm, order, axis=1)
        a, bb = np.nonzero(np.isfinite(dd))
        rows.append(pd.DataFrame({"i": e[a], "ctrl_rank": bb + 1, "j": p[order[a, bb]], "dist": dd[a, bb]}))
    if not rows:
        return pd.DataFrame(columns=["split", "session", "matcher", "symbol", "ctrl_rank", "ctrl_symbol", "dist"])
    c = pd.concat(rows, ignore_index=True)
    return pd.DataFrame({"split": d.split.to_numpy()[c.i], "session": d.session.to_numpy()[c.i], "matcher": matcher,
                         "symbol": sym[c.i], "ctrl_rank": c.ctrl_rank.to_numpy(), "ctrl_symbol": sym[c.j],
                         "dist": c.dist.to_numpy()}).sort_values(["session", "symbol", "ctrl_rank"])


def d_bucket(D: pd.Series) -> pd.Series:
    return pd.Series(np.where(D == 0, "0", np.where(D <= 2, "1-2", "3+")), index=D.index)


# ----------------------------------------------------------------------------------------------------------
# assemble
# ----------------------------------------------------------------------------------------------------------
FEAT_OPT = ["cand", "has_contract", "expiry", "strike", "call_sym", "put_sym", "n_exp", "n_strikes", "edge_strike",
            "D", "D_trd", "D_bucket", "s0", "s0_exact", "c_m_last", "p_m_last", "c_n_sum", "p_n_sum", "c_v_sum",
            "p_v_sum", "c_nb", "p_nb", "call_px", "put_px", "c_vwap", "p_vwap", "P", "par_miss", "f_bar", "f_fresh",
            "f_n", "f_px", "f_par", "f_atm", "basis_mismatch", "reason", "valid", "sig", "IM", "sig_r2", "IM_r2",
            "P_vw", "sig_vw", "IM_vw", "valid_vw", "optn", "im_atr", "im_rel", "im_rel_n", "im_med20", "sig_prev",
            "sig_prev_src", "im_stale", "im_atr_stale", "im_rel_stale", "im_atr_t3", "atr_t3o", "px_t3",
            "n_ctrl_main", "n_ctrl_alt"]
POST950 = ["sv_m", "sv_S", "sv_call_px", "sv_put_px", "sv_m_call", "sv_m_put", "sv_optn", "sv_tau_today", "sv_sig",
           "sv_IM", "sv_valid", "sv_im_atr", "sv_t3", "n_ctrl_salvage"]            # decided AFTER 09:50 (DA16)
FLAGS = ["in_E950", "anchor", "split", "dev_part", "tier", "shock", "hist_gap", "rank", "flag", "buffer", "unflag",
         "rank_weights", "kind", "class_known", "lev_inv", "common", "tradable", "list", "earn_cal_covered",
         "earn_today", "earn_to_exp"]


def earnings_flags(d: pd.DataFrame, cal: Cal) -> None:
    """HOLDOUT only (calendar usable from 2026-05-13).  earn_today: an event after the prior trading day's 16:00
    and at or before 09:50 today.  earn_to_exp: an event after 09:50 today and at or before 16:00 on the expiry
    (rows without a contract: False)."""
    e = pd.read_csv(EARN_CAL, usecols=["symbol", "event_ts_et"])
    assert e.event_ts_et.astype(str).str[:10].min() >= "2025-03-01"
    e["ts"] = e.event_ts_et.astype(str).str[:16]
    ev = e.groupby("symbol").ts.apply(lambda v: np.array(sorted(v))).to_dict()
    cov = ((d.split == "holdout") & (d.session >= EARN_FROM)).to_numpy()
    et_, ee = np.zeros(len(d), bool), np.zeros(len(d), bool)
    ses, sym, exp = d.session.to_numpy(), d.symbol.to_numpy().astype(str), d.expiry.fillna("").to_numpy().astype(str)
    prev = {s: cal.prev_trd(s) for s in set(ses)}
    for i in np.flatnonzero(cov):
        a = ev.get(sym[i])
        if a is None:
            continue
        lo, mid = f"{prev[ses[i]]} 16:00", f"{ses[i]} 09:50"
        et_[i] = bool(((a > lo) & (a <= mid)).any())
        if exp[i]:
            ee[i] = bool(((a > mid) & (a <= f"{exp[i]} 16:00")).any())
    d["earn_cal_covered"], d["earn_today"], d["earn_to_exp"] = cov, et_, ee


def history_facts(d: pd.DataFrame, nx: pd.DataFrame, cal: Cal) -> None:
    """im_rel and the stale control, from PRIOR good sessions only.
    im_rel = IM / median IM of the name's valid sessions among its prior 20 good sessions (>= 5, else missing).
    sig_prev = the prior good session's 09:50 volatility on an expiry >= this session: that session's main
    straddle when its expiry >= s, else its next-expiry straddle (same rules)."""
    g = d.session.map(cal.gidx).to_numpy()
    syms = np.unique(d.symbol.to_numpy().astype(str))
    si = pd.Series(np.arange(len(syms)), index=syms)
    c = si.reindex(d.symbol.to_numpy().astype(str)).to_numpy()
    G = max(cal.gidx.values()) + 1
    IMm = np.full((G, len(syms)), np.nan)
    IMm[g, c] = np.where(d.valid, d.IM, np.nan)
    med, cnt = np.full(len(d), np.nan), np.zeros(len(d), int)
    for gi in np.unique(g):
        rows = np.flatnonzero(g == gi)
        w = IMm[max(0, gi - 20):gi][:, c[rows]]
        if not len(w):
            continue
        n = np.isfinite(w).sum(axis=0)
        with np.errstate(all="ignore"), __import__("warnings").catch_warnings():
            __import__("warnings").simplefilter("ignore")
            md = np.nanmedian(w, axis=0)
        med[rows], cnt[rows] = np.where(n >= 5, md, np.nan), n
    d["im_med20"], d["im_rel_n"] = med, cnt
    d["im_rel"] = np.where(d.valid, d.IM / d.im_med20, np.nan)
    # stale control
    Sg = np.full((G, len(syms)), np.nan)
    Eg = np.full((G, len(syms)), "", dtype="U10")
    Sg[g, c] = np.where(d.valid, d.sig, np.nan)
    Eg[g, c] = d.expiry.fillna("").to_numpy().astype(str)
    Sn = np.full((G, len(syms)), np.nan)
    En = np.full((G, len(syms)), "", dtype="U10")
    nx = nx[nx.symbol.isin(syms)]
    gn, cn = nx.session.map(cal.gidx).to_numpy(), si.reindex(nx.symbol.to_numpy().astype(str)).to_numpy()
    nv = (nx.f_fresh & nx.f_n & nx.f_px & nx.f_par & nx.f_atm & np.isfinite(nx.sig) & ~nx.hist_gap).to_numpy()
    Sn[gn, cn] = np.where(nv, nx.sig, np.nan)
    En[gn, cn] = nx.expiry.fillna("").to_numpy().astype(str)
    ses = d.session.to_numpy().astype(str)
    okp = g - 1 >= 0
    gp = np.maximum(g - 1, 0)
    s_main, e_main = Sg[gp, c], Eg[gp, c]
    s_next, e_next = Sn[gp, c], En[gp, c]
    use_main = okp & np.isfinite(s_main) & (e_main >= ses)
    use_next = okp & ~use_main & np.isfinite(s_next) & (e_next >= ses)
    d["sig_prev"] = np.where(use_main, s_main, np.where(use_next, s_next, np.nan))
    d["sig_prev_src"] = np.where(use_main, "main", np.where(use_next, "next", ""))
    d["im_stale"] = implied_move(d.s0.to_numpy(float), d.sig_prev.to_numpy(float), TAU_TODAY / YEAR)
    d["im_atr_stale"] = d.im_stale * d.s0 / d.atr14
    d["im_rel_stale"] = d.im_stale / d.im_med20


def assemble(out: str, patch_days: list[str] | None = None, base: pd.DataFrame | None = None,
             sessions: list[str] | None = None) -> dict:
    """Returns the frames (does not write).  patch_days = seam check: those sessions use option bars before
    09:50 only and the truncated stock reduce in <out>/seam/r09; `base` is then the truncated rebuild."""
    cal = Cal(out)
    idlib, lists = load_cost_lib(out)
    trad = O.tradable_names()
    if base is None:
        base = pd.read_parquet(os.path.join(out, "base09.parquet"))
    base = base[(base.session >= O.FIRST_OPT) & (base.session <= O.LAST_SESSION)].copy()
    base["symbol"] = base.symbol.astype(str)
    have = [s for s in cal.pull if os.path.exists(os.path.join(out, "opt", "bars", f"{s}.parquet"))]
    if sessions:
        have = [s for s in have if s in sessions]
    M, N, SV, T, OC = [], [], [], [], []
    for s in have:
        tr = bool(patch_days and s in patch_days)
        m, nx, sv, t, oc = session_rows(out, s, cal, trad, idlib, lists, truncate=tr,
                                        r09_dir=os.path.join(out, "seam", "r09") if tr else None)
        M.append(m), N.append(nx), SV.append(sv), OC.append(oc)
        if t is not None:
            T.append(t)
    d = pd.concat(M, ignore_index=True)
    nx = pd.concat(N, ignore_index=True)
    sv = pd.concat([x.assign(session=s) for x, s in zip(SV, have) if len(x)], ignore_index=True) if any(
        len(x) for x in SV) else pd.DataFrame(columns=["session", "symbol"])
    # ---- join the universe facts (anchors outside E950 keep NaN facts) ----
    bcols = ["session", "symbol", "split", "dev_part", "tier", "shock", "hist_gap", "rank", "flag", "buffer",
             "unflag", "rank_weights", "kind", "class_known", "lev_inv", "atr14", "atr_pct", "ladv", "c950"]
    d = d.merge(base[bcols].assign(in_E950=True), on=["session", "symbol"], how="left")
    d["in_E950"] = d.in_E950.fillna(False).astype(bool)
    d["anchor"] = d.symbol.isin(O.ANCHORS)
    assert (d.in_E950 | d.anchor).all()
    d["split"] = d.session.map(cal.block)
    d["dev_part"] = d.session.map(cal.dev_part)
    d["tier"] = d.session.map(cal.tier)
    for c_ in ("shock", "hist_gap", "flag", "buffer", "unflag", "lev_inv", "class_known"):
        d[c_] = d[c_].fillna(False).astype(bool)
    d["rank"] = d["rank"].fillna(0).astype(int)
    d["kind"] = d.kind.fillna("UNKNOWN")
    d["common"] = d.class_known & (d.kind == "STOCK")
    d["cand"] = True
    d["tradable"] = d.symbol.isin(trad)
    d["list"] = d.symbol.map(lists).fillna("")
    d["s0_exact"] = np.isfinite(d.s0)
    d["D_bucket"] = d_bucket(d.D).where(d.has_contract, "")
    nx = nx.merge(base[["session", "symbol", "hist_gap"]], on=["session", "symbol"], how="left")
    nx["hist_gap"] = nx.hist_gap.fillna(False).astype(bool)
    # ---- validity and the reason (first failing rule, in this order) ----
    conds = [("hist_gap", d.hist_gap), ("no_s0", ~d.s0_exact), ("no_contract", ~d.has_contract),
             ("no_bar", ~d.f_bar), ("stale_leg", ~d.f_fresh), ("few_trades", ~d.f_n), ("low_price", ~d.f_px),
             ("parity", ~d.f_par), ("not_atm", ~d.f_atm), ("no_vol", ~np.isfinite(d.sig))]
    reason = np.full(len(d), "", dtype=object)
    for name, c_ in reversed(conds):
        reason = np.where(c_.to_numpy(), name, reason)
    d["reason"] = reason
    d["valid"] = d.reason == ""
    d["valid_vw"] = d.valid_vw & d.valid
    for c_ in ("sig", "IM", "sig_r2", "IM_r2"):
        d[c_] = d[c_].where(d.valid)
    for c_ in ("sig_vw", "IM_vw"):
        d[c_] = d[c_].where(d.valid_vw)
    d["optn"] = (d.c_n_sum.fillna(0) + d.p_n_sum.fillna(0)).astype(int)
    d["im_atr"] = d.IM * d.s0 / d.atr14
    history_facts(d, nx, cal)
    # ---- terciles among OPTV(s) = valid rows inside E950 ----
    d["optv"] = d.valid & d.in_E950
    ov = d[d.optv]
    gs = ov.groupby("session", sort=False)
    for col, src in (("im_atr_t3", "im_atr"), ("atr_t3o", "atr_pct"), ("px_t3", "s0")):
        d[col] = -1
        d.loc[ov.index, col] = gs[src].transform(t3).astype(int)
    # ---- salvage ----
    if len(sv):
        d = d.merge(sv, on=["session", "symbol"], how="left")
    else:
        for c_ in POST950[:10]:
            d[c_] = np.nan
    d["sv_valid"] = np.isfinite(d.sv_IM) & d.in_E950 & ~d.hist_gap & ~d.valid
    d["sv_im_atr"] = np.where(d.sv_valid, d.sv_IM * d.sv_S / d.atr14, np.nan)
    d["sv_t3"] = -1
    svr = d[d.sv_valid]
    if len(svr):
        d.loc[svr.index, "sv_t3"] = svr.groupby("session", sort=False).sv_im_atr.transform(t3).astype(int)
    # ---- trades ----
    t = pd.concat(T, ignore_index=True) if T else None
    if t is not None:
        t = t.merge(d[["session", "symbol", "split", "dev_part", "tier", "rank", "flag", "buffer", "unflag", "in_E950",
                       "anchor", "valid", "optv", "D_bucket", "im_atr_t3", "IM", "im_atr", "hist_gap", "lev_inv",
                       "common", "s0"]], on=["session", "symbol"], how="left")
        t["abc"] = t["list"].isin(["A", "B", "C"])
    # ---- controls ----
    d["lnIM"] = np.log(d.IM.where(d.IM > 0))
    d["sv_lnIM"] = np.log(d.sv_IM.where(d.sv_IM > 0))
    ov = d[d.optv].reset_index(drop=True)
    C = [match_pairs(ov, ov.flag.to_numpy(), ov.unflag.to_numpy(), ["session", "D_bucket", "im_atr_t3"], "lnIM",
                     matcher="main"),
         match_pairs(ov, ov.flag.to_numpy(), ov.unflag.to_numpy(), ["session", "D_bucket", "atr_t3o", "px_t3"], "ladv",
                     matcher="alt")]
    svr = d[d.sv_valid].reset_index(drop=True)
    if len(svr):
        C.append(match_pairs(svr, svr.flag.to_numpy(), svr.unflag.to_numpy(), ["session", "D_bucket", "sv_t3"],
                             "sv_lnIM", matcher="salvage"))
    if t is not None:
        tk = t[t.x_ok & t.abc & t.optv][["session", "symbol"]].assign(_t=True)
        ot = ov.merge(tk, on=["session", "symbol"], how="inner").reset_index(drop=True)
        C.append(match_pairs(ot, ot.flag.to_numpy(), ot.unflag.to_numpy(), ["session", "D_bucket", "im_atr_t3"],
                             "lnIM", matcher="trade"))
    ctr = pd.concat(C, ignore_index=True)
    for mt in ("main", "alt", "salvage", "trade"):
        n = ctr[ctr.matcher == mt].groupby(["session", "symbol"]).size().rename(f"n_ctrl_{mt}").reset_index()
        tgt = t if mt == "trade" else d
        if tgt is None:
            continue
        mrg = tgt.merge(n, on=["session", "symbol"], how="left")[f"n_ctrl_{mt}"].fillna(0).astype(int).to_numpy()
        tgt[f"n_ctrl_{mt}"] = mrg
    earnings_flags(d, cal)
    # ---- outcomes (separate frame) ----
    oc = pd.concat(OC, ignore_index=True)
    key = d[["session", "symbol", "split", "dev_part", "tier", "in_E950", "anchor", "s0", "strike", "P", "D", "IM",
             "IM_r2", "IM_vw", "im_stale", "valid", "sv_valid", "sv_S", "sv_IM"]]
    o = base[["session", "symbol", "split", "dev_part", "tier"] + [c_ for c_ in
             ("y", "y_up", "y_dn", "rank_u", "rank_d", "mv_u_atr", "mv_d_atr", "mdec_u", "mdec_d") if c_ in base.columns]]
    o = o.merge(key.drop(columns=["split", "dev_part", "tier"]), on=["session", "symbol"], how="outer")
    o["in_E950"] = o.in_E950.fillna(True).astype(bool) if "in_E950" in o else True
    o["split"] = o.session.map(cal.block)
    o["dev_part"] = o.session.map(cal.dev_part)
    o["tier"] = o.session.map(cal.tier)
    o = o.merge(oc, on=["session", "symbol"], how="left")
    S0 = o.s0.where(np.isfinite(o.s0), o.s0_out)                      # E950 rows without a candidate row: s0 from r09
    with np.errstate(all="ignore"):
        o["s0"] = S0
        o["absr"] = (o.s_close / S0 - 1).abs()
        o["MX_move"] = np.fmax(o.hmax - S0, S0 - o.lmin) / S0
        for tag, im in (("", "IM"), ("_r2", "IM_r2"), ("_vw", "IM_vw"), ("_stale", "im_stale")):
            q = o.absr / o[im]
            o[f"Q{tag}_raw"] = q
            o[f"Q{tag}"] = np.minimum(q, 5.0).where(q.notna())
            o[f"X{tag}"] = o[f"Q{tag}"] - 1
        o["MX"] = o.MX_move / o.IM
        q0 = ((o.s_close - o.strike).abs() / o.P).where(o.valid.fillna(False).astype(bool) & (o.D == 0))
        o["Q0_raw"], o["Q0"] = q0, np.minimum(q0, 5.0).where(q0.notna())
        o["X0"] = o.Q0 - 1
        o["sv_absr"] = (o.s_close / o.sv_S - 1).abs().where(o.sv_valid.fillna(False).astype(bool))
        qs = o.sv_absr / o.sv_IM
        o["sv_Q_raw"], o["sv_Q"] = qs, np.minimum(qs, 5.0).where(qs.notna())
        o["sv_X"] = o.sv_Q - 1
    o = o.drop(columns=["s0_out", "strike", "P", "D", "IM", "IM_r2", "IM_vw", "im_stale", "valid", "sv_valid", "sv_S",
                        "sv_IM", "anchor"])
    o["anchor"] = o.symbol.isin(O.ANCHORS)
    # ---- universe09: every E950 row, features + option facts (no outcome) ----
    ucols = [c_ for c_ in base.columns if c_ not in ("y", "y_up", "y_dn", "rank_u", "rank_d", "mv_u_atr", "mv_d_atr",
                                                     "mdec_u", "mdec_d")]
    optf = ["cand", "has_contract", "expiry", "strike", "D", "D_bucket", "s0", "valid", "optv", "reason", "sig", "IM",
            "IM_r2", "IM_vw", "valid_vw", "optn", "im_atr", "im_rel", "im_rel_n", "im_med20", "sig_prev",
            "sig_prev_src", "im_stale", "im_atr_stale", "im_rel_stale", "im_atr_t3", "atr_t3o", "px_t3",
            "n_ctrl_main", "n_ctrl_alt", "common", "tradable", "list", "earn_cal_covered", "earn_today", "earn_to_exp"]
    u = base[ucols].merge(d[d.in_E950][["session", "symbol"] + optf], on=["session", "symbol"], how="left")
    for c_ in ("cand", "has_contract", "valid", "optv", "valid_vw", "earn_cal_covered", "earn_to_exp"):
        u[c_] = u[c_].fillna(False).astype(bool)
    u["tradable"] = u.symbol.isin(trad)
    u["list"] = u.symbol.map(lists).fillna("")
    u["common"] = u.class_known & (u.kind == "STOCK")
    u["n_optv"] = u.groupby("session").optv.transform("sum")
    miss = u.earn_today.isna()
    if miss.any():                                                    # non-candidates: earn_today from the calendar
        tmp = u.loc[miss, ["session", "symbol", "split"]].assign(expiry="")
        earnings_flags(tmp, cal)
        u.loc[miss, "earn_today"] = tmp.earn_today.to_numpy()
        u.loc[miss, "earn_cal_covered"] = tmp.earn_cal_covered.to_numpy()
    u["earn_today"] = u.earn_today.astype(bool)
    d = d.drop(columns=["lnIM", "sv_lnIM"])
    return {"opt": d, "next": nx, "universe": u, "outcomes": o, "controls": ctr, "trades": t, "cal": cal,
            "sessions": have}


def write_split(out: str, stem: str, df: pd.DataFrame) -> dict:
    import hashlib
    res = {}
    for sfx, part in (("", df), ("_dev", df[df.split == "dev"]), ("_holdout", df[df.split == "holdout"])):
        p = os.path.join(out, f"{stem}{sfx}.parquet")
        part.to_parquet(p, index=False)
        res[f"{stem}{sfx}"] = {"rows": int(len(part)), "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(),
                               "bytes": os.path.getsize(p)}
    log(f"{stem}: " + json.dumps({k: v["rows"] for k, v in res.items()}))
    return res


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--run", default=os.path.abspath(os.path.join(HERE, "..")))
    a = ap.parse_args()
    F = assemble(a.out)
    files = {}
    for stem, key in (("opt09", "opt"), ("universe09", "universe"), ("outcomes09", "outcomes"),
                      ("controls09", "controls"), ("trades09", "trades")):
        if F[key] is not None:
            files.update(write_split(a.out, stem, F[key]))
    F["next"].to_parquet(os.path.join(a.out, "opt09_next.parquet"), index=False)
    cols = {k: list(F[k].columns) for k in ("opt", "universe", "outcomes", "controls", "trades") if F[k] is not None}
    json.dump({"files": files, "columns": cols, "post950_cols_of_opt09": POST950,
               "sessions_with_option_bars": len(F["sessions"])}, open(os.path.join(a.out, "asm_files.json"), "w"),
              indent=1)


if __name__ == "__main__":
    main()
