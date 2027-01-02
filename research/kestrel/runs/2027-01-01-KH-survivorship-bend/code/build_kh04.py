# Educational only — not financial advice
"""Educational only — not financial advice

KH-04 data builder (PREREG.md sections 2-6, role "Builder" of section 8).

Research only.  Reads public 1-minute bar packs (GitHub Release assets: "2-year history bars" bars2y-YYYY-MM to
2026-10-05, "Live session bars" bars-YYYY-MM from 2026-10-06) and writes ONLY to the scratch directory --out.
No orders, no Alpaca request, no config.  This file prints COUNTS only, never an outcome statistic.

Stages (re-runnable / resume-safe)
  list      release assets -> <out>/meta/assets.json
  reduce    per pack session 2025-03-03..2026-12-23: download the pack, footer check (min ts on the session date,
            >= 2025-03-01) BEFORE reading, then write
              <out>/daily/<day>.parquet   every pack symbol: daily bar, the 09:30-09:49 facts, entry / exit prices
              <out>/catraw/<day>.parquet  every pack symbol: best 90-minute move per side (3 variants)
              <out>/win/<day>.npz         O/H/L of minutes 09:51..11:24 for names with 09:50 coverage and an entry
              <out>/spy/<day>.npz         SPY's dense 390-minute O/C
              <out>/meta/<day>.json       session facts (FULL test inputs, footer, duplicates)
            and DELETE the raw pack.
  assemble  sessions.csv, universe (one row per eligible name-session), controls, catalogue; each as a full file
            + *_dev.parquet + *_holdout.parquet.

Engine label of the trade-form columns: "KH-04 bar-return event study with costs" (not the MCF backtest engine,
not Live trades).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import time

import warnings

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research", "kestrel", "runs", "2026-12-28-KH-crypto-equity-lead", "code"))
import build_kh03 as K3  # noqa: E402  (pack listing / download / footer check / grid loader / LR8 cost helpers)

FOOTER_MIN = dt.date(2025, 3, 1)
FIRST_DAY = dt.date(2025, 3, 3)
LAST_DAY = dt.date(2026, 12, 23)
K3.LAST_DAY = LAST_DAY                       # the 2026-12-24 half-day pack and later sessions are never opened
LIVE_FROM = dt.date(2026, 10, 6)
BLOCKS = (("warmup1", "2025-03-03", "2025-03-28"), ("warmup2", "2025-03-31", "2025-04-04"),
          ("dev", "2025-04-07", "2026-05-21"), ("purge", "2026-05-22", "2026-05-29"),
          ("holdout", "2026-06-01", "2026-12-23"))
DEV_PARTS = (("fit", "2025-04-07", "2025-08-29"), ("inner_purge", "2025-09-02", "2025-09-08"),
             ("score", "2025-09-09", "2026-05-21"))
SHOCK = ("2025-04-07", "2025-04-11")
FIXED_EXCL = {"2025-07-03": "half-day", "2025-11-28": "half-day", "2025-12-24": "half-day",
              "2026-11-27": "half-day", "2026-12-24": "half-day", "2026-12-02": "short pack",
              "2026-12-15": "short pack"}
NMIN = 390
M_CAP90 = 384                                # the 15:54 bar
ADV_E = 75e6                                 # eligibility / CAT75 floor (minute-built adv20)
ADV_95 = 95e6                                # CAT95
LN_BREAK = float(np.log(1.5))
BREAK_HOLD = 14
W0, W1 = 21, 118                             # minutes kept in win/<day>.npz (09:51 .. 11:28)
ENTRY_WIN = (21, 25)                         # registered entry: first bar starting 09:51..09:55
ENTRY5_WIN = (25, 29)                        # DB9: first bar starting 09:55..09:59
HKEYS = ("90", "cl", "60", "90_5", "cl_5")   # outcome horizons (entry 09:51+: 90 min, CLOSE, 60 min; 09:55+: 90, CLOSE)
BASE9 = ("atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20")
LAGS = (1, 2, 3, 4, 5)

log = K3.log
warnings.simplefilter("ignore", pd.errors.PerformanceWarning)


def block_of(day: str) -> str:
    for name, a, b in BLOCKS:
        if a <= day <= b:
            return name
    return "none"


def dev_part_of(day: str) -> str:
    for name, a, b in DEV_PARTS:
        if a <= day <= b:
            return name
    return ""


# ----------------------------------------------------------------------------------------------------------
# reduce
# ----------------------------------------------------------------------------------------------------------
def first_in(pres: np.ndarray, a: int, b: int) -> np.ndarray:
    w = pres[:, a:b + 1]
    return np.where(w.any(axis=1), a + w.argmax(axis=1), -1)


def catalogue_raw(arr: dict, m_start: int, pct: bool, tag: str) -> dict:
    """Best 90-minute move per symbol and side (research/bdi/moves/moves.py v1 as rebuilt in KH-02 / KH-03):
    decision points every 5 minutes m_start..15:00, decision price = last close before the decision minute,
    extreme = best high / low of the next 90 minutes capped at the 15:54 bar, >= 5 bars in the window.
    pct=False: best in PRICE units (ATR is a per-name constant, so this is the best move in ATR units too).
    pct=True : best as a fraction of the decision price."""
    C, H, L = arr["close"], arr["high"], arr["low"]
    pres = ~np.isnan(C)
    n = C.shape[0]
    rows = np.arange(n)
    last = K3.last_index(pres)
    out = {s: [np.full(n, -np.inf), np.full(n, -1), np.full(n, -1), np.full(n, np.nan), np.full(n, np.nan)]
           for s in ("u", "d")}
    for m0 in range(m_start, 331, 5):
        li = last[:, m0 - 1]
        c = np.where(li >= 0, C[rows, np.maximum(li, 0)], np.nan)
        k = min(m0 + 89, M_CAP90)
        w = pres[:, m0:k + 1]
        ok = (w.sum(axis=1) >= 5) & np.isfinite(c)
        hi = np.where(w, H[:, m0:k + 1], -np.inf)
        lo = np.where(w, L[:, m0:k + 1], np.inf)
        den = c if pct else 1.0
        with np.errstate(invalid="ignore", divide="ignore"):
            cand = (("u", (hi.max(axis=1) - c) / den, m0 + hi.argmax(axis=1), hi.max(axis=1)),
                    ("d", (c - lo.min(axis=1)) / den, m0 + lo.argmin(axis=1), lo.min(axis=1)))
        for s, mv, tx, px in cand:
            b = out[s]
            with np.errstate(invalid="ignore"):
                upd = ok & (mv > b[0])
            b[0][upd], b[1][upd], b[2][upd], b[3][upd], b[4][upd] = mv[upd], m0, tx[upd], px[upd], c[upd]
    d = {}
    for s, b in out.items():
        d[f"{tag}mv_{s}"] = np.where(np.isfinite(b[0]), b[0], np.nan)
        d[f"{tag}mdec_{s}"], d[f"{tag}mext_{s}"] = b[1], b[2]
        d[f"{tag}extpx_{s}"], d[f"{tag}decpx_{s}"] = b[3], b[4]
    return d


def exit_at(C, last, rows, m_e, k):
    """Close of the last actual bar starting <= k (array), valid when that bar is within the last 5 minutes of
    the window and not before the entry bar.  Returns (price, minute) with NaN / -1 when invalid."""
    kc = np.clip(k, 0, NMIN - 1)
    li = last[rows, kc]
    ok = (m_e >= 0) & (li >= kc - 4) & (li >= m_e)
    return np.where(ok, C[rows, np.maximum(li, 0)], np.nan), np.where(ok, li, -1)


def reduce_arrays(syms: np.ndarray, arr: dict):
    """Everything the assemble stage needs from one session's dense minute grid.
    Returns (daily DataFrame, catraw DataFrame, window dict, spy dict)."""
    O, H, L, C, V = (arr[k] for k in ("open", "high", "low", "close", "volume"))
    pres = ~np.isnan(C)
    n = len(syms)
    rows = np.arange(n)
    last = K3.last_index(pres)
    n_bars = pres.sum(axis=1)
    m_first = pres.argmax(axis=1)
    m_last = NMIN - 1 - pres[:, ::-1].argmax(axis=1)
    with np.errstate(all="ignore"):
        d = {"symbol": syms, "open": O[rows, m_first], "high": np.nanmax(H, axis=1), "low": np.nanmin(L, axis=1),
             "close": C[rows, m_last], "volume": np.nansum(V, axis=1), "dv": np.nansum(C * V, axis=1),
             "n_bars": n_bars, "m_first": m_first, "m_last": m_last}
    # ---- facts known at 09:50:00 (bars that START 09:30..09:49 only) ----
    p20 = pres[:, :20]
    m_o = first_in(pres, 0, 19)
    li19 = last[:, 19]
    with np.errstate(all="ignore"):
        d["n20"] = p20.sum(axis=1)
        d["has_late5"] = pres[:, 15:20].any(axis=1)
        d["m_o930"] = m_o
        d["o930"] = np.where(m_o >= 0, O[rows, np.maximum(m_o, 0)], np.nan)
        d["hi20"] = np.where(m_o >= 0, np.nanmax(np.where(p20, H[:, :20], -np.inf), axis=1), np.nan)
        d["lo20"] = np.where(m_o >= 0, np.nanmin(np.where(p20, L[:, :20], np.inf), axis=1), np.nan)
        d["vol20"] = np.nansum(V[:, :20], axis=1)
        d["c950"] = np.where(li19 >= 0, C[rows, np.maximum(li19, 0)], np.nan)
    # ---- entry and exits (at or after 09:51) ----
    cols = np.arange(NMIN)[None, :]
    for sfx, (a, b) in (("", ENTRY_WIN), ("_5", ENTRY5_WIN)):
        m_e = first_in(pres, a, b)
        d[f"m_e{sfx}"] = m_e
        d[f"p_e{sfx}"] = np.where(m_e >= 0, O[rows, np.maximum(m_e, 0)], np.nan)
        pre = pres & (cols < m_e[:, None])
        d[f"lo_pre_e{sfx}"] = np.where(pre.any(axis=1), np.min(np.where(pre, L, np.inf), axis=1), np.nan)
        hs = (60, 90) if sfx == "" else (90,)
        for h in hs:
            px, mx = exit_at(C, last, rows, m_e, m_e + h - 1)
            d[f"px{h}{sfx}"], d[f"mx{h}{sfx}"] = px, mx
        px, mx = exit_at(C, last, rows, m_e, np.full(n, M_CAP90))
        d[f"pxcl{sfx}"], d[f"mxcl{sfx}"] = px, mx
    daily = pd.DataFrame(d)
    cat = {"symbol": syms}
    cat.update(catalogue_raw(arr, 20, False, ""))        # primary: from 09:50, price (= ATR) units
    cat.update(catalogue_raw(arr, 20, True, "p"))        # % label: from 09:50, fraction of the decision price
    cat.update(catalogue_raw(arr, 5, False, "f"))        # CATFULL: from 09:35, price units
    cat = pd.DataFrame(cat)
    cov = (daily.n20.to_numpy() >= 15) & daily.has_late5.to_numpy() & (daily.m_e.to_numpy() >= 0)
    win = {"syms": syms[cov].astype("U"), "O": O[cov, W0:W1 + 1], "H": H[cov, W0:W1 + 1], "L": L[cov, W0:W1 + 1]}
    i_spy = int(np.flatnonzero(syms == "SPY")[0]) if "SPY" in syms else -1
    spy = {"O": O[i_spy].copy(), "C": C[i_spy].copy()} if i_spy >= 0 else {"O": np.full(NMIN, np.nan),
                                                                         "C": np.full(NMIN, np.nan)}
    return daily, cat, win, spy


def reduce_session(day: dt.date, out: str, assets: dict, force: bool = False) -> None:
    meta_path = os.path.join(out, "meta", f"{day}.json")
    if os.path.exists(meta_path) and not force:
        return
    assert FIRST_DAY <= day <= LAST_DAY and day >= FOOTER_MIN, f"{day} out of the allowed window"
    t0 = time.time()
    tier, tag = K3.tier_tag(day)
    for sub in ("daily", "catraw", "win", "spy", "raw"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    p1m = K3.download(assets, day, os.path.join(out, "raw", f"1min-{day}.parquet"))
    syms, arr, stats = K3.load_minute_grid(p1m, day)     # footer check (min ts on the session date) before reading
    os.remove(p1m)
    daily, cat, win, spy = reduce_arrays(syms, arr)
    daily.to_parquet(os.path.join(out, "daily", f"{day}.parquet"), index=False)
    cat.to_parquet(os.path.join(out, "catraw", f"{day}.parquet"), index=False)
    np.savez_compressed(os.path.join(out, "win", f"{day}.npz"), **win)
    np.savez_compressed(os.path.join(out, "spy", f"{day}.npz"), **spy)
    pres = ~np.isnan(arr["close"])
    spy_bars = int(daily.n_bars[daily.symbol == "SPY"].sum())
    n_late = int(pres[:, 330:].any(axis=1).sum())
    meta = {"session": str(day), "tier": tier, "release_tag": tag, "full": bool(spy_bars >= 385 and n_late >= 2000),
            "spy_bars": spy_bars, "n_symbols": int(len(syms)), "n_late330": n_late, "n_win": int(len(win["syms"])),
            **stats}
    json.dump(meta, open(meta_path + ".tmp", "w"))
    os.replace(meta_path + ".tmp", meta_path)
    log(f"reduce {day} {tier} full={meta['full']} syms={len(syms)} win={meta['n_win']} {time.time() - t0:.1f}s")


# ----------------------------------------------------------------------------------------------------------
# assemble
# ----------------------------------------------------------------------------------------------------------
def session_table(out: str, assets: dict) -> pd.DataFrame:
    rows = []
    for d in K3.pack_days(assets):
        m = json.load(open(os.path.join(out, "meta", f"{d}.json")))
        s = str(d)
        blk = block_of(s)
        reason = FIXED_EXCL.get(s, "") or ("" if m["full"] else "not FULL")
        rows.append({"session": s, "block": blk, "dev_part": dev_part_of(s), "tier": m["tier"], "full": m["full"],
                     "spy_bars": m["spy_bars"], "n_symbols": m["n_symbols"], "n_late330": m["n_late330"],
                     "n_dup": m["n_dup"], "footer_min_utc": m["footer_min_utc"], "excluded": reason,
                     "good": reason == "", "scored": reason == "" and blk in ("dev", "holdout")})
    st = pd.DataFrame(rows)
    st["gidx"] = np.where(st.good, st.good.cumsum() - 1, -1)
    return st


def load_world(out: str, good: list[str]) -> dict:
    """Reduced data of the good sessions: {'daily': {day: df}, 'cat': {day: df}, 'spy': {day: {O, C}}}."""
    W = {"daily": {}, "cat": {}, "spy": {}}
    for d in good:
        W["daily"][d] = pd.read_parquet(os.path.join(out, "daily", f"{d}.parquet"))
        W["cat"][d] = pd.read_parquet(os.path.join(out, "catraw", f"{d}.parquet"))
        z = np.load(os.path.join(out, "spy", f"{d}.npz"))
        W["spy"][d] = {"O": z["O"], "C": z["C"]}
    return W


def daily_features(W: dict, good: list[str]) -> pd.DataFrame:
    """One row per pack symbol-session with everything known BEFORE that session's open, from the symbol's own
    prior daily bars on good sessions (built from the 1-minute packs), plus that session's own reduced facts."""
    d = pd.concat([W["daily"][s].assign(session=s, gidx=i) for i, s in enumerate(good)], ignore_index=True)
    d = d.sort_values(["symbol", "gidx"]).reset_index(drop=True)
    g = d.groupby("symbol", sort=False)
    pc = g["close"].shift()
    d["tr"] = np.fmax(d.high - d.low, np.fmax((d.high - pc).abs(), (d.low - pc).abs()))   # mcf/features.py atr()
    g = d.groupby("symbol", sort=False)
    roll = lambda col, n: g[col].rolling(n, min_periods=n).mean().reset_index(level=0, drop=True)  # noqa: E731
    d["_atr"], d["_adv"], d["_tr5"], d["_v20"] = roll("tr", 14), roll("dv", 20), roll("tr", 5), roll("vol20", 20)
    d["_n"] = g.cumcount() + 1
    d["_brk"] = (np.log(d.open / pc).abs() >= LN_BREAK)          # this session's open vs the symbol's prior close
    g = d.groupby("symbol", sort=False)
    d["n_daily"] = g["_n"].shift().fillna(0).astype(int)
    d["prev_close"] = g["close"].shift()
    d["prev_gidx"] = g["gidx"].shift().fillna(-1).astype(int)
    d["atr14"] = g["_atr"].shift()
    d["adv20"] = g["_adv"].shift()
    d["tr_prev"] = g["tr"].shift()
    d["tr5_prev"] = g["_tr5"].shift()
    d["dv_prev"] = g["dv"].shift()
    d["vol20_mean20"] = g["_v20"].shift()
    d["low_prev"] = g["low"].shift()
    d["close_prev2"] = g["close"].shift(2)
    # good sessions spanned by the symbol's last 20 prior daily bars (20 = no gap; larger = the name was missing
    # from some packs, so its ATR14 / ADV20 / prior close mix non-consecutive sessions)
    d["span20"] = (d.gidx - g["gidx"].shift(20)).fillna(-1).astype(int)
    d["brk"] = d["_brk"].fillna(False)
    # price-break hold: a break on good session j blocks the name on j .. j+14 (good-session index)
    lastbrk = d.gidx.where(d.brk).groupby(d.symbol, sort=False).ffill()
    d["brk_hold"] = (d.gidx - lastbrk) <= BREAK_HOLD
    return d.drop(columns=[c for c in d.columns if c.startswith("_")])


