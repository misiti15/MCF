#!/usr/bin/env python3
"""KQ-08 panel builder (PREREG.md sections 2-4, 8).  Educational only - not financial advice.

Research only.  Reads public 1-minute / daily bar packs (GitHub release assets, no Alpaca call) and writes ONLY
to the scratch directory given by --out.  NOTHING IS SCORED: no statistic that joins a feature to an outcome is
computed anywhere in this file.

Stages (run in this order):
  list     release asset list -> <out>/meta/assets.json            (KQ-04 helper, imported)
  reduce   parallel, one session per task: 1min pack + the 1day pack it may use -> <out>/s5/<day>.npz
           (filled 5-minute bars, decision-time readings, outcome prints, daily facts); raw packs deleted.
  build    ONE process, sessions in date order, every trailing quantity from sessions strictly before the one
           in hand -> panel_dev.parquet, panel_hold_x.parquet, locked/panel_hold_y.parquet, sessions.csv
  final    planted controls (DEV only), counts, missingness, ties, hashes -> build/*.json

LOCKED BLOCK 2024-11-01..2025-02-28 is never downloaded or read (KQ-04 `assert_unlocked`, footer check, donor
rule for 1day packs before 2025-05-20).  LAST_DAY = 2026-12-23 asserted on every load.
"""
from __future__ import annotations

import argparse
import ast
import copy
import datetime as dt
import hashlib
import importlib.util
import json
import multiprocessing as mp
import os
import sys
import time
import warnings

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.dirname(os.path.dirname(HERE))
KQ04 = os.path.join(RUNS, "2026-12-30-KQ-tod-vol-norm", "code", "build_panel.py")
_spec = importlib.util.spec_from_file_location("kq04_build_panel", KQ04)
kq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kq)          # helpers only: list_assets, pack_days, download, get_daily, minute grid

LAST_DAY = dt.date(2026, 12, 23)
assert kq.LAST_DAY == LAST_DAY and kq.FIRST_DAY == dt.date(2025, 3, 3)
T5 = np.array([20, 60, 120, 210, 300])            # decision minutes m_t (09:50, 10:30, 11:30, 13:00, 14:30)
JB5 = T5 // 5 - 1                                 # index of the decision 5-minute bar (ends at m_t - 1)
NT = len(T5)
NB = 78
TAIL = 60
TICK = 0.01
R_CAP = 20.0
BASIS_LN = float(np.log(1.05))                    # carried 15:59 close vs the daily prior close: > 5% = basis break
BLOCK_DATES = [("WARM", dt.date(2025, 3, 3), dt.date(2025, 4, 21)),
               ("DEVFIT", dt.date(2025, 4, 22), dt.date(2025, 12, 31)),
               ("PURGE1", dt.date(2026, 1, 1), dt.date(2026, 1, 8)),
               ("DEVVAL", dt.date(2026, 1, 9), dt.date(2026, 6, 30)),
               ("PURGE2", dt.date(2026, 7, 1), dt.date(2026, 7, 8)),
               ("HOLD", dt.date(2026, 7, 9), dt.date(2026, 12, 23))]
SCORED = ("DEVFIT", "DEVVAL", "HOLD")

A_CONT = ["fromOpen", "vwapDistPct", "gap", "volumeRatio", "volumeSurge", "rsi", "rsi5", "rsiSlope", "momentum",
          "sma20_dist_pct", "sma50_dist_pct", "sma20_slope_pct", "macdPct", "emaDiff", "buyPressure", "flow3",
          "flow9prev", "flowFlip", "dist_pdh_atr", "dist_pdl_atr", "dist_hod_atr", "dist_lod_atr", "dayRangePos",
          "dist_round_atr", "upper_wick", "lower_wick", "pricePosition", "atrPct", "heat"]
A_FLAG = ["vwapReclaim", "bear_div", "bull_div"]
B_FACT = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap_abs", "or20", "rvol20", "fo20"]
C_FACT = ["wr_mean20", "rv_today", "rv_d", "rng_sofar", "rvol_sofar", "ret15", "zero1_so", "lprice"]
FEATS = A_CONT + A_FLAG + B_FACT + C_FACT
assert len(A_CONT) == 29 and len(FEATS) == 49 and len(set(FEATS)) == 49
NEG = ["neg_shuf", "neg_noise"]
KEYS = ["rid", "symbol", "session", "k_idx", "ti", "m_t", "cell", "block", "dblock", "dpurge", "tier", "n_cell"]
AUX = ["p0", "atr14", "prev_close", "dv_med20", "beta", "beta_fit", "or20_3", "liq_rank", "ssr", "prev_short",
       "basis_break", "n_bars_sofar", "atr_d5"]
X_COLS = KEYS + AUX + FEATS + NEG
Y_COLS = ["p1", "m1", "r_raw_bp", "r_adj_bp", "r_spy_bp", "r_raw_R", "r_adj_R", "y", "abs_y", "side", "size3",
          "rng60_bp", "rng60_R", "n_bars_60", "fut30", "cost_lr8_r", "cost_strict_r", "cost_quote_r", "one_r_bp"]
I8 = {"ti", "dpurge", "or20_3", "ssr", "prev_short", "basis_break", "side", "size3", "beta_fit", "vwapReclaim",
      "bear_div", "bull_div"}
I16 = {"k_idx", "m_t", "n_cell", "n_bars_sofar", "n_bars_60", "m1"}
I32 = {"cell"}
DICT = {"symbol", "block", "dblock", "tier"}


def log(msg: str) -> None:
    print(f"[{dt.datetime.now():%H:%M:%S}] {msg}", flush=True)


def block_of(day: dt.date) -> str:
    for name, lo, hi in BLOCK_DATES:
        if lo <= day <= hi:
            return name
    return "NONE"


