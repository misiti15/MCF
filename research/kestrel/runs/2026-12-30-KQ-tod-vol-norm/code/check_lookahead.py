#!/usr/bin/env python3
"""KQ-04 builder check: no look-ahead (PREREG section 11, checks 1-3, 5, 8).  Educational only - not financial advice.

DEV sessions only: the holdout files are never opened here.  Nothing is scored: values are only compared with
values, no statistic of any outcome is taken.  Raw packs are deleted afterwards.

  A  perturb-after   builder's own today(): every 1-minute bar with m >= m_t multiplied by 3 (volume x 7) ->
                     every feature of every close <= that decision time is bit-identical for every symbol; the
                     outcomes change.  (The first print is compared on symbols whose first bar is by 09:34;
                     later starters have no row and no reading, which is also checked.)
  B  perturb-day     two mini builds (pass1 + mid + pass2) of 31 sessions ending one session after d, one of
                     them with EVERY bar of session d changed by a time-varying factor -> for session d: shapes
                     (P1 / P3, all quantities incl. abs60 and r5), g2_*, n_own, wr20, wr_n20, liq, atr14,
                     prev_close, dv_med20, n_valid20, adj_prev_ok, elig_static are identical; today's readings
                     differ (the perturbation bites); every earlier session is identical; session d + 1 differs
                     (the test has power).
  C  recompute       3 seeded random `elig` rows of panel_dev (one in the donor / short-window weeks, one whose
                     60-session window spans the 2025-11-02 clock change, one spanning 2026-03-08): the packs of
                     the session and of its previous <= 60 K-sessions are downloaded again and every panel column,
                     plus the whole P1 / P3 shape vectors of that session and liquidity third, are recomputed
                     with SEPARATE code (pandas wide tables for the cross-sections, plain per-minute loops for
                     the row; the system's ATR transcribed in pandas).  Shapes are built from sessions strictly
                     before d only; if the builder had used anything else the vectors would not match.

Usage: check_lookahead.py --out /home/user/kq04-scratch [--seed 20261230] [--parts A,B,C]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import multiprocessing as mp
import os
import shutil
import subprocess
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_panel as bp  # noqa: E402  (asset listing, download, date asserts, constants; today() for part A only)

BUILDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_panel.py")
DEV_END = dt.date(2026, 6, 30)
QN = ["fo", "ret15", "vwapd", "brange"]


def dev_only(day: dt.date) -> None:
    bp.assert_unlocked(day)
    assert day <= DEV_END, f"{day}: holdout session refused in the check"


# =========================================================================================================== A
def part_a(out: str, assets: dict, picks: list[tuple[dt.date, int]]) -> list[dict]:
    res = []
    for day, k5 in picks:
        dev_only(day)
        mt = int(bp.MT[k5])
        raw = bp.download(assets, "1min", day, out)
        bp.PERTURB.clear()
        s0, *g0, _ = bp.load_minute_grid(raw, day)
        bp.PERTURB[day] = ("from", mt, 3.0)
        s1, *g1, _ = bp.load_minute_grid(raw, day)
        bp.PERTURB.clear()
        os.remove(raw)
        a, b = bp.today(*g0), bp.today(*g1)
        assert (s0 == s1).all()
        ks = slice(0, k5 + 1)
        # the first print of a symbol whose first bar comes after 09:34 is not a feature: such a symbol has no
        # row and no reading (checked below), so o_day is compared on the symbols that can have a row
        row_ok = a["m_first"] <= 4
        same = lambda x, y: bool(np.array_equal(x, y, equal_nan=True))
        chk = {"p0": same(a["p0"][:, ks], b["p0"][:, ks]), "n_bars_sofar": same(a["nsofar"][:, ks], b["nsofar"][:, ks]),
               "e5": same(a["e5"][:, ks], b["e5"][:, ks]), "m_first": same(a["m_first"], b["m_first"]),
               "o_day": same(a["o_day"][row_ok], b["o_day"][row_ok]), "or_rng": same(a["or_rng"], b["or_rng"]),
               "no_reading_without_open_by_0934": bool(np.isnan(a["d"]["fo"][~row_ok]).all()
                                                       and np.isnan(b["d"]["fo"][~row_ok]).all()
                                                       and not a["e5"][~row_ok].any() and not b["e5"][~row_ok].any()),
               "r5": same(a["r5"][:, :k5 + 3], b["r5"][:, :k5 + 3])}
        for q in QN:
            chk["d_" + q] = same(a["d"][q][:, ks], b["d"][q][:, ks])
            chk["q0_" + q] = same(a["q0"][q][:, ks], b["q0"][q][:, ks])
        ei = k5 // 2
        fin = np.isfinite(a["y"]["fwd60"][:, ei])
        ychg = float(np.mean(a["y"]["rng60"][fin, ei] != b["y"]["rng60"][fin, ei]))
        later = float(np.mean(a["d"]["fo"][:, k5 + 1:] != b["d"]["fo"][:, k5 + 1:])) if k5 < 62 else None
        res.append({"session": str(day), "k5": k5, "m_t": mt, "symbols": int(len(s0)), "features_identical": all(chk.values()),
                    "symbols_first_bar_after_0934": int((~row_ok).sum()),
                    "detail": chk, "share_outcome_rows_changed": round(ychg, 4),
                    "share_later_readings_changed": None if later is None else round(later, 4)})
        bp.log(f"A {day} k5={k5}: identical={all(chk.values())} outcome rows changed={ychg:.3f}")
    return res


# =========================================================================================================== B
def run(cmd: list[str]) -> None:
    r = subprocess.run([sys.executable, BUILDER] + cmd, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-4000:]


def part_b(out: str, d: dt.date, K: list[dt.date], cuts: list[float]) -> dict:
    i = K.index(d)
    win = K[i - 29:i + 2]                                    # 29 sessions before d, d, d + 1
    for x in win:
        dev_only(x)
    dirs = {}
    for tag, pert in (("A", ""), ("B", f"{d}:ramp:0.3")):
        o = os.path.join(out, "chk", tag)
        shutil.rmtree(o, ignore_errors=True)
        os.makedirs(o)
        base = ["--out", o, "--from", str(win[0]), "--to", str(win[-1])]
        run(["pass1", "--assets-from", out, "--workers", "4"] + base + (["--perturb", pert] if pert else []))
        run(["mid", "--cuts", f"{cuts[0]!r},{cuts[1]!r}"] + base)
        run(["pass2", "--workers", "3"] + base + (["--perturb", pert] if pert else []))
        dirs[tag] = o
    ld = lambda o, f: pd.read_parquet(os.path.join(o, f))
    res = {"session": str(d), "window": [str(win[0]), str(win[-1])], "n_sessions": len(win)}
    # ---- eligibility inputs of d (symx)
    sa, sb = (ld(dirs[t], f"symx/{d}.parquet").set_index("symbol") for t in "AB")
    cols = ["n_daily", "prev_close", "atr14", "dv_med20", "n_valid20", "adj_prev_ok", "elig_static", "shape_static", "liq"]
    res["symx_trailing_identical"] = bool(sa[cols].equals(sb[cols]))
    res["symx_today_changed_share"] = round(float((sa["or_rng"] != sb["or_rng"]).mean()), 4)
    # ---- shapes
    ha, hb = (ld(dirs[t], "shapes_dev.parquet") for t in "AB")
    for name, sel in (("d", lambda h: h[h["session"] == d]), ("before_d", lambda h: h[h["session"] < d]),
                      ("d_plus_1", lambda h: h[h["session"] > d])):
        xa, xb = sel(ha).reset_index(drop=True), sel(hb).reset_index(drop=True)
        res[f"shapes_{name}_rows"] = len(xa)
        res[f"shapes_{name}_identical"] = bool(xa.equals(xb))
    # ---- panel rows
    pa_, pb_ = (ld(dirs[t], "panel_dev.parquet") for t in "AB")
    for p in (pa_, pb_):
        p["symbol"] = p["symbol"].astype(str)
    ea, eb = pa_[pa_["session"] < d].reset_index(drop=True), pb_[pb_["session"] < d].reset_index(drop=True)
    res["panel_before_d_rows"] = len(ea)
    res["panel_before_d_identical"] = bool(ea.equals(eb))
    m = pa_[pa_["session"] == d].merge(pb_[pb_["session"] == d], on=["symbol", "k5"], suffixes=("_a", "_b"))
    res["panel_d_rows_a"] = int((pa_["session"] == d).sum())
    res["panel_d_rows_common"] = len(m)
    tr = ["g2_fo", "g2_ret15", "g2_vwapd", "g2_brange", "n_own", "wr20", "wr_n20", "liq", "atr14", "dv_med20"]
    res["trailing_cols_identical"] = {c: bool(np.array_equal(m[c + "_a"].to_numpy(), m[c + "_b"].to_numpy(), equal_nan=True))
                                      for c in tr}
    res["today_cols_changed_share"] = {c: round(float((m[c + "_a"] != m[c + "_b"]).mean()), 4)
                                       for c in ("q1_ret15", "q1_brange", "q1_vwapd", "rng60_r")}
    n1a, n1b = pa_[pa_["session"] > d], pb_[pb_["session"] > d]
    m1 = n1a.merge(n1b, on=["symbol", "k5"], suffixes=("_a", "_b"))
    res["d_plus_1_g2_changed_share"] = round(float((m1["g2_ret15_a"] != m1["g2_ret15_b"]).mean()), 4)
    res["d_plus_1_wr20_changed_share"] = round(float((m1["wr20_a"] != m1["wr20_b"]).mean()), 4)
    res["pass"] = bool(res["symx_trailing_identical"] and res["shapes_d_identical"] and res["shapes_before_d_identical"]
                       and res["panel_before_d_identical"] and all(res["trailing_cols_identical"].values())
                       and not res["shapes_d_plus_1_identical"] and res["today_cols_changed_share"]["q1_ret15"] > 0.5
                       and res["panel_d_rows_common"] > 0.5 * res["panel_d_rows_a"])
    shutil.rmtree(os.path.join(out, "chk"), ignore_errors=True)
    bp.log(f"B {d}: pass={res['pass']}")
    return res


# =========================================================================================================== C
def ref_daily(out: str, assets: dict, day: dt.date) -> pd.DataFrame:
    """Daily features with pandas (ATR = the system's rolling code); own pack, or the donor before 2025-05-20."""
    src = day if day >= bp.DAILY_OWN_FROM else bp.DAILY_OWN_FROM
    path = bp.download(assets, "1day", src, out, os.path.join(out, "raw", f"chk-{os.getpid()}-1day-{src}.parquet"))
    assert bp.footer_min_date(path) >= bp.FOOTER_MIN
    d = pd.read_parquet(path)
    os.remove(path)
    d["date"] = d["ts"].dt.tz_convert("America/New_York").dt.date
    assert d["date"].min() > bp.LOCK_HI
    d = d[(d["date"] < day) & (d["date"] >= bp.FIRST_DAY)].copy()
    d["symbol"] = d["symbol"].astype(str)
    d = d.sort_values(["symbol", "date"]).drop_duplicates(["symbol", "date"], keep="last")
    d = d.groupby("symbol", sort=False).tail(30)
    g = d.groupby("symbol", sort=False)
    pc = g["close"].shift()
    d["tr"] = pd.concat([d["high"] - d["low"], (d["high"] - pc).abs(), (d["low"] - pc).abs()], axis=1).max(axis=1)
    d["dv"] = d["close"] * d["volume"]
    g = d.groupby("symbol", sort=False)
    o = pd.DataFrame({"n_daily": g.size(), "prev_close": g["close"].last(),
                      "atr14": g["tr"].apply(lambda s: s.rolling(14, min_periods=14).mean().iloc[-1]),
                      "dv_med20": g["dv"].apply(lambda s: s.tail(20).median())})
    return o


def ref_session(args) -> dict:
    """Separate code path (pandas wide tables).  Cross-sections of one session + the facts of the target symbol."""
    day, target, out, assets, cuts, is_target_day = args
    dev_only(day)
    path = bp.download(assets, "1min", day, out, os.path.join(out, "raw", f"chk-{os.getpid()}-1min-{day}.parquet"))
    b = pd.read_parquet(path)
    os.remove(path)
    et = b["ts"].dt.tz_convert("America/New_York")
    assert (et.dt.date == day).all()
    b["m"] = (et.dt.hour * 60 + et.dt.minute - 570).to_numpy()
    b["symbol"] = b["symbol"].astype(str)
    b = b[(b["m"] >= 0) & (b["m"] < 390)].drop_duplicates(["symbol", "m"], keep="last")
    b = b[b["low"] > 0]
    spy = b[b["symbol"] == "SPY"]["m"]
    late = b[b["m"] >= 330]["symbol"].nunique()
    full = len(spy) >= 385 and spy.min() == 0 and spy.max() >= 388 and late >= 2000
    W = {k: b.pivot(index="symbol", columns="m", values=k).reindex(columns=range(390)) for k in
         ("open", "high", "low", "close", "volume")}
    has = W["close"].notna()
    m_first = has.to_numpy().argmax(axis=1)
    first_open = pd.Series(W["open"].to_numpy()[np.arange(len(has)), m_first], index=has.index)
    prevc = W["close"].ffill(axis=1).shift(1, axis=1)
    flat = prevc.apply(lambda c: c.fillna(first_open))
    F = {k: W[k].where(has, flat) for k in ("high", "low", "close")}
    grp = np.arange(390) // 5
    H5 = F["high"].T.groupby(grp).max().T
    L5 = F["low"].T.groupby(grp).min().T
    C5 = F["close"].iloc[:, 4::5].copy()
    C5.columns = range(78)
    V5 = W["volume"].fillna(0.0).T.groupby(grp).sum().T
    cpv = ((H5 + L5 + C5) / 3.0 * V5).cumsum(axis=1)
    cv = V5.cumsum(axis=1)
    VW = cpv / cv.where(cv > 0)
    dl = ref_daily(out, assets, day).reindex(has.index)
    n_daily = dl["n_daily"].fillna(0)
    atr = dl["atr14"].where(n_daily >= 15)
    okopen = pd.Series(m_first <= 4, index=has.index)
    apc = dl["atr14"] / dl["prev_close"]
    shape_static = (n_daily >= 15) & (dl["prev_close"] >= 2.0) & (dl["dv_med20"] >= 5e6) & (apc >= 0.01)
    liq = pd.Series(np.where(dl["dv_med20"].notna(), (dl["dv_med20"] >= cuts[0]).astype(int) + (dl["dv_med20"] >= cuts[1]), -1),
                    index=has.index)
    n_bars = has.sum(axis=1)
    valid = okopen & (n_bars >= 195)
    o_day = first_open
    gapbad = (np.log(o_day / dl["prev_close"]).abs() > np.log(1.5)).fillna(False)
    csum = has.cumsum(axis=1)
    A = {q: {} for q in QN + ["abs60", "r5"]}
    E5 = {}
    for k5 in range(63):
        mt, j = 20 + 5 * k5, k5 + 3
        p0 = W["close"].iloc[:, mt - 5:mt].ffill(axis=1).iloc[:, -1]
        E5[k5] = okopen & p0.notna() & (p0 >= 2.0) & (csum.iloc[:, mt - 1] >= 0.5 * mt)
        A["fo"][k5] = (C5[j] - o_day).abs() / atr
        A["ret15"][k5] = (C5[j] - C5[j - 3]).abs() / atr
        A["vwapd"][k5] = (C5[j] - VW[j]).abs() / atr
        A["brange"][k5] = (H5[j] - L5[j]) / atr
        A["r5"][k5] = (C5[j] - C5[j - 1]).abs() / atr
        if k5 % 2 == 0 and k5 <= 60:
            p1 = W["open"].iloc[:, mt:mt + 5].bfill(axis=1).iloc[:, 0]
            cl = W["close"].iloc[:, :mt + 60].ffill(axis=1).iloc[:, -1]
            A["abs60"][k5] = ((cl - p1) / (0.25 * atr)).clip(-20, 20).abs()
    for k5 in (-2, -1):
        A["r5"][k5] = (C5[k5 + 3] - C5[k5 + 2]).abs() / atr
        E5[k5] = E5[0]
    for q in A:
        for k5 in A[q]:
            A[q][k5] = A[q][k5].where(okopen)
    xs = {}
    for g in range(3):
        rows = shape_static & (liq == g)
        for q in A:
            for k5, a in A[q].items():
                v = a[rows & E5[k5]]
                xs[(q, g, k5)] = (float(v.mean()), float(v.median()))
    t = {"day": day, "full": bool(full), "xs": xs, "traded": target in has.index}
    if t["traded"]:
        S = target
        t.update(valid=bool(valid[S]), atr_def=bool(pd.notna(atr[S])), liq=int(liq[S]), gapbad=bool(gapbad[S]),
                 n_daily=int(n_daily[S]), prev_close=float(dl["prev_close"][S]), atr14=float(dl["atr14"][S]),
                 dv_med20=float(dl["dv_med20"][S]), o_day=float(o_day[S]),
                 a={q: {k5: float(A[q][k5][S]) for k5 in A[q]} for q in QN},
                 static=bool((n_daily[S] >= 21) and dl["prev_close"][S] >= 2.0 and dl["dv_med20"][S] >= 5e6 and apc[S] >= 0.01))
        hi = W["high"].loc[S].to_numpy()
        lo = W["low"].loc[S].to_numpy()
        rr = {}
        for k5 in range(0, 61, 2):
            mt = 20 + 5 * k5
            w = ~np.isnan(hi[mt:mt + 60])
            rng = (np.nanmax(hi[mt:mt + 60]) - np.nanmin(lo[mt:mt + 60])) if w.any() else 0.0
            rr[k5] = max(rng, 0.01) / (0.25 * float(atr[S])) if pd.notna(atr[S]) else np.nan
        t["rng60_r"] = rr
        if is_target_day:
            t["bars"] = b[b["symbol"] == S][["m", "open", "high", "low", "close", "volume"]].sort_values("m").to_dict("records")
    return t


def ref_row(bars: list[dict], k5: int, atr: float) -> dict:
    """The target row from the stock's own bar list with plain loops.  Features use ONLY bars with m <= m_t - 1
    (the list is cut before any arithmetic); outcomes use ONLY bars with m >= m_t."""
    mt = 20 + 5 * k5
    past = {int(r["m"]): r for r in bars if r["m"] <= mt - 1}
    fut = {int(r["m"]): r for r in bars if r["m"] >= mt}
    first = min(past)
    o_day = past[first]["open"]
    fo, prev = [], None
    for m in range(mt):                                       # filled minute grid
        if m in past:
            r = past[m]
            fo.append((r["high"], r["low"], r["close"], r["volume"]))
            prev = r["close"]
        elif prev is None:
            fo.append((o_day, o_day, o_day, 0.0))
        else:
            fo.append((prev, prev, prev, 0.0))
    H5, L5, C5, V5 = [], [], [], []
    for j in range(mt // 5):
        seg = fo[5 * j:5 * j + 5]
        H5.append(max(x[0] for x in seg)); L5.append(min(x[1] for x in seg)); C5.append(seg[-1][2])
        V5.append(sum(x[3] for x in seg))
    j = k5 + 3
    pv = sum((H5[i] + L5[i] + C5[i]) / 3.0 * V5[i] for i in range(j + 1))
    vv = sum(V5[: j + 1])
    vw = pv / vv
    lastm = max(past)
    p0 = past[lastm]["close"] if lastm >= mt - 5 else float("nan")
    u = 0.25 * atr
    orr = max(max(r["high"] for m, r in past.items() if m < 20) - min(r["low"] for m, r in past.items() if m < 20), 0.01)
    o = {"p0": p0, "n_bars_sofar": len(past), "atr_pct": atr / p0,
         "q0_fo": C5[j] / o_day - 1, "q0_ret15": C5[j] / C5[j - 3] - 1, "q0_vwapd": (C5[j] - vw) / vw,
         "q0_brange": (H5[j] - L5[j]) / C5[j], "q1_fo": (C5[j] - o_day) / atr, "q1_ret15": (C5[j] - C5[j - 3]) / atr,
         "q1_vwapd": (C5[j] - vw) / atr, "q1_brange": (H5[j] - L5[j]) / atr, "or20_r": orr / u,
         "cost_stop_r": (0.0001 * p0 + max(0.02, 0.0004 * p0)) / u, "cost_mkt_r": (0.0001 * p0 + max(0.01, 0.0001 * p0)) / u}
    clip = lambda x: max(-20.0, min(20.0, x))
    f1 = [m for m in sorted(fut) if m <= mt + 4]
    if f1:
        p1 = fut[f1[0]]["open"]
        o["p1"] = p1
        for name, h in (("fwd30_r", 30), ("fwd60_r", 60)):
            o[name] = clip((fut[max(m for m in fut if m <= mt + h - 1)]["close"] - p1) / u)
    else:
        o["p1"] = o["fwd30_r"] = o["fwd60_r"] = float("nan")
    f2 = [m for m in sorted(fut) if mt + 1 <= m <= mt + 5]
    o["fwd60s_r"] = clip((fut[max(m for m in fut if m <= mt + 60)]["close"] - fut[f2[0]]["open"]) / u) if f2 else float("nan")
    win = [r for m, r in fut.items() if m <= mt + 59]
    rng = (max(r["high"] for r in win) - min(r["low"] for r in win)) if win else 0.0
    o["rng60_r"] = max(rng, 0.01) / u
    o["n_bars_60"] = len(win)
    o["y_floor"] = int(rng < 0.01)
    return o


def part_c(out: str, assets: dict, K: list[dt.date], cuts: list[float], row: pd.Series, pool) -> dict:
    S, d, k5 = str(row["symbol"]), row["session"], int(row["k5"])
    dev_only(d)
    i = K.index(d)
    prev = K[max(0, i - 60):i]                                # K-sessions STRICTLY before d
    assert all(x < d for x in prev)
    jobs = [(x, S, out, assets, cuts, False) for x in prev] + [(d, S, out, assets, cuts, True)]
    rs = {r["day"]: r for r in pool.imap_unordered(ref_session, jobs)}
    assert all(rs[x]["full"] for x in prev + [d]), "a session of the builder's calendar K is not FULL in the check"
    T = rs[d]
    liq = T["liq"]
    exp = ref_row(T["bars"], k5, T["atr14"])
    exp.update(atr14=T["atr14"], dv_med20=T["dv_med20"], liq=liq, elig=1, m_t=20 + 5 * k5)
    hhmm = (9 * 60 + 30 + 20 + 5 * k5)
    exp["bucket"] = 1 + sum(hhmm >= x for x in (10 * 60 + 30, 11 * 60 + 30, 12 * 60 + 30, 13 * 60 + 30, 14 * 60 + 30))
    # ---- eligibility (E6, E7)
    n_valid20 = sum(1 for x in prev[-20:] if rs[x]["traded"] and rs[x]["valid"])
    gap_prev = any(rs[x]["traded"] and rs[x]["gapbad"] for x in prev[-14:])
    elig = T["static"] and n_valid20 >= 15 and not gap_prev and not T["gapbad"]
    # ---- shapes P1 / P3 (sessions before d only)
    usable = [x for x in prev if np.isfinite(rs[x]["xs"][("fo", liq, 0)][0])]
    shp, cmp_shape = {}, {}
    for q in QN + ["abs60", "r5"]:
        ks = sorted(k for (qq, g, k) in T["xs"] if qq == q and g == liq)
        m1 = np.array([np.mean([rs[x]["xs"][(q, liq, k)][0] for x in usable]) for k in ks])
        m3 = np.array([np.median([rs[x]["xs"][(q, liq, k)][1] for x in usable]) for k in ks])
        nrm = [n for n, k in enumerate(ks) if k >= 0]
        shp[q] = (dict(zip(ks, m1 / m1[nrm].mean())), dict(zip(ks, m3 / m3[nrm].mean())))
    sh = pd.read_parquet(os.path.join(out, "shapes_dev.parquet"), filters=[("session", "=", d), ("liq", "=", liq)])
    worst_shape, n_cmp = 0.0, 0
    for r in sh.itertuples():
        e1, e3 = shp[r.q][0][int(r.k5)], shp[r.q][1][int(r.k5)]
        worst_shape = max(worst_shape, abs(r.shape_p1 / e1 - 1), abs(r.shape_p3 / e3 - 1))
        n_cmp += 2
        assert r.n_sessions == len(usable), (r.n_sessions, len(usable))
    assert len(sh) == 4 * 63 + 31 + 65, len(sh)
    # ---- P2 (own, capped, shrunk)
    own_s = [x for x in prev if rs[x]["traded"] and rs[x]["valid"] and rs[x]["atr_def"] and rs[x]["liq"] >= 0
             and np.isfinite(rs[x]["xs"][("fo", rs[x]["liq"], 0)][0])]
    n = len(own_s)
    exp["n_own"] = n
    for q in QN:
        if n >= 20:
            own = np.array([np.nanmean([min(rs[x]["a"][q][k], 5.0 * rs[x]["xs"][(q, rs[x]["liq"], k)][0])
                                        if np.isfinite(rs[x]["a"][q][k]) else np.nan for x in own_s]) for k in range(63)])
            osh = own / np.nanmean(own)
            exp["g2_" + q] = n / (n + 60.0) * osh[k5] + 60.0 / (n + 60.0) * shp[q][0][k5]
        else:
            exp["g2_" + q] = shp[q][0][k5]
    # ---- wr20
    w = [rs[x]["rng60_r"][k5] for x in prev[-20:] if rs[x]["traded"] and rs[x]["valid"] and rs[x]["atr_def"]
         and np.isfinite(rs[x]["rng60_r"][k5])]
    exp["wr_n20"] = len(w)
    exp["wr20"] = float(np.mean(w)) if len(w) >= 15 else float("nan")
    worst, wcol, n_cols = 0.0, "", 0
    detail = {}
    for c, e in exp.items():
        got = float(row[c])
        if np.isnan(e) and np.isnan(got):
            diff = 0.0
        else:
            diff = abs(got - e) / max(abs(e), 1e-9) if e != 0 else abs(got)
        detail[c] = [got, float(e), diff]
        n_cols += 1
        if not diff <= worst:
            worst, wcol = diff, c
    res = {"row": f"{S} {d} k5={k5} ({20 + 5 * k5} min)", "prev_sessions_used": len(prev), "shape_sessions": len(usable),
           "n_own": n, "elig_recomputed": bool(elig), "columns_compared": n_cols, "max_rel_diff": worst,
           "max_rel_diff_col": wcol, "shape_values_compared": n_cmp, "shape_max_rel_diff": worst_shape,
           "pass": bool(elig and worst < 1e-4 and worst_shape < 1e-4), "detail": detail}
    bp.log(f"C {res['row']}: cols {n_cols} max rel diff {worst:.2e} ({wcol}); shapes {n_cmp} values max {worst_shape:.2e}; "
           f"elig {elig}; pass={res['pass']}")
    return res


def pick_rows(out: str, rng: np.random.Generator) -> list[pd.Series]:
    rows = []
    for lo, hi in (("2025-04-22", "2025-06-30"), ("2025-11-03", "2025-12-31"), ("2026-03-09", "2026-04-30")):
        ym = sorted({f"{d:%Y-%m}" for d in pd.date_range(lo, hi)})
        p = pd.concat([pd.read_parquet(os.path.join(out, "panel_dev.parquet", f"part-{m}.parquet")) for m in ym])
        p = p[(p["session"] >= dt.date.fromisoformat(lo)) & (p["session"] <= dt.date.fromisoformat(hi))
              & (p["elig"] == 1) & (p["purge"] == 0)]
        assert p["session"].max() <= DEV_END
        rows.append(p.iloc[int(rng.integers(len(p)))])
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=20261230)
    ap.add_argument("--parts", default="A,B,C")
    a = ap.parse_args()
    out = a.out
    assets = bp.list_assets(out)
    mid = json.load(open(os.path.join(out, "meta", "mid.json")))
    K = [dt.date.fromisoformat(x) for x in mid["K"]]
    cuts = mid["cuts"]
    rng = np.random.default_rng(a.seed)
    devK = [d for d in K if dt.date(2025, 6, 1) <= d <= DEV_END]
    path = os.path.join(out, "meta", "lookahead_check.json")
    res = json.load(open(path)) if os.path.exists(path) else {}
    res["seed"] = a.seed
    if "A" in a.parts:
        picks = [(devK[int(rng.integers(len(devK)))], int(rng.integers(0, 61))) for _ in range(3)]
        res["A_perturb_after_decision"] = part_a(out, assets, picks)
    if "B" in a.parts:
        res["B_perturb_whole_session"] = part_b(out, devK[int(rng.integers(40, len(devK) - 2))], K, cuts)
    if "C" in a.parts:
        rows = pick_rows(out, rng)
        with mp.Pool(4) as pool:
            res["C_independent_recompute"] = [part_c(out, assets, K, cuts, r, pool) for r in rows]
    ok = []
    if "A_perturb_after_decision" in res:
        ok.append(all(x["features_identical"] and x["share_outcome_rows_changed"] > 0.9 for x in res["A_perturb_after_decision"]))
    if "B_perturb_whole_session" in res:
        ok.append(res["B_perturb_whole_session"]["pass"])
    if "C_independent_recompute" in res:
        ok.append(all(x["pass"] for x in res["C_independent_recompute"]))
    res["pass_all"] = bool(all(ok)) and len(ok) == 3
    json.dump(res, open(path, "w"), indent=1, default=str)
    bp.log(f"lookahead check: pass_all={res['pass_all']}")
    sys.exit(0 if res["pass_all"] else 1)


if __name__ == "__main__":
    main()