def spy_betas(d: pd.DataFrame, n_good: int) -> pd.Series:
    """OLS slope (with intercept) of the name's daily close-to-close returns on SPY's over the prior 60 good
    sessions (returns need both closes on consecutive good sessions); >= 30 pairs, else 1.0; clipped [-3, 4]."""
    px = d.pivot(index="gidx", columns="symbol", values="close").reindex(range(n_good))
    with np.errstate(all="ignore"):
        r = np.log(px / px.shift())
    R = r.to_numpy()
    x = r["SPY"].to_numpy()
    B = np.full(R.shape, 1.0)
    NB = np.zeros(R.shape, int)
    for i in range(n_good):
        a = max(0, i - 60)
        if i - a < 30:
            continue
        Y, X = R[a:i], x[a:i, None]
        m = np.isfinite(Y) & np.isfinite(X)
        nn = m.sum(axis=0)
        Xm = np.where(m, X, 0.0)
        Ym = np.where(m, Y, 0.0)
        with np.errstate(all="ignore"):
            mx, my = Xm.sum(axis=0) / nn, Ym.sum(axis=0) / nn
            sxy = (Xm * Ym).sum(axis=0) - nn * mx * my
            sxx = (Xm * Xm).sum(axis=0) - nn * mx * mx
            b = sxy / sxx
        ok = (nn >= 30) & np.isfinite(b)
        B[i] = np.where(ok, np.clip(b, -3.0, 4.0), 1.0)
        NB[i] = nn
    bs = pd.DataFrame(B, index=px.index, columns=px.columns).stack().rename("beta")
    ns = pd.DataFrame(NB, index=px.index, columns=px.columns).stack().rename("beta_n")
    return pd.concat([bs, ns], axis=1)