# ----------------------------------------------------------------------------------------------------------
# stage reduce: one session -> s5/<day>.npz
# ----------------------------------------------------------------------------------------------------------
DAILY2 = ["symbol", "n_daily", "prev_close", "atr14", "dv_med20", "adv20", "tr_prev", "tr5_prev", "dv_prev",
          "low_prev", "close_prev2", "prev_gap_days"]


def daily_features2(path: str, day: dt.date) -> pd.DataFrame:
    """Per symbol from daily bars with FIRST_DAY <= ET date < day (the session's own bar is EXCLUDED); the last
    30 such bars.  Replaces kq04.daily_features inside kq04.get_daily (same guards, more columns)."""
    d = pd.read_parquet(path)
    d["date"] = d["ts"].dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    assert d["date"].min().date() >= kq.FOOTER_MIN, "daily rows before 2025-03-01 present: refused"
    assert d["date"].min().date() > kq.LOCK_HI
    d = d[(d["date"] < pd.Timestamp(day)) & (d["date"] >= pd.Timestamp(kq.FIRST_DAY))]
    if not len(d):
        return pd.DataFrame(columns=DAILY2)
    assert d["date"].max().date() < day and d["date"].min().date() > kq.LOCK_HI
    d["symbol"] = d["symbol"].astype(str)
    d = d.sort_values(["symbol", "date"]).drop_duplicates(["symbol", "date"], keep="last")
    sym = d["symbol"].to_numpy()
    h, l, c = (d[k].to_numpy(float) for k in ("high", "low", "close"))
    v = d["volume"].to_numpy(float)
    dd = d["date"].to_numpy().astype("datetime64[D]")
    cut = np.flatnonzero(sym[1:] != sym[:-1]) + 1
    rows = []
    for a, b in zip(np.concatenate([[0], cut]), np.concatenate([cut, [len(sym)]])):
        a = max(a, b - 30)
        hh, ll, cc, vv = h[a:b].copy(), l[a:b], c[a:b], v[a:b]
        n = b - a
        tr = hh - ll
        if n > 1:
            tr[1:] = np.maximum(tr[1:], np.maximum(np.abs(hh[1:] - cc[:-1]), np.abs(ll[1:] - cc[:-1])))
        dv = cc * vv
        rows.append((sym[a], n, cc[-1], kq.atr14_np(h[a:b].copy(), ll, cc), float(np.median(dv[-20:])),
                     float(np.mean(dv[-20:])) if n >= 20 else np.nan, float(tr[-1]),
                     float(np.mean(tr[-5:])) if n >= 5 else np.nan, float(dv[-1]), float(ll[-1]),
                     float(cc[-2]) if n >= 2 else np.nan,
                     int((np.datetime64(day) - dd[b - 1]).astype(int))))
    return pd.DataFrame(rows, columns=DAILY2)


kq.daily_features = daily_features2      # kq.get_daily now returns the wider table (same download / footer rules)


def reduce_arrays(syms, O, H, L, C, V) -> dict:
    """Everything stage `build` needs from one session's 1-minute grid.  Per decision minute m_t: a READING uses
    bars with m <= m_t - 1 only; an OUTCOME uses bars with m >= m_t only."""
    n = C.shape[0]
    rows = np.arange(n)
    pres, last, m_first, Of, Hf, Lf, Cf = kq.filled_grid(O, H, L, C)
    Vf = np.where(pres, V, 0.0)
    cnt = pres.sum(axis=0)
    thr = 0.25 * np.median(cnt[cnt > 0])
    m_end = int(np.flatnonzero(cnt >= thr)[-1])
    n5v = (m_end + 1) // 5                                    # complete 5-minute bars of this session
    r = {"syms": np.asarray(syms).astype(str), "n5v": np.int64(n5v),
         "O5": Of[:, 0::5].astype(np.float32), "H5": Hf.reshape(n, NB, 5).max(axis=2).astype(np.float32),
         "L5": Lf.reshape(n, NB, 5).min(axis=2).astype(np.float32), "C5": Cf[:, 4::5].astype(np.float32),
         "V5": Vf.reshape(n, NB, 5).sum(axis=2).astype(np.float32),
         "n_bars": pres.sum(axis=1).astype(np.int16), "m_first": m_first.astype(np.int16),
         "o_day": np.where(m_first < 390, O[rows, np.minimum(m_first, 389)], np.nan)}
    ho, lo_, no = kq.window_range(pres, H, L, 0, 19)
    r["or_rng"] = np.where(no > 0, np.maximum(ho - lo_, TICK), np.nan)
    zero1 = (Hf == Lf)
    nxt = np.minimum.accumulate(np.where(pres, np.arange(390)[None, :], 10 ** 6)[:, ::-1], axis=1)[:, ::-1]
    f8 = lambda: np.full((n, NT), np.nan)
    p0, zs, cvol, lowsf = f8(), f8(), f8(), f8()
    p1, pe, c30, hi60, lo60 = f8(), f8(), f8(), f8(), f8()
    nsofar = np.zeros((n, NT), np.int16)
    nb60 = np.zeros((n, NT), np.int16)
    m1 = np.full((n, NT), -1, np.int16)
    for i, mt in enumerate(T5):
        mt = int(mt)
        ml = last[:, mt - 1]
        p0[:, i] = np.where(ml >= mt - 5, C[rows, np.maximum(ml, 0)], np.nan)
        nsofar[:, i] = pres[:, :mt].sum(axis=1)
        zs[:, i] = zero1[:, :mt].mean(axis=1)
        cvol[:, i] = Vf[:, :mt].sum(axis=1)
        _, lo_s, nb_s = kq.window_range(pres, H, L, 0, mt - 1)
        lowsf[:, i] = lo_s
        # ---- outcome prints: ACTUAL bars with m >= m_t only
        a = nxt[:, mt]
        has = a <= mt + 4
        p1[:, i] = np.where(has, O[rows, np.minimum(a, 389)], np.nan)
        m1[:, i] = np.where(has, a, -1)
        pe[:, i] = np.where(has, C[rows, np.maximum(last[:, mt + 59], 0)], np.nan)
        e30 = last[:, mt + 29]
        c30[:, i] = np.where(has, C[rows, np.maximum(e30, 0)], np.nan)
        hi, lo, nb = kq.window_range(pres, H, L, mt, mt + 59)
        hi60[:, i], lo60[:, i], nb60[:, i] = hi, lo, nb
    r.update(p0=p0, nsofar=nsofar, zero1=zs, cumvol=cvol, lowsf=lowsf, p1=p1, m1=m1, pe=pe, c30=c30, hi60=hi60,
             lo60=lo60, nb60=nb60)
    sp = np.flatnonzero(r["syms"] == "SPY")
    if len(sp):
        b = np.flatnonzero(pres[sp[0]])
        spy = (int(len(b)), int(b[0]), int(b[-1]))
    else:
        spy = (0, -1, -1)
    n_late = int(pres[:, 330:].any(axis=1).sum())
    full = spy[0] >= 385 and spy[1] == 0 and spy[2] >= 388 and n_late >= 2000
    r["_meta"] = {"full": bool(full), "spy_bars": spy[0], "spy_first": spy[1], "spy_last": spy[2],
                  "n_late330": n_late, "n_symbols": int(n), "m_end": m_end, "n5v": int(n5v)}
    return r


