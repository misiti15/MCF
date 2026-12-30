#!/usr/bin/env python3
"""KQ-04 panel builder (PREREG.md sections 2-5, 10, 11).  Educational only - not financial advice.

Research only: reads public 1-minute / daily bar packs (GitHub Release assets) and, for the Live read-out,
the arena journals already copied to <out>/journals (read-only sqlite).  Writes ONLY to the scratch directory
given by --out.  No trade simulator, no orders, no config.  NOTHING IS SCORED: no statistic of any outcome
column is computed or printed beyond row and NaN counts.

Stages (run in this order):
  list      one `gh api` call per release tag -> <out>/meta/assets.json
  pass1     parallel, per session: 1min pack + the 1day pack it may use -> <out>/sym/<day>.parquet (one row per
            symbol: bars, first minute, first print, opening range, E5 bit mask over the 63 closes, daily
            features) + <out>/meta/<day>.json; raw packs deleted.
  mid       calendar K, trailing eligibility (E6, E7), liquidity cut points (FIT `elig` rows, features only),
            purge flags, first fitted session -> <out>/symx/<day>.parquet, symday.parquet, meta/mid.json
  lotlist   (symbol, date) of closed Live lots, 9 arena journals -> meta/lot_symdays.json (for live_x, R9)
  pass2     parallel workers re-read each 1min pack (deleted again) and return today's readings, outcomes and
            cross-sections; the parent consumes the sessions IN DATE ORDER, computes every trailing quantity
            from sessions strictly before the one in hand (shapes P1 / P3, per-stock shape P2, wr20), and writes
            per-month parts: panel_dev.parquet/, panel_hold_x.parquet/, panel_hold_y.parquet/, plus
            live_x.parquet, live_b5.parquet, shapes_dev.parquet, shapes_hold.parquet, sessions.csv,
            BUILD_LOG.md, meta/hashes.json
  lots      live_lots.parquet (closed lots, safe fields, R after LR8 costs via mcf.costs, identical signals
            once, decision-bar features joined from live_x).  Built, not scored.

LOCKED BLOCK 2024-11-01..2025-02-28: never downloaded, never read (`assert_unlocked`, the release-tag list,
the 1day footer check, and after every load).  RESERVED: no session on or after 2026-12-28 is touched;
LAST_DAY = 2026-12-23 is asserted on every date, after every pack load and on the journals.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import multiprocessing as mp
import os
import sqlite3
import subprocess
import sys
import time
import warnings

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

# ----------------------------------------------------------------------------------------------------------
# Fixed design (PREREG.md)
# ----------------------------------------------------------------------------------------------------------
REPO = "misiti15/mcf"
URL = "https://github.com/" + REPO + "/releases/download/{tag}/{name}"
LOCK_LO, LOCK_HI = dt.date(2024, 11, 1), dt.date(2025, 2, 28)
FIRST_DAY = dt.date(2025, 3, 3)            # first pack ever touched (warm-up start)
LAST_DAY = dt.date(2026, 12, 23)           # last usable session (PREREG section 2)
RESERVED_FROM = dt.date(2026, 12, 28)      # KQ-15 / KQ-17: never touched
LIVE_FROM = dt.date(2026, 10, 6)           # bars-<YYYY-MM> ("Live session bars") from here
DAILY_OWN_FROM = dt.date(2025, 5, 20)      # 1day packs of earlier sessions are NOT opened (donor instead)
FOOTER_MIN = dt.date(2025, 3, 1)           # footer check: min(ts) before this -> delete unopened
BLOCKS = [("WARM", dt.date(2025, 3, 3), dt.date(2025, 3, 31)),
          ("FIT", dt.date(2025, 4, 1), dt.date(2025, 12, 31)),
          ("VAL", dt.date(2026, 1, 2), dt.date(2026, 6, 30)),
          ("HOLD", dt.date(2026, 7, 1), dt.date(2026, 12, 23))]
NMIN = 390
TICK = 0.01
NK5 = 63                                    # five-minute closes 09:50..15:00
MT = 20 + 5 * np.arange(NK5)                # decision minute m_t (minutes from 09:30) of close k5
JB = 3 + np.arange(NK5)                     # index of the decision 5-minute bar (ends at minute m_t - 1)
EVEN = np.arange(0, 61, 2)                  # the 31 scored ten-minute closes 09:50..14:50
EVEN_MASK = int(sum(1 << int(k) for k in EVEN))
QS = ["fo", "ret15", "vwapd", "brange", "abs60", "r5"]   # shape quantities; slot s = k5 + 2 (r5 has k5 -2, -1)
NSLOT = NK5 + 2
SHAPE_WIN, SHAPE_MIN, SHRINK = 60, 20, 60.0
OWN_CAP = 5.0
R_CAP = 20.0
FOMC = {"2025-05-07", "2025-06-18", "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
        "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29", "2026-09-16", "2026-10-28",
        "2026-12-09"}
HOLIDAYS = {"2025-04-18", "2025-05-26", "2025-06-19", "2025-07-04", "2025-09-01", "2025-11-27", "2025-12-25",
            "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19", "2026-07-03",
            "2026-09-07", "2026-11-26"}
ARENA = ["mcf-data", "mcf-data-testing", "mcf-data-testing2", "mcf-data-explore1", "mcf-data-livelab",
         "mcf-data-testingd", "mcf-data-testinge", "mcf-data-testingf", "mcf-data-gen"]   # Graveyard not read

KEY_COLS = ["symbol", "session", "k5", "m_t", "bucket", "block", "purge", "tier"]
ELIG_COLS = ["p0", "atr14", "atr_pct", "liq", "dv_med20", "n_bars_sofar", "elig"]
TRIG_COLS = ["q0_fo", "q0_ret15", "q0_vwapd", "q0_brange", "q1_fo", "q1_ret15", "q1_vwapd", "q1_brange"]
SHAPE_COLS = ["g2_fo", "g2_ret15", "g2_vwapd", "g2_brange", "n_own"]
BASE_COLS = ["wr20", "wr_n20", "or20_r"]
COST_COLS = ["cost_stop_r", "cost_mkt_r"]
Y_COLS = ["p1", "fwd30_r", "fwd60_r", "fwd60s_r", "rng60_r", "n_bars_60", "y_floor"]
X_COLS = KEY_COLS + ELIG_COLS + TRIG_COLS + SHAPE_COLS + BASE_COLS + COST_COLS
PANEL_COLS = X_COLS + Y_COLS
assert len(PANEL_COLS) == 40 and len(set(PANEL_COLS)) == 40
LIVE_X_COLS = [c for c in X_COLS if c not in ("wr20", "wr_n20")]     # R8: no holdout outcome averages in live_x
I8 = {"k5", "bucket", "purge", "liq", "elig", "n_own", "wr_n20", "y_floor"}
I16 = {"m_t", "n_bars_sofar", "n_bars_60"}
DICT = {"symbol", "block", "tier"}
FALLBACK_A = ["atr_pct", "cost_stop_r", "cost_mkt_r"]
FALLBACK_B = ["n_bars_sofar", "wr_n20"]

PERTURB: dict = {}      # {date: ("from", m_from, factor) | ("ramp", amplitude)}; used ONLY by check_lookahead.py


def assert_unlocked(day: dt.date) -> None:
    """Hard stop: nothing inside the locked block, nothing before the first allowed pack, nothing after
    LAST_DAY (so nothing on or after the reserved 2026-12-28)."""
    assert not (LOCK_LO <= day <= LOCK_HI), f"LOCKED BLOCK date {day}: refused"
    assert day >= FIRST_DAY, f"{day} is before {FIRST_DAY}: refused (would need locked / unused data)"
    assert day <= LAST_DAY < RESERVED_FROM, f"{day} is after {LAST_DAY}: refused (reserved sessions)"


def block_of(day: dt.date) -> str:
    for name, lo, hi in BLOCKS:
        if lo <= day <= hi:
            return name
    return "NONE"


def tier_tag(day: dt.date) -> tuple[str, str]:
    if day >= LIVE_FROM:
        return "live", f"bars-{day:%Y-%m}"
    return "2y", f"bars2y-{day:%Y-%m}"


def bucket_of(k5: np.ndarray) -> np.ndarray:
    """B1 09:50-10:20, B2 10:30-11:20, B3 11:30-12:20, B4 12:30-13:20, B5 13:30-14:20, B6 14:30-.. (an odd
    close, live_x only, takes the bucket of the ten-minute close before it)."""
    return (1 + (k5 >= 8).astype(int) + (k5 >= 20) + (k5 >= 32) + (k5 >= 44) + (k5 >= 56)).astype(np.int8)


def log(msg: str) -> None:
    print(f"[{dt.datetime.now():%H:%M:%S}] {msg}", flush=True)


# ----------------------------------------------------------------------------------------------------------
# Release assets
# ----------------------------------------------------------------------------------------------------------
def month_tags() -> list[str]:
    tags, d = [], dt.date(2025, 3, 1)
    while d <= LAST_DAY:
        if d <= dt.date(2026, 10, 1):
            tags.append(f"bars2y-{d:%Y-%m}")
        if d >= dt.date(2026, 10, 1):
            tags.append(f"bars-{d:%Y-%m}")
        d = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    for t in tags:
        assert t.split("-", 1)[1] >= "2025-03", t
    return tags


def list_assets(out: str, refresh: bool = False) -> dict:
    path = os.path.join(out, "meta", "assets.json")
    if os.path.exists(path) and not refresh:
        return json.load(open(path))
    res = {}
    for tag in month_tags():
        r = subprocess.run(["gh", "api", f"repos/{REPO}/releases/tags/{tag}", "--jq",
                            '.assets[]|"\\(.name) \\(.size)"'], capture_output=True, text=True)
        if r.returncode != 0:
            log(f"list: tag {tag} not found ({r.stderr.strip()[:80]})")
            res[tag] = {}
            continue
        res[tag] = {ln.split()[0]: int(ln.split()[1]) for ln in r.stdout.splitlines() if ln.strip()}
        log(f"list: {tag}: {len(res[tag])} assets")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(res, open(path + ".tmp", "w"))
    os.replace(path + ".tmp", path)
    return res


def pack_days(assets: dict) -> list[dt.date]:
    """Every session with a 1min pack in its OWN tier's release, FIRST_DAY..LAST_DAY (never later)."""
    days, d = [], FIRST_DAY
    while d <= LAST_DAY:
        _, tag = tier_tag(d)
        if f"1min-{d}.parquet" in assets.get(tag, {}):
            days.append(d)
        d += dt.timedelta(days=1)
    return days