def rank_desc(v: np.ndarray, sym: np.ndarray, ok: np.ndarray) -> np.ndarray:
    """Rank 1 = largest value among ok rows with a finite value (ties A-Z); 0 = unranked."""
    r = np.zeros(len(v), int)
    idx = np.flatnonzero(ok & np.isfinite(v))
    o = idx[np.lexsort((sym[idx], -v[idx]))]
    r[o] = np.arange(1, len(o) + 1)
    return r


def pct_rank(v: pd.Series) -> pd.Series:
    """Percentile rank in (0, 1): (average rank - 0.5) / n among non-missing; missing -> 0.5."""
    n = v.notna().sum()
    return ((v.rank(method="average") - 0.5) / max(n, 1)).fillna(0.5)


def build_universe(W: dict, st: pd.DataFrame, classes: pd.DataFrame | None = None) -> tuple[pd.DataFrame, dict]:
    """One row per eligible name-session E(s) for every good session from warm-up 2 on.  Columns in FEATURES are
    known at 09:50:00 of that session; everything else is an outcome / target."""
    good = st[st.good].session.tolist()
    blk = dict(zip(st.session, st.block))
    tier = dict(zip(st.session, st.tier))
    dpart = dict(zip(st.session, st.dev_part))
    d = daily_features(W, good)
    bt = spy_betas(d, len(good))
    d = d.join(bt, on=["gidx", "symbol"])
    d["beta"] = d.beta.fillna(1.0)
    d["beta_n"] = d.beta_n.fillna(0).astype(int)
    counts = {"pack_symbol_sessions_good": int(len(d)), "break_sessions": int(d.brk.sum()),
              "break_symbols": int(d.symbol[d.brk].nunique())}
    d = d[d.gidx >= 20].copy()
    with np.errstate(all="ignore"):
        base = (d.n_daily >= 20) & (d.prev_close >= 5) & (d.atr14 / d.prev_close >= 0.01) & (d.adv20 >= ADV_E)
    cover = (d.n20 >= 15) & d.has_late5
    counts.update(base_rows=int(base.sum()), base_dropped_break_hold=int((base & d.brk_hold).sum()),
                  base_dropped_coverage=int((base & ~d.brk_hold & ~cover).sum()))
    counts["break_list"] = d[base & d.brk][["session", "symbol"]].assign(
        open_over_prev_close=(d.open / d.prev_close)[base & d.brk].round(4)).to_dict("records")
    u = d[base & ~d.brk_hold & cover].copy()
    u["split"] = u.session.map(blk)
    u["dev_part"] = u.session.map(dpart)
    u["tier"] = u.session.map(tier)
    u["shock"] = (u.session >= SHOCK[0]) & (u.session <= SHOCK[1])
    u["elig95"] = u.adv20 >= ADV_95
    u["prev_is_lag1"] = u.prev_gidx == u.gidx - 1
    u["hist_gap"] = u.span20 != 20
    # ---- baseline features (raw) ----
    u["atr_pct"] = u.atr14 / u.prev_close
    u["ladv"] = np.log(u.adv20)
    u["prng"] = u.tr_prev / u.atr14
    u["rr5"] = u.tr5_prev / u.atr14
    u["pdv"] = u.dv_prev / u.adv20
    u["gap_signed"] = (u.o930 - u.prev_close) / u.atr14
    u["gap"] = u.gap_signed.abs()
    u["or20"] = (u.hi20 - u.lo20) / u.atr14
    with np.errstate(all="ignore"):
        u["rvol20"] = np.where(u.vol20_mean20 > 0, u.vol20 / u.vol20_mean20, np.nan)
    u["fo20_signed"] = (u.c950 - u.o930) / u.atr14
    u["fo20"] = u.fo20_signed.abs()
    u["one_r"] = 0.25 * u.atr14
    u = u.merge(W_cat_frame(W, good), on=["session", "symbol"], how="left")
    u = u.sort_values(["gidx", "symbol"]).reset_index(drop=True)
    # ---- per-session ranks: baseline percentiles, catalogue ranks ----
    gs = u.groupby("gidx", sort=False)
    for f in BASE9:
        u[f"{f}_pr"] = gs[f].transform(pct_rank)
        u[f"{f}_miss"] = u[f].isna()
    u["rr5_q5"] = np.minimum((u.rr5_pr * 5).astype(int), 4)
    u["or20_q5"] = np.minimum((u.or20_pr * 5).astype(int), 4)
    u["atr_t3"] = np.minimum((u.atr_pct_pr * 3).astype(int), 2)
    u["n_E"] = gs.symbol.transform("size")
    u["n_E95"] = gs.elig95.transform("sum")
    for s in "ud":
        u[f"mv_{s}_atr"] = u[f"mv_{s}"] / u.atr14            # best 90-minute move from 09:50, ATR units
        u[f"fmv_{s}_atr"] = u[f"fmv_{s}"] / u.atr14          # same from 09:35 (CATFULL)
        u[f"mv_{s}_pct"] = u[f"mv_{s}"] / u[f"decpx_{s}"]    # the ATR-best move expressed in %
    sym = u.symbol.to_numpy().astype(str)
    allok = np.ones(len(u), bool)
    e95 = u.elig95.to_numpy()
    for col, src, ok in (("rank_{s}", "mv_{s}_atr", allok), ("prank_{s}", "pmv_{s}", allok),
                         ("rank95_{s}", "mv_{s}_atr", e95), ("frank_{s}", "fmv_{s}_atr", allok)):
        for s in "ud":
            r = np.zeros(len(u), int)
            v = u[src.format(s=s)].to_numpy(float)
            for _, ix in gs.indices.items():
                r[ix] = rank_desc(v[ix], sym[ix], ok[ix])
            u[col.format(s=s)] = r
    top = lambda c: (u[c] >= 1) & (u[c] <= 25)  # noqa: E731
    u["y_up"], u["y_dn"] = top("rank_u"), top("rank_d")
    u["y"] = u.y_up | u.y_dn
    u["y_pct_up"], u["y_pct_dn"] = top("prank_u"), top("prank_d")
    u["y_pct"] = u.y_pct_up | u.y_pct_dn
    u["y95_up"], u["y95_dn"] = top("rank95_u"), top("rank95_d")
    u["y95"] = u.y95_up | u.y95_dn
    u["yfull_up"], u["yfull_dn"] = top("frank_u"), top("frank_d")
    u["yfull"] = u.yfull_up | u.yfull_dn
    add_flags(u, len(good))
    if classes is not None:
        u = u.merge(classes, on="symbol", how="left")
        u["class_known"] = u.kind.notna()
        u["etb"] = u.etb.fillna(False).astype(bool)
        u["kind"] = u.kind.fillna("UNKNOWN")
        u["lev_inv"] = u.kind.isin(["LEVLONG", "INVERSE"])
    with np.errstate(all="ignore"):
        u["ssr_prev"] = u.low_prev <= 0.90 * u.close_prev2
        u["ssr_today"] = u.lo_pre_e <= 0.90 * u.prev_close       # low of today's bars before the entry bar
    u["ssr"] = u.ssr_prev.fillna(False) | u.ssr_today.fillna(False)
    return u, counts


