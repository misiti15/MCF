#!/usr/bin/env python3
"""KQ-01 panel builder (PREREG.md sections 2-5 and 12).  Educational only - not financial advice.

Research only: reads public 1-minute / daily bar packs (GitHub Release assets), writes ONLY to the scratch
directory given by --out.  No trade simulator, no orders, no config.

Stages (each one re-runnable; a finished session is skipped unless --force):

  list      one `gh api` call per release tag -> <out>/meta/assets.json
  selftest  formula self-test (PREREG section 10 item 12) + ATR14 check against the system's pandas code
  reduce    per session: download the 1min pack (and the 1day pack it may use) to <out>/raw, reduce to
            <out>/red/<day>.parquet   one row per (symbol, tau) with p0 defined: today's features + targets
            <out>/sym/<day>.parquet   one row per symbol: n_bars, m_first, rv5_day (for trailing features)
            <out>/daily/<day>.parquet one row per symbol: n_daily, prev_close, atr14, dv_med20, Yang-Zhang
            <out>/meta/<day>.json     session facts (SPY bars, symbols, FULL test inputs, footer check)
            then DELETE the raw packs.
  assemble  calendar K, trailing features (previous K-sessions only), eligibility, per-month panels in
            <out>/panel/, then panel_dev.parquet / panel_holdout.parquet / panel_live_x.parquet,
            sessions.csv and BUILD_LOG.md.  No statistic of any holdout target is computed or printed.

Usage:
  build_panel.py list     --out DIR
  build_panel.py selftest --out DIR
  build_panel.py reduce   --out DIR [--days 2025-06-02,2025-06-03 | --from D --to D] [--shard i/n] [--force]
  build_panel.py assemble --out DIR

LOCKED BLOCK 2024-11-01..2025-02-28: never downloaded, never read (asserted in `assert_unlocked`, in the 1day
footer check and after every load).  No pack before 2025-03-03 is touched.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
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
LAST_DAY = dt.date(2026, 12, 24)
LIVE_FROM = dt.date(2026, 10, 6)           # bars-<YYYY-MM> ("Live session bars") from here
DAILY_OWN_FROM = dt.date(2025, 5, 20)      # 1day packs of earlier sessions are NOT opened (donor instead)
FOOTER_MIN = dt.date(2025, 3, 1)           # footer check: min(ts) before this -> delete unopened
BLOCKS = [("WARM", dt.date(2025, 3, 3), dt.date(2025, 3, 31)),
          ("FIT", dt.date(2025, 4, 1), dt.date(2025, 12, 31)),
          ("VAL", dt.date(2026, 1, 2), dt.date(2026, 6, 30)),
          ("HOLD", dt.date(2026, 7, 1), dt.date(2026, 12, 24))]
TAUS = [("09:50", 20), ("10:30", 60), ("11:30", 120), ("13:00", 210), ("14:30", 300)]
NMIN = 390
TICK = 0.01
LN2 = np.log(2.0)
# NYSE full-day holidays in the window (only used to label weekdays without a pack in the log).
HOLIDAYS = {"2025-04-18", "2025-05-26", "2025-06-19", "2025-07-04", "2025-09-01", "2025-11-27", "2025-12-25",
            "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19", "2026-07-03",
            "2026-09-07", "2026-11-26", "2026-12-25"}

EST = ["pk", "gk", "rs"]
V_COLS = [f"v_{e}_{b}_{w}" for e in EST for b in ("1m", "5m") for w in ("w30", "w60", "so")]
KEY_COLS = ["symbol", "session", "tau", "m_t", "k_idx", "block", "purge", "tier"]
ELIG_COLS = ["n_daily", "prev_close", "dv_med20", "atr14", "atr_pct_prev", "m_first", "n_bars_sofar", "m_last",
             "p0", "adj_ok", "elig_static", "elig"]
TGT_COLS = ["n_bars_60", "hi60", "lo60", "y_range", "y_floor", "y_env", "y_exc", "y_range120", "y_rangeclose"]
BASE_COLS = ["x_b0", "wr_prev", "wr_mean20", "wr_n20", "or20"]
YZ_COLS = ["v_yz_d10", "v_yz_d20", "v_yzrth_d10", "v_yzrth_d20"]
HAR_COLS = ["rv_d", "rv_w", "rv_w_n", "rv_m", "rv_m_n", "rv_today"]
PANEL_COLS = KEY_COLS + ELIG_COLS + TGT_COLS + BASE_COLS + V_COLS + ["zero1_so"] + YZ_COLS + HAR_COLS
assert len(PANEL_COLS) == 63 and len(set(PANEL_COLS)) == 63
LIVE_X_COLS = [c for c in PANEL_COLS if c not in TGT_COLS]
F64 = {"prev_close", "atr14", "p0", "hi60", "lo60"}                     # prices: float64
I8 = {"purge", "adj_ok", "elig_static", "elig", "y_floor", "wr_n20", "rv_w_n", "rv_m_n"}
I16 = {"m_t", "k_idx", "n_daily", "m_first", "n_bars_sofar", "m_last", "n_bars_60"}
STR = {"symbol", "session", "tau", "block", "tier"}


def assert_unlocked(day: dt.date) -> None:
    """Hard stop: nothing dated inside the locked block, nothing before the first allowed pack."""
    assert not (LOCK_LO <= day <= LOCK_HI), f"LOCKED BLOCK date {day}: refused"
    assert day >= FIRST_DAY, f"{day} is before {FIRST_DAY}: refused (would need locked / unused data)"
    assert day <= LAST_DAY, f"{day} is after {LAST_DAY}"


def block_of(day: dt.date) -> str:
    for name, lo, hi in BLOCKS:
        if lo <= day <= hi:
            return name
    return "NONE"


def tier_tag(day: dt.date) -> tuple[str, str]:
    """(tier, release tag).  2-year history bars to 2026-10-05, Live session bars from 2026-10-06."""
    if day >= LIVE_FROM:
        return "live", f"bars-{day:%Y-%m}"
    return "2y", f"bars2y-{day:%Y-%m}"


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
    for t in tags:                                   # never the superseded / locked-month releases
        ym = t.split("-", 1)[1]
        assert ym >= "2025-03", t
    return tags


def list_assets(out: str, refresh: bool = False) -> dict:
    """{tag: {asset name: size}} via the GitHub API (read-only), cached in <out>/meta/assets.json."""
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
    """Every session with a 1min pack in its OWN tier's release, FIRST_DAY..LAST_DAY."""
    days = []
    d = FIRST_DAY
    while d <= LAST_DAY:
        _, tag = tier_tag(d)
        if f"1min-{d}.parquet" in assets.get(tag, {}):
            days.append(d)
        d += dt.timedelta(days=1)
    return days