def download(assets: dict, kind: str, day: dt.date, out: str, dest: str | None = None) -> str:
    assert_unlocked(day)
    _, tag = tier_tag(day)
    name = f"{kind}-{day}.parquet"
    assert name in assets.get(tag, {}), f"asset {tag}/{name} not in the release"
    dest = dest or os.path.join(out, "raw", f"{os.getpid()}-{name}")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = f"{dest}.{os.getpid()}.tmp"
    r = None
    for attempt in range(5):
        r = subprocess.run(["curl", "-sSL", "--fail", "--retry", "5", "--retry-delay", "3", "-o", tmp,
                            URL.format(tag=tag, name=name)], capture_output=True, text=True)
        if r.returncode == 0 and os.path.getsize(tmp) == assets[tag][name]:
            os.replace(tmp, dest)
            return dest
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"download failed: {tag}/{name}: {r.stderr[:200]}")


# ----------------------------------------------------------------------------------------------------------
# Daily features (the session's own daily bar is EXCLUDED)
# ----------------------------------------------------------------------------------------------------------
def atr14_np(h, l, c):
    """ATR14 exactly as mcf/features.py atr(daily, n=14) on g = the last <= 30 daily bars: TR = max(H-L,
    |H-prevC|, |L-prevC|) (first bar of g: H-L), simple mean of the last 14 TR; NaN with fewer than 14."""
    if len(c) < 14:
        return np.nan
    tr = h - l
    pc = c[:-1]
    tr[1:] = np.maximum(tr[1:], np.maximum(np.abs(h[1:] - pc), np.abs(l[1:] - pc)))
    return float(np.mean(tr[-14:]))


def atr14_system(g: pd.DataFrame) -> float:
    """Literal transcription of the trading code (read only): mcf/features.py atr(daily, n=14)."""
    pc = g["close"].shift()
    tr = pd.concat([g["high"] - g["low"], (g["high"] - pc).abs(), (g["low"] - pc).abs()], axis=1).max(axis=1)
    return float(tr.rolling(14, min_periods=14).mean().iloc[-1])


def footer_min_date(path: str) -> dt.date:
    """Read ONLY the parquet footer statistics of `ts` (no data page is read)."""
    f = pq.ParquetFile(path)
    md = f.metadata
    i = f.schema_arrow.names.index("ts")
    mins = []
    for r in range(md.num_row_groups):
        st = md.row_group(r).column(i).statistics
        assert st is not None and st.has_min_max, "1day pack has no ts footer statistics"
        mins.append(st.min)
    return pd.Timestamp(min(mins)).tz_convert("America/New_York").date()


DAILY_COLS = ["symbol", "n_daily", "prev_close", "atr14", "dv_med20"]


def daily_features(path: str, day: dt.date) -> pd.DataFrame:
    """Per symbol from daily bars with FIRST_DAY <= ET date < day; g = the last 30 such bars."""
    d = pd.read_parquet(path)
    d["date"] = d["ts"].dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    assert d["date"].min().date() >= FOOTER_MIN, "daily rows before 2025-03-01 present: refused"
    assert d["date"].min().date() > LOCK_HI
    d = d[(d["date"] < pd.Timestamp(day)) & (d["date"] >= pd.Timestamp(FIRST_DAY))]
    if not len(d):
        return pd.DataFrame(columns=DAILY_COLS)
    assert d["date"].max().date() < day and d["date"].min().date() > LOCK_HI
    d["symbol"] = d["symbol"].astype(str)
    d = d.sort_values(["symbol", "date"]).drop_duplicates(["symbol", "date"], keep="last")
    rows = []
    sym = d["symbol"].to_numpy()
    h, l, c = (d[k].to_numpy(float) for k in ("high", "low", "close"))
    v = d["volume"].to_numpy(float)
    cut = np.flatnonzero(sym[1:] != sym[:-1]) + 1
    for a, b in zip(np.concatenate([[0], cut]), np.concatenate([cut, [len(sym)]])):
        a = max(a, b - 30)
        hh, ll, cc, vv = h[a:b], l[a:b], c[a:b], v[a:b]
        rows.append((sym[a], b - a, cc[-1], atr14_np(hh.copy(), ll, cc), float(np.median((cc * vv)[-20:]))))
    return pd.DataFrame(rows, columns=DAILY_COLS)


def get_daily(assets: dict, day: dt.date, out: str, days_all: list[dt.date]) -> tuple[pd.DataFrame, dict]:
    """Sessions before 2025-05-20 (warm-up included): the donor pack 1day-2025-05-20, rows dated before the
    session (their own packs are never downloaded).  Otherwise the session's own pack after the footer check;
    a pack failing the check is deleted unopened and the next session's pack is used."""
    info = {"daily_source": "none", "footer_checks": []}
    cands = [x for x in days_all if x >= max(day, DAILY_OWN_FROM)]
    for cand in cands[:10]:
        own = cand == day
        dest = os.path.join(out, "raw", f"{os.getpid()}-1day-{cand}.parquet") if own else \
            os.path.join(out, "raw", "donor", f"1day-{cand}.parquet")
        if not os.path.exists(dest):
            download(assets, "1day", cand, out, dest)
        mn = footer_min_date(dest)
        ok = mn >= FOOTER_MIN
        info["footer_checks"].append({"pack": f"1day-{cand}", "min_ts_et": str(mn), "ok": bool(ok)})
        if not ok:
            os.remove(dest)
            continue
        df = daily_features(dest, day)
        if own:
            os.remove(dest)
        info["daily_source"] = "own" if own else f"donor 1day-{cand}"
        return df, info
    raise RuntimeError(f"no usable 1day pack for {day}")


# ----------------------------------------------------------------------------------------------------------
# One session: 1-minute pack -> dense grid -> today's quantities
# ----------------------------------------------------------------------------------------------------------
def load_minute_grid(path: str, day: dt.date):
    """Dense (symbol x 390) arrays of the ACTUAL bars (NaN = no trade bar that minute).  Stamps are bar STARTS
    in UTC, converted to America/New_York; every bar must be dated `day`."""
    assert_unlocked(day)
    m = pd.read_parquet(path)
    et = m["ts"].dt.tz_convert("America/New_York")
    assert len(m) and (et.dt.date == day).all(), f"bars not dated {day} in the 1min pack"
    assert et.dt.date.max() <= LAST_DAY
    utc_h = int(m["ts"].dt.hour.min())
    mm = (et.dt.hour * 60 + et.dt.minute - 570).to_numpy()
    n_raw = len(m)
    keep = (mm >= 0) & (mm < NMIN)
    n_out = int((~keep).sum())
    m, mm = m[keep], mm[keep]
    dup = m.duplicated(["symbol", "ts"], keep="last").to_numpy()
    n_dup = int(dup.sum())
    m, mm = m[~dup], mm[~dup]
    syms, code = np.unique(m["symbol"].astype(str).to_numpy(), return_inverse=True)
    n = len(syms)
    arr = {}
    for k in ("open", "high", "low", "close", "volume"):
        a = np.full((n, NMIN), np.nan)
        a[code, mm] = m[k].to_numpy(float)
        arr[k] = a
    badpx = ~(np.nan_to_num(arr["low"], nan=1.0) > 0)
    n_badpx = int(badpx.sum())
    for k in arr:
        arr[k][badpx] = np.nan
    if day in PERTURB:                                         # check_lookahead.py only
        p = PERTURB[day]
        if p[0] == "from":
            f = np.where(np.arange(NMIN) >= p[1], p[2], 1.0)
        else:
            f = 1.0 + p[1] * np.arange(NMIN) / NMIN * (1.0 + np.sin(np.arange(NMIN) / 17.0))
        for k in ("open", "high", "low", "close"):
            arr[k] = arr[k] * f[None, :]
        arr["volume"] = arr["volume"] * np.where(f != 1.0, 7.0, 1.0)[None, :]
    stats = {"n_bars_raw": n_raw, "n_outside_rth": n_out, "n_dup": n_dup, "n_badpx": n_badpx,
             "utc_hour_first_bar": utc_h}
    return syms, arr["open"], arr["high"], arr["low"], arr["close"], arr["volume"], stats


def filled_grid(O, H, L, C):
    """An actual bar keeps its OHLC; a missing minute after the first bar is a flat bar at the previous
    minute's close; minutes before the first bar are flat at the first bar's open (only used when the first
    bar is at m <= 4, i.e. before any decision time).  Forward information is never used."""
    n = C.shape[0]
    pres = ~np.isnan(C)
    idx = np.where(pres, np.arange(NMIN)[None, :], -1)
    last = np.maximum.accumulate(idx, axis=1)                 # last actual bar with index <= m
    m_first = np.where(pres.any(axis=1), pres.argmax(axis=1), NMIN)
    rows = np.arange(n)[:, None]
    first_open = O[np.arange(n), np.minimum(m_first, NMIN - 1)]
    prev = np.concatenate([np.full((n, 1), -1), last[:, :-1]], axis=1)
    flat = np.where(prev >= 0, C[rows, np.maximum(prev, 0)], first_open[:, None])
    Of, Hf, Lf, Cf = (np.where(pres, X, flat) for X in (O, H, L, C))
    return pres, last, m_first, Of, Hf, Lf, Cf