def W_cat_frame(W: dict, good: list[str]) -> pd.DataFrame:
    return pd.concat([W["cat"][s].assign(session=s) for s in good[20:]], ignore_index=True)


def add_flags(u: pd.DataFrame, n_good: int) -> None:
    """Repeat flags from the catalogue lists of PRIOR good sessions only (lag k = good index - k)."""
    syms = np.unique(u.symbol.to_numpy().astype(str))
    si = pd.Series(np.arange(len(syms)), index=syms)
    r, c = u.gidx.to_numpy(), si.reindex(u.symbol).to_numpy()

    def mat(col, fill, dtype):
        M = np.full((n_good, len(syms)), fill, dtype)
        M[r, c] = u[col].to_numpy()
        return M
    E = np.zeros((n_good, len(syms)), bool)
    E[r, c] = True
    Mu, Md = mat("y_up", False, bool), mat("y_dn", False, bool)
    Vu, Vd = mat("mv_u_atr", np.nan, float), mat("mv_d_atr", np.nan, float)
    Ru, Rd = mat("rank_u", 0, int), mat("rank_d", 0, int)
    M95, MF = mat("y95", False, bool), mat("yfull", False, bool)
    n = len(u)
    cnt = np.zeros(n, int)
    cnt95 = np.zeros(n, int)
    cntf = np.zeros(n, int)
    lag_last = np.zeros(n, int)
    last_side = np.zeros(n, int)
    both_day = np.zeros(n, bool)
    last_rank = np.zeros(n, int)
    last_move = np.full(n, np.nan)
    sides = np.zeros((n, 5), int)                          # member side per lag (larger ATR move if both), 0 = none
    for k in LAGS:
        ok = r - k >= 0
        rr = np.maximum(r - k, 0)
        el = ok & E[rr, c]
        mu, md = ok & Mu[rr, c], ok & Md[rr, c]
        vu, vd = np.where(el, Vu[rr, c], np.nan), np.where(el, Vd[rr, c], np.nan)
        ru, rd = np.where(el, Ru[rr, c], 0), np.where(el, Rd[rr, c], 0)
        mem = mu | md
        side = np.where(mu & md, np.where(vu >= vd, 1, -1), np.where(mu, 1, np.where(md, -1, 0)))
        u[f"elig_{k}"], u[f"mem_{k}"], u[f"mem_up_{k}"], u[f"mem_dn_{k}"] = el, mem, mu, md
        u[f"side_{k}"] = side
        u[f"mv_up_{k}"], u[f"mv_dn_{k}"], u[f"rank_up_{k}"], u[f"rank_dn_{k}"] = vu, vd, ru, rd
        with np.errstate(invalid="ignore"):
            # DB8 side rule for any name eligible on the lag session: the larger of its own best up / down move
            u[f"bside_{k}"] = np.where(el & np.isfinite(vu) & np.isfinite(vd), np.where(vu >= vd, 1, -1),
                                       np.where(el & np.isfinite(vu), 1, np.where(el & np.isfinite(vd), -1, 0)))
        u[f"mem95_{k}"], u[f"memfull_{k}"] = ok & M95[rr, c], ok & MF[rr, c]
        cnt += mem
        cnt95 += u[f"mem95_{k}"].to_numpy()
        cntf += u[f"memfull_{k}"].to_numpy()
        first = mem & (lag_last == 0)
        lag_last[first] = k
        last_side[first] = side[first]
        both_day[first] = (mu & md)[first]
        last_rank[first] = np.where(side > 0, ru, rd)[first]
        last_move[first] = np.where(side > 0, vu, vd)[first]
        sides[:, k - 1] = side
    u["CNT5"], u["REP5"] = cnt, cnt > 0
    u["CNT5_95"], u["REP5_95"], u["CNT5_full"], u["REP5_full"] = cnt95, cnt95 > 0, cntf, cntf > 0
    u["lag_last"], u["last_side"], u["both_day"] = lag_last, last_side, both_day
    u["last_rank"], u["last_move_atr"] = last_rank, last_move
    # pattern (CNT5 >= 2): SAME = every appearance on one side (a both-sides session breaks it); else MIXED;
    # FLIP = the two most recent appearances on opposite sides (by member side).
    bothany = np.zeros(n, bool)
    for k in LAGS:
        bothany |= (u[f"mem_up_{k}"] & u[f"mem_dn_{k}"]).to_numpy()
    has_u, has_d = (sides == 1).any(axis=1), (sides == -1).any(axis=1)
    same = (cnt >= 2) & ~bothany & ~(has_u & has_d)
    pat = np.where(cnt >= 2, np.where(same, "SAME", "MIXED"), "")
    flip = np.zeros(n, bool)
    for i in np.flatnonzero(cnt >= 2):
        s2 = sides[i][sides[i] != 0][:2]
        flip[i] = s2[0] != s2[1]
    u["pattern"], u["flip"] = pat, flip
    # H: long-run membership rate from sessions s-6 and earlier, (k + 2) / (n + 50)
    cE = np.cumsum(E, axis=0)
    cM = np.cumsum(Mu | Md, axis=0)
    ok = r - 6 >= 0
    rr = np.maximum(r - 6, 0)
    hn = np.where(ok, cE[rr, c], 0)
    hk = np.where(ok, cM[rr, c], 0)
    u["H_n"], u["H_k"] = hn, hk
    u["H"] = (hk + 2.0) / (hn + 50.0)
    u["H_pr"] = u.groupby("gidx", sort=False).H.transform(pct_rank)
    u["side_sign"] = last_side