_G: dict = {}


def _init(out, assets, days_all):
    _G.update(out=out, assets=assets, days_all=days_all)


def save_npz(path: str, r: dict, daily: pd.DataFrame, meta: dict) -> None:
    d = pd.DataFrame({"symbol": r["syms"]}).merge(daily, on="symbol", how="left")
    arrs = {k: v for k, v in r.items() if k != "_meta"}
    for c in DAILY2[1:]:
        arrs["d_" + c] = pd.to_numeric(d[c]).to_numpy(float)
    arrs["meta"] = np.array(json.dumps(meta))
    tmp = path + f".{os.getpid()}.tmp.npz"
    np.savez_compressed(tmp, **arrs)
    os.replace(tmp, path)


def reduce_session(day: dt.date) -> str:
    out, assets, days_all = _G["out"], _G["assets"], _G["days_all"]
    kq.assert_unlocked(day)
    path = os.path.join(out, "s5", f"{day}.npz")
    if os.path.exists(path):
        return f"{day} skip"
    t0 = time.time()
    tier, tag = kq.tier_tag(day)
    raw = kq.download(assets, "1min", day, out)
    syms, O, H, L, C, V, stats = kq.load_minute_grid(raw, day)
    os.remove(raw)
    r = reduce_arrays(syms, O, H, L, C, V)
    daily, dinfo = kq.get_daily(assets, day, out, days_all)
    meta = {"session": str(day), "tier": tier, "release_tag": tag, **r["_meta"], **stats,
            "daily_source": dinfo["daily_source"], "n_daily_symbols": int(len(daily)),
            "pack_bytes": assets[tag][f"1min-{day}.parquet"]}
    save_npz(path, r, daily, meta)
    return f"{day} {tier} full={meta['full']} syms={len(syms)} n5v={meta['n5v']} {time.time() - t0:.1f}s"