def window_range(pres, H, L, a, b):
    """(hi, lo, n bars) over ACTUAL bars with a <= m <= b; NaN when the window has no bar."""
    p = pres[:, a:b + 1]
    hi = np.where(p, H[:, a:b + 1], -np.inf).max(axis=1)
    lo = np.where(p, L[:, a:b + 1], np.inf).min(axis=1)
    nb = p.sum(axis=1)
    hi[nb == 0] = np.nan
    lo[nb == 0] = np.nan
    return hi, lo, nb


def today(O, H, L, C, V, want_y: bool = True) -> dict:
    """Everything that depends on TODAY's bars only.  Per symbol and five-minute close k5 (decision minute
    m_t = 20 + 5 k5): a reading uses bars with m <= m_t - 1 only; an outcome uses bars with m >= m_t only."""
    n = C.shape[0]
    rows = np.arange(n)
    pres, last, m_first, Of, Hf, Lf, Cf = filled_grid(O, H, L, C)
    ok_open = m_first <= 4
    Vf = np.where(pres, V, 0.0)
    H5 = Hf.reshape(n, 78, 5).max(axis=2)
    L5 = Lf.reshape(n, 78, 5).min(axis=2)
    C5 = Cf[:, 4::5]
    V5 = Vf.reshape(n, 78, 5).sum(axis=2)
    cv = np.cumsum(V5, axis=1)
    cpv = np.cumsum((H5 + L5 + C5) / 3.0 * V5, axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        VW = np.where(cv > 0, cpv / cv, np.nan)
    o_day = np.where(m_first < NMIN, O[rows, np.minimum(m_first, NMIN - 1)], np.nan)
    ml = last[:, MT - 1]
    p0 = np.where(ml >= (MT - 5)[None, :], C[rows[:, None], np.maximum(ml, 0)], np.nan)
    nsofar = np.cumsum(pres, axis=1)[:, MT - 1]
    Ck, Ck3, vw = C5[:, JB], C5[:, JB - 3], VW[:, JB]
    nanrow = np.where(ok_open, 1.0, np.nan)[:, None]
    with np.errstate(divide="ignore", invalid="ignore"):
        d = {"fo": Ck - o_day[:, None], "ret15": Ck - Ck3, "vwapd": Ck - vw, "brange": H5[:, JB] - L5[:, JB]}
        q0 = {"fo": Ck / o_day[:, None] - 1.0, "ret15": Ck / Ck3 - 1.0, "vwapd": (Ck - vw) / vw,
              "brange": (H5[:, JB] - L5[:, JB]) / Ck}
    for k in d:
        d[k] = d[k] * nanrow
        q0[k] = q0[k] * nanrow
    r5 = np.abs(C5[:, 1:66] - C5[:, 0:65]) * nanrow            # slots: k5 = -2..62 (bar j = k5 + 3)
    ho, lo_, no = window_range(pres, H, L, 0, 19)
    or_rng = np.where(no > 0, np.maximum(ho - lo_, TICK), np.nan)
    e5 = ok_open[:, None] & np.isfinite(p0) & (np.nan_to_num(p0) >= 2.0) & (nsofar >= 0.5 * MT[None, :])
    res = {"pres": pres, "m_first": m_first, "n_bars": pres.sum(axis=1), "o_day": o_day, "or_rng": or_rng,
           "p0": p0, "nsofar": nsofar, "e5": e5, "d": d, "q0": q0, "r5": r5, "H5": H5, "L5": L5}
    if not want_y:
        return res
    # ---- outcomes: ACTUAL bars with m >= m_t only (31 scored closes)
    nxt = np.minimum.accumulate(np.where(pres, np.arange(NMIN)[None, :], 10 ** 6)[:, ::-1], axis=1)[:, ::-1]
    y = {k: np.full((n, len(EVEN)), np.nan) for k in ("p1", "fwd30", "fwd60", "fwd60s", "rng60")}
    y["n_bars_60"] = np.zeros((n, len(EVEN)), np.int16)
    y["y_floor"] = np.zeros((n, len(EVEN)), np.int8)
    for i, k5 in enumerate(EVEN):
        mt = int(MT[k5])
        a = nxt[:, mt]
        has = a <= mt + 4
        p1 = np.where(has, O[rows, np.minimum(a, NMIN - 1)], np.nan)
        y["p1"][:, i] = p1
        for name, h in (("fwd30", 30), ("fwd60", 60)):
            e = last[:, mt + h - 1]
            y[name][:, i] = np.where(has, C[rows, np.maximum(e, 0)], np.nan) - p1
        a1 = nxt[:, mt + 1]                                    # S4: the whole window one minute later
        has1 = a1 <= mt + 5
        e = last[:, mt + 60]
        y["fwd60s"][:, i] = np.where(has1, C[rows, np.maximum(e, 0)] - O[rows, np.minimum(a1, NMIN - 1)], np.nan)
        hi, lo, nb = window_range(pres, H, L, mt, mt + 59)
        rng = np.where(nb > 0, hi - lo, 0.0)
        y["rng60"][:, i] = np.maximum(rng, TICK)
        y["n_bars_60"][:, i] = nb
        y["y_floor"][:, i] = rng < TICK
    res["y"] = y
    return res


def e5_to_mask(e5: np.ndarray) -> np.ndarray:
    return (e5.astype(np.int64) << np.arange(NK5, dtype=np.int64)[None, :]).sum(axis=1)


def mask_to_e5(mask: np.ndarray) -> np.ndarray:
    return ((mask[:, None] >> np.arange(NK5, dtype=np.int64)[None, :]) & 1).astype(bool)


# ----------------------------------------------------------------------------------------------------------
# pass 1
# ----------------------------------------------------------------------------------------------------------
_G: dict = {}


def _init(out, assets, days_all, perturb=None, kset=None, lots=None):
    _G.update(out=out, assets=assets, days_all=days_all, kset=kset or {}, lots=lots or {})
    if perturb:
        PERTURB.update(perturb)


def pass1_session(day: dt.date) -> str:
    out, assets, days_all = _G["out"], _G["assets"], _G["days_all"]
    assert_unlocked(day)
    meta_path = os.path.join(out, "meta", f"{day}.json")
    if os.path.exists(meta_path):
        return f"{day} skip"
    t0 = time.time()
    tier, tag = tier_tag(day)
    raw = download(assets, "1min", day, out)
    syms, O, H, L, C, V, stats = load_minute_grid(raw, day)
    os.remove(raw)
    t = today(O, H, L, C, V, want_y=False)
    pres = t["pres"]
    spy = np.flatnonzero(syms == "SPY")
    if len(spy):
        sp = np.flatnonzero(pres[spy[0]])
        spy_bars, spy_first, spy_last = int(len(sp)), int(sp[0]), int(sp[-1])
    else:
        spy_bars, spy_first, spy_last = 0, -1, -1
    n_late = int(pres[:, 330:].any(axis=1).sum())
    full = spy_bars >= 385 and spy_first == 0 and spy_last >= 388 and n_late >= 2000
    reason = "" if full else "; ".join(x for x in (
        f"SPY bars {spy_bars} < 385" if spy_bars < 385 else "",
        f"SPY first m {spy_first}" if spy_first != 0 else "",
        f"SPY last m {spy_last} < 388" if spy_last < 388 else "",
        f"symbols with a bar at m>=330: {n_late} < 2000" if n_late < 2000 else "") if x)
    daily, dinfo = get_daily(assets, day, out, days_all)
    s = pd.DataFrame({"symbol": syms, "n_bars": t["n_bars"].astype(np.int16), "m_first": t["m_first"].astype(np.int16),
                      "o_day": t["o_day"], "or_rng": t["or_rng"], "e5mask": e5_to_mask(t["e5"])})
    s = s.merge(daily, on="symbol", how="left")
    s["n_daily"] = pd.to_numeric(s["n_daily"]).fillna(0).astype(np.int16)
    for c in ("prev_close", "atr14", "dv_med20"):
        s[c] = pd.to_numeric(s[c]).astype(float)
    s.to_parquet(os.path.join(out, "sym", f"{day}.parquet"), compression="zstd", index=False)
    meta = {"session": str(day), "tier": tier, "release_tag": tag, "full": bool(full), "reason": reason,
            "spy_bars": spy_bars, "spy_first": spy_first, "spy_last": spy_last, "n_symbols": int(len(syms)),
            "n_late330": n_late, "pack_bytes": assets[tag][f"1min-{day}.parquet"],
            "n_daily_symbols": int(len(daily)), **stats, **dinfo}
    json.dump(meta, open(meta_path + ".tmp", "w"))
    os.replace(meta_path + ".tmp", meta_path)
    return f"{day} {tier} full={full} syms={len(syms)} daily={dinfo['daily_source']} {time.time() - t0:.1f}s"


def run_pass1(out: str, days: list[dt.date], workers: int, perturb=None) -> None:
    assets = list_assets(out)
    days_all = pack_days(assets)
    for sub in ("raw/donor", "sym", "meta"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    if any(d < DAILY_OWN_FROM for d in days):                 # donor pack fetched once, before the workers start
        dest = os.path.join(out, "raw", "donor", f"1day-{DAILY_OWN_FROM}.parquet")
        if not os.path.exists(dest):
            download(assets, "1day", DAILY_OWN_FROM, out, dest)
    for d in days:
        assert_unlocked(d)
    with mp.Pool(workers, initializer=_init, initargs=(out, assets, days_all, perturb)) as pool:
        for i, msg in enumerate(pool.imap_unordered(pass1_session, days)):
            if i % 20 == 0 or "skip" not in msg:
                log(f"pass1 {i + 1}/{len(days)} {msg}")
    log("pass1 finished")


# ----------------------------------------------------------------------------------------------------------
# mid: calendar, trailing eligibility, liquidity cuts
# ----------------------------------------------------------------------------------------------------------
def run_mid(out: str, days: list[dt.date], cuts_override: list[float] | None = None) -> dict:
    metas = {d: json.load(open(os.path.join(out, "meta", f"{d}.json"))) for d in days}
    sym = {d: pd.read_parquet(os.path.join(out, "sym", f"{d}.parquet")) for d in days}
    all_syms = np.array(sorted(set().union(*[set(s["symbol"]) for s in sym.values()])))
    col = pd.Series(np.arange(len(all_syms)), index=all_syms)
    ND, NS = len(days), len(all_syms)
    K = [d for d in days if metas[d]["full"]]
    kpos = {d: i for i, d in enumerate(K)}
    VALID = np.zeros((len(K), NS), bool)                      # valid session: first bar m <= 4 and >= 195 bars
    GAPBAD = np.zeros((len(K), NS), bool)                     # |ln(day open / prev_close)| > ln 1.5
    for d in K:
        s = sym[d]
        gi = col[s["symbol"]].to_numpy()
        VALID[kpos[d], gi] = ((s["m_first"] <= 4) & (s["n_bars"] >= 195)).to_numpy()
        with np.errstate(divide="ignore", invalid="ignore"):
            g = np.abs(np.log(s["o_day"].to_numpy(float) / s["prev_close"].to_numpy(float)))
        GAPBAD[kpos[d], gi] = np.nan_to_num(g, nan=0.0) > np.log(1.5)
    cv = np.concatenate([np.zeros((1, NS), np.int32), np.cumsum(VALID, axis=0, dtype=np.int32)])
    cg = np.concatenate([np.zeros((1, NS), np.int32), np.cumsum(GAPBAD, axis=0, dtype=np.int32)])
    frames = {}
    shape_sess = []                                           # K-sessions that have a shape cross-section
    for d in days:
        s = sym[d].copy()
        gi = col[s["symbol"]].to_numpy()
        pos = kpos[d] if d in kpos else sum(1 for x in K if x < d)       # K-sessions strictly before d
        s["gi"] = gi.astype(np.int32)
        s["n_valid20"] = (cv[pos, gi] - cv[max(0, pos - 20), gi]).astype(np.int8)
        s["adj_prev_ok"] = ((cg[pos, gi] - cg[max(0, pos - 14), gi]) == 0).astype(np.int8)
        with np.errstate(divide="ignore", invalid="ignore"):
            gap = np.abs(np.log(s["o_day"].to_numpy(float) / s["prev_close"].to_numpy(float)))
            apc = (s["atr14"] / s["prev_close"]).to_numpy(float)
        s["adj_ok"] = ((s["adj_prev_ok"] == 1) & (np.nan_to_num(gap, nan=np.inf) <= np.log(1.5))).astype(np.int8)
        base = (s["prev_close"] >= 2.0) & (s["dv_med20"] >= 5e6) & (np.nan_to_num(apc) >= 0.01)       # E3, E4
        s["elig_static"] = ((s["n_daily"] >= 21) & base).astype(np.int8)                              # E2-E4
        s["shape_static"] = ((s["n_daily"] >= 15) & base).astype(np.int8)                              # R1
        blk = block_of(d)
        s["symelig"] = ((s["elig_static"] == 1) & (s["n_valid20"] >= 15) & (s["adj_ok"] == 1)
                        & (s["m_first"] <= 4) & (d in kpos) & (blk in ("FIT", "VAL", "HOLD"))).astype(np.int8)
        frames[d] = s
        if d in kpos and int(((s["shape_static"] == 1) & (s["e5mask"] != 0)).sum()) >= 100:
            shape_sess.append(d)
    first_fit = None
    for d in K:
        if block_of(d) != "WARM" and sum(1 for x in shape_sess if x < d) >= SHAPE_MIN:
            first_fit = d
            break
    purge = {}
    for blk in ("VAL", "HOLD"):
        for d in [x for x in K if block_of(x) == blk][:5]:
            purge[d] = 1
    for d in K:
        if block_of(d) == "FIT" and (first_fit is None or d < first_fit):
            purge[d] = 2                                       # FIT session before the first fitted one (R1)
    # ---- liquidity cut points: dv_med20 over FIT `elig` rows (31 scored closes), features only
    pc = lambda m: np.array([bin(int(x) & EVEN_MASK).count("1") for x in m])
    vals, valsall = [], []
    for d in K:
        if block_of(d) != "FIT":
            continue
        s = frames[d]
        e = s[s["symelig"] == 1]
        rep = np.repeat(e["dv_med20"].to_numpy(float), pc(e["e5mask"].to_numpy()))
        valsall.append(rep)
        if purge.get(d, 0) == 0:
            vals.append(rep)
    cuts_fit = [float(x) for x in np.percentile(np.concatenate(vals), [100 / 3, 200 / 3])] if vals else None
    cuts_all = [float(x) for x in np.percentile(np.concatenate(valsall), [100 / 3, 200 / 3])] if valsall else None
    cuts = cuts_override or cuts_fit
    assert cuts is not None, "no FIT rows for the liquidity cuts: pass --cuts"
    os.makedirs(os.path.join(out, "symx"), exist_ok=True)
    sd, srows = [], []
    for d in days:
        s = frames[d]
        dv = s["dv_med20"].to_numpy(float)
        s["liq"] = np.where(np.isfinite(dv), (dv >= cuts[0]).astype(int) + (dv >= cuts[1]), -1).astype(np.int8)
        s.to_parquet(os.path.join(out, "symx", f"{d}.parquet"), compression="zstd", index=False)
        with np.errstate(divide="ignore", invalid="ignore"):
            or20_r = (s["or_rng"] / (0.25 * s["atr14"])).astype(np.float32)
        sd.append(pd.DataFrame({
            "symbol": s["symbol"], "session": np.datetime64(d), "atr14": s["atr14"], "prev_close": s["prev_close"],
            "dv_med20": s["dv_med20"].astype(np.float32), "o_day": s["o_day"], "or20_r": or20_r,
            "n_valid20": s["n_valid20"], "adj_ok": s["adj_ok"], "elig_static": s["elig_static"],
            "adj_prev_ok": s["adj_prev_ok"], "shape_static": s["shape_static"], "liq": s["liq"],
            "n_daily": s["n_daily"], "m_first": s["m_first"], "n_bars": s["n_bars"]}))
        me = metas[d]
        st = s[s["elig_static"] == 1]
        el = s[s["symelig"] == 1]
        inpanel = d in kpos and block_of(d) in ("FIT", "VAL", "HOLD")
        srows.append({"session": str(d), "tier": me["tier"], "release_tag": me["release_tag"],
                      "full": int(me["full"]), "reason": me["reason"], "spy_bars": me["spy_bars"],
                      "n_symbols": me["n_symbols"], "k_idx": kpos.get(d, -1), "block": block_of(d),
                      "purge": purge.get(d, 0), "fomc": int(str(d) in FOMC), "daily_source": me["daily_source"],
                      "n_rows": int(pc(st["e5mask"].to_numpy()).sum()) if inpanel else 0,
                      "n_elig": int(pc(el["e5mask"].to_numpy()).sum()) if inpanel else 0})
    x = pd.concat(sd, ignore_index=True)
    x["session"] = x["session"].dt.date
    assert x["session"].max() <= LAST_DAY and x["session"].min() >= FIRST_DAY
    x.to_parquet(os.path.join(out, "symday.parquet"), compression="zstd", index=False)
    pd.DataFrame(srows).to_csv(os.path.join(out, "sessions.csv"), index=False)
    mid = {"n_days": ND, "n_K": len(K), "n_symbols_all": NS, "cuts": cuts, "cuts_fit_purge0": cuts_fit,
           "cuts_all_fit_elig_rows": cuts_all, "cuts_override": bool(cuts_override),
           "first_fitted_session": str(first_fit), "n_shape_sessions_before_first_fit":
               sum(1 for x_ in shape_sess if first_fit and x_ < first_fit),
           "first_shape_session": str(shape_sess[0]) if shape_sess else None,
           "purge": {str(k): v for k, v in sorted(purge.items())}, "K": [str(d) for d in K]}
    json.dump(mid, open(os.path.join(out, "meta", "mid.json"), "w"), indent=1)
    np.save(os.path.join(out, "meta", "all_syms.npy"), all_syms)
    log(f"mid: {ND} sessions, {len(K)} FULL, {NS} symbols, cuts {cuts}, first fitted session {first_fit}, "
        f"first shape session {mid['first_shape_session']}")
    return mid


# ----------------------------------------------------------------------------------------------------------
# lot list (R9): only `symbol` and `date` are read here
# ----------------------------------------------------------------------------------------------------------
def run_lotlist(out: str) -> None:
    res: dict[str, set] = {}
    n = 0
    for b in ARENA:
        con = sqlite3.connect(f"file:{out}/journals/{b}.db?mode=ro", uri=True)
        kind = dict(con.execute("select id, kind from runs").fetchall())
        assert kind.get(1) == "paper", (b, kind)
        q = ("select symbol, date from trades where run_id = 1 and exit_time is not null and exit is not null "
             "and date >= ? and date <= ?")
        for s, d in con.execute(q, (str(LIVE_FROM), str(LAST_DAY))):
            assert str(LIVE_FROM) <= d <= str(LAST_DAY)
            res.setdefault(d, set()).add(s)
            n += 1
        con.close()
    json.dump({d: sorted(v) for d, v in sorted(res.items())}, open(os.path.join(out, "meta", "lot_symdays.json"), "w"))
    log(f"lotlist: {n} closed lots, {sum(len(v) for v in res.values())} symbol-sessions on {len(res)} dates")


# ----------------------------------------------------------------------------------------------------------
# pass 2: worker (today only) and parent (trailing, in date order)
# ----------------------------------------------------------------------------------------------------------
def pass2_session(day: dt.date) -> dict:
    out, assets = _G["out"], _G["assets"]
    lots = _G.get("lots", {})
    assert_unlocked(day)
    raw = download(assets, "1min", day, out)
    syms, O, H, L, C, V, _ = load_minute_grid(raw, day)
    os.remove(raw)
    sx = pd.read_parquet(os.path.join(out, "symx", f"{day}.parquet"))
    assert (sx["symbol"].to_numpy() == syms).all(), f"{day}: pack symbols differ from pass 1"
    t = today(O, H, L, C, V)
    assert (e5_to_mask(t["e5"]) == sx["e5mask"].to_numpy()).all(), f"{day}: E5 differs from pass 1"
    n = len(syms)
    is_k = bool(_G["kset"].get(day, False))
    blk = block_of(day)
    atr = sx["atr14"].to_numpy(float)
    atr = np.where(sx["n_daily"].to_numpy() >= 15, atr, np.nan)          # ATR14 "defined" = 15 daily bars (R1)
    unit = 0.25 * atr
    liq = sx["liq"].to_numpy()
    gi = sx["gi"].to_numpy()
    e5 = t["e5"]
    y = t["y"]
    with np.errstate(divide="ignore", invalid="ignore"):
        q1 = {k: t["d"][k] / atr[:, None] for k in QS[:4]}
        fwd = {k: np.clip(y[k] / unit[:, None], -R_CAP, R_CAP) for k in ("fwd30", "fwd60", "fwd60s")}
        rng60_r = y["rng60"] / unit[:, None]
        A = np.full((6, n, NSLOT), np.nan)
        for qi, k in enumerate(QS[:4]):
            A[qi, :, 2:] = np.abs(q1[k])
        A[4][:, 2 + EVEN] = np.abs(fwd["fwd60"])
        A[5] = t["r5"] / atr[:, None]
    res = {"day": day, "is_k": is_k, "n": n}
    # ---- cross-sections over shape-eligible rows (per liquidity third), K-sessions only
    xs_mean = np.full((6, 3, NSLOT), np.nan)
    xs_med = np.full((6, 3, NSLOT), np.nan)
    xs_n = np.zeros((6, 3, NSLOT), np.int32)
    if is_k:
        SR = np.zeros((n, NSLOT), bool)
        SR[:, 2:] = e5 & (sx["shape_static"].to_numpy() == 1)[:, None]
        SR[:, 0] = SR[:, 1] = SR[:, 2]                         # r5 at k5 = -2, -1: the rows of the 09:50 close
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            for g in range(3):
                Mg = SR & (liq == g)[:, None]
                for qi in range(6):
                    a = np.where(Mg, A[qi], np.nan)
                    xs_n[qi, g] = np.isfinite(a).sum(axis=0)
                    xs_mean[qi, g] = np.nanmean(a, axis=0)
                    xs_med[qi, g] = np.nanmedian(a, axis=0)
        # ---- own values for P2 (valid session, ATR14 defined), capped at 5 x the session's P1 cross-section mean
        v = ((sx["m_first"] <= 4) & (sx["n_bars"] >= 195)).to_numpy() & np.isfinite(atr) & (liq >= 0)
        vi = np.flatnonzero(v)
        cap = OWN_CAP * xs_mean[:4][:, liq[vi], 2:]            # [4, nv, 63]
        own = np.minimum(A[:4][:, vi, 2:], cap)
        own = np.where(np.isfinite(cap), own, np.nan)
        res.update(own_gi=gi[vi], own=own.astype(np.float32), wr=rng60_r[vi].astype(np.float32))
    res.update(xs_mean=xs_mean, xs_med=xs_med, xs_n=xs_n)

    def rows_of(mask2d, k5s):
        si, ci = np.nonzero(mask2d)
        k5 = k5s[ci]
        r = {"symbol": syms[si], "gi": gi[si], "k5": k5.astype(np.int8), "p0": t["p0"][si, k5], "atr14": atr[si],
             "dv_med20": sx["dv_med20"].to_numpy(float)[si], "liq": liq[si],
             "n_bars_sofar": t["nsofar"][si, k5].astype(np.int16),
             "or20_r": (t["or_rng"] / unit)[si]}
        for k in QS[:4]:
            r["q0_" + k] = t["q0"][k][si, k5]
            r["q1_" + k] = q1[k][si, k5]
        return r, si, ci

    if is_k and blk in ("FIT", "VAL", "HOLD"):
        r, si, ci = rows_of(e5[:, EVEN] & (sx["symelig"].to_numpy() == 1)[:, None], EVEN)
        r["elig"] = np.ones(len(si), np.int8)
        r.update(p1=y["p1"][si, ci], fwd30_r=fwd["fwd30"][si, ci], fwd60_r=fwd["fwd60"][si, ci],
                 fwd60s_r=fwd["fwd60s"][si, ci], rng60_r=rng60_r[si, ci], n_bars_60=y["n_bars_60"][si, ci],
                 y_floor=y["y_floor"][si, ci])
        res["panel"] = r
    if day >= LIVE_FROM and str(day) in lots:
        want = np.isin(syms, lots[str(day)]) & (t["m_first"] <= 4)
        allk = np.arange(NK5)
        r, si, ci = rows_of(want[:, None] & np.isfinite(t["p0"]) & (np.nan_to_num(t["p0"]) > 0), allk)
        r["elig"] = (e5[si, ci] & (sx["symelig"].to_numpy() == 1)[si]).astype(np.int8)
        res["live"] = r
        wi = np.flatnonzero(np.isin(syms, lots[str(day)]))
        has5 = t["pres"].reshape(n, 78, 5).any(axis=2)
        res["live_b5"] = pd.DataFrame({
            "symbol": np.repeat(syms[wi], 78), "session": day, "j": np.tile(np.arange(78, dtype=np.int8), len(wi)),
            "low5": t["L5"][wi].ravel().astype(np.float32), "high5": t["H5"][wi].ravel().astype(np.float32),
            "has_bar": has5[wi].ravel().astype(np.int8), "m_first": np.repeat(t["m_first"][wi], 78).astype(np.int16)})
        res["live_missing"] = sorted(set(lots[str(day)]) - set(syms[t["m_first"] <= 4]))
    return res


def norm_slots(qi: int) -> np.ndarray:
    return 2 + EVEN if qi == 4 else np.arange(2, NSLOT)


def shapes_from(hist_mean: list, hist_med: list):
    """P1 / P3 shapes from the cross-sections of the previous <= 60 K-sessions (the caller passes ONLY sessions
    strictly before the one in hand).  Returns P1[6,3,65], P3[6,3,65] (mean 1 over the norm slots), n[6,3]."""
    P1 = np.full((6, 3, NSLOT), np.nan)
    P3 = np.full((6, 3, NSLOT), np.nan)
    ns = np.zeros((6, 3), np.int16)
    if not hist_mean:
        return P1, P3, ns
    hm, hd = np.stack(hist_mean[-SHAPE_WIN:]), np.stack(hist_med[-SHAPE_WIN:])
    ns = np.isfinite(hm).any(axis=3).sum(axis=0).astype(np.int16)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m1, m3 = np.nanmean(hm, axis=0), np.nanmedian(hd, axis=0)
        for qi in range(6):
            sl = norm_slots(qi)
            for g in range(3):
                if ns[qi, g] >= SHAPE_MIN:
                    P1[qi, g] = m1[qi, g] / np.nanmean(m1[qi, g, sl])
                    P3[qi, g] = m3[qi, g] / np.nanmean(m3[qi, g, sl])
    return P1, P3, ns


class Trailing:
    """Everything that looks back over earlier sessions.  `features(...)` reads the state; `update(...)` folds
    a session in.  The parent always calls features(d) BEFORE update(d), and sessions arrive in date order."""

    def __init__(self, NS: int):
        self.NS = NS
        self.hist_mean, self.hist_med = [], []
        self.own_q: list = []                                  # last 60 K-sessions: (gi, own[4, nv, 63])
        self.SUM = np.zeros((4, NS, NK5))
        self.CNTQ = np.zeros((4, NS, NK5), np.int16)
        self.CNT = np.zeros(NS, np.int16)
        self.wr_q: list = []                                   # last 20 K-sessions: (gi, rng60_r[nv, 31])
        self.WSUM = np.zeros((NS, len(EVEN)))
        self.WCNT = np.zeros((NS, len(EVEN)), np.int16)

    def shapes(self):
        return shapes_from(self.hist_mean, self.hist_med)

    def g2(self, P1, gi, liq, k5):
        """Final shrunk P2 shape per row and quantity, and n_own."""
        u, inv = np.unique(gi, return_inverse=True)
        lu = np.zeros(len(u), int)
        lu[inv] = liq
        n = self.CNT[u].astype(float)
        w = (n / (n + SHRINK))[:, None]
        outv = {}
        with np.errstate(divide="ignore", invalid="ignore"), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            for qi, k in enumerate(QS[:4]):
                own = self.SUM[qi, u] / self.CNTQ[qi, u]
                osh = own / np.nanmean(own, axis=1)[:, None]
                p1 = np.where((lu >= 0)[:, None], P1[qi, np.maximum(lu, 0), 2:], np.nan)
                g = np.where((n >= SHAPE_MIN)[:, None] & np.isfinite(osh), w * osh + (1.0 - w) * p1, p1)
                outv["g2_" + k] = g[inv, k5]
        outv["n_own"] = np.minimum(self.CNT[gi], 127).astype(np.int8)
        return outv

    def wr20(self, gi, k5):
        ei = (k5 // 2).astype(int)
        ok = (k5 % 2 == 0) & (k5 <= 60)
        ei = np.where(ok, ei, 0)
        c = self.WCNT[gi, ei]
        with np.errstate(divide="ignore", invalid="ignore"):
            v = np.where(ok & (c >= 15), self.WSUM[gi, ei] / c, np.nan)
        return v, np.where(ok, c, 0).astype(np.int8)

    def update(self, r: dict) -> None:
        if not r["is_k"]:
            return
        self.hist_mean.append(r["xs_mean"])
        self.hist_med.append(r["xs_med"])
        del self.hist_mean[:-SHAPE_WIN], self.hist_med[:-SHAPE_WIN]
        gi, own = r["own_gi"], r["own"].astype(np.float64)
        f = np.isfinite(own)
        self.SUM[:, gi] += np.where(f, own, 0.0)
        self.CNTQ[:, gi] += f
        self.CNT[gi] += 1
        self.own_q.append((gi, own, f))
        if len(self.own_q) > SHAPE_WIN:
            g0, o0, f0 = self.own_q.pop(0)
            self.SUM[:, g0] -= np.where(f0, o0, 0.0)
            self.CNTQ[:, g0] -= f0
            self.CNT[g0] -= 1
        wr = r["wr"].astype(np.float64)
        fw = np.isfinite(wr)
        self.WSUM[gi] += np.where(fw, wr, 0.0)
        self.WCNT[gi] += fw
        self.wr_q.append((gi, wr, fw))
        if len(self.wr_q) > 20:
            g0, w0, f0 = self.wr_q.pop(0)
            self.WSUM[g0] -= np.where(f0, w0, 0.0)
            self.WCNT[g0] -= f0


def to_table(r: dict, cols: list[str]) -> pa.Table:
    arrs, fields = [], []
    for c in cols:
        v = r[c]
        if c == "session":
            a = pa.array(v, pa.date32())
        elif c in DICT:
            a = pa.array(np.asarray(v, dtype=object), pa.string()).dictionary_encode()
        elif c in I8:
            a = pa.array(np.asarray(v).astype(np.int8), pa.int8())
        elif c in I16:
            a = pa.array(np.asarray(v).astype(np.int16), pa.int16())
        else:
            a = pa.array(np.asarray(v).astype(np.float32), pa.float32())
        arrs.append(a)
        fields.append(pa.field(c, a.type))
    return pa.Table.from_arrays(arrs, schema=pa.schema(fields))


def write_part(tabs: list[pa.Table], path: str) -> int:
    t = pa.concat_tables([x.unify_dictionaries() for x in tabs]).unify_dictionaries()
    fl = [f.name for f in t.schema if pa.types.is_floating(f.type)]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pq.write_table(t, path + ".tmp", compression="zstd", compression_level=6, use_dictionary=list(DICT & set(t.column_names)),
                   use_byte_stream_split=fl, row_group_size=1 << 20)
    os.replace(path + ".tmp", path)
    return t.num_rows


def finish_rows(r: dict, tr: Trailing, P1, day: dt.date, purge: int, tier: str, with_wr: bool) -> dict:
    n = len(r["k5"])
    k5 = r["k5"].astype(int)
    r.update(tr.g2(P1, r["gi"], r["liq"], k5))
    if with_wr:
        r["wr20"], r["wr_n20"] = tr.wr20(r["gi"], k5)
    r["session"] = np.full(n, np.datetime64(day), "datetime64[D]")
    r["m_t"] = MT[k5]
    r["bucket"] = bucket_of(k5)
    r["block"] = np.full(n, block_of(day), object)
    r["purge"] = np.full(n, purge, np.int8)
    r["tier"] = np.full(n, tier, object)
    with np.errstate(divide="ignore", invalid="ignore"):
        r["atr_pct"] = r["atr14"] / r["p0"]
        u = 0.25 * r["atr14"]
        r["cost_stop_r"] = (0.0001 * r["p0"] + np.maximum(0.02, 0.0004 * r["p0"])) / u
        r["cost_mkt_r"] = (0.0001 * r["p0"] + np.maximum(0.01, 0.0001 * r["p0"])) / u
    return r


def run_pass2(out: str, days: list[dt.date], workers: int, perturb=None, quiet: bool = False) -> dict:
    assets = list_assets(out)
    mid = json.load(open(os.path.join(out, "meta", "mid.json")))
    Kset = {dt.date.fromisoformat(x): True for x in mid["K"]}
    purge = {dt.date.fromisoformat(k): v for k, v in mid["purge"].items()}
    lots_path = os.path.join(out, "meta", "lot_symdays.json")
    lots = json.load(open(lots_path)) if os.path.exists(lots_path) else {}
    NS = len(np.load(os.path.join(out, "meta", "all_syms.npy"), allow_pickle=True))
    tr = Trailing(NS)
    for name in ("panel_dev.parquet", "panel_hold_x.parquet", "panel_hold_y.parquet"):
        p = os.path.join(out, name)
        os.makedirs(p, exist_ok=True)
        for f in os.listdir(p):
            os.remove(os.path.join(p, f))
    cur = {"ym": None, "dev": [], "hx": [], "hy": []}
    drop: list[str] = []
    stat = {"rows": {"dev": 0, "hold": 0, "live": 0}, "bytes": 0, "fallback": [], "months": 0, "projection_gb": None,
            "live_missing": {}, "nan_g2_elig_rows": 0, "panel_rows_by_block": {}, "shape_missing_rows_by_block": {},
            "y_nan_rows": {"dev": 0}, "no_p1_rows": {"dev": 0, "hold": 0}}
    shape_rows, live_parts, live_b5 = [], [], []
    n_panel_sessions_total = sum(1 for d in days if d in Kset and block_of(d) in ("FIT", "VAL", "HOLD"))
    n_panel_sessions_done = 0

    def flush():
        ym = cur["ym"]
        if ym is None:
            return
        wrote = False
        for key, name, cols in (("dev", "panel_dev.parquet", PANEL_COLS), ("hx", "panel_hold_x.parquet", X_COLS),
                                ("hy", "panel_hold_y.parquet", KEY_COLS + Y_COLS)):
            if cur[key]:
                keep = [c for c in cols if c not in drop]
                path = os.path.join(out, name, f"part-{ym}.parquet")
                write_part([t.select(keep) for t in cur[key]], path)
                stat["bytes"] += os.path.getsize(path)
                cur[key] = []
                wrote = True
        stat["months"] += int(wrote)

    def rewrite_without(cols):
        for name in ("panel_dev.parquet", "panel_hold_x.parquet", "panel_hold_y.parquet"):
            for f in sorted(os.listdir(os.path.join(out, name))):
                p = os.path.join(out, name, f)
                t = pq.read_table(p)
                stat["bytes"] -= os.path.getsize(p)
                write_part([t.select([c for c in t.column_names if c not in cols])], p)
                stat["bytes"] += os.path.getsize(p)

    t0 = time.time()
    with mp.Pool(workers, initializer=_init, initargs=(out, assets, days, perturb, Kset, lots)) as pool:
        for i, r in enumerate(pool.imap(pass2_session, days, chunksize=1)):
            day = r["day"]
            assert_unlocked(day)
            tier, _ = tier_tag(day)
            ym = f"{day:%Y-%m}"
            if cur["ym"] is not None and ym != cur["ym"]:
                flush()
                done_rows = stat["rows"]["dev"] + stat["rows"]["hold"]
                if stat["months"] == 2 and n_panel_sessions_done and not quiet:      # R9 projection
                    proj = stat["bytes"] / n_panel_sessions_done * n_panel_sessions_total * 1.2 / 1e9
                    stat["projection_gb"] = round(proj, 3)
                    log(f"size projection after two months: {proj:.2f} GB for the three panels "
                        f"({stat['bytes'] / max(done_rows, 1):.1f} bytes a row; x1.2 for universe growth)")
                    for lvl, cols in (("a", FALLBACK_A), ("b", FALLBACK_B)):
                        if proj > 3.0:
                            log(f"fallback ({lvl}): dropping {cols}")
                            b0 = stat["bytes"]
                            drop.extend(cols)
                            rewrite_without(cols)
                            proj *= stat["bytes"] / b0
                            stat["fallback"].append({"level": lvl, "cols": cols, "projection_gb": round(proj, 3)})
                    assert proj <= 4.0, f"INFRA: projected panel size {proj:.2f} GB > 4 GB after the fallbacks"
            cur["ym"] = ym
            # ---- trailing features of `day`: state holds sessions strictly before it
            P1, P3, ns = tr.shapes()
            want_shape = (r["is_k"] and block_of(day) != "WARM") or day >= LIVE_FROM
            if want_shape and (ns >= SHAPE_MIN).any():
                for qi, q in enumerate(QS):
                    sl = norm_slots(qi) if qi != 5 else np.arange(NSLOT)
                    for g in range(3):
                        if ns[qi, g] < SHAPE_MIN:
                            continue
                        shape_rows.append(pd.DataFrame({
                            "session": day, "liq": np.int8(g), "k5": (sl - 2).astype(np.int8), "q": q,
                            "shape_p1": P1[qi, g, sl].astype(np.float32), "shape_p3": P3[qi, g, sl].astype(np.float32),
                            "n_sessions": np.int16(ns[qi, g])}))
            if "panel" in r:
                p = finish_rows(r["panel"], tr, P1, day, purge.get(day, 0), tier, True)
                grp = "hold" if block_of(day) == "HOLD" else "dev"
                nrow = len(p["k5"])
                stat["rows"][grp] += nrow
                b = block_of(day)
                stat["panel_rows_by_block"][b] = stat["panel_rows_by_block"].get(b, 0) + nrow
                if purge.get(day, 0) != 2:
                    miss = int((~np.isfinite(np.column_stack([p["g2_" + k] for k in QS[:4]]))).any(axis=1).sum())
                    stat["shape_missing_rows_by_block"][b] = stat["shape_missing_rows_by_block"].get(b, 0) + miss
                stat["no_p1_rows"][grp] += int((~np.isfinite(p["p1"])).sum())          # a count, not a statistic
                p["session"] = p["session"].astype("datetime64[D]")
                if grp == "dev":
                    cur["dev"].append(to_table(p, PANEL_COLS))
                else:
                    cur["hx"].append(to_table(p, X_COLS))
                    cur["hy"].append(to_table(p, KEY_COLS + Y_COLS))
                n_panel_sessions_done += 1
            if "live" in r:
                lv = finish_rows(r["live"], tr, P1, day, purge.get(day, 0), tier, False)
                stat["rows"]["live"] += len(lv["k5"])
                live_parts.append(to_table(lv, LIVE_X_COLS))
                live_b5.append(r["live_b5"])
                if r["live_missing"]:
                    stat["live_missing"][str(day)] = len(r["live_missing"])
            tr.update(r)                                       # only now does `day` enter the trailing state
            if not quiet and (i % 25 == 0 or i == len(days) - 1):
                log(f"pass2 {i + 1}/{len(days)} {day} rows dev={stat['rows']['dev']:,} hold={stat['rows']['hold']:,} "
                    f"live={stat['rows']['live']:,} panel bytes={stat['bytes'] / 1e9:.2f} GB {time.time() - t0:.0f}s")
    flush()
    sh = pd.concat(shape_rows, ignore_index=True) if shape_rows else pd.DataFrame(
        columns=["session", "liq", "k5", "q", "shape_p1", "shape_p3", "n_sessions"])
    if len(sh):
        assert sh["session"].max() <= LAST_DAY
        dev_end = dt.date(2026, 6, 30)
        sh[sh["session"] <= dev_end].to_parquet(os.path.join(out, "shapes_dev.parquet"), compression="zstd", index=False)
        sh[sh["session"] > dev_end].to_parquet(os.path.join(out, "shapes_hold.parquet"), compression="zstd", index=False)
    stat["shape_rows"] = {"dev": int((sh["session"] <= dt.date(2026, 6, 30)).sum()) if len(sh) else 0,
                          "hold": int((sh["session"] > dt.date(2026, 6, 30)).sum()) if len(sh) else 0}
    if live_parts:
        write_part(live_parts, os.path.join(out, "live_x.parquet"))
        pd.concat(live_b5, ignore_index=True).to_parquet(os.path.join(out, "live_b5.parquet"), compression="zstd",
                                                          index=False)
    stat["dropped_columns"] = drop
    stat["seconds"] = round(time.time() - t0, 1)
    json.dump(stat, open(os.path.join(out, "meta", "pass2.json"), "w"), indent=1)
    if not quiet:
        log(f"pass2 done: {stat['rows']} in {stat['seconds']}s")
    return stat


# ----------------------------------------------------------------------------------------------------------
# finalize: hashes, sessions.csv row counts, BUILD_LOG.md
# ----------------------------------------------------------------------------------------------------------
def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def run_finalize(out: str) -> None:
    hashes = {}
    for name in ("panel_dev.parquet", "panel_hold_x.parquet", "panel_hold_y.parquet"):
        p = os.path.join(out, name)
        parts = {f: sha256_file(os.path.join(p, f)) for f in sorted(os.listdir(p))}
        lines = "".join(f"{v}  {k}\n" for k, v in parts.items())
        nrows = sum(pq.ParquetFile(os.path.join(p, f)).metadata.num_rows for f in parts)   # footers only
        hashes[name] = {"dataset_sha256": hashlib.sha256(lines.encode()).hexdigest(), "rows": nrows,
                        "bytes": sum(os.path.getsize(os.path.join(p, f)) for f in parts), "parts": parts}
    for name in ("live_x.parquet", "live_b5.parquet", "shapes_dev.parquet", "shapes_hold.parquet", "symday.parquet",
                 "sessions.csv", "live_lots.parquet"):
        p = os.path.join(out, name)
        if os.path.exists(p):
            hashes[name] = {"sha256": sha256_file(p), "bytes": os.path.getsize(p),
                            "rows": pq.ParquetFile(p).metadata.num_rows if name.endswith(".parquet") else None}
    json.dump(hashes, open(os.path.join(out, "meta", "hashes.json"), "w"), indent=1)
    assets = list_assets(out)
    days = pack_days(assets)
    metas = {d: json.load(open(os.path.join(out, "meta", f"{d}.json"))) for d in days}
    mid = json.load(open(os.path.join(out, "meta", "mid.json")))
    p2 = json.load(open(os.path.join(out, "meta", "pass2.json")))
    sess = pd.read_csv(os.path.join(out, "sessions.csv"), keep_default_na=False)
    L = ["Educational only — not financial advice", "", "# KQ-04 BUILD_LOG (written by build_panel.py finalize)", "",
         f"Written {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M}Z. Source labels: 2-year history bars (bars2y-*, "
         "sessions to 2026-10-05), Live session bars (bars-*, from 2026-10-06). Nothing scored.", ""]
    byt = sum(m["pack_bytes"] for m in metas.values())
    L += ["## Packs read", f"- 1min packs: {len(days)} sessions {days[0]}..{days[-1]} ({byt / 1e9:.2f} GB per pass, "
          "read twice (pass 1 and pass 2), each copy deleted after reduction).",
          f"- by tier: 2y {sum(m['tier'] == '2y' for m in metas.values())}, live "
          f"{sum(m['tier'] == 'live' for m in metas.values())}.",
          f"- 1min bars: {sum(m['n_bars_raw'] for m in metas.values()):,} rows; duplicated (symbol, ts) dropped: "
          f"{sum(m['n_dup'] for m in metas.values())}; outside 09:30-15:59 ET dropped: "
          f"{sum(m['n_outside_rth'] for m in metas.values())}; non-positive prices blanked: "
          f"{sum(m['n_badpx'] for m in metas.values())}.", ""]
    miss, d = [], FIRST_DAY
    have = set(days)
    while d <= LAST_DAY:
        if d.weekday() < 5 and d not in have:
            miss.append(f"{d}" + (" (market holiday)" if str(d) in HOLIDAYS else " (NO PACK - not a known holiday)"))
        d += dt.timedelta(days=1)
    L += ["## Weekdays without a 1min pack", "- " + ("; ".join(miss) if miss else "none"), ""]
    fc = [(str(dd), c) for dd, m in metas.items() for c in m["footer_checks"]]
    bad = [x for x in fc if not x[1]["ok"]]
    donors = sorted(dd for dd, m in metas.items() if m["daily_source"].startswith("donor"))
    L += ["## 1day packs and footer checks",
          f"- footer checks done: {len(fc)}; failed: {len(bad)}"
          + ("" if not bad else " -> " + "; ".join(f"{a}: {c['pack']} min {c['min_ts_et']}" for a, c in bad)),
          f"- earliest min(ts) in any accepted 1day pack: {min((c['min_ts_et'] for _, c in fc if c['ok']), default='n/a')}.",
          f"- own 1day pack: {sum(m['daily_source'] == 'own' for m in metas.values())} sessions; donor sessions "
          f"({len(donors)}): " + (f"{donors[0]}..{donors[-1]}, " + ", ".join(sorted({metas[x]['daily_source'] for x in donors}))
                                  if donors else "none"), ""]
    L += ["## DST (bar-start stamps, UTC -> America/New_York)",
          "| session | UTC hour of the first bar | SPY first m | SPY last m | SPY bars |", "|---|---|---|---|---|"]
    for s in ("2025-03-07", "2025-03-10", "2025-10-31", "2025-11-03", "2026-03-06", "2026-03-09", "2026-10-30",
              "2026-11-02"):
        m = metas.get(dt.date.fromisoformat(s))
        if m:
            L.append(f"| {s} | {m['utc_hour_first_bar']} | {m['spy_first']} | {m['spy_last']} | {m['spy_bars']} |")
    hrs = sorted({(m["utc_hour_first_bar"]) for m in metas.values()})
    L += [f"- UTC hours of the first bar seen over all sessions: {hrs}; sessions whose SPY first bar is not m = 0: "
          f"{sum(1 for m in metas.values() if m['spy_first'] != 0)}.", ""]
    nf = sess[sess["full"] == 0]
    L += ["## Calendar", f"- sessions with a pack: {len(sess)}; FULL (calendar K): {int(sess['full'].sum())}; not FULL: {len(nf)}.",
          "- per block (sessions / FULL / not FULL / purge 1 / purge 2):"]
    for b in ("WARM", "FIT", "VAL", "HOLD"):
        x = sess[sess["block"] == b]
        L.append(f"  - {b}: {len(x)} / {int(x['full'].sum())} / {int((x['full'] == 0).sum())} / "
                 f"{int((x['purge'] == 1).sum())} / {int((x['purge'] == 2).sum())} "
                 f"({100 * (x['full'] == 0).mean():.1f}% not FULL)")
    L += [f"- first shape session: {mid['first_shape_session']}; first fitted session: {mid['first_fitted_session']} "
          f"({mid['n_shape_sessions_before_first_fit']} earlier shape sessions).",
          f"- purge = 1: {', '.join(k for k, v in mid['purge'].items() if v == 1)}",
          f"- purge = 2 (FIT before the first fitted session): {', '.join(k for k, v in mid['purge'].items() if v == 2)}",
          "- non-FULL sessions:"]
    L += [f"  - {r.session} ({r.block}, {r.tier}): {r.reason}; SPY bars {r.spy_bars}, symbols {r.n_symbols}"
          for r in nf.itertuples()]
    L += ["", "## Liquidity cut points (dv_med20, dollars; FIT `elig` rows of fitted sessions, 31 scored closes)",
          f"- cuts used: {mid['cuts']}", f"- same over ALL FIT elig rows (incl. purge = 2 sessions), not used: "
          f"{mid['cuts_all_fit_elig_rows']}", ""]
    L += ["## Row counts (counts only)", "```", json.dumps({k: p2[k] for k in (
        "rows", "panel_rows_by_block", "shape_missing_rows_by_block", "no_p1_rows", "shape_rows", "projection_gb",
        "fallback", "dropped_columns", "live_missing", "seconds")}, indent=1), "```", "",
          "## Files", "```", json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "parts"} for k, v in hashes.items()},
                                        indent=1), "```"]
    open(os.path.join(out, "BUILD_LOG.md"), "w").write("\n".join(L) + "\n")
    log("finalize done")