# Columns known at 09:50:00 ET of the row's session (the look-ahead check compares exactly these).
def feature_cols(u: pd.DataFrame) -> list[str]:
    f = ["session", "gidx", "symbol", "split", "dev_part", "tier", "shock", "elig95", "prev_is_lag1", "n_daily",
         "prev_close", "prev_gidx", "span20", "hist_gap", "atr14", "adv20", "tr_prev", "tr5_prev", "dv_prev", "vol20_mean20", "low_prev",
         "close_prev2", "beta", "beta_n", "n20", "has_late5", "m_o930", "o930", "hi20", "lo20", "vol20", "c950",
         "gap_signed", "fo20_signed", "one_r", "rr5_q5", "or20_q5", "atr_t3", "n_E", "n_E95", "CNT5", "REP5",
         "CNT5_95", "REP5_95", "CNT5_full", "REP5_full", "lag_last", "last_side", "both_day", "last_rank",
         "last_move_atr", "pattern", "flip", "H_n", "H_k", "H", "H_pr", "side_sign", "ssr_prev"]
    f += list(BASE9) + [f"{x}_pr" for x in BASE9] + [f"{x}_miss" for x in BASE9]
    for k in LAGS:
        f += [f"{p}_{k}" for p in ("elig", "mem", "mem_up", "mem_dn", "side", "mv_up", "mv_dn", "rank_up",
                                   "rank_dn", "bside", "mem95", "memfull")]
    return [c for c in f if c in u.columns] + [c for c in ("etb", "kind", "class_known", "lev_inv") if c in u.columns]