def run_reduce(out: str, workers: int) -> None:
    assets = kq.list_assets(out)
    days_all = kq.pack_days(assets)
    for sub in ("raw/donor", "s5", "meta"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    dest = os.path.join(out, "raw", "donor", f"1day-{kq.DAILY_OWN_FROM}.parquet")
    if not os.path.exists(dest):
        kq.download(assets, "1day", kq.DAILY_OWN_FROM, out, dest)
    for d in days_all:
        kq.assert_unlocked(d)
    with mp.Pool(workers, initializer=_init, initargs=(out, assets, days_all)) as pool:
        for i, msg in enumerate(pool.imap_unordered(reduce_session, days_all)):
            if i % 25 == 0:
                log(f"reduce {i + 1}/{len(days_all)} {msg}")
    log("reduce finished")


# ----------------------------------------------------------------------------------------------------------
# family A: the code-branch formulas (mcf/research/heat.py heat_frame, mcf/research/setup_lab.py extra_features,
# research/primitives/primitives/scan.py derive) written for a WIDE frame (rows = 5-minute bars, columns =
# symbols).  check_parity.py calls the original per-symbol functions on the same frames and compares.
# ----------------------------------------------------------------------------------------------------------
def family_a(o, h, l, c, v, n_today: int, pc5, pdh, pdl, atr_d) -> dict:
    """o..v: float64 arrays (T, n): the live frame = the symbol's prior <= 60 five-minute bars (NaN where none)
    followed by today's `n_today` bars.  pc5 / pdh / pdl: last close, high, low of the symbol's previous session;
    atr_d: mean of its last 14 daily true ranges (>= 10), all from 5-minute bars.  Returns {name: (n_today, n)}."""
    T, n = c.shape
    t0 = T - n_today
    D = pd.DataFrame
    c_, h_, l_, v_, o_ = D(c), D(h), D(l), D(v), D(o)
    nz = lambda x: x.where(x != 0)                             # .replace(0, nan)

    def rsi_simple(k):
        d = c_.diff()
        g = d.clip(lower=0).rolling(k).sum() / k
        ls = (-d.clip(upper=0)).rolling(k).sum() / k
        r = 100 - 100 / (1 + g / nz(ls))
        return r.where(ls != 0, 100.0)

    f = {}
    rsi = rsi_simple(14)
    f["rsi"], f["rsi5"] = rsi, rsi_simple(5)
    f["momentum"] = (c_ / c_.shift(4) - 1) * 100 * 0.6 + (c_ / c_.shift(9) - 1) * 100 * 0.4
    ema = lambda k: c_.ewm(span=k, adjust=False).mean()
    e9, e21 = ema(9), ema(21)
    f["emaDiff"] = (e9 - e21) / e21 * 100
    f["macdPct"] = (ema(12) - ema(26)) / c_ * 100
    f["volumeRatio"] = v_ / nz(v_.rolling(20).mean())
    f["volumeSurge"] = v_.rolling(5).mean() / nz(v_.shift(5).rolling(15).mean())
    hi20, lo20 = h_.rolling(20).max(), l_.rolling(20).min()
    f["pricePosition"] = ((c_ - lo20) / nz(hi20 - lo20)).fillna(0.5)
    ct, ht, lt, vt, ot = c[t0:], h[t0:], l[t0:], v[t0:], o[t0:]
    cv = np.cumsum(vt, axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        vw = np.cumsum((ht + lt + ct) / 3 * vt, axis=0) / np.where(cv == 0, np.nan, cv)
        vwd = (ct - vw) / vw * 100
    sgn = np.sign(c - o)
    f["buyPressure"] = (D(sgn * v).rolling(19).sum() / nz(v_.rolling(19).sum())).clip(-1, 1)
    f["rsiSlope"] = rsi - rsi.shift(3)
    pc = c_.shift(1)
    tr = D(np.fmax(np.fmax((h_ - l_).to_numpy(), (h_ - pc).abs().to_numpy()), (l_ - pc).abs().to_numpy()))
    f["atrPct"] = tr.rolling(14).mean() / c_ * 100
    f = {k: x.to_numpy()[t0:] for k, x in f.items()}
    f["vwapDistPct"] = vwd
    past = np.full_like(vwd, np.nan)
    past[3:] = vwd[:-3]
    with np.errstate(invalid="ignore"):
        f["vwapReclaim"] = np.where((vwd > 0) & (past <= 0), 1, np.where((vwd < 0) & (past >= 0), -1, 0)).astype(float)
        day_open = ot[0][None, :]
        f["gap"] = np.broadcast_to((day_open / pc5[None, :] - 1) * 100, ct.shape).copy()
        f["fromOpen"] = (ct / day_open - 1) * 100
        # ---- MarcoFlow component scores (piecewise, as in heat_frame)
        vr = np.nan_to_num(f["volumeRatio"], nan=1.0)
        vs = np.nan_to_num(f["volumeSurge"], nan=1.0)
        volumeHeat = np.select([vs > 2, vr > 1.5, vr < 0.5], [20, np.minimum(20, (vr - 1) * 20), -10], (vr - 1) * 15)
        r = np.nan_to_num(f["rsi"], nan=50.0)
        rsiHeat = np.select([r >= 80, r >= 70, r <= 20, r <= 30, r < 45, r > 55],
                            [-25, -((r - 70) / 10) * 20, 25, ((30 - r) / 10) * 20, (45 - r) / 15 * 10,
                             (55 - r) / 15 * 10], 0)
        momentumHeat = np.clip(np.nan_to_num(f["momentum"], nan=0.0) * 8, -20, 20)
        pp = f["pricePosition"]
        priceActionHeat = np.select([pp <= 0.2, pp >= 0.8], [15, -15], (0.5 - pp) * 20)
        trendHeat = np.clip(np.nan_to_num(f["emaDiff"], nan=0.0) * 5, -15, 15)
        macdHeat = np.clip(np.nan_to_num(f["macdPct"], nan=0.0) * 20, -10, 10)
        vwapHeat = np.clip(np.nan_to_num(vwd, nan=0.0) * 12, -12, 12)
        bonus = (np.where((volumeHeat > 5) & (momentumHeat > 5), 5, 0)
                 + np.where((rsiHeat > 10) & (priceActionHeat > 5), 5, 0)
                 + np.where((volumeHeat < -5) & (momentumHeat < -5), -5, 0)
                 + np.where((rsiHeat < -10) & (priceActionHeat < -5), -5, 0))
        comp = sum(np.nan_to_num(x, nan=0.0) for x in (volumeHeat, rsiHeat, momentumHeat, priceActionHeat,
                                                      trendHeat, macdHeat, vwapHeat))
        f["heat"] = np.clip(comp + bonus, -100, 100)
        # ---- extra_features
        atr = np.where(atr_d == 0, np.nan, atr_d)[None, :]
        hod, lod = np.maximum.accumulate(ht, axis=0), np.minimum.accumulate(lt, axis=0)
        f["dist_pdh_atr"] = (pdh[None, :] - ct) / atr
        f["dist_pdl_atr"] = (ct - pdl[None, :]) / atr
        f["dist_hod_atr"] = (hod - ct) / atr
        f["dist_lod_atr"] = (ct - lod) / atr
        step = np.where(ct >= 100, 5.0, np.where(ct >= 20, 1.0, 0.5))
        f["dist_round_atr"] = np.abs(ct - np.round(ct / step) * step) / atr
    sma20, sma50 = c_.rolling(20).mean(), c_.rolling(50).mean()
    g = {"sma20_dist_pct": (c_ / sma20 - 1) * 100, "sma50_dist_pct": (c_ / sma50 - 1) * 100,
         "sma20_slope_pct": (sma20 / sma20.shift(5) - 1) * 100}
    sv = D(sgn * v)
    g["flow3"] = (sv.rolling(3).sum() / nz(v_.rolling(3).sum())).clip(-1, 1)
    g["flow9prev"] = (sv.shift(3).rolling(9).sum() / nz(v_.shift(3).rolling(9).sum())).clip(-1, 1)
    g["bear_div"] = ((h_ >= hi20) & (rsi < rsi.rolling(20).max() - 5)).astype(float)
    g["bull_div"] = ((l_ <= lo20) & (rsi > rsi.rolling(20).min() + 5)).astype(float)
    hl = nz(h_ - l_)
    g["upper_wick"] = (h_ - np.maximum(o_, c_)) / hl
    g["lower_wick"] = (np.minimum(o_, c_) - l_) / hl
    f.update({k: x.to_numpy()[t0:] for k, x in g.items()})
    f["flowFlip"] = f["flow3"] - f["flow9prev"]
    with np.errstate(invalid="ignore", divide="ignore"):
        rng = f["dist_hod_atr"] + f["dist_lod_atr"]
        f["dayRangePos"] = f["dist_lod_atr"] / np.where(rng == 0, np.nan, rng)
    return f


# ----------------------------------------------------------------------------------------------------------
# stage build: trailing state, one session at a time, in date order
# ----------------------------------------------------------------------------------------------------------
def etf_beta_map(mcf_code: str) -> dict:
    """ETF_BETA literal from the code branch's mcf/analytics/madj.py (parsed, not imported)."""
    src = open(os.path.join(mcf_code, "mcf", "analytics", "madj.py")).read()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", "") == "ETF_BETA":
            return ast.literal_eval(node.value)
    raise RuntimeError("ETF_BETA not found")


class State:
    """Everything carried from earlier sessions.  K-rings hold the last 20 FULL sessions (row 0 = oldest)."""

    def __init__(self, NS: int):
        nan = lambda *s: np.full(s, np.nan)
        self.NS = NS
        self.tail = np.full((5, NS, TAIL), np.nan, np.float32)     # o, h, l, c, v of the last 60 valid bars
        self.pc5, self.pdh, self.pdl = nan(NS), nan(NS), nan(NS)
        self.tr14 = nan(14, NS)
        self.last_di = np.full(NS, -9, np.int64)
        self.prev_short = np.zeros(NS, bool)                       # previous pack session of the symbol was short
        self.valid = np.zeros((20, NS), bool)
        self.gapbad = np.zeros((14, NS), bool)
        self.vol20 = nan(20, NS)
        self.cumvol = nan(20, NT, NS)
        self.wr = nan(20, NT, NS)
        self.sy, self.sxy = nan(20, NS), nan(20, NS)
        self.sx, self.sxx = nan(20), nan(20)
        self.rv_d = nan(NS)
        self.nK = 0

    def copy(self) -> "State":
        return copy.deepcopy(self)


def _roll(ring: np.ndarray, new) -> None:
    ring[:-1] = ring[1:]
    ring[-1] = new


def load_s5(path: str) -> dict:
    z = np.load(path, allow_pickle=False)
    r = {k: z[k] for k in z.files}
    r["meta"] = json.loads(str(r["meta"]))
    return r


def process_session(st: State, z: dict, day: dt.date, di: int, gidx_of: dict, prior: np.ndarray,
                    k_idx: int, want_rows: bool):
    """Returns (x frame, y frame, info) for the session (None frames unless want_rows), then updates `st`.
    Every trailing quantity is read from `st` BEFORE the update, i.e. from sessions strictly before `day`."""
    meta = z["meta"]
    syms = z["syms"]
    n = len(syms)
    gi = np.array([gidx_of[s] for s in syms], np.int64)
    isK = bool(meta["full"])
    n5v = NB if isK else min(int(meta["n5v"]), 42)            # not-full sessions end by 13:00 ET (42 bars) at most:
    #                                                           later prints on a half-day are post-close (2025-07-03)
    blk = block_of(day)
    O5, H5, L5, C5, V5 = (z[k].astype(np.float64) for k in ("O5", "H5", "L5", "C5", "V5"))
    o_day, prev_close, atr14 = z["o_day"], z["d_prev_close"], z["d_atr14"]
    m_first = z["m_first"].astype(int)
    info = {"session": str(day), "n_symbols": n}
    with np.errstate(divide="ignore", invalid="ignore"):
        cc = st.pc5[gi]
        lag1 = st.last_di[gi] == di - 1
        jb = np.abs(np.log(cc / prev_close))
        basis_break = lag1 & (np.nan_to_num(jb, nan=0.0) > BASIS_LN)
        gap1 = np.abs(np.log(o_day / prev_close))
        gap2 = np.where(lag1, np.abs(np.log(o_day / cc)), 0.0)
        gapbad = (np.nan_to_num(gap1, nan=0.0) > np.log(1.5)) | (np.nan_to_num(gap2, nan=0.0) > np.log(1.5))
        apc = atr14 / prev_close
    info["n_basis_break"] = int(basis_break.sum())
    if basis_break.any():                                     # carried bars are on another price basis: drop them
        g = gi[basis_break]
        st.tail[:, g, :] = np.nan
        st.pc5[g], st.pdh[g], st.pdl[g] = np.nan, np.nan, np.nan
        st.tr14[:, g] = np.nan
    n_valid20 = st.valid[:, gi].sum(axis=0)
    adj_ok = (~st.gapbad[:, gi].any(axis=0)) & ~gapbad
    static = ((z["d_n_daily"] >= 21) & (prev_close >= 2.0) & (z["d_dv_med20"] >= 5e6)
              & (np.nan_to_num(apc) >= 0.01) & (n_valid20 >= 15) & adj_ok & (m_first <= 4))
    e5 = ((m_first <= 4)[:, None] & np.isfinite(z["p0"]) & (np.nan_to_num(z["p0"]) >= 2.0)
          & (z["nsofar"] >= 0.5 * T5[None, :]))
    info["n_static"] = int(static.sum())
    x_out = y_out = None
    if want_rows and isK and blk in SCORED:
        sel = np.flatnonzero(static & e5.any(axis=1))
        g = gi[sel]
        ns = len(sel)
        fr = [np.concatenate([st.tail[k][g].astype(np.float64).T, X[sel].T], axis=0)
              for k, X in enumerate((O5, H5, L5, C5, V5))]
        tr = st.tr14[:, g]
        cnt = np.isfinite(tr).sum(axis=0)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            atr_d = np.where(cnt >= 10, np.nanmean(tr, axis=0), np.nan)
            fa = family_a(*fr, NB, st.pc5[g], st.pdh[g], st.pdl[g], atr_d)
            # ---- trailing means over the prior 20 full sessions
            v20m = np.where(np.isfinite(st.vol20[:, g]).sum(axis=0) >= 10, np.nanmean(st.vol20[:, g], axis=0), np.nan)
            cvm = np.where(np.isfinite(st.cumvol[:, :, g]).sum(axis=0) >= 10, np.nanmean(st.cumvol[:, :, g], axis=0), np.nan)
            wrm = np.where(np.isfinite(st.wr[:, :, g]).sum(axis=0) >= 10, np.nanmean(st.wr[:, :, g], axis=0), np.nan)
        # ---- beta from the prior 20 full sessions (pooled 5-minute returns, with intercept), shrunk to the prior
        ok = np.isfinite(st.sy[:, g])
        N = 77.0 * ok.sum(axis=0)
        sx = (ok * np.nan_to_num(st.sx)[:, None]).sum(axis=0)
        sxx = (ok * np.nan_to_num(st.sxx)[:, None]).sum(axis=0)
        sy, sxy = np.nansum(st.sy[:, g], axis=0), np.nansum(st.sxy[:, g], axis=0)
        with np.errstate(divide="ignore", invalid="ignore"):
            slope = (sxy - sx * sy / N) / (sxx - sx * sx / N)
        fit = (N >= 150) & np.isfinite(slope)
        pr = prior[g]
        beta = np.where(fit, np.clip(0.5 * pr + 0.5 * np.where(fit, slope, 0.0), -4.0, 4.0), pr)
        # ---- today's level facts
        a14, pcl = atr14[sel], prev_close[sel]
        c5, h5, l5 = C5[sel], H5[sel], L5[sel]
        od = o_day[sel]
        with np.errstate(divide="ignore", invalid="ignore"):
            r5 = np.log(np.concatenate([c5[:, :1] / od[:, None], c5[:, 1:] / c5[:, :-1]], axis=1))
            rvcum = np.cumsum(r5 * r5, axis=1)
            hod, lod = np.maximum.accumulate(h5, axis=1), np.minimum.accumulate(l5, axis=1)
            sess = {"atr_pct": a14 / pcl, "ladv": np.log(z["d_adv20"][sel]), "prng": z["d_tr_prev"][sel] / a14,
                    "rr5": z["d_tr5_prev"][sel] / a14, "pdv": z["d_dv_prev"][sel] / z["d_adv20"][sel],
                    "gap_abs": np.abs(od - pcl) / a14, "or20": z["or_rng"][sel] / a14,
                    "rvol20": z["cumvol"][sel, 0] / np.where(v20m > 0, v20m, np.nan),
                    "fo20": np.abs(c5[:, 3] - od) / a14, "rv_d": st.rv_d[g]}
            ssr_prev = np.nan_to_num(z["d_low_prev"][sel], nan=np.inf) <= 0.9 * np.nan_to_num(z["d_close_prev2"][sel], nan=0.0)
        spy = np.flatnonzero(syms == "SPY")
        assert len(spy) == 1
        with np.errstate(divide="ignore", invalid="ignore"):
            r_spy = np.log(z["pe"][spy[0]] / z["p1"][spy[0]])
        assert np.isfinite(r_spy).all()
        xs, ys = [], []
        dropped = []
        for ti in range(NT):
            jb5 = int(JB5[ti])
            e = e5[sel, ti]
            if int(e.sum()) < 200:
                dropped.append(ti)
                continue
            ii = np.flatnonzero(e)
            m = len(ii)
            cell = k_idx * NT + ti
            p0 = z["p0"][sel[ii], ti]
            x = {"rid": (cell * 10000 + g[ii]).astype(np.int64), "symbol": syms[sel[ii]],
                 "session": np.full(m, np.datetime64(day, "D")), "k_idx": np.full(m, k_idx), "ti": np.full(m, ti),
                 "m_t": np.full(m, T5[ti]), "cell": np.full(m, cell), "n_cell": np.full(m, m),
                 "p0": p0, "atr14": a14[ii], "prev_close": pcl[ii], "dv_med20": z["d_dv_med20"][sel[ii]],
                 "beta": beta[ii], "beta_fit": fit[ii], "n_bars_sofar": z["nsofar"][sel[ii], ti],
                 "atr_d5": atr_d[ii], "basis_break": basis_break[sel[ii]], "prev_short": st.prev_short[g[ii]]}
            for k in A_CONT + A_FLAG:
                x[k] = fa[k][jb5][ii]
            for k, vals in sess.items():
                x[k] = vals[ii]
            with np.errstate(divide="ignore", invalid="ignore"):
                x["wr_mean20"] = wrm[ti][ii]
                x["rv_today"] = rvcum[ii, jb5]
                x["rng_sofar"] = (hod[ii, jb5] - lod[ii, jb5]) / a14[ii]
                x["rvol_sofar"] = z["cumvol"][sel[ii], ti] / np.where(cvm[ti][ii] > 0, cvm[ti][ii], np.nan)
                x["ret15"] = (c5[ii, jb5] - c5[ii, jb5 - 3]) / a14[ii]
                x["zero1_so"] = z["zero1"][sel[ii], ti]
                x["lprice"] = np.log(p0)
                x["ssr"] = ssr_prev[ii] | (np.nan_to_num(z["lowsf"][sel[ii], ti], nan=np.inf) <= 0.9 * pcl[ii])
            # ---- in-cell items that use features only
            rk = pd.Series(x["or20"]).rank(method="first").to_numpy()
            x["or20_3"] = np.where(np.isfinite(x["or20"]), np.minimum((rk - 1) * 3 // np.isfinite(x["or20"]).sum(), 2), -1)
            x["liq_rank"] = pd.Series(x["dv_med20"]).rank(method="first", ascending=False).to_numpy()
            x["neg_shuf"] = np.random.default_rng([1, cell]).permutation(x["fromOpen"])
            x["neg_noise"] = np.random.default_rng([2, cell]).standard_normal(m)
            # ---- outcomes (bars with m >= m_t only)
            p1, pe = z["p1"][sel[ii], ti], z["pe"][sel[ii], ti]
            with np.errstate(divide="ignore", invalid="ignore"):
                u = 0.25 * a14[ii] / p1                        # 1R as a return
                r = np.log(pe / p1)
                r_adj = r - beta[ii] * r_spy[ti]
                okr = np.isfinite(r_adj) & np.isfinite(u) & (u > 0)
                med = np.median(r_adj[okr])
                yv = np.where(okr, np.clip((r_adj - med) / u, -R_CAP, R_CAP), np.nan)
                ay = np.abs(yv)
                rk = pd.Series(np.where(okr, ay, np.nan)).rank(method="first").to_numpy()
                size3 = np.where(okr, np.minimum((rk - 1) * 3 // okr.sum(), 2), -1)
                rng = np.where(z["nb60"][sel[ii], ti] > 0, z["hi60"][sel[ii], ti] - z["lo60"][sel[ii], ti], np.nan)
                y = {"rid": x["rid"], "p1": p1, "m1": z["m1"][sel[ii], ti], "r_raw_bp": r * 1e4, "r_adj_bp": r_adj * 1e4,
                     "r_spy_bp": np.full(m, r_spy[ti] * 1e4), "r_raw_R": r / u, "r_adj_R": r_adj / u, "y": yv,
                     "abs_y": ay, "side": np.where(okr, np.sign(yv), 0), "size3": size3,
                     "rng60_bp": rng / p1 * 1e4, "rng60_R": rng / (0.25 * a14[ii]),
                     "n_bars_60": z["nb60"][sel[ii], ti], "fut30": np.log(z["c30"][sel[ii], ti] / p1) / u,
                     "cost_lr8_r": (1e-4 * p1 + np.maximum(0.01, 1e-4 * p1)) / (0.25 * a14[ii]),
                     "cost_strict_r": (2 * (0.01 + 1e-4 * p1) + 1.4e-4 * p1) / (0.25 * a14[ii]),
                     "cost_quote_r": (21e-4 if ti == 0 else 12e-4) * p1 / (0.25 * a14[ii]), "one_r_bp": u * 1e4}
            xs.append(pd.DataFrame(x))
            ys.append(pd.DataFrame(y))
        info["dropped_cells"] = dropped
        if xs:
            x_out, y_out = pd.concat(xs, ignore_index=True), pd.concat(ys, ignore_index=True)
            info["n_rows"] = int(len(x_out))
    # ------------------------------------------------------------------ state update (after every read above)
    vb = n5v
    if vb >= 1:
        for k, X in enumerate((O5, H5, L5, C5, V5)):
            st.tail[k][gi] = np.concatenate([st.tail[k][gi], X[:, :vb].astype(np.float32)], axis=1)[:, -TAIL:]
        hh, ll = H5[:, :vb].max(axis=1), L5[:, :vb].min(axis=1)
        pc_old = st.pc5[gi]
        dtr = np.fmax(np.fmax(hh - ll, np.abs(hh - pc_old)), np.abs(ll - pc_old))
        ring = st.tr14[:, gi]
        ring[:-1] = ring[1:]
        ring[-1] = dtr
        st.tr14[:, gi] = ring
        st.pc5[gi], st.pdh[gi], st.pdl[gi] = C5[:, vb - 1], hh, ll
        st.last_di[gi] = di
        st.prev_short[gi] = vb < 40                           # shorter than a half-day: prior-day levels truncated
    if isK:
        full = np.zeros(st.NS, bool)
        full[gi] = (m_first <= 4) & (z["n_bars"] >= 195)
        _roll(st.valid, full)
        gb = np.zeros(st.NS, bool)
        gb[gi] = gapbad
        _roll(st.gapbad, gb)
        a = np.full(st.NS, np.nan)
        a[gi] = z["cumvol"][:, 0]
        _roll(st.vol20, a)
        a = np.full((NT, st.NS), np.nan)
        a[:, gi] = z["cumvol"].T
        _roll(st.cumvol, a)
        with np.errstate(divide="ignore", invalid="ignore"):
            rng = np.where(z["nb60"] > 0, z["hi60"] - z["lo60"], 0.0)
            wr = np.maximum(rng, TICK) / z["p0"]
            r5 = np.log(C5[:, 1:] / C5[:, :-1])
            r5o = np.log(np.concatenate([C5[:, :1] / o_day[:, None], C5[:, 1:] / C5[:, :-1]], axis=1))
        a = np.full((NT, st.NS), np.nan)
        a[:, gi] = wr.T
        _roll(st.wr, a)
        spy = np.flatnonzero(syms == "SPY")[0]
        xm = r5[spy]
        good = full[gi] & np.isfinite(r5).all(axis=1)
        a, b = np.full(st.NS, np.nan), np.full(st.NS, np.nan)
        a[gi[good]] = r5[good].sum(axis=1)
        b[gi[good]] = (r5[good] * xm[None, :]).sum(axis=1)
        _roll(st.sy, a)
        _roll(st.sxy, b)
        _roll(st.sx, xm.sum())
        _roll(st.sxx, (xm * xm).sum())
        a = np.full(st.NS, np.nan)
        a[gi] = np.where(m_first <= 4, (r5o * r5o).sum(axis=1), np.nan)
        st.rv_d = a
        st.nK += 1
    return x_out, y_out, info


def to_table(df: pd.DataFrame, cols: list[str]) -> pa.Table:
    arrs = []
    for c in cols:
        v = df[c].to_numpy()
        if c in DICT:
            arrs.append(pa.array(v.astype(str)).dictionary_encode())
        elif c == "rid":
            arrs.append(pa.array(v.astype(np.int64)))
        elif c == "session":
            arrs.append(pa.array(v.astype("datetime64[D]")))
        elif c in I8:
            arrs.append(pa.array(v.astype(np.int8)))
        elif c in I16:
            arrs.append(pa.array(v.astype(np.int16)))
        elif c in I32:
            arrs.append(pa.array(v.astype(np.int32)))
        else:
            arrs.append(pa.array(v.astype(np.float32)))
    return pa.Table.from_arrays(arrs, names=cols)


def calendar(out: str):
    """sessions table: every pack day, K (full) flag, block, DEV block D1-D5, purge flags."""
    assets = kq.list_assets(out)
    days = kq.pack_days(assets)
    rows = []
    for d in days:
        z = np.load(os.path.join(out, "s5", f"{d}.npz"))
        m = json.loads(str(z["meta"]))
        rows.append({"session": d, "tier": m["tier"], "full": int(m["full"]), "spy_bars": m["spy_bars"],
                     "n_late330": m["n_late330"], "n_symbols": m["n_symbols"], "n5v": m["n5v"],
                     "daily_source": m["daily_source"], "block": block_of(d)})
    s = pd.DataFrame(rows)
    s["k_idx"] = np.where(s["full"] == 1, np.cumsum(s["full"]) - 1, -1)
    dev = s[(s["full"] == 1) & s["block"].isin(["DEVFIT", "DEVVAL"])].index.to_numpy()
    q = len(dev) // 5
    s["dblock"], s["dpurge"] = "", 0
    for b in range(5):
        idx = dev[b * q:(b + 1) * q] if b < 4 else dev[4 * q:]
        s.loc[idx, "dblock"] = f"D{b + 1}"
        if b > 0:
            s.loc[idx[:5], "dpurge"] = 1
    return s


def run_build(out: str, mcf_code: str, days_limit=None, quiet=False) -> None:
    s = calendar(out)
    s.to_csv(os.path.join(out, "sessions.csv"), index=False)
    days = list(s["session"])
    all_syms = sorted(set().union(*[set(np.load(os.path.join(out, "s5", f"{d}.npz"))["syms"].tolist()) for d in days]))
    assert len(all_syms) < 10000
    gidx_of = {x: i for i, x in enumerate(all_syms)}
    json.dump(all_syms, open(os.path.join(out, "meta", "all_syms.json"), "w"))
    eb = etf_beta_map(mcf_code)
    prior = np.array([float(eb.get(x.upper(), 1.0)) for x in all_syms])
    st = State(len(all_syms))
    os.makedirs(os.path.join(out, "locked"), exist_ok=True)
    paths = {"dev": os.path.join(out, "panel_dev.parquet"), "hx": os.path.join(out, "panel_hold_x.parquet"),
             "hy": os.path.join(out, "locked", "panel_hold_y.parquet")}
    cols = {"dev": X_COLS + Y_COLS, "hx": X_COLS, "hy": ["rid"] + Y_COLS}
    wr = {}
    infos = []
    t0 = time.time()
    for di, row in enumerate(s.itertuples()):
        d = row.session
        assert d <= LAST_DAY
        z = load_s5(os.path.join(out, "s5", f"{d}.npz"))
        x, y, info = process_session(st, z, d, di, gidx_of, prior, int(row.k_idx), True)
        info.update(block=row.block, full=int(row.full))
        infos.append(info)
        if x is not None:
            for c in ("block", "dblock", "tier"):
                x[c] = getattr(row, c)
            x["dpurge"] = int(row.dpurge)
            if row.block == "HOLD":
                parts = {"hx": x, "hy": y}
            else:
                parts = {"dev": pd.concat([x, y.drop(columns="rid")], axis=1)}
            for k, df in parts.items():
                t = to_table(df, cols[k])
                if k not in wr:
                    wr[k] = pq.ParquetWriter(paths[k] + ".tmp", t.schema, compression="zstd")
                wr[k].write_table(t)
        if not quiet and di % 25 == 0:
            log(f"build {di + 1}/{len(days)} {d} {row.block} rows={info.get('n_rows', 0)} {time.time() - t0:.0f}s")
    for k, w in wr.items():
        w.close()
        os.replace(paths[k] + ".tmp", paths[k])
    json.dump(infos, open(os.path.join(out, "meta", "build_infos.json"), "w"))
    log("build finished")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["list", "reduce", "build"])
    ap.add_argument("--out", default="/home/user/kq08-scratch")
    ap.add_argument("--mcf-code", default="/home/user/MCF")
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    if a.stage == "list":
        kq.list_assets(a.out, refresh=True)
    elif a.stage == "reduce":
        run_reduce(a.out, a.workers)
    else:
        run_build(a.out, a.mcf_code)


if __name__ == "__main__":
    main()