# ----------------------------------------------------------------------------------------------------------
# Live lots (PREREG section 10): built, not scored
# ----------------------------------------------------------------------------------------------------------
SAFE = ["strategy", "symbol", "side", "date", "signal_time", "entry_time", "entry", "stop", "target", "exit",
        "exit_time", "exit_reason", "shares", "pnl", "pnl_adj"]


def run_lots(out: str, mcf_root: str) -> None:
    sys.path.insert(0, mcf_root)
    from mcf.costs import with_cost_r                          # read-only import of the system's cost code

    frames, counts = [], {}
    for b in ARENA:
        con = sqlite3.connect(f"file:{out}/journals/{b}.db?mode=ro", uri=True)
        kind = dict(con.execute("select id, kind from runs").fetchall())
        assert kind.get(1) == "paper", (b, kind)
        t = pd.read_sql("select " + ", ".join(SAFE + ["r_multiple", "meta"]) + " from trades where run_id = 1 "
                        "and date >= ? and date <= ?", con, params=(str(LIVE_FROM), str(LAST_DAY)))
        con.close()
        assert not len(t) or (t["date"].min() >= str(LIVE_FROM) and t["date"].max() <= str(LAST_DAY))
        counts[b] = {"rows": len(t)}
        t = t[t["exit_time"].notna() & t["exit"].notna()]
        t = with_cost_r(t)                                     # r_multiple = R after LR8 costs; r_raw = raw broker R
        t = t.drop(columns=["meta"])                           # meta is used ONLY inside with_cost_r (exit parts)
        t["branch"] = b
        counts[b]["closed"] = len(t)
        frames.append(t)
    d = pd.concat(frames, ignore_index=True)
    d = d.rename(columns={"r_multiple": "r_lr8"})
    d["sig_hm"] = d["signal_time"].astype(str).str.slice(11, 16)
    d["key"] = d["strategy"] + "|" + d["symbol"] + "|" + d["date"] + "|" + d["sig_hm"]
    order = {b: i for i, b in enumerate(ARENA)}
    d["bo"] = d["branch"].map(order)
    first = d.groupby("key")["bo"].transform("min")
    counts["_closed_all"] = len(d)
    counts["_dedup_dropped"] = int((d["bo"] != first).sum())
    d = d[d["bo"] == first].drop(columns="bo").reset_index(drop=True)
    for c in ("entry", "stop", "target", "exit", "shares", "pnl", "pnl_adj", "r_lr8", "r_raw"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    st = pd.to_datetime(d["signal_time"], utc=True, format="ISO8601").dt.tz_convert("America/New_York")
    et = pd.to_datetime(d["entry_time"], utc=True, format="ISO8601").dt.tz_convert("America/New_York")
    assert (st.dt.strftime("%Y-%m-%d") == d["date"]).all() and (et.dt.strftime("%Y-%m-%d") == d["date"]).all()
    d["m_sig"] = (st.dt.hour * 60 + st.dt.minute - 570).astype(int)
    d["m_entry"] = (et.dt.hour * 60 + et.dt.minute - 570).astype(int)
    d["m_t"] = (d["m_sig"] // 5) * 5                           # last complete 5-minute bar at signal_time
    d["k5"] = (d["m_t"] - 20) // 5
    d["session"] = pd.to_datetime(d["date"]).dt.date
    d["regime"] = np.where(d["date"] >= "2026-12-02", "from_2026-12-02", "before_2026-12-02")
    d["risk"] = (d["entry"] - d["stop"]).abs()
    sess = pd.read_csv(os.path.join(out, "sessions.csv"), keep_default_na=False).set_index("session")
    d["full"] = d["date"].map(sess["full"]).fillna(-1).astype(int)
    lx = pq.read_table(os.path.join(out, "live_x.parquet")).to_pandas()
    lx["symbol"] = lx["symbol"].astype(str)
    feat = [c for c in LIVE_X_COLS if c not in ("m_t", "block", "purge")]
    d = d.merge(lx[feat], on=["symbol", "session", "k5"], how="left", indicator="has_row")
    d["has_row"] = (d["has_row"] == "both").astype(np.int8)
    # ---- KM-01 style price-basis check: the fill against the 5-minute bar holding the entry minute (+-3%)
    b5 = pd.read_parquet(os.path.join(out, "live_b5.parquet"))
    b5["symbol"] = b5["symbol"].astype(str)
    d["j"] = (d["m_entry"] // 5).clip(0, 77).astype(np.int8)
    d = d.merge(b5[["symbol", "session", "j", "low5", "high5", "has_bar"]], on=["symbol", "session", "j"], how="left")
    inb = (d["entry"] >= d["low5"] * 0.97) & (d["entry"] <= d["high5"] * 1.03)
    d["basis_ok"] = np.where(d["low5"].notna(), inb, False).astype(np.int8)
    d["ebar_missing"] = d["low5"].isna().astype(np.int8)
    d["after_1450"] = (d["k5"] > 60).astype(np.int8)
    d["drop_reason"] = np.select(
        [d["risk"].isna() | ~(d["risk"] > 0) | d["r_lr8"].isna(), d["k5"] < 0, d["k5"] > 62, d["has_row"] == 0,
         d["basis_ok"] == 0], ["bad_risk_or_r", "signal_before_0950", "signal_after_1500", "no_bar_row", "off_basis"], "")
    counts["_kept_after_dedup"] = len(d)
    counts["_drop_reason"] = d["drop_reason"].value_counts().to_dict()
    counts["_lots_on_non_full_sessions"] = int((d["full"] != 1).sum())
    counts["_after_1450_kept"] = int(((d["after_1450"] == 1) & (d["drop_reason"] == "")).sum())
    counts["_by_regime"] = d.groupby("regime").size().to_dict()
    counts["_sessions"] = int(d["date"].nunique())
    assert d["date"].max() <= str(LAST_DAY) and d["date"].min() >= str(LIVE_FROM)
    d.to_parquet(os.path.join(out, "live_lots.parquet"), compression="zstd", index=False)
    json.dump(counts, open(os.path.join(out, "meta", "live_lots_counts.json"), "w"), indent=1, default=str)
    log("lots: " + json.dumps(counts, default=str))


# ----------------------------------------------------------------------------------------------------------
def parse_perturb(s: str) -> dict:
    """'2025-09-10:from:120:3.0' or '2025-09-10:ramp:0.3' (check_lookahead.py only)."""
    res = {}
    for tok in filter(None, s.split(",")):
        p = tok.split(":")
        res[dt.date.fromisoformat(p[0])] = ("from", int(p[2]), float(p[3])) if p[1] == "from" else ("ramp", float(p[2]))
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=["list", "pass1", "mid", "lotlist", "pass2", "finalize", "lots"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--assets-from", default="", help="copy meta/assets.json from this scratch (mini runs)")
    ap.add_argument("--from", dest="d0", default=str(FIRST_DAY))
    ap.add_argument("--to", dest="d1", default=str(LAST_DAY))
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--cuts", default="", help="c1,c2 override (mini runs of check_lookahead.py only)")
    ap.add_argument("--perturb", default="")
    ap.add_argument("--mcf-root", default="/home/user/MCF")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "meta"), exist_ok=True)
    if a.assets_from:
        src = os.path.join(a.assets_from, "meta", "assets.json")
        open(os.path.join(a.out, "meta", "assets.json"), "w").write(open(src).read())
    if a.stage == "list":
        list_assets(a.out, refresh=True)
        return
    if a.stage == "lotlist":
        return run_lotlist(a.out)
    if a.stage == "finalize":
        return run_finalize(a.out)
    if a.stage == "lots":
        return run_lots(a.out, a.mcf_root)
    days = [d for d in pack_days(list_assets(a.out))
            if dt.date.fromisoformat(a.d0) <= d <= dt.date.fromisoformat(a.d1)]
    for d in days:
        assert_unlocked(d)
    pert = parse_perturb(a.perturb)
    if a.stage == "pass1":
        run_pass1(a.out, days, a.workers, pert)
    elif a.stage == "mid":
        run_mid(a.out, days, [float(x) for x in a.cuts.split(",")] if a.cuts else None)
    else:
        run_pass2(a.out, days, a.workers, pert)


if __name__ == "__main__":
    main()