def add_outcomes(u: pd.DataFrame, W: dict) -> None:
    """Forward moves from the entry (>= 09:51), SPY-beta-adjusted, in ATR units; UNSIGNED (long direction):
    multiply by side_sign for the event's direction."""
    n = len(u)
    ses = u.session.to_numpy()
    spyO = {s: W["spy"][s]["O"] for s in W["spy"]}
    spyC = {s: W["spy"][s]["C"] for s in W["spy"]}
    spyL = {s: K3.last_index(~np.isnan(spyC[s])) for s in spyC}

    def spy_open(m):            # SPY open of the bar at minute m (else its last close before m, flagged)
        o = np.full(n, np.nan)
        isopen = np.zeros(n, bool)
        for i in range(n):
            if m[i] < 0:
                continue
            s = ses[i]
            v = spyO[s][m[i]]
            if np.isfinite(v):
                o[i], isopen[i] = v, True
            else:
                li = spyL[s][m[i] - 1]
                o[i] = spyC[s][li] if li >= 0 else np.nan
        return o, isopen

    def spy_close(m):           # SPY close of its last bar starting <= minute m
        o = np.full(n, np.nan)
        for i in range(n):
            if m[i] < 0:
                continue
            s = ses[i]
            li = spyL[s][m[i]]
            o[i] = spyC[s][li] if li >= 0 else np.nan
        return o
    beta, atr = u.beta.to_numpy(float), u.atr14.to_numpy(float)
    for sfx in ("", "_5"):
        m_e, p_e = u[f"m_e{sfx}"].to_numpy(), u[f"p_e{sfx}"].to_numpy(float)
        se, isopen = spy_open(m_e)
        u[f"spy_e{sfx}"], u[f"spy_e_is_open{sfx}"] = se, isopen
        for h in (("60", "90", "cl") if sfx == "" else ("90", "cl")):
            key = f"{h}{sfx}"
            px, mx = u[f"px{key}"].to_numpy(float), u[f"mx{key}"].to_numpy()
            sh = spy_close(mx)
            with np.errstate(all="ignore"):
                lr, ls = np.log(px / p_e), np.log(sh / se)
            u[f"valid{key}"] = np.isfinite(lr) & np.isfinite(ls)
            u[f"lr{key}"], u[f"spy_lr{key}"] = lr, ls
            u[f"raw{key}"] = lr * p_e / atr
            u[f"adj{key}"] = (lr - beta * ls) * p_e / atr