def download(assets: dict, kind: str, day: dt.date, out: str, dest: str | None = None) -> str:
    """curl one asset into <out>/raw (atomic rename; size checked against the release listing)."""
    assert_unlocked(day)
    _, tag = tier_tag(day)
    name = f"{kind}-{day}.parquet"
    assert name in assets.get(tag, {}), f"asset {tag}/{name} not in the release"
    dest = dest or os.path.join(out, "raw", name)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = f"{dest}.{os.getpid()}.tmp"
    for attempt in range(5):
        r = subprocess.run(["curl", "-sSL", "--fail", "--retry", "5", "--retry-delay", "3", "-o", tmp,
                            URL.format(tag=tag, name=name)], capture_output=True, text=True)
        if r.returncode == 0 and os.path.getsize(tmp) == assets[tag][name]:
            os.replace(tmp, dest)
            return dest
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"download failed: {tag}/{name}: {r.stderr[:200]}")


# ----------------------------------------------------------------------------------------------------------
# Estimator formulas (PREREG section 5)
# ----------------------------------------------------------------------------------------------------------
def bar_terms(O, H, L, C):
    """Per-bar Parkinson, Garman-Klass, Rogers-Satchell variance terms (natural logs)."""
    with np.errstate(divide="ignore", invalid="ignore"):
        hl = np.log(H / L)
        c = np.log(C / O)
        u = np.log(H / O)
        d = np.log(L / O)
    pk = hl * hl / (4.0 * LN2)
    gk = 0.5 * hl * hl - (2.0 * LN2 - 1.0) * c * c
    rs = u * (u - c) + d * (d - c)
    return pk, gk, rs


def yang_zhang(o, h, l, c, n):
    """Yang-Zhang on the last n daily bars (needs n + 1 bars: C_0 = the close before bar 1).
    Returns (v_yz, v_yzrth) = (v_O + k v_C + (1-k) v_RS,  k v_C + (1-k) v_RS); variance per day."""
    if len(c) < n + 1:
        return np.nan, np.nan
    o_, h_, l_, c_, cp = o[-n:], h[-n:], l[-n:], c[-n:], c[-n - 1:-1]
    if not (np.all(o_ > 0) and np.all(l_ > 0) and np.all(c_ > 0) and np.all(cp > 0) and np.all(h_ > 0)):
        return np.nan, np.nan
    j = np.log(o_ / cp)
    cc = np.log(c_ / o_)
    u = np.log(h_ / o_)
    d = np.log(l_ / o_)
    v_o = np.var(j, ddof=1)
    v_c = np.var(cc, ddof=1)
    v_rs = np.mean(u * (u - cc) + d * (d - cc))
    k = 0.34 / (1.34 + (n + 1.0) / (n - 1.0))
    rth = k * v_c + (1.0 - k) * v_rs
    return v_o + rth, rth


def atr14_np(h, l, c):
    """ATR14 exactly as mcf/features.py atr(daily, n=14) applied to g = the last <= 30 daily bars
    (mcf/data/priors.py _daily_part): TR = max(H-L, |H-prevC|, |L-prevC|) (first bar of g: H-L, because the
    pandas max skips the NaN previous close), simple mean of the last 14 TR; NaN with fewer than 14 bars."""
    if len(c) < 14:
        return np.nan
    tr = h - l
    pc = c[:-1]
    tr[1:] = np.maximum(tr[1:], np.maximum(np.abs(h[1:] - pc), np.abs(l[1:] - pc)))
    return float(np.mean(tr[-14:]))


def atr14_system(g: pd.DataFrame) -> float:
    """Literal transcription of the trading code (read only) for the self-test:
    mcf/features.py  atr(daily, n=14)."""
    pc = g["close"].shift()
    tr = pd.concat([g["high"] - g["low"], (g["high"] - pc).abs(), (g["low"] - pc).abs()], axis=1).max(axis=1)
    return float(tr.rolling(14, min_periods=14).mean().iloc[-1])


# ----------------------------------------------------------------------------------------------------------
# Daily features
# ----------------------------------------------------------------------------------------------------------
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
    mn = min(mins)
    return pd.Timestamp(mn).tz_convert("America/New_York").date()