def add_costs_trades(u: pd.DataFrame, out: str) -> None:
    """Costs at the entry price and the two-sided trade form (1R = 0.25 x atr14, 1R stop on 1-minute lows / highs
    from the entry bar, stop first, gap through -> the bar open, time exit at 90 minutes).  tl_* = long,
    ts_* = short.  Engine label: "KH-04 bar-return event study with costs"."""
    n = len(u)
    res = {k: np.full(n, np.nan) for k in ("cost_lr8_ps", "cost_lr8_base_ps", "cost_lr8_mkt_ps", "tl_gross_R",
                                           "tl_R_lr8", "tl_R_strict", "ts_gross_R", "ts_R_lr8", "ts_R_strict",
                                           "tl_stop_min", "ts_stop_min", "tl_fill", "ts_fill")}
    stp = {"tl_stopped": np.zeros(n, bool), "ts_stopped": np.zeros(n, bool)}
    p_e, m_e = u.p_e.to_numpy(float), u.m_e.to_numpy()
    one_r, px90 = u.one_r.to_numpy(float), u.px90.to_numpy(float)
    for s, ix in u.groupby("session", sort=False).indices.items():
        base, mkt = K3.lr8_parts(p_e[ix], dt.date.fromisoformat(s))
        res["cost_lr8_base_ps"][ix], res["cost_lr8_mkt_ps"][ix], res["cost_lr8_ps"][ix] = base, mkt, base + mkt
        z = np.load(os.path.join(out, "win", f"{s}.npz"))
        pos = pd.Series(np.arange(len(z["syms"])), index=z["syms"].astype(str)).reindex(u.symbol.to_numpy()[ix])
        have = pos.notna().to_numpy() & (m_e[ix] >= 0) & np.isfinite(px90[ix])
        j, p = ix[have], pos.to_numpy()[have].astype(int)
        O, H, L = z["O"][p], z["H"][p], z["L"][p]
        cols = np.arange(W0, W1 + 1)[None, :]
        w = (cols >= m_e[j][:, None]) & (cols <= (m_e[j] + 89)[:, None]) & np.isfinite(L)
        strict = K3.strict_cost_per_share(p_e[j])
        for tag, sd in (("tl", 1.0), ("ts", -1.0)):
            stop_px = p_e[j] - sd * one_r[j]
            hit = w & ((L <= stop_px[:, None]) if sd > 0 else (H >= stop_px[:, None]))
            anyh = hit.any(axis=1)
            jj = hit.argmax(axis=1)
            o_hit = O[np.arange(len(j)), jj]
            fill = np.where(sd > 0, np.minimum(o_hit, stop_px), np.maximum(o_hit, stop_px))
            fill = np.where(anyh, fill, np.nan)
            stop_cost = np.maximum(0.02, 4e-4 * fill)
            gross = np.where(anyh, sd * (fill - p_e[j]), sd * (px90[j] - p_e[j]))
            res[f"{tag}_gross_R"][j] = gross / one_r[j]
            # LR8: a stop exit pays the stop cost in place of the market-exit slip; LR8-strict: on top
            res[f"{tag}_R_lr8"][j] = (gross - base[have] - np.where(anyh, stop_cost, mkt[have])) / one_r[j]
            res[f"{tag}_R_strict"][j] = (gross - strict - np.where(anyh, stop_cost, 0.0)) / one_r[j]
            res[f"{tag}_stop_min"][j] = np.where(anyh, W0 + jj, np.nan)
            res[f"{tag}_fill"][j] = fill
            stp[f"{tag}_stopped"][j] = anyh
    u["cost_lr8_bp"] = res["cost_lr8_ps"] / p_e * 1e4
    u["cost_strict_bp"] = K3.strict_cost_per_share(p_e) / p_e * 1e4
    u["cost_lr8_R"] = res["cost_lr8_ps"] / one_r
    u["cost_strict_R"] = K3.strict_cost_per_share(p_e) / one_r
    u["cost_tier"] = np.where(np.isfinite(p_e), np.where(u.cost_strict_bp <= 10, "low", "high"), "")
    for tag in ("tl", "ts"):
        u[f"{tag}_valid"] = np.isfinite(res[f"{tag}_gross_R"])
        u[f"{tag}_stopped"] = stp[f"{tag}_stopped"]
        for k in ("gross_R", "R_lr8", "R_strict", "stop_min", "fill"):
            u[f"{tag}_{k}"] = res[f"{tag}_{k}"]


def match_controls(u: pd.DataFrame, key: str, cnt_col: str = "CNT5", elig_col: str | None = None,
                   prefix: str = "ctrl", keep_pairs: bool = True) -> pd.DataFrame | None:
    """PREREG section 5 matched control, built for EVERY row of E(s) with a valid entry and exit at `key`:
    pool = other names of the session with cnt_col = 0, valid at `key`, same rr5 quintile and atr_pct tercile;
    the 5 nearest by |or20 difference| (ties A-Z); fewer than 5 -> all; none -> no control (counted).
    Writes <prefix>_n<key>, <prefix>_adj<key>, <prefix>_raw<key> (UNSIGNED means: multiply by the event's side)."""
    n = len(u)
    valid = u[f"valid{key}"].to_numpy()
    if elig_col:
        valid = valid & u[elig_col].to_numpy()
    cnt0 = u[cnt_col].to_numpy() == 0
    or20, adj, raw = u.or20.to_numpy(float), u[f"adj{key}"].to_numpy(float), u[f"raw{key}"].to_numpy(float)
    sym = u.symbol.to_numpy().astype(str)
    nc = np.zeros(n, int)
    ca, cr = np.full(n, np.nan), np.full(n, np.nan)
    rows = []
    cell = u.gidx.to_numpy() * 100 + u.rr5_q5.to_numpy() * 10 + u.atr_t3.to_numpy()
    for _, ix in pd.Series(np.arange(n)).groupby(cell).indices.items():
        ev = ix[valid[ix]]
        pool = ix[valid[ix] & cnt0[ix]]
        if not len(ev) or not len(pool):
            continue
        pool = pool[np.argsort(sym[pool], kind="stable")]              # A-Z, so a stable sort breaks ties A-Z
        D = np.abs(or20[ev][:, None] - or20[pool][None, :])
        D[ev[:, None] == pool[None, :]] = np.inf                       # never its own control
        order = np.argsort(D, axis=1, kind="stable")[:, :5]
        dd = np.take_along_axis(D, order, axis=1)
        ok = np.isfinite(dd)
        nc[ev] = ok.sum(axis=1)
        with np.errstate(all="ignore"):
            ca[ev] = np.where(ok, adj[pool][order], 0.0).sum(axis=1) / ok.sum(axis=1)
            cr[ev] = np.where(ok, raw[pool][order], 0.0).sum(axis=1) / ok.sum(axis=1)
        if not keep_pairs:
            continue
        a, b = np.nonzero(ok)
        rows.append(pd.DataFrame({"i": ev[a], "ctrl_rank": b + 1, "j": pool[order[a, b]], "d_or20": dd[a, b]}))
    u[f"{prefix}_n{key}"], u[f"{prefix}_adj{key}"], u[f"{prefix}_raw{key}"] = nc, ca, cr
    if not keep_pairs:
        return None
    c = pd.concat(rows, ignore_index=True)
    return pd.DataFrame({"split": u.split.to_numpy()[c.i], "session": u.session.to_numpy()[c.i], "key": key,
                         "pool": cnt_col, "symbol": sym[c.i], "ctrl_rank": c.ctrl_rank, "ctrl_symbol": sym[c.j],
                         "d_or20": c.d_or20})