def daily_features(path: str, day: dt.date, min_date: dt.date) -> pd.DataFrame:
    """Per symbol from daily bars with min_date <= ET date < day (the session's own bar is EXCLUDED);
    g = the last 30 such bars."""
    d = pd.read_parquet(path)
    d["date"] = d["ts"].dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    assert d["date"].min().date() >= FOOTER_MIN, "daily rows before 2025-03-01 present: refused"
    d = d[(d["date"] < pd.Timestamp(day)) & (d["date"] >= pd.Timestamp(min_date))]
    assert len(d) and d["date"].max().date() < day and d["date"].min().date() > LOCK_HI
    d["symbol"] = d["symbol"].astype(str)
    d = d.sort_values(["symbol", "date"]).drop_duplicates(["symbol", "date"], keep="last")
    rows = []
    sym = d["symbol"].to_numpy()
    o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    v = d["volume"].to_numpy(float)
    cut = np.flatnonzero(sym[1:] != sym[:-1]) + 1
    starts = np.concatenate([[0], cut])
    ends = np.concatenate([cut, [len(sym)]])
    for a, b in zip(starts, ends):
        a = max(a, b - 30)                                  # g = last 30 bars before the session
        oo, hh, ll, cc, vv = o[a:b], h[a:b], l[a:b], c[a:b], v[a:b]
        yz10, yzr10 = yang_zhang(oo, hh, ll, cc, 10)
        yz20, yzr20 = yang_zhang(oo, hh, ll, cc, 20)
        rows.append((sym[a], b - a, cc[-1], atr14_np(hh.copy(), ll, cc), float(np.median((cc * vv)[-20:])),
                     yz10, yz20, yzr10, yzr20))
    return pd.DataFrame(rows, columns=["symbol", "n_daily", "prev_close", "atr14", "dv_med20"] + YZ_COLS)


def get_daily(assets: dict, day: dt.date, out: str, days_all: list[dt.date]) -> tuple[pd.DataFrame | None, dict]:
    """Daily features for a target session + the footer-check record.
    Warm-up sessions: none.  Sessions before 2025-05-20: the donor pack 1day-2025-05-20 (their own packs are
    never downloaded).  Otherwise the session's own pack after the footer check; a pack failing the check is
    deleted unopened and the next session's pack is used as donor."""
    info = {"daily_source": "none", "footer_checks": []}
    if block_of(day) in ("WARM", "NONE"):
        return None, info
    cands = [x for x in days_all if x >= max(day, DAILY_OWN_FROM)]
    for cand in cands[:10]:
        own = cand == day
        # a donor file is shared by the parallel workers: keep it under raw/donor, delete at assemble
        dest = os.path.join(out, "raw", f"1day-{cand}.parquet") if own else \
            os.path.join(out, "raw", "donor", f"1day-{cand}.parquet")
        if not os.path.exists(dest):
            download(assets, "1day", cand, out, dest)
        mn = footer_min_date(dest)
        ok = mn >= FOOTER_MIN
        info["footer_checks"].append({"pack": f"1day-{cand}", "min_ts_et": str(mn), "ok": bool(ok)})
        if not ok:
            os.remove(dest)                                  # deleted unopened (footer only was read)
            continue
        df = daily_features(dest, day, FIRST_DAY)
        if own:
            os.remove(dest)
        info["daily_source"] = "own" if own else f"donor 1day-{cand}"
        return df, info
    raise RuntimeError(f"no usable 1day pack for {day}")


# ----------------------------------------------------------------------------------------------------------
# One session: 1-minute pack -> reduced rows
# ----------------------------------------------------------------------------------------------------------
def load_minute_grid(path: str, day: dt.date):
    """Dense (symbol x 390) arrays of the ACTUAL bars (NaN = no trade bar that minute)."""
    m = pd.read_parquet(path)
    et = m["ts"].dt.tz_convert("America/New_York")
    bad_date = int((et.dt.date != day).sum()) if len(m) else 0
    assert bad_date == 0, f"{bad_date} bars not dated {day} in the 1min pack"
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
    for k in ("open", "high", "low", "close"):
        a = np.full((n, NMIN), np.nan)
        a[code, mm] = m[k].to_numpy(float)
        arr[k] = a
    # non-positive prices are treated as "no bar"
    badpx = ~(np.nan_to_num(arr["low"], nan=1.0) > 0)
    n_badpx = int(badpx.sum())
    for k in arr:
        arr[k][badpx] = np.nan
    stats = {"n_bars_raw": n_raw, "n_outside_rth": n_out, "n_dup": n_dup, "n_badpx": n_badpx}
    return syms, arr["open"], arr["high"], arr["low"], arr["close"], stats


def filled_grid(O, H, L, C):
    """PREREG section 5: an actual bar keeps its OHLC; a missing minute after the first bar is a flat bar at
    the previous minute's close; minutes before the first bar are flat at the first bar's open.
    Forward information is never used for a minute >= m_first (the pre-open fill only touches m < m_first,
    and intraday features are NaN unless m_first <= 4 < m_t)."""
    n = C.shape[0]
    pres = ~np.isnan(C)
    idx = np.where(pres, np.arange(NMIN)[None, :], -1)
    last = np.maximum.accumulate(idx, axis=1)                 # last actual bar with index <= m
    m_first = np.where(pres.any(axis=1), pres.argmax(axis=1), NMIN)
    rows = np.arange(n)[:, None]
    first_open = O[np.arange(n), np.minimum(m_first, NMIN - 1)]
    prev = np.concatenate([np.full((n, 1), -1), last[:, :-1]], axis=1)   # last actual bar with index <= m-1
    flat = np.where(prev >= 0, C[rows, np.maximum(prev, 0)], first_open[:, None])
    Of, Hf, Lf, Cf = (np.where(pres, X, flat) for X in (O, H, L, C))
    return pres, last, m_first, Of, Hf, Lf, Cf