def load_classes() -> pd.DataFrame:
    c = pd.read_csv(os.path.join(ROOT, "research", "explorer", "2026-12-26-B-tradable-shorts", "results",
                                 "classes.csv"))
    c["etb"] = c.etb.astype(str).str.lower() == "true"
    return c[["symbol", "etb", "kind"]].drop_duplicates("symbol")


def add_earnings(u: pd.DataFrame, good: list[str]) -> None:
    """Descriptive only (DA12): calendar date of an earnings headline = this session or the prior good session.
    Calendar starts 2026-04-29; the flag is empty (False) before 2026-05-13.  NOT a model feature: an intraday
    headline dated today may come after 09:50."""
    e = pd.read_csv(os.path.join(ROOT, "research", "earnings_cal_1222", "earnings_calendar.csv"),
                    usecols=["symbol", "event_ts_et"])
    e["date"] = e.event_ts_et.astype(str).str[:10]
    assert e.date.min() >= "2025-03-01"
    keys = set(zip(e.symbol.astype(str), e.date))
    prev = {s: good[i - 1] for i, s in enumerate(good) if i > 0}
    ses, sym = u.session.to_numpy(), u.symbol.to_numpy().astype(str)
    covered = ses >= "2026-05-13"
    u["earn_cal_covered"] = covered
    u["earn_today"] = np.array([(sym[i], ses[i]) in keys for i in range(len(u))]) & covered
    u["earn_prev"] = np.array([(sym[i], prev.get(ses[i], "")) in keys for i in range(len(u))]) & covered
    u["earn_win"] = u.earn_today | u.earn_prev


def write_split(out: str, stem: str, df: pd.DataFrame) -> None:
    df.to_parquet(os.path.join(out, f"{stem}.parquet"), index=False)
    for sp in ("dev", "holdout"):
        df[df.split == sp].to_parquet(os.path.join(out, f"{stem}_{sp}.parquet"), index=False)
    log(f"{stem}: rows {len(df)} " + json.dumps(df.split.value_counts().to_dict()))


def assemble(out: str) -> None:
    assets = K3.list_assets(out)
    st = session_table(out, assets)
    st.to_csv(os.path.join(out, "sessions.csv"), index=False)          # written BEFORE any outcome is computed
    log("sessions: " + json.dumps(st.groupby(["block", "excluded"]).size().rename("n").reset_index()
                                  .to_dict("records")))
    assert pd.to_datetime(st.footer_min_utc).min() >= pd.Timestamp("2025-03-01", tz="UTC")
    good = st[st.good].session.tolist()
    W = load_world(out, good)
    u, counts = build_universe(W, st, load_classes())
    feats = feature_cols(u)
    add_earnings(u, good)
    add_outcomes(u, W)
    add_costs_trades(u, out)
    ctr = [match_controls(u, k) for k in ("90", "cl")]                 # pair lists kept for 90 minutes and CLOSE
    for k in HKEYS[2:]:
        match_controls(u, k, keep_pairs=False)
    match_controls(u, "90", cnt_col="CNT5_95", elig_col="elig95", prefix="ctrl95", keep_pairs=False)
    sgn = u.side_sign.to_numpy()
    for k in HKEYS:                                                    # excess e_h, signed by last_side (REP5 rows)
        u[f"e{k}"] = np.where(u.REP5, sgn * (u[f"adj{k}"] - u[f"ctrl_adj{k}"]), np.nan)
    drop = [c for c in u.columns if c[:2] in ("pm", "fm") and c[:3] in ("pmd", "pme", "fmd", "fme")] + \
           [c for c in u.columns if c.startswith(("pextpx", "pdecpx", "fextpx", "fdecpx"))]
    u = u.drop(columns=drop + ["tr", "brk", "brk_hold", "m_first", "m_last"])
    # TODAY's own full-session daily bar is NOT known at 09:50: prefixed day_ so nobody takes it for a feature
    u = u.rename(columns={k: f"day_{k}" for k in ("open", "high", "low", "close", "volume", "dv", "n_bars")})
    json.dump({"feature_cols": feats, "counts": counts}, open(os.path.join(out, "build_counts.json"), "w"), indent=1)
    write_split(out, "universe", u)
    write_split(out, "controls", pd.concat(ctr, ignore_index=True))
    cat = []
    for s, side in (("u", "up"), ("d", "down")):
        x = u[u[f"rank_{s}"].between(1, 50)]
        cat.append(pd.DataFrame({"split": x.split, "session": x.session, "tier": x.tier, "symbol": x.symbol,
                                 "side": side, "rank": x[f"rank_{s}"], "top25": x[f"rank_{s}"] <= 25,
                                 "move_atr": x[f"mv_{s}_atr"], "move_pct": x[f"mv_{s}_pct"],
                                 "m_dec": x[f"mdec_{s}"], "m_ext": x[f"mext_{s}"], "dec_px": x[f"decpx_{s}"],
                                 "ext_px": x[f"extpx_{s}"], "atr14": x.atr14, "adv20": x.adv20,
                                 "rank95": x[f"rank95_{s}"], "rank_pct": x[f"prank_{s}"],
                                 "rank_full": x[f"frank_{s}"], "n_E": x.n_E}))
    write_split(out, "catalogue", pd.concat(cat, ignore_index=True).sort_values(["session", "side", "rank"]))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["list", "reduce", "assemble"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "meta"), exist_ok=True)
    if a.stage == "list":
        K3.list_assets(a.out, refresh=True)
        return
    assets = K3.list_assets(a.out)
    if a.stage == "reduce":
        days = K3.pack_days(assets)
        i, n = map(int, a.shard.split("/"))
        days = [d for k, d in enumerate(days) if k % n == i]
        log(f"reduce: {len(days)} sessions (shard {a.shard})")
        for d in days:
            reduce_session(d, a.out, assets, a.force)
        log("reduce: shard finished")
    else:
        assemble(a.out)


if __name__ == "__main__":
    main()