def five_min(Of, Hf, Lf, Cf):
    n = Of.shape[0]
    return (Of[:, 0::5], Hf.reshape(n, NMIN // 5, 5).max(axis=2), Lf.reshape(n, NMIN // 5, 5).min(axis=2),
            Cf[:, 4::5])


def window_range(pres, H, L, a, b):
    """(hi, lo, n bars) over ACTUAL bars with a <= m <= b; hi = lo = NaN when the window has no bar."""
    b = min(b, NMIN - 1)
    if a > b:
        n = pres.shape[0]
        return np.full(n, np.nan), np.full(n, np.nan), np.zeros(n, int)
    p = pres[:, a:b + 1]
    hi = np.where(p, H[:, a:b + 1], -np.inf).max(axis=1)
    lo = np.where(p, L[:, a:b + 1], np.inf).min(axis=1)
    nb = p.sum(axis=1)
    hi[nb == 0] = np.nan
    lo[nb == 0] = np.nan
    return hi, lo, nb


def reduce_minutes(syms, O, H, L, C):
    """All per-(symbol, tau) features and targets of one session, plus the per-symbol session summary."""
    n = len(syms)
    pres, last, m_first, Of, Hf, Lf, Cf = filled_grid(O, H, L, C)
    n_bars = pres.sum(axis=1)
    rows = np.arange(n)
    t1 = bar_terms(Of, Hf, Lf, Cf)                            # 1-min per-bar terms on the filled grid
    O5, H5, L5, C5 = five_min(Of, Hf, Lf, Cf)
    t5 = bar_terms(O5, H5, L5, C5)                            # 5-min per-bar terms
    with np.errstate(divide="ignore", invalid="ignore"):
        r5 = np.log(C5 / np.concatenate([O5[:, :1], C5[:, :-1]], axis=1))   # r_1 = ln(C1/O1), r_k = ln(Ck/Ck-1)
    r5sq = r5 * r5
    zero1 = (Hf == Lf)
    ok_open = m_first <= 4                                    # intraday features NaN otherwise
    sym_df = pd.DataFrame({"symbol": syms, "n_bars": n_bars.astype(np.int16), "m_first": m_first.astype(np.int16),
                           "rv5_day": r5sq.sum(axis=1)})
    out = []
    for tau, mt in TAUS:
        # ---- decision price: close of the last ACTUAL bar with m_t-5 <= m <= m_t-1
        ml = last[:, mt - 1]
        p0 = np.where(ml >= mt - 5, C[rows, np.maximum(ml, 0)], np.nan)
        d = {"symbol": syms, "tau": tau, "m_t": mt, "m_first": m_first, "n_bars_sofar": pres[:, :mt].sum(axis=1),
             "m_last": ml, "p0": p0}
        # ---- targets: ACTUAL bars with m_t <= m (strictly after the decision minute m_t-1)
        hi, lo, nb = window_range(pres, H, L, mt, mt + 59)
        rng = np.where(nb > 0, hi - lo, 0.0)
        d["n_bars_60"], d["hi60"], d["lo60"] = nb, hi, lo
        d["y_range"] = np.maximum(rng, TICK) / p0
        d["y_floor"] = (rng < TICK).astype(np.int8)
        hi_e = np.where(nb > 0, np.maximum(hi, p0), p0)
        lo_e = np.where(nb > 0, np.minimum(lo, p0), p0)
        d["y_env"] = np.maximum(hi_e - lo_e, TICK) / p0
        d["y_exc"] = np.maximum(np.maximum(hi_e - p0, p0 - lo_e), TICK) / p0
        for name, b in (("y_range120", mt + 119), ("y_rangeclose", NMIN - 1)):
            h2, l2, n2 = window_range(pres, H, L, mt, b)
            d[name] = np.maximum(np.where(n2 > 0, h2 - l2, 0.0), TICK) / p0
        # ---- opening range 09:30-09:49 (actual bars 0 <= m <= 19); all tau >= 09:50
        ho, lo_, no = window_range(pres, H, L, 0, 19)
        d["or20"] = np.where(no > 0, np.maximum(ho - lo_, TICK), np.nan) / p0
        # ---- intraday estimators: mean per-bar term over the window, bars m <= m_t-1 only
        for e, a1, a5 in zip(EST, t1, t5):
            for w, lo_m in (("w30", max(0, mt - 30)), ("w60", max(0, mt - 60)), ("so", 0)):
                d[f"v_{e}_1m_{w}"] = np.where(ok_open, a1[:, lo_m:mt].mean(axis=1), np.nan)
                d[f"v_{e}_5m_{w}"] = np.where(ok_open, a5[:, lo_m // 5:mt // 5].mean(axis=1), np.nan)
        d["zero1_so"] = np.where(ok_open, zero1[:, :mt].mean(axis=1), np.nan)
        d["rv_today"] = np.where(ok_open, r5sq[:, :mt // 5].sum(axis=1), np.nan)
        df = pd.DataFrame(d)
        out.append(df[np.isfinite(p0) & (p0 > 0)])
    return pd.concat(out, ignore_index=True), sym_df, pres


def reduce_session(day: dt.date, out: str, assets: dict, days_all: list[dt.date], force: bool = False) -> None:
    assert_unlocked(day)
    meta_path = os.path.join(out, "meta", f"{day}.json")
    if os.path.exists(meta_path) and not force:
        return
    t0 = time.time()
    for sub in ("raw", "red", "sym", "daily", "meta"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    tier, tag = tier_tag(day)
    raw = download(assets, "1min", day, out)
    syms, O, H, L, C, stats = load_minute_grid(raw, day)
    os.remove(raw)                                            # raw pack deleted right after it is in memory
    red, sym_df, pres = reduce_minutes(syms, O, H, L, C)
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
    for c in red.columns:
        if c in ("symbol", "tau") or c in F64:
            continue
        red[c] = red[c].astype(np.float32 if red[c].dtype.kind == "f" else np.int16)
    red.to_parquet(os.path.join(out, "red", f"{day}.parquet"), compression="zstd", index=False)
    sym_df.to_parquet(os.path.join(out, "sym", f"{day}.parquet"), compression="zstd", index=False)
    if daily is not None:
        daily.to_parquet(os.path.join(out, "daily", f"{day}.parquet"), compression="zstd", index=False)
    meta = {"session": str(day), "tier": tier, "release_tag": tag, "full": bool(full), "reason": reason,
            "spy_bars": spy_bars, "spy_first": spy_first, "spy_last": spy_last, "n_symbols": int(len(syms)),
            "n_late330": n_late, "median_bars_per_symbol": float(np.median(pres.sum(axis=1))),
            "share_bars_h_eq_l": float(np.nanmean((H == L)[pres])), "pack_bytes": assets[tag][f"1min-{day}.parquet"],
            "n_red_rows": int(len(red)), "n_daily_symbols": 0 if daily is None else int(len(daily)), **stats, **dinfo}
    json.dump(meta, open(meta_path + ".tmp", "w"))
    os.replace(meta_path + ".tmp", meta_path)                 # meta is written LAST = the "done" marker
    log(f"reduce {day} {tier} full={full} syms={len(syms)} rows={len(red)} daily={dinfo['daily_source']} "
        f"{time.time() - t0:.1f}s")


# ----------------------------------------------------------------------------------------------------------
# Self-test (PREREG section 10 item 12)
# ----------------------------------------------------------------------------------------------------------
def selftest(out: str) -> dict:
    """Seeded Brownian paths, 1,000 sub-steps per minute, 390 minutes, 200 paths.  PK / GK / RS per-bar means
    must be within -6% / +2% of the true per-bar variance without drift; with a strong drift RS stays in the
    band while PK and GK rise.  Also: 5-min aggregation, Yang-Zhang on daily bars, ATR14 against the system's
    pandas code, and the filled-grid rule."""
    rng = np.random.default_rng(20261227)
    sig2 = 1e-6                                               # true variance per minute
    res = {}
    # (label, drift in sd per minute, sub-steps per minute, paths).  The first two rows are the pre-registered
    # test; the others are diagnostics (milder drift; finer steps to show the shortfall is discretisation).
    grid = (("driftless", 0.0, 1000, 200), ("drift", 2.0, 1000, 200), ("diag_drift_0.5sd", 0.5, 1000, 200),
            ("diag_driftless_8000steps", 0.0, 8000, 60), ("diag_drift_8000steps", 2.0, 8000, 60))
    for label, mu_sd, nsub, npath in grid:
        mu = mu_sd * np.sqrt(sig2)
        acc = {k: [] for k in ("pk1", "gk1", "rs1", "pk5", "gk5", "rs5")}
        for _ in range(npath):
            steps = rng.normal(mu / nsub, np.sqrt(sig2 / nsub), size=(NMIN, nsub))
            path = np.cumsum(steps.ravel()).reshape(NMIN, nsub)
            start = np.concatenate([[0.0], path[:-1, -1]])
            O = np.exp(start)
            Hh = np.exp(np.maximum(path.max(axis=1), start))
            Ll = np.exp(np.minimum(path.min(axis=1), start))
            Cc = np.exp(path[:, -1])
            pk, gk, rs = bar_terms(O[None], Hh[None], Ll[None], Cc[None])
            o5, h5, l5, c5 = five_min(O[None], Hh[None], Ll[None], Cc[None])
            pk5, gk5, rs5 = bar_terms(o5, h5, l5, c5)
            for k, v in zip(acc, (pk, gk, rs, pk5 / 5, gk5 / 5, rs5 / 5)):
                acc[k].append(v.mean())
        res[label] = {k: round(float(np.mean(v) / sig2), 4) for k, v in acc.items()}
    d0, d1 = res["driftless"], res["drift"]
    band = lambda x: 0.94 <= x <= 1.02
    res["pass_driftless"] = all(band(d0[k]) for k in d0)
    res["pass_drift_rs"] = band(d1["rs1"]) and band(d1["rs5"])
    res["pass_drift_pk_gk_rise"] = d1["pk1"] > 1.02 and d1["gk1"] > 1.02
    # Yang-Zhang: daily bars with an overnight gap; true total variance = v_overnight + v_day
    v_on, v_day, est, est_r = 4e-5, 1e-4, [], []
    for _ in range(4000):
        n = 20
        close_prev, o, h, l, c = 0.0, [], [], [], []
        cs = [0.0]
        for _i in range(n):
            op = cs[-1] + rng.normal(0, np.sqrt(v_on))
            p = op + np.cumsum(rng.normal(0, np.sqrt(v_day / 390), 390))
            o.append(op); h.append(max(op, p.max())); l.append(min(op, p.min())); c.append(p[-1]); cs.append(p[-1])
        oo, hh, ll = np.exp(o), np.exp(h), np.exp(l)
        cc = np.exp(np.array(cs))                              # n + 1 closes: C_0 .. C_n
        a, b = yang_zhang(np.concatenate([[1.0], oo]), np.concatenate([[1.0], hh]), np.concatenate([[1.0], ll]),
                          cc, n)
        est.append(a); est_r.append(b)
    res["yz_ratio"] = float(np.mean(est) / (v_on + v_day))
    res["yzrth_ratio"] = float(np.mean(est_r) / v_day)
    res["pass_yz"] = 0.93 <= res["yz_ratio"] <= 1.03 and 0.90 <= res["yzrth_ratio"] <= 1.03
    # ATR14: numpy version against the system's pandas code on random daily frames of 14..30 bars
    worst = 0.0
    for _ in range(300):
        nb = int(rng.integers(14, 31))
        c = 50 * np.exp(np.cumsum(rng.normal(0, 0.03, nb)))
        o = c * np.exp(rng.normal(0, 0.01, nb))
        h = np.maximum(o, c) * np.exp(np.abs(rng.normal(0, 0.01, nb)))
        l = np.minimum(o, c) * np.exp(-np.abs(rng.normal(0, 0.01, nb)))
        g = pd.DataFrame({"open": o, "high": h, "low": l, "close": c})
        worst = max(worst, abs(atr14_np(h.copy(), l, c) - atr14_system(g)))
    res["atr14_max_abs_diff_vs_system_code"] = worst
    res["pass_atr"] = worst < 1e-9
    # filled grid: bars at m = 2 and m = 5 only
    O = np.full((1, NMIN), np.nan); H = O.copy(); L = O.copy(); C = O.copy()
    O[0, 2], H[0, 2], L[0, 2], C[0, 2] = 10.0, 10.5, 9.9, 10.2
    O[0, 5], H[0, 5], L[0, 5], C[0, 5] = 10.3, 10.4, 10.3, 10.4
    pres, last, mf, Of, Hf, Lf, Cf = filled_grid(O, H, L, C)
    res["pass_fill"] = bool(mf[0] == 2 and np.all(Of[0, :2] == 10.0) and np.all(Cf[0, :2] == 10.0)
                            and Of[0, 3] == 10.2 and Hf[0, 4] == 10.2 and Of[0, 5] == 10.3 and Cf[0, 6] == 10.4
                            and Cf[0, 389] == 10.4 and last[0, 4] == 2 and last[0, 1] == -1)
    res["pass_all"] = all(v for k, v in res.items() if k.startswith("pass_"))
    os.makedirs(os.path.join(out, "meta"), exist_ok=True)
    json.dump(res, open(os.path.join(out, "meta", "selftest.json"), "w"), indent=1)
    log("selftest: " + json.dumps(res))
    return res


# ----------------------------------------------------------------------------------------------------------
# Assemble
# ----------------------------------------------------------------------------------------------------------
def cast_panel(df: pd.DataFrame, cols: list[str]) -> pa.Table:
    arrs, fields = [], []
    for c in cols:
        s = df[c]
        if c in STR:
            a = pa.array(s.astype(str).to_numpy(), pa.string()).dictionary_encode() if c != "symbol" else \
                pa.array(s.astype(str).to_numpy(), pa.string())
        elif c in F64:
            a = pa.array(s.to_numpy(np.float64), pa.float64())
        elif c in I8:
            a = pa.array(s.to_numpy(np.int8), pa.int8())
        elif c in I16:
            a = pa.array(s.to_numpy(np.int16), pa.int16())
        else:
            a = pa.array(s.to_numpy(np.float32), pa.float32())
        arrs.append(a)
        fields.append(pa.field(c, a.type))
    return pa.Table.from_arrays(arrs, schema=pa.schema(fields))


def assemble(out: str) -> None:
    assets = list_assets(out)
    days = pack_days(assets)
    metas = {}
    for d in days:
        p = os.path.join(out, "meta", f"{d}.json")
        assert os.path.exists(p), f"session {d} not reduced yet"
        metas[d] = json.load(open(p))
    # ---- calendar K = ordered FULL sessions
    K = [d for d in days if metas[d]["full"]]
    kpos = {d: i for i, d in enumerate(K)}
    purge = set()
    for blk in ("VAL", "HOLD"):
        purge |= set([d for d in K if block_of(d) == blk][:5])
    log(f"assemble: {len(days)} sessions with a pack, {len(K)} FULL; purge = {sorted(map(str, purge))}")
    # ---- trailing stores over K: valid same-window range wr (per tau) and rv5_day
    symset = set()
    symf = {}
    for d in K:
        s = pd.read_parquet(os.path.join(out, "sym", f"{d}.parquet"))
        symf[d] = s
        symset.update(s["symbol"])
    for d in days:
        if d not in kpos and d >= LIVE_FROM:
            symset.update(pd.read_parquet(os.path.join(out, "sym", f"{d}.parquet"), columns=["symbol"])["symbol"])
    all_syms = np.array(sorted(symset))
    col = pd.Series(np.arange(len(all_syms)), index=all_syms)
    WR = np.full((len(TAUS), len(K), len(all_syms)), np.nan, np.float32)
    RV = np.full((len(K), len(all_syms)), np.nan)
    tau_i = {t: i for i, (t, _) in enumerate(TAUS)}
    for d in K:
        s = symf[d]
        valid = s[(s["m_first"] <= 4) & (s["n_bars"] >= 195)]          # V(i, s)
        RV[kpos[d], col[valid["symbol"]].to_numpy()] = valid["rv5_day"].to_numpy()
        r = pd.read_parquet(os.path.join(out, "red", f"{d}.parquet"), columns=["symbol", "tau", "y_range"])
        r = r[r["symbol"].isin(set(valid["symbol"]))]                  # p0 defined is implied by the red row
        WR[r["tau"].map(tau_i).to_numpy(), kpos[d], col[r["symbol"]].to_numpy()] = r["y_range"].to_numpy()
    del symf

    def trailing(day: dt.date) -> dict:
        """Features from the K-sessions strictly BEFORE `day` (previous 1 / 5 / 20)."""
        pos = kpos[day] if day in kpos else sum(1 for x in K if x < day)
        res = {}
        with np.errstate(invalid="ignore"), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            nan = np.full(len(all_syms), np.nan)
            res["rv_d"] = RV[pos - 1] if pos >= 1 else nan
            w, mth = RV[max(0, pos - 5):pos], RV[max(0, pos - 20):pos]
            res["rv_w"] = np.nanmean(w, axis=0) if len(w) else nan
            res["rv_w_n"] = np.isfinite(w).sum(axis=0)
            res["rv_m"] = np.nanmean(mth, axis=0) if len(mth) else nan
            res["rv_m_n"] = np.isfinite(mth).sum(axis=0)
            for t, i in tau_i.items():
                w20 = WR[i, max(0, pos - 20):pos]
                res[("wr_prev", t)] = WR[i, pos - 1] if pos >= 1 else nan
                res[("wr_mean20", t)] = np.nanmean(w20.astype(np.float64), axis=0) if len(w20) else nan
                res[("wr_n20", t)] = np.isfinite(w20).sum(axis=0)
        return res

    # ---- per session: join, eligibility, write per-month panel files
    pdir = os.path.join(out, "panel")
    os.makedirs(pdir, exist_ok=True)
    for f in os.listdir(pdir):
        os.remove(os.path.join(pdir, f))
    month_parts: dict[tuple[str, str], list[pa.Table]] = {}
    srows = []
    live_parts = []
    for d in days:
        me = metas[d]
        blk = block_of(d)
        in_k = d in kpos
        row = {"session": str(d), "tier": me["tier"], "release_tag": me["release_tag"], "full": int(me["full"]),
               "reason": me["reason"], "spy_bars": me["spy_bars"], "n_symbols": me["n_symbols"],
               "k_idx": kpos.get(d, -1), "block": blk, "purge": int(d in purge),
               "daily_source": me["daily_source"], "n_rows": 0, "n_elig": 0}
        want_panel = in_k and blk in ("FIT", "VAL", "HOLD")
        want_live = d >= LIVE_FROM
        if want_panel or want_live:
            df = pd.read_parquet(os.path.join(out, "red", f"{d}.parquet"))
            dl = pd.read_parquet(os.path.join(out, "daily", f"{d}.parquet"))
            df = df.merge(dl, on="symbol", how="left")
            tr = trailing(d)
            ci = col[df["symbol"]].to_numpy()
            for k in ("rv_d", "rv_w", "rv_w_n", "rv_m", "rv_m_n"):
                df[k] = tr[k][ci]
            for k in ("wr_prev", "wr_mean20", "wr_n20"):
                v = np.empty(len(df), np.float64)
                for t in tau_i:
                    msk = (df["tau"] == t).to_numpy()
                    v[msk] = tr[(k, t)][ci[msk]]
                df[k] = v
            df["n_daily"] = df["n_daily"].fillna(0)
            df["session"], df["k_idx"], df["block"] = str(d), kpos.get(d, -1), blk
            df["purge"], df["tier"] = int(d in purge), me["tier"]
            df["atr_pct_prev"] = df["atr14"] / df["prev_close"]
            df["x_b0"] = df["atr14"] / df["p0"]
            with np.errstate(divide="ignore", invalid="ignore"):
                df["adj_ok"] = (np.abs(np.log(df["p0"] / df["prev_close"])) <= np.log(3.0)).astype(np.int8)
            df["elig_static"] = ((df["n_daily"] >= 21) & (df["prev_close"] >= 2.0) & (df["p0"] >= 2.0)        # E2
                                 & (df["dv_med20"] >= 5e6)                                               # E3
                                 & (df["atr_pct_prev"] >= 0.01)).astype(np.int8)                         # E4
            e5 = (df["m_first"] <= 4) & (df["n_bars_sofar"] >= 0.5 * df["m_t"]) & np.isfinite(df["p0"])
            e6 = (np.isfinite(df["wr_prev"]) & (df["wr_n20"] >= 15) & np.isfinite(df["rv_d"])
                  & (df["rv_w_n"] >= 4) & (df["rv_m_n"] >= 15))
            e1 = in_k and blk in ("FIT", "VAL", "HOLD")
            df["elig"] = ((df["elig_static"] == 1) & e5 & e6 & (df["adj_ok"] == 1) & e1).astype(np.int8)
            df = df.sort_values(["m_t", "symbol"], kind="stable")
            if want_live:
                live_parts.append(cast_panel(df, LIVE_X_COLS))
            if want_panel:
                p = df[df["elig_static"] == 1]
                row["n_rows"], row["n_elig"] = int(len(p)), int(p["elig"].sum())
                month_parts.setdefault(("dev" if blk in ("FIT", "VAL") else "holdout", f"{d:%Y-%m}"), []).append(
                    cast_panel(p, PANEL_COLS))
        srows.append(row)
    sess = pd.DataFrame(srows)
    sess.to_csv(os.path.join(out, "sessions.csv"), index=False)
    for (grp, ym), parts in sorted(month_parts.items()):
        pq.write_table(pa.concat_tables(parts), os.path.join(pdir, f"{grp}-{ym}.parquet"), compression="zstd")
    del month_parts
    # ---- final files (streamed month by month; holdout content is never summarised)
    counts = {}
    for grp in ("dev", "holdout"):
        files = sorted(f for f in os.listdir(pdir) if f.startswith(grp + "-"))
        dest = os.path.join(out, f"panel_{grp}.parquet")
        w, nr = None, 0
        for f in files:
            t = pq.read_table(os.path.join(pdir, f)).unify_dictionaries()
            t = t.cast(pa.schema([pa.field(x.name, pa.string() if pa.types.is_dictionary(x.type) else x.type)
                                  for x in t.schema]))
            if w is None:
                w = pq.ParquetWriter(dest + ".tmp", t.schema, compression="zstd")
            w.write_table(t, row_group_size=1 << 20)
            nr += t.num_rows
        w.close()
        os.replace(dest + ".tmp", dest)
        counts[grp] = nr
    lt = pa.concat_tables([t.cast(pa.schema([pa.field(x.name, pa.string() if pa.types.is_dictionary(x.type)
                                                      else x.type) for x in t.schema])) for t in live_parts])
    pq.write_table(lt, os.path.join(out, "panel_live_x.parquet"), compression="zstd")
    counts["live_x"] = lt.num_rows
    # ---- donor raw file no longer needed
    ddir = os.path.join(out, "raw", "donor")
    if os.path.isdir(ddir):
        for f in os.listdir(ddir):
            os.remove(os.path.join(ddir, f))
    write_build_log(out, assets, days, metas, sess, counts, sorted(map(str, purge)))
    log(f"assemble done: {counts}")


def write_build_log(out, assets, days, metas, sess, counts, purge) -> None:
    st = json.load(open(os.path.join(out, "meta", "selftest.json"))) if os.path.exists(
        os.path.join(out, "meta", "selftest.json")) else {}
    L = ["Educational only - not financial advice", "", "# KQ-01 BUILD_LOG (written by build_panel.py assemble)", "",
         f"Written {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M}Z. Source labels: 2-year history bars "
         "(bars2y-*, sessions to 2026-10-05), Live session bars (bars-*, from 2026-10-06).", ""]
    # packs read
    byt = sum(m["pack_bytes"] for m in metas.values())
    L += ["## Packs read", f"- 1min packs: {len(days)} sessions {days[0]}..{days[-1]} ({byt / 1e9:.2f} GB downloaded, "
          "each deleted after reduction).",
          f"- by tier: 2y {sum(m['tier'] == '2y' for m in metas.values())}, live "
          f"{sum(m['tier'] == 'live' for m in metas.values())}.",
          f"- 1min bars: {sum(m['n_bars_raw'] for m in metas.values()):,} rows; duplicated (symbol, ts) dropped: "
          f"{sum(m['n_dup'] for m in metas.values())}; outside 09:30-15:59 ET dropped: "
          f"{sum(m['n_outside_rth'] for m in metas.values())}; non-positive prices blanked: "
          f"{sum(m['n_badpx'] for m in metas.values())}.",
          f"- median bars per symbol (median over sessions): "
          f"{np.median([m['median_bars_per_symbol'] for m in metas.values()]):.0f} of 390; share of actual bars "
          f"with H = L (mean over sessions): {np.mean([m['share_bars_h_eq_l'] for m in metas.values()]):.3f}.", ""]
    # weekdays without a pack
    miss, d = [], FIRST_DAY
    have = set(days)
    while d <= LAST_DAY:
        if d.weekday() < 5 and d not in have:
            miss.append(f"{d}" + (" (market holiday)" if str(d) in HOLIDAYS else " (NO PACK - not a known holiday)"))
        d += dt.timedelta(days=1)
    L += ["## Weekdays without a 1min pack", "- " + ("; ".join(miss) if miss else "none"), ""]
    # footer checks
    fc = [(str(dd), c) for dd, m in metas.items() for c in m["footer_checks"]]
    bad = [x for x in fc if not x[1]["ok"]]
    own = sum(m["daily_source"] == "own" for m in metas.values())
    donors = sorted(dd for dd, m in metas.items() if m["daily_source"].startswith("donor"))
    L += ["## 1day packs and footer checks",
          f"- footer checks done: {len(fc)} (only the parquet footer statistics of `ts` are read first); failed: "
          f"{len(bad)}" + ("" if not bad else " -> " + "; ".join(f"{a}: {c['pack']} min {c['min_ts_et']}" for a, c in bad)),
          f"- earliest min(ts) seen in any accepted 1day pack: "
          f"{min((c['min_ts_et'] for _, c in fc if c['ok']), default='n/a')} (ET date).",
          f"- sessions using their own 1day pack: {own}; warm-up sessions with no daily data: "
          f"{sum(m['daily_source'] == 'none' for m in metas.values())}.",
          f"- donor sessions ({len(donors)}; their own 1day packs were never downloaded): "
          + (f"{donors[0]}..{donors[-1]}, all from "
             + ", ".join(sorted({metas[x]['daily_source'] for x in donors})) if donors else "none"), ""]
    L += ["## Formula self-test (PREREG section 10 item 12)", "```", json.dumps(st, indent=1), "```", ""]
    nf = sess[sess["full"] == 0]
    L += ["## Calendar", f"- sessions with a pack: {len(sess)}; FULL (calendar K): {int(sess['full'].sum())}; "
          f"not FULL: {len(nf)}.", "- per block (sessions / FULL / not FULL / purge):"]
    for b in ("WARM", "FIT", "VAL", "HOLD"):
        x = sess[sess["block"] == b]
        L.append(f"  - {b}: {len(x)} / {int(x['full'].sum())} / {int((x['full'] == 0).sum())} / {int(x['purge'].sum())}"
                 f" ({100 * (x['full'] == 0).mean():.1f}% not FULL)")
    L += [f"- purge sessions: {', '.join(purge)}", "- non-FULL sessions:"]
    L += [f"  - {r.session} ({r.block}, {r.tier}): {r.reason}; SPY bars {r.spy_bars}, symbols {r.n_symbols}"
          for r in nf.itertuples()]
    L += ["", "## Row counts", f"- panel_dev.parquet: {counts['dev']:,} rows; panel_holdout.parquet: "
          f"{counts['holdout']:,} rows; panel_live_x.parquet: {counts['live_x']:,} rows.",
          "- rows / elig rows per block (from sessions.csv; row counts only):"]
    for b in ("FIT", "VAL", "HOLD"):
        x = sess[(sess["block"] == b) & (sess["full"] == 1)]
        L.append(f"  - {b}: {int(x['n_rows'].sum()):,} rows, {int(x['n_elig'].sum()):,} elig, "
                 f"{len(x)} K-sessions")
    open(os.path.join(out, "BUILD_LOG.md"), "w").write("\n".join(L) + "\n")


# ----------------------------------------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=["list", "selftest", "reduce", "assemble"])
    ap.add_argument("--out", required=True, help="scratch directory (not in git)")
    ap.add_argument("--days", default="", help="comma-separated YYYY-MM-DD list")
    ap.add_argument("--from", dest="d0", default=str(FIRST_DAY))
    ap.add_argument("--to", dest="d1", default=str(LAST_DAY))
    ap.add_argument("--shard", default="0/1", help="i/n: this process takes every n-th session")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if a.stage == "list":
        list_assets(a.out, refresh=True)
    elif a.stage == "selftest":
        sys.exit(0 if selftest(a.out)["pass_all"] else 1)
    elif a.stage == "reduce":
        assets = list_assets(a.out)
        days_all = pack_days(assets)
        if a.days:
            todo = [dt.date.fromisoformat(x) for x in a.days.split(",")]
        else:
            todo = [d for d in days_all if dt.date.fromisoformat(a.d0) <= d <= dt.date.fromisoformat(a.d1)]
        i, n = map(int, a.shard.split("/"))
        todo = [d for k, d in enumerate(todo) if k % n == i]
        for d in todo:
            assert_unlocked(d)
        log(f"reduce: {len(todo)} sessions (shard {a.shard})")
        for d in todo:
            reduce_session(d, a.out, assets, days_all, a.force)
        log("reduce: shard finished")
    else:
        assemble(a.out)


if __name__ == "__main__":
    main()
