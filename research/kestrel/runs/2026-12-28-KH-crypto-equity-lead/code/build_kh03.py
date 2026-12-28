#!/usr/bin/env python3
"""KH-03 data builder (PREREG.md sections 2-8).  Educational only - not financial advice.

Research only.  Reads public 1-minute bar packs (GitHub Release assets) and Alpaca crypto 1-minute bars (GET);
writes ONLY to the scratch directory --out.  No orders, no config, no scoring: this file prints COUNTS only,
never a forward-return statistic.

Stages (each re-runnable / resume-safe)
  list      release assets -> <out>/meta/assets.json (GitHub API, else the dispatcher's scout/assets.txt)
  crypto    BTC/USD + ETH/USD 1-minute bars by calendar month -> <out>/crypto_full/YYYY-MM.parquet
            (<= 37 requests a minute; months already on disk are skipped: 0 requests when all are there)
  reduce    per session 2025-03-03..2026-12-24: download the 1min pack, footer check (min ts on the session
            date, >= 2025-03-01) BEFORE reading, then write
              <out>/bars/<day>.npz     dense 390-minute O/H/L/C/V of the 30 listed symbols
              <out>/daily/<day>.parquet  every pack symbol: daily O/H/L/C, volume, dollar volume, bar counts
              <out>/catraw/<day>.parquet every pack symbol: best 90-minute move (price units) long and short
              <out>/meta/<day>.json    session facts (FULL test inputs, footer, duplicates)
            and DELETE the raw pack.
  assemble  sessions.csv, priors (sigma, beta, point-in-time list, ATR), shocks, follower rows, placebo rows,
            catalogue; each as a full file + *_dev.parquet + *_holdout.parquet.

Bar tiers: sessions to 2026-10-05 = "2-year history bars" (bars2y-YYYY-MM); from 2026-10-06 = "Live session
bars" (bars-YYYY-MM).  The locked block 2024-11-01..2025-02-28 is never in range.
Trade forms T1 / T2 are computed here because they need 1-minute bars; engine label
"KH-03 bar-return event study with costs" (not the MCF backtest engine, not Live).
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import os
import shutil
import subprocess
import sys
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(0, ROOT)

REPO = "misiti15/mcf"
URL = "https://github.com/" + REPO + "/releases/download/{tag}/{name}"
CRYPTO_URL = "https://data.alpaca.markets/v1beta3/crypto/us/bars"
FOOTER_MIN = dt.date(2025, 3, 1)
FIRST_DAY = dt.date(2025, 3, 3)
LAST_DAY = dt.date(2026, 12, 24)
LIVE_FROM = dt.date(2026, 10, 6)
WARM = (dt.date(2025, 3, 3), dt.date(2025, 3, 28))
DEV = (dt.date(2025, 3, 31), dt.date(2026, 5, 21))
PURGE = (dt.date(2026, 5, 22), dt.date(2026, 5, 29))
HOLD = (dt.date(2026, 6, 1), dt.date(2026, 12, 23))
FIXED_EXCL = {"2025-07-03": "half-day", "2025-11-28": "half-day", "2025-12-24": "half-day",
              "2026-11-27": "half-day", "2026-12-24": "half-day", "2026-12-02": "short pack",
              "2026-12-15": "short pack"}
NMIN = 390
M_CAP90 = 384                               # the 15:54 bar (90-minute capture windows are capped 15:55)
ET = "America/New_York"
HORIZONS = (5, 15, 30)
ADV_CAT = 95e6
ADV_CAT_ALT = 75e6                          # exploratory: $95M x 0.79 (minute-built / stored daily dollar volume)

GROUPS = {
    "EX": ["COIN", "HOOD", "CRCL", "GLXY", "FIGR", "BLSH"],
    "MIN": ["MARA", "RIOT", "CLSK", "HUT", "CIFR", "IREN", "WULF", "CORZ", "BTDR"],
    "TRE": ["MSTR", "BMNR", "SBET"],
    "LEV": ["BITX", "MSTU", "MSTX", "CONL"],
    "CTL": ["FBTC", "GBTC", "BITO"],
}
GROUP_OF = {s: g for g, ss in GROUPS.items() for s in ss}
GROUP_OF["ETHU"] = "LEV"
STK = GROUPS["EX"] + GROUPS["MIN"] + GROUPS["TRE"]
SETS = {"STK": STK, "MIN": GROUPS["MIN"], "LEV": GROUPS["LEV"], "CTL": GROUPS["CTL"],
        "EX": GROUPS["EX"], "TRE": GROUPS["TRE"], "ETH": ["BMNR", "SBET", "ETHU", "COIN", "HOOD"]}
MIN_FOLLOWERS = {"STK": 3, "MIN": 3, "LEV": 2, "ETH": 2, "CTL": 2, "EX": 3, "TRE": 2}
BTC_NAMES = STK + GROUPS["LEV"] + GROUPS["CTL"]          # followers / controls of the IBIT, SPY, QQQ shocks
ETH_NAMES = SETS["ETH"]
TRIGS = ["IBIT", "ETHA"]
MKT = ["SPY", "QQQ"]
KEEP = sorted(set(BTC_NAMES + ETH_NAMES + TRIGS + MKT))
# event definitions: id -> (shock series, hedge trigger, form in minutes, K, follower names, entry delays)
DEFS = {
    "IBIT_1m_K3": ("IBIT", "IBIT", 1, 3.0, BTC_NAMES, (2, 1, 5)),
    "IBIT_1m_K4": ("IBIT", "IBIT", 1, 4.0, BTC_NAMES, (2, 1, 5)),
    "IBIT_5m_K3": ("IBIT", "IBIT", 5, 3.0, BTC_NAMES, (2, 1, 5)),
    "ETHA_1m_K3": ("ETHA", "ETHA", 1, 3.0, ETH_NAMES, (2, 1, 5)),
    "SPY_1m_K3": ("SPY", "IBIT", 1, 3.0, BTC_NAMES, (2,)),
    "QQQ_1m_K3": ("QQQ", "IBIT", 1, 3.0, BTC_NAMES, (2,)),
}
PLACEBO_DEFS = ("IBIT_1m_K3", "IBIT_1m_K4", "IBIT_5m_K3", "ETHA_1m_K3")
SPOT_OF = {"IBIT": "BTC/USD", "ETHA": "ETH/USD"}
SPOT_FROM = dt.date(2025, 9, 16)
SPOT_EXCL = {"2026-03-12"}
T_LO = {1: 20, 5: 24}                       # 09:50 / 09:54
T_HI = 355                                  # 15:25
REFRACT = 31
GRID5 = np.arange(20, 386, 5)               # clock grid 09:50 .. 15:55 (price = last close before the stamp)


def log(msg: str) -> None:
    print(f"[{dt.datetime.now():%H:%M:%S}] {msg}", flush=True)


def tier_tag(day: dt.date) -> tuple[str, str]:
    if day >= LIVE_FROM:
        return "live", f"bars-{day:%Y-%m}"
    return "2y", f"bars2y-{day:%Y-%m}"


def block_of(day: dt.date) -> str:
    for name, (a, b) in (("warmup", WARM), ("dev", DEV), ("purge", PURGE), ("holdout", HOLD)):
        if a <= day <= b:
            return name
    return "none"


def assert_ok_day(day: dt.date) -> None:
    assert FIRST_DAY <= day <= LAST_DAY and day >= FOOTER_MIN, f"{day} out of the allowed window"


def hhmm(m: int) -> str:
    return f"{(570 + int(m)) // 60:02d}:{(570 + int(m)) % 60:02d}"


# ----------------------------------------------------------------------------------------------------------
# Release assets
# ----------------------------------------------------------------------------------------------------------
def list_assets(out: str, refresh: bool = False) -> dict:
    path = os.path.join(out, "meta", "assets.json")
    if os.path.exists(path) and not refresh:
        return json.load(open(path))
    tags = sorted({tier_tag(d.date())[1] for d in pd.date_range(FIRST_DAY, LAST_DAY, freq="D")})
    res, ok = {}, True
    for tag in tags:
        res[tag] = {}
        for page in (1, 2, 3):
            r = subprocess.run(["curl", "-sS", "--fail", "--retry", "3",
                                f"https://api.github.com/repos/{REPO}/releases/tags/{tag}"], capture_output=True,
                               text=True) if page == 1 else None
            if page > 1:
                break
            if r.returncode != 0:
                ok = False
                break
            j = json.loads(r.stdout)
            rid, n = j["id"], 0
            pg = 1
            while True:
                r2 = subprocess.run(["curl", "-sS", "--fail", "--retry", "3",
                                     f"https://api.github.com/repos/{REPO}/releases/{rid}/assets?per_page=100&page={pg}"],
                                    capture_output=True, text=True)
                if r2.returncode != 0:
                    ok = False
                    break
                a = json.loads(r2.stdout)
                for x in a:
                    res[tag][x["name"]] = int(x["size"])
                n += len(a)
                if len(a) < 100:
                    break
                pg += 1
        if not ok:
            break
        log(f"list: {tag}: {len(res[tag])} assets")
    if not ok:                                # fall back to the dispatcher's listing (same API, earlier today)
        res = {}
        for ln in open(os.path.join(out, "scout", "assets.txt")):
            tag, name, size = ln.split()
            res.setdefault(tag, {})[name] = int(size)
        res = {t: v for t, v in res.items() if t in tags}
        log(f"list: GitHub API not reachable, used scout/assets.txt ({sum(len(v) for v in res.values())} assets)")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(res, open(path + ".tmp", "w"))
    os.replace(path + ".tmp", path)
    return res


def pack_days(assets: dict) -> list[dt.date]:
    days, d = [], FIRST_DAY
    while d <= LAST_DAY:
        if f"1min-{d}.parquet" in assets.get(tier_tag(d)[1], {}):
            days.append(d)
        d += dt.timedelta(days=1)
    return days


def download(assets: dict, day: dt.date, dest: str) -> str:
    assert_ok_day(day)
    _, tag = tier_tag(day)
    name = f"1min-{day}.parquet"
    assert name in assets.get(tag, {}), f"asset {tag}/{name} not in the release"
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


def footer_range(path: str, col: str = "ts"):
    f = pq.ParquetFile(path)
    md = f.metadata
    i = f.schema_arrow.names.index(col)
    mins, maxs = [], []
    for r in range(md.num_row_groups):
        st = md.row_group(r).column(i).statistics
        assert st is not None and st.has_min_max, f"{path}: no {col} footer statistics"
        mins.append(st.min)
        maxs.append(st.max)
    return pd.Timestamp(min(mins)), pd.Timestamp(max(maxs))


# ----------------------------------------------------------------------------------------------------------
# Crypto bars (Alpaca GET only; keys from env, never printed or written)
# ----------------------------------------------------------------------------------------------------------
def pull_crypto(out: str, seed: str | None) -> None:
    dest = os.path.join(out, "crypto_full")
    os.makedirs(dest, exist_ok=True)
    months = pd.period_range("2025-03", "2026-12", freq="M")
    if seed:
        for m in months:
            a, b = os.path.join(seed, f"{m}.parquet"), os.path.join(dest, f"{m}.parquet")
            if os.path.exists(a) and not os.path.exists(b):
                shutil.copyfile(a, b)
    todo = [m for m in months if not os.path.exists(os.path.join(dest, f"{m}.parquet"))]
    log(f"crypto: {len(months) - len(todo)} months on disk, {len(todo)} to pull")
    nreq = 0
    if todo:
        import requests
        hdr = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
        for m in todo:
            s = m.start_time.strftime("%Y-%m-%dT00:00:00Z")
            e = min((m + 1).start_time, pd.Timestamp("2026-12-25")).strftime("%Y-%m-%dT00:00:00Z")
            assert s >= "2025-03-01"
            rows, tok = [], None
            while True:
                p = {"symbols": "BTC/USD,ETH/USD", "timeframe": "1Min", "start": s, "end": e, "limit": 10000,
                     "sort": "asc"}
                if tok:
                    p["page_token"] = tok
                for attempt in range(4):
                    time.sleep(1.6)                        # <= 37.5 requests a minute, retries included
                    nreq += 1
                    r = requests.get(CRYPTO_URL, headers=hdr, params=p, timeout=60)
                    if r.status_code == 200:
                        break
                    log(f"crypto: HTTP {r.status_code}")
                    time.sleep(20)
                r.raise_for_status()
                j = r.json()
                for k, v in (j.get("bars") or {}).items():
                    for b in v:
                        b["symbol"] = k
                    rows += v
                tok = j.get("next_page_token")
                if not tok:
                    break
            d = pd.DataFrame(rows)
            d["t"] = pd.to_datetime(d.t, utc=True)
            assert d.t.min() >= pd.Timestamp("2025-03-01", tz="UTC")
            d.to_parquet(os.path.join(dest, f"{m}.parquet.tmp"), compression="zstd")
            os.replace(os.path.join(dest, f"{m}.parquet.tmp"), os.path.join(dest, f"{m}.parquet"))
            log(f"crypto: {m} rows {len(d)} requests so far {nreq}")
    log(f"crypto: requests made in this run {nreq}")


def load_crypto(out: str, days: list[str]) -> dict:
    """{symbol: {session: dict(c, n, flat)}} dense 390-minute arrays (NaN = no bar), bar stamp = bar START."""
    parts = []
    for f in sorted(glob.glob(os.path.join(out, "crypto_full", "*.parquet"))):
        lo, _ = footer_range(f, "t")
        assert lo.tz_convert("UTC").date() >= FOOTER_MIN, f"{f}: min(t) {lo} before 2025-03-01 (refused)"
        parts.append(pd.read_parquet(f, columns=["symbol", "t", "h", "l", "c", "n"]))
    d = pd.concat(parts, ignore_index=True)
    assert d.t.min() >= pd.Timestamp("2025-03-01", tz="UTC")
    dup = int(d.duplicated(["symbol", "t"]).sum())
    d = d.drop_duplicates(["symbol", "t"], keep="last")
    et = d.t.dt.tz_convert(ET)
    d["day"] = et.dt.strftime("%Y-%m-%d")
    d["m"] = et.dt.hour * 60 + et.dt.minute - 570
    d = d[(d.m >= 0) & (d.m < NMIN) & d.day.isin(set(days))]
    res = {"_dup": dup}
    for sym, g in d.groupby("symbol"):
        res[sym] = {}
        for day, x in g.groupby("day"):
            c = np.full(NMIN, np.nan)
            n = np.full(NMIN, np.nan)
            fl = np.full(NMIN, np.nan)
            mm = x.m.to_numpy()
            c[mm], n[mm], fl[mm] = x.c.to_numpy(float), x.n.to_numpy(float), (x.h.to_numpy() == x.l.to_numpy())
            res[sym][day] = {"c": c, "n": n, "flat": fl}
    return res


# ----------------------------------------------------------------------------------------------------------
# reduce: 1-minute pack -> dense grid, daily bars, raw catalogue
# ----------------------------------------------------------------------------------------------------------
def load_minute_grid(path: str, day: dt.date):
    lo, hi = footer_range(path)
    lo_d, hi_d = lo.tz_convert(ET).date(), hi.tz_convert(ET).date()
    assert lo_d >= FOOTER_MIN and lo_d == day and hi_d == day, f"{path}: footer {lo}..{hi} not on {day} (refused)"
    m = pd.read_parquet(path)
    et = m["ts"].dt.tz_convert(ET)
    assert int((et.dt.date != day).sum()) == 0, f"bars not dated {day} in the 1min pack"
    mm = (et.dt.hour * 60 + et.dt.minute - 570).to_numpy()
    sec_bad = int(((m["ts"].dt.second != 0) | (m["ts"].dt.microsecond != 0)).sum())
    n_raw = len(m)
    keep = (mm >= 0) & (mm < NMIN)
    m, mm = m[keep], mm[keep]
    dup = m.duplicated(["symbol", "ts"], keep="last").to_numpy()
    m, mm = m[~dup], mm[~dup]
    syms, code = np.unique(m["symbol"].astype(str).to_numpy(), return_inverse=True)
    arr = {}
    for k in ("open", "high", "low", "close", "volume"):
        a = np.full((len(syms), NMIN), np.nan)
        a[code, mm] = m[k].to_numpy(float)
        arr[k] = a
    badpx = ~(np.nan_to_num(arr["low"], nan=1.0) > 0)
    for k in arr:
        arr[k][badpx] = np.nan
    stats = {"n_bars_raw": n_raw, "n_outside_rth": int((~keep).sum()), "n_dup": int(dup.sum()),
             "n_badpx": int(badpx.sum()), "n_not_on_minute": sec_bad, "footer_min_utc": str(lo),
             "footer_max_utc": str(hi), "first_bar_et": str(et.min().time()), "last_bar_et": str(et.max().time())}
    return syms, arr, stats


def last_index(pres: np.ndarray) -> np.ndarray:
    idx = np.where(pres, np.arange(pres.shape[-1]), -1)
    return np.maximum.accumulate(idx, axis=-1)


def catalogue_raw(arr: dict) -> pd.DataFrame:
    """Best 90-minute move per symbol and side in PRICE units (research/bdi/moves/moves.py v1 as rebuilt in the
    KH-02 run: decision every 5 minutes 09:50..15:00, decision price = last close before the decision minute,
    extreme = best high / low of the next 90 minutes capped 15:55, >= 5 bars in the window).  ATR and the
    liquidity floor are applied later (the argmax over decision points does not depend on ATR)."""
    C, H, L = arr["close"], arr["high"], arr["low"]
    pres = ~np.isnan(C)
    n = C.shape[0]
    rows = np.arange(n)
    last = last_index(pres)
    out = {}
    for side in ("long", "short"):
        out[side] = [np.full(n, -np.inf), np.zeros(n, int), np.zeros(n, int), np.full(n, np.nan), np.full(n, np.nan)]
    for m0 in range(20, 331, 5):
        li = last[:, m0 - 1]
        c = np.where(li >= 0, C[rows, np.maximum(li, 0)], np.nan)
        k = min(m0 + 89, M_CAP90)
        w = pres[:, m0:k + 1]
        ok = (w.sum(axis=1) >= 5) & np.isfinite(c)
        hi = np.where(w, H[:, m0:k + 1], -np.inf)
        lo = np.where(w, L[:, m0:k + 1], np.inf)
        for side, mv, tx, px in (("long", hi.max(axis=1) - c, m0 + hi.argmax(axis=1), hi.max(axis=1)),
                                 ("short", c - lo.min(axis=1), m0 + lo.argmin(axis=1), lo.min(axis=1))):
            b = out[side]
            with np.errstate(invalid="ignore"):
                upd = ok & (mv > b[0])
            b[0][upd], b[1][upd], b[2][upd], b[3][upd], b[4][upd] = mv[upd], m0, tx[upd], px[upd], c[upd]
    d = {}
    for side, b in out.items():
        s = side[0]
        d[f"mv_{s}"] = np.where(np.isfinite(b[0]), b[0], np.nan)
        d[f"mdec_{s}"], d[f"mext_{s}"], d[f"extpx_{s}"], d[f"decpx_{s}"] = b[1], b[2], b[3], b[4]
    return pd.DataFrame(d)


def reduce_session(day: dt.date, out: str, assets: dict, force: bool = False) -> None:
    meta_path = os.path.join(out, "meta", f"{day}.json")
    if os.path.exists(meta_path) and not force:
        return
    assert_ok_day(day)
    t0 = time.time()
    tier, tag = tier_tag(day)
    for sub in ("daily", "bars", "catraw", "raw"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    p1m = download(assets, day, os.path.join(out, "raw", f"1min-{day}.parquet"))
    syms, arr, stats = load_minute_grid(p1m, day)
    os.remove(p1m)
    pres = ~np.isnan(arr["close"])
    n_bars = pres.sum(axis=1)
    rows = np.arange(len(syms))
    m_first = pres.argmax(axis=1)
    m_last = NMIN - 1 - pres[:, ::-1].argmax(axis=1)
    daily = pd.DataFrame({
        "symbol": syms, "open": arr["open"][rows, m_first], "high": np.nanmax(arr["high"], axis=1),
        "low": np.nanmin(arr["low"], axis=1), "close": arr["close"][rows, m_last],
        "volume": np.nansum(arr["volume"], axis=1), "dv": np.nansum(arr["close"] * arr["volume"], axis=1),
        "n_bars": n_bars, "m_first": m_first, "m_last": m_last})
    cat = catalogue_raw(arr)
    cat.insert(0, "symbol", syms)
    daily.to_parquet(os.path.join(out, "daily", f"{day}.parquet"), index=False)
    cat.to_parquet(os.path.join(out, "catraw", f"{day}.parquet"), index=False)
    keep = np.isin(syms, KEEP)
    np.savez_compressed(os.path.join(out, "bars", f"{day}.npz"), syms=syms[keep].astype("U"),
                        O=arr["open"][keep], H=arr["high"][keep], L=arr["low"][keep], C=arr["close"][keep],
                        V=arr["volume"][keep].astype(np.float32))
    i_spy = int(np.flatnonzero(syms == "SPY")[0]) if "SPY" in syms else -1
    spy_bars = int(n_bars[i_spy]) if i_spy >= 0 else 0
    n_late = int(pres[:, 330:].any(axis=1).sum())
    meta = {"session": str(day), "tier": tier, "release_tag": tag, "full": bool(spy_bars >= 385 and n_late >= 2000),
            "spy_bars": spy_bars, "n_symbols": int(len(syms)), "n_late330": n_late, "n_kept": int(keep.sum()),
            "kept_missing": sorted(set(KEEP) - set(syms[keep])), "last_minute_any": int(m_last.max()), **stats}
    json.dump(meta, open(meta_path + ".tmp", "w"))
    os.replace(meta_path + ".tmp", meta_path)
    log(f"reduce {day} {tier} full={meta['full']} syms={len(syms)} kept={int(keep.sum())} {time.time() - t0:.1f}s")


# ----------------------------------------------------------------------------------------------------------
# Sessions
# ----------------------------------------------------------------------------------------------------------
def session_table(out: str, assets: dict) -> pd.DataFrame:
    rows = []
    for d in pack_days(assets):
        m = json.load(open(os.path.join(out, "meta", f"{d}.json")))
        blk = block_of(d)
        reason = FIXED_EXCL.get(str(d), "") or ("" if m["full"] else "not FULL")
        if blk == "none":
            reason = reason or "outside blocks"
        r = {"session": str(d), "block": blk, "tier": m["tier"], "full": m["full"], "spy_bars": m["spy_bars"],
             "n_symbols": m["n_symbols"], "n_late330": m["n_late330"], "last_minute_any": m["last_minute_any"],
             "n_dup": m["n_dup"], "excluded": reason, "good": reason == "",
             "scored": reason == "" and blk in ("dev", "holdout")}
        rows.append(r)
    st = pd.DataFrame(rows)
    st["gidx"] = np.where(st.good, st.good.cumsum() - 1, -1)
    return st


# ----------------------------------------------------------------------------------------------------------
# One session's bars
# ----------------------------------------------------------------------------------------------------------
class Sess:
    def __init__(self, day: str, z: dict):
        self.day = day
        self.syms = [str(s) for s in z["syms"]]
        self.ix = {s: i for i, s in enumerate(self.syms)}
        self.O, self.H, self.L, self.C = (np.asarray(z[k], float) for k in "OHLC")
        self.pres = ~np.isnan(self.C)
        self.last = last_index(self.pres)

    @classmethod
    def load(cls, out: str, day: str) -> "Sess":
        return cls(day, dict(np.load(os.path.join(out, "bars", f"{day}.npz"), allow_pickle=False)))

    def close_at(self, i, k):
        """Close of the last actual bar of row(s) i with minute <= k (NaN if none)."""
        k = np.asarray(k)
        li = np.where(k >= 0, self.last[i, np.clip(k, 0, NMIN - 1)], -1)
        return np.where(li >= 0, self.C[i, np.maximum(li, 0)], np.nan)

    def open_at(self, i, m):
        """Price at the start of minute m: that bar's open, else the last close before it."""
        m = np.asarray(m)
        o = self.O[i, np.clip(m, 0, NMIN - 1)]
        return np.where(np.isnan(o), self.close_at(i, m - 1), o)


def session_stats(S: Sess) -> dict:
    """Per-session inputs of the trailing estimates: sd of 1-minute returns 09:50..15:54 (triggers, SPY, QQQ) and
    5-minute returns on the 09:50..15:55 clock grid with a 'really traded' mask (every listed symbol)."""
    st = {"sd1": {}, "n1": {}, "r5": {}, "u5": {}}
    for s in TRIGS + MKT:
        if s not in S.ix:
            continue
        c = S.C[S.ix[s]]
        with np.errstate(invalid="ignore", divide="ignore"):
            r = np.log(c[20:385] / c[19:384])                  # t = 20..384, both bars must exist
        r = r[np.isfinite(r)]
        st["sd1"][s] = float(np.std(r, ddof=1)) if len(r) >= 30 else np.nan
        st["n1"][s] = int(len(r))
    for s, i in S.ix.items():
        p = S.close_at(i, GRID5 - 1)                           # price at each stamp = last close before it
        cnt = np.add.reduceat(S.pres[i, 15:385].astype(int), np.arange(0, 370, 5))   # bars in [g-5, g-1]
        with np.errstate(invalid="ignore", divide="ignore"):
            r = np.log(p[1:] / p[:-1])
        u = np.isfinite(r) & (cnt[1:] > 0)
        st["r5"][s] = np.where(u, r, 0.0)
        st["u5"][s] = u
    return st


def ols2(y, x1, x2):
    """OLS with intercept of y on x1, x2 -> (b1, b2, n)."""
    n = len(y)
    X = np.column_stack([np.ones(n), x1, x2])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return float(b[1]), float(b[2]), n


def beta_for(stats: dict, win: list[str], f: str, trig: str, need: int):
    ys, x1, x2, ns = [], [], [], 0
    for d in win:
        st = stats[d]
        if f not in st["r5"] or trig not in st["r5"] or "SPY" not in st["r5"]:
            continue
        u = st["u5"][f] & st["u5"][trig] & st["u5"]["SPY"]
        if u.sum() < 60:
            continue
        ys.append(st["r5"][f][u])
        x1.append(st["r5"][trig][u])
        x2.append(st["r5"]["SPY"][u])
        ns += 1
    if ns < need:
        return np.nan, np.nan, ns, 0
    b1, b2, n = ols2(np.concatenate(ys), np.concatenate(x1), np.concatenate(x2))
    return b1, b2, ns, n


def daily_features(daily: pd.DataFrame) -> pd.DataFrame:
    """Per symbol-session, from that symbol's PRIOR daily bars only (good sessions; built from 1-minute packs):
    n_daily, prev_close, atr14 (mcf/features.py atr(daily, 14)), adv20 (mean), dv_med20 (median)."""
    d = daily.sort_values(["symbol", "session"]).reset_index(drop=True)
    g = d.groupby("symbol", sort=False)
    pc = g["close"].shift()
    tr = np.fmax(d.high - d.low, np.fmax((d.high - pc).abs(), (d.low - pc).abs()))
    d["tr"] = tr
    g = d.groupby("symbol", sort=False)
    atr = g["tr"].rolling(14, min_periods=14).mean().reset_index(level=0, drop=True)
    adv = g["dv"].rolling(20, min_periods=20).mean().reset_index(level=0, drop=True)
    med = g["dv"].rolling(20, min_periods=20).median().reset_index(level=0, drop=True)
    d["atr_incl"], d["adv_incl"], d["med_incl"], d["n_incl"] = atr, adv, med, g.cumcount() + 1
    g = d.groupby("symbol", sort=False)
    res = pd.DataFrame({"symbol": d.symbol, "session": d.session, "n_daily": g["n_incl"].shift().fillna(0).astype(int),
                        "prev_close": g["close"].shift(), "atr14": g["atr_incl"].shift(),
                        "adv20": g["adv_incl"].shift(), "dv_med20": g["med_incl"].shift(),
                        "prev_session": g["session"].shift()})
    return res


def build_priors(good: list[str], stats: dict, dfeat: pd.DataFrame, i: int) -> dict | None:
    """Everything known before the open of good[i]: uses stats / daily bars of good[:i] only."""
    if i < 20:
        return None
    day = good[i]
    win = good[i - 20:i]
    win60 = good[i - 60:i] if i >= 60 else None
    P = {"sigma": {}, "names": {}}
    for s in TRIGS + MKT:
        v = [stats[d]["sd1"].get(s, np.nan) for d in win]
        P["sigma"][s] = float(np.median(v)) if np.all(np.isfinite(v)) else np.nan
    df = dfeat.get(day, {})
    for f in sorted(set(BTC_NAMES + ETH_NAMES)):
        n_pres = sum(f in stats[d]["r5"] for d in win)
        r = df.get(f)
        rec = {"n_prior_present": n_pres, "prev_close": np.nan, "atr14": np.nan, "dv_med20": np.nan}
        if r is not None:
            rec.update(prev_close=r[0], atr14=r[1], dv_med20=r[2], prev_session=r[3])
        for trig in TRIGS:
            if trig == "ETHA" and f not in ETH_NAMES:
                continue
            if trig == "IBIT" and f not in BTC_NAMES:
                continue
            b1, b2, ns, n = beta_for(stats, win, f, trig, 15)
            rec[f"bT_raw_{trig}"], rec[f"bS_raw_{trig}"], rec[f"nb_sess_{trig}"], rec[f"nb_obs_{trig}"] = b1, b2, ns, n
            rec[f"bT_{trig}"] = float(np.clip(b1, 0, 6)) if np.isfinite(b1) else np.nan
            rec[f"bS_{trig}"] = float(np.clip(b2, -2, 6)) if np.isfinite(b2) else np.nan
            if win60 is not None:
                c1, c2, _, _ = beta_for(stats, win60, f, trig, 45)
                rec[f"bT60_{trig}"] = float(np.clip(c1, 0, 6)) if np.isfinite(c1) else np.nan
                rec[f"bS60_{trig}"] = float(np.clip(c2, -2, 6)) if np.isfinite(c2) else np.nan
            else:
                rec[f"bT60_{trig}"] = rec[f"bS60_{trig}"] = np.nan
        base = (n_pres == 20 and rec.get("prev_session") == good[i - 1] and rec["prev_close"] >= 5
                and rec["dv_med20"] >= 50e6 and np.isfinite(rec["atr14"]) and rec["atr14"] > 0)
        rec["pit_base"] = bool(base)
        P["names"][f] = rec
    return P


# ----------------------------------------------------------------------------------------------------------
# Shock events (trigger bars up to t only)
# ----------------------------------------------------------------------------------------------------------
def z_series(c: np.ndarray, sigma: float, form: int):
    """(ret, z) arrays over minutes; NaN where bar t or bar t - form is missing."""
    r = np.full(NMIN, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        r[form:] = np.log(c[form:] / c[:-form])
    return r, r / (sigma * np.sqrt(form))


def find_shocks(c: np.ndarray, sigma: float, form: int, K: float) -> list[tuple[int, int, float, float]]:
    if not np.isfinite(sigma) or sigma <= 0:
        return []
    r, z = z_series(c, sigma, form)
    out, nxt = [], T_LO[form]
    for t in range(T_LO[form], T_HI + 1):
        if t < nxt or not np.isfinite(z[t]):
            continue
        if abs(z[t]) >= K and r[t] != 0:
            out.append((t, int(np.sign(r[t])), float(z[t]), float(r[t])))
            nxt = t + REFRACT
    return out


# ----------------------------------------------------------------------------------------------------------
# Costs
# ----------------------------------------------------------------------------------------------------------
_CM: dict = {}


def _cost_model() -> dict:
    if "m" not in _CM:
        import yaml
        cfg = yaml.safe_load(open(os.path.join(ROOT, "config", "default.yaml")))
        _CM["m"] = cfg["costs"]["live_model"]
    return _CM["m"]


def lr8_parts(p: np.ndarray, day) -> tuple[np.ndarray, np.ndarray]:
    """LR8 per share at price p (mcf.costs.lot_costs formulas, rates from config costs.live_model), split into
    (everything except the exit slip, market-exit slip): entry 1 bp + SEC (one sale) + TAF (one sale) + CAT (two
    sides); market exit max($0.01, 1 bp).  Sum = the KH-02 run's lr8_cost_per_share."""
    m = _cost_model()
    from mcf.costs import rate_on
    f = m.get("fees") or {}
    sec = rate_on(f.get("sec_per_million"), day).get("rate", 0.0) / 1e6
    taf = float(rate_on(f.get("taf"), day).get("per_share", 0.0))
    cat = float(rate_on(f.get("cat"), day).get("per_share_side", 0.0))
    base = float(m.get("entry_bps", 1.0)) * p / 1e4 + sec * p + taf + 2 * cat
    mkt = np.maximum(float(m.get("market_exit_min_per_share", 0.01)), float(m.get("market_exit_bps", 1.0)) * p / 1e4)
    return base, mkt


def lr8_cost_per_share(p: np.ndarray, day) -> np.ndarray:
    a, b = lr8_parts(p, day)
    return a + b


def strict_cost_per_share(p):
    return 2 * (0.01 + 1e-4 * p) + 1.4e-4 * p


# ----------------------------------------------------------------------------------------------------------
# Follower rows of one (session, minute, side)
# ----------------------------------------------------------------------------------------------------------
FEATURE_COLS = ["symbol", "group", "t", "t0", "side", "pit_ok", "prev_close", "atr14", "dv_med20", "bT", "bS",
                "bT_raw", "bS_raw", "nb_sess", "nb_obs", "bT60", "bS60", "etb", "has_bar_t", "has_ref", "m_ref",
                "F_ref", "T_ref", "S_ref", "F_t", "T_t", "S_t", "fmv_t_bp", "imp_t_bp", "G_bp", "one_r"]
ENTRY_COLS = ["delay", "m_e", "entry_late", "has_entry", "F_e", "T_e", "S_e", "T_e_is_open", "S_e_is_open",
              "fmv_e_bp", "imp_e_bp", "cost_lr8_bp", "cost_strict_bp", "cost_lr8_R", "cost_strict_R", "cost_tier",
              "stop_px", "t2_cost_strict_R", "t2_cost_lr8_R"]
OUTCOME_COLS = ([f"{a}_{h}" for h in HORIZONS for a in
                 ("valid", "exit_min", "F", "T", "S", "raw_bp", "trig_bp", "spy_bp", "H_bp", "H60_bp", "fmv_bp",
                  "imp_bp", "t1_stopped", "t1_gross_R", "t1_R_lr8", "t1_R_strict", "t2_gross_R", "t2_R_lr8",
                  "t2_R_strict")]
                + ["t1_stop_min", "t1_fill", "fwd90_up_atr", "fwd90_dn_atr", "fwd90_up_min", "fwd90_dn_min",
                   "fwd90_bars"])


def rows_for(S: Sess, P: dict, hedge: str, form: int, t: int, side: int, delay: int, names: list[str],
             etb: dict) -> pd.DataFrame:
    """One row per listed, point-in-time-eligible name.  FEATURE_COLS use bars with minute <= t only (and the
    priors P, which use earlier sessions only); ENTRY_COLS add the opens of the entry minute; OUTCOME_COLS use
    bars at / after the entry."""
    names = [f for f in names if f in S.ix and P["names"][f]["pit_base"]
             and np.isfinite(P["names"][f][f"bT_{hedge}"]) and np.isfinite(P["names"][f][f"bS_{hedge}"])]
    n = len(names)
    if n == 0 or hedge not in S.ix or "SPY" not in S.ix:
        return pd.DataFrame()
    idx = np.array([S.ix[f] for f in names])
    iT, iS = S.ix[hedge], S.ix["SPY"]
    pr = [P["names"][f] for f in names]
    bT = np.array([p[f"bT_{hedge}"] for p in pr])
    bS = np.array([p[f"bS_{hedge}"] for p in pr])
    bT60 = np.array([p[f"bT60_{hedge}"] for p in pr])
    bS60 = np.array([p[f"bS60_{hedge}"] for p in pr])
    atr = np.array([p["atr14"] for p in pr])
    one_r = 0.25 * atr
    t0 = t if form == 1 else t - 4
    # ---------------------------------------------------------------- known at the decision (bars <= t)
    has_t = S.pres[idx, t]
    sub = S.pres[idx, t0 - 3:t0]
    has_ref = sub.any(axis=1)
    m_ref = t0 - 1 - sub[:, ::-1].argmax(axis=1)
    F_ref = np.where(has_ref, S.C[idx, m_ref], np.nan)
    T_ref, S_ref = S.close_at(iT, m_ref), S.close_at(iS, m_ref)
    F_t = S.C[idx, t]
    T_t, S_t = np.full(n, float(S.close_at(iT, t))), np.full(n, float(S.close_at(iS, t)))
    with np.errstate(invalid="ignore", divide="ignore"):
        fmv_t = np.log(F_t / F_ref)
        imp_t = bT * np.log(T_t / T_ref) + bS * np.log(S_t / S_ref)
    G = side * (imp_t - fmv_t)
    f = {"symbol": names, "group": [GROUP_OF[x] for x in names], "t": t, "t0": t0, "side": side, "pit_ok": True,
         "prev_close": [p["prev_close"] for p in pr], "atr14": atr, "dv_med20": [p["dv_med20"] for p in pr],
         "bT": bT, "bS": bS, "bT_raw": [p[f"bT_raw_{hedge}"] for p in pr],
         "bS_raw": [p[f"bS_raw_{hedge}"] for p in pr], "nb_sess": [p[f"nb_sess_{hedge}"] for p in pr],
         "nb_obs": [p[f"nb_obs_{hedge}"] for p in pr], "bT60": bT60, "bS60": bS60,
         "etb": [bool(etb.get(x, False)) for x in names], "has_bar_t": has_t, "has_ref": has_ref,
         "m_ref": np.where(has_ref, m_ref, -1), "F_ref": F_ref, "T_ref": np.where(has_ref, T_ref, np.nan),
         "S_ref": np.where(has_ref, S_ref, np.nan), "F_t": F_t, "T_t": T_t, "S_t": S_t,
         "fmv_t_bp": fmv_t * 1e4, "imp_t_bp": imp_t * 1e4, "G_bp": G * 1e4, "one_r": one_r}
    # ---------------------------------------------------------------- entry (open of minute t + delay, else + 1)
    m1, m2 = t + delay, t + delay + 1
    p1 = S.pres[idx, m1] if m1 < NMIN else np.zeros(n, bool)
    p2 = S.pres[idx, m2] if m2 < NMIN else np.zeros(n, bool)
    has_e = p1 | p2
    m_e = np.where(p1, m1, m2)
    m_ec = np.minimum(m_e, NMIN - 1)
    F_e = np.where(has_e, S.O[idx, m_ec], np.nan)
    T_e, S_e = S.open_at(iT, m_ec), S.open_at(iS, m_ec)
    T_e, S_e = np.where(has_e, T_e, np.nan), np.where(has_e, S_e, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        fmv_e = np.log(F_e / F_ref)
        imp_e = bT * np.log(T_e / T_ref) + bS * np.log(S_e / S_ref)
    lr8_base, lr8_mkt = lr8_parts(F_e, S.day)
    c_lr8 = lr8_base + lr8_mkt
    c_strict = strict_cost_per_share(F_e)
    with np.errstate(invalid="ignore", divide="ignore"):
        hs = bT * F_e / T_e                                       # trigger-fund shares per follower share (T2)
    c2_strict = c_strict + hs * strict_cost_per_share(T_e)
    c2_lr8 = c_lr8 + hs * lr8_cost_per_share(T_e, S.day)
    stop_px = F_e - side * one_r
    strict_bp = c_strict / F_e * 1e4
    e = {"delay": delay, "m_e": np.where(has_e, m_e, -1), "entry_late": has_e & ~p1, "has_entry": has_e,
         "F_e": F_e, "T_e": T_e, "S_e": S_e, "T_e_is_open": S.pres[iT, m_ec] & has_e,
         "S_e_is_open": S.pres[iS, m_ec] & has_e, "fmv_e_bp": fmv_e * 1e4, "imp_e_bp": imp_e * 1e4,
         "cost_lr8_bp": c_lr8 / F_e * 1e4, "cost_strict_bp": strict_bp, "cost_lr8_R": c_lr8 / one_r,
         "cost_strict_R": c_strict / one_r,
         "cost_tier": np.where(np.isfinite(strict_bp), np.where(strict_bp <= 10, "low", "high"), ""),
         "stop_px": stop_px, "t2_cost_strict_R": c2_strict / one_r, "t2_cost_lr8_R": c2_lr8 / one_r}
    # ---------------------------------------------------------------- outcomes (bars at / after the entry)
    o = {}
    cols = np.arange(NMIN)[None, :]
    w = S.pres[idx] & (cols >= m_e[:, None]) & has_e[:, None]
    with np.errstate(invalid="ignore"):
        hit = w & np.where(side > 0, S.L[idx] <= stop_px[:, None], S.H[idx] >= stop_px[:, None])
    any_hit = hit.any(axis=1)
    j = hit.argmax(axis=1)
    o_hit = S.O[idx, j]
    fill = np.where(side > 0, np.minimum(o_hit, stop_px), np.maximum(o_hit, stop_px))
    fill = np.where(any_hit, fill, np.nan)
    stop_min = np.where(any_hit, j, np.nan)
    stop_cost = np.maximum(0.02, 4e-4 * fill)
    for h in HORIZONS:
        k = m_e + h - 1
        inb = has_e & (k <= NMIN - 1)
        kc = np.minimum(k, NMIN - 1)
        li = S.last[idx, kc]
        exit_ok = inb & (li >= k - 2) & (li >= m_e)
        F_h = np.where(inb & (li >= 0), S.C[idx, np.maximum(li, 0)], np.nan)
        T_h = np.where(inb, S.close_at(iT, kc), np.nan)
        S_h = np.where(inb, S.close_at(iS, kc), np.nan)
        with np.errstate(invalid="ignore", divide="ignore"):
            rf, rt, rs = np.log(F_h / F_e), np.log(T_h / T_e), np.log(S_h / S_e)
        valid = has_t & has_ref & exit_ok
        o[f"valid_{h}"] = valid
        o[f"exit_min_{h}"] = np.where(inb, li, -1)
        o[f"F_{h}"], o[f"T_{h}"], o[f"S_{h}"] = F_h, T_h, S_h
        o[f"raw_bp_{h}"], o[f"trig_bp_{h}"], o[f"spy_bp_{h}"] = side * rf * 1e4, side * rt * 1e4, side * rs * 1e4
        o[f"H_bp_{h}"] = side * (rf - bT * rt - bS * rs) * 1e4
        o[f"H60_bp_{h}"] = side * (rf - bT60 * rt - bS60 * rs) * 1e4
        with np.errstate(invalid="ignore", divide="ignore"):
            o[f"fmv_bp_{h}"] = np.log(F_h / F_ref) * 1e4
            o[f"imp_bp_{h}"] = (bT * np.log(T_h / T_ref) + bS * np.log(S_h / S_ref)) * 1e4
        stopped = any_hit & (stop_min <= k) & inb
        gross = np.where(stopped, side * (fill - F_e), side * (F_h - F_e))
        net_strict = gross - c_strict - np.where(stopped, stop_cost, 0.0)
        net_lr8 = gross - lr8_base - np.where(stopped, stop_cost, lr8_mkt)       # LR8: a stop exit pays the stop
        o[f"t1_stopped_{h}"] = stopped                                           # cost instead of the market exit
        o[f"t1_gross_R_{h}"] = gross / one_r
        o[f"t1_R_lr8_{h}"] = net_lr8 / one_r
        o[f"t1_R_strict_{h}"] = net_strict / one_r
        g2 = side * ((F_h - F_e) - bT * F_e * (T_h / T_e - 1.0))                 # $ per follower share, no stop
        o[f"t2_gross_R_{h}"] = g2 / one_r
        o[f"t2_R_lr8_{h}"] = (g2 - c2_lr8) / one_r
        o[f"t2_R_strict_{h}"] = (g2 - c2_strict) / one_r
    o["t1_stop_min"], o["t1_fill"] = stop_min, fill
    k90 = np.minimum(m_e + 89, M_CAP90)
    w90 = w & (cols <= k90[:, None])
    hi = np.where(w90, S.H[idx], -np.inf)
    lo = np.where(w90, S.L[idx], np.inf)
    some = w90.any(axis=1)
    o["fwd90_up_atr"] = np.where(some, (hi.max(axis=1) - F_e) / atr, np.nan)
    o["fwd90_dn_atr"] = np.where(some, (F_e - lo.min(axis=1)) / atr, np.nan)
    o["fwd90_up_min"] = np.where(some, hi.argmax(axis=1), -1)
    o["fwd90_dn_min"] = np.where(some, lo.argmin(axis=1), -1)
    o["fwd90_bars"] = w90.sum(axis=1)
    df = pd.DataFrame({**f, **e, **o})
    assert list(df.columns) == FEATURE_COLS + ENTRY_COLS + OUTCOME_COLS
    return df


def shock_features(S: Sess, P: dict, shock_sym: str, form: int, t: int, side: int, ret: float, spot: dict,
                   def_id: str) -> dict:
    """Event-level facts known at the close of bar t (SPY's own z, the spot cross-check)."""
    f = {}
    for s in MKT:
        if s in S.ix:
            _, z = z_series(S.C[S.ix[s]], P["sigma"][s], 1)
            f[f"{s.lower()}_z_t"], f[f"{s.lower()}_z_tm1"] = float(z[t]), float(z[t - 1])
    sp = SPOT_OF.get(shock_sym)
    f["spot_eligible"] = bool(sp and dt.date.fromisoformat(S.day) >= SPOT_FROM and S.day not in SPOT_EXCL)
    f["spot_bar_t"] = f["spot_bar_tm1"] = False
    f["spot_ret_t_bp"] = f["spot_ret_tm1_bp"] = f["spot_n_t"] = f["spot_flat_t"] = np.nan
    f["spot_confirm"] = False
    if sp and S.day in spot.get(sp, {}):
        b = spot[sp][S.day]
        c = b["c"]
        with np.errstate(invalid="ignore", divide="ignore"):
            r0 = np.log(c[t] / c[t - form])
            r1 = np.log(c[t - 1] / c[t - 1 - form])
        f["spot_bar_t"], f["spot_bar_tm1"] = bool(np.isfinite(c[t])), bool(np.isfinite(c[t - 1]))
        f["spot_ret_t_bp"], f["spot_ret_tm1_bp"] = float(r0 * 1e4), float(r1 * 1e4)
        f["spot_n_t"], f["spot_flat_t"] = float(b["n"][t]), float(b["flat"][t])
        f["spot_confirm"] = bool(any(np.isfinite(r) and np.sign(r) == side and abs(r) >= 0.5 * abs(ret)
                                     for r in (r0, r1)))
    return f


def session_shocks(S: Sess, P: dict) -> dict:
    out = {}
    for def_id, (shock_sym, hedge, form, K, names, delays) in DEFS.items():
        out[def_id] = find_shocks(S.C[S.ix[shock_sym]], P["sigma"][shock_sym], form, K) if shock_sym in S.ix else []
    return out


def build_session(S: Sess, P: dict, shocks: dict, etb: dict, spot: dict, meta: dict):
    """Shock table and follower rows of one session."""
    ev_rows, rows = [], []
    for def_id, (shock_sym, hedge, form, K, names, delays) in DEFS.items():
        for (t, side, z, ret) in shocks[def_id]:
            eid = f"{S.day}_{def_id}_{t:03d}"
            e = {"event_id": eid, "def_id": def_id, "shock_sym": shock_sym, "hedge": hedge, "form": form, "K": K,
                 "t": t, "t_et": hhmm(t), "side": side, "z": z, "ret_bp": ret * 1e4,
                 "sigma_bp": P["sigma"][shock_sym] * 1e4, **meta}
            e.update(shock_features(S, P, shock_sym, form, t, side, ret, spot, def_id))
            for delay in delays:
                r = rows_for(S, P, hedge, form, t, side, delay, names, etb)
                if not len(r):
                    continue
                r.insert(0, "event_id", eid)
                r.insert(1, "def_id", def_id)
                rows.append(r)
                if delay == 2:
                    e["n_rows"] = len(r)
                    for sname, members in SETS.items():
                        mem = r.symbol.isin(members).to_numpy()
                        e[f"n_pit_{sname}"] = int(mem.sum())
                        for h in HORIZONS:
                            e[f"n_valid_{sname}_{h}"] = int((mem & r[f"valid_{h}"].to_numpy()).sum())
            ev_rows.append(e)
    R = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
    for k, v in meta.items():
        if len(R):
            R.insert(0, k, v)
    return pd.DataFrame(ev_rows), R


def placebo_candidates(c: np.ndarray, sigma: float, form: int, t: int, ev_minutes: list[int]):
    """Is minute t of an earlier session a placebo minute?  -> (kept, reason, side, z, ret)."""
    if not np.isfinite(sigma) or sigma <= 0:
        return False, "no_sigma", 0, np.nan, np.nan
    r, z = z_series(c, sigma, form)
    if not np.isfinite(z[t]):
        return False, "no_bar", 0, np.nan, np.nan
    if abs(z[t]) >= 2:
        return False, "z_ge_2", 0, float(z[t]), float(r[t])
    if any(abs(t - m) <= 30 for m in ev_minutes):
        return False, "event_within_30", 0, float(z[t]), float(r[t])
    if r[t] == 0:
        return False, "zero_return", 0, 0.0, 0.0
    return True, "", int(np.sign(r[t])), float(z[t]), float(r[t])


def placebo_for(d: str, scored: list[str], sess: dict, priors: dict, shocks: dict, etb: dict, blk: dict,
                tier: dict, with_rows: bool = True):
    """Placebo minutes of every crypto shock of session d: the same clock minute in each of the prior 5 scored
    sessions (kept when the trigger's own |z| < 2 there and no event of that definition within 30 minutes)."""
    PM, PL = [], []
    si = scored.index(d)
    prev5 = scored[max(0, si - 5):si][::-1]
    for def_id in PLACEBO_DEFS:
        shock_sym, hedge, form, K, names, _ = DEFS[def_id]
        for (t, side, z, ret) in shocks[d][def_id]:
            eid = f"{d}_{def_id}_{t:03d}"
            for rank, pd_ in enumerate(prev5, 1):
                Sp, Pp = sess[pd_], priors[pd_]
                kept, why, pside, pz, pret = placebo_candidates(
                    Sp.C[Sp.ix[shock_sym]], Pp["sigma"][shock_sym], form, t, [x[0] for x in shocks[pd_][def_id]])
                pm = {"split": blk[d], "parent_event_id": eid, "parent_session": d, "def_id": def_id,
                      "placebo_session": pd_, "placebo_rank": rank, "t": t, "kept": kept, "reason": why,
                      "side": pside, "z": pz, "ret_bp": pret * 1e4 if np.isfinite(pret) else np.nan, "n_rows": 0}
                if kept and with_rows:
                    r = rows_for(Sp, Pp, hedge, form, t, pside, 2, names, etb)
                    if len(r):
                        for j, (k, v) in enumerate((("split", blk[d]), ("parent_event_id", eid),
                                                    ("parent_session", d), ("def_id", def_id), ("session", pd_),
                                                    ("tier", tier[pd_]), ("placebo_rank", rank), ("z", pz),
                                                    ("ret_bp", pret * 1e4))):
                            r.insert(j, k, v)
                        PL.append(r)
                        pm["n_rows"] = len(r)
                PM.append(pm)
    return PM, PL



# ----------------------------------------------------------------------------------------------------------
# assemble
# ----------------------------------------------------------------------------------------------------------
def load_etb() -> dict:
    c = pd.read_csv(os.path.join(ROOT, "research", "explorer", "2026-12-26-B-tradable-shorts", "results",
                                 "classes.csv"))
    return dict(zip(c.symbol.astype(str), c.etb.astype(bool)))


def load_world(out: str, st: pd.DataFrame):
    """Bars of every good session, per-session stats, daily features (all symbols)."""
    good = st[st.good].session.tolist()
    sess = {d: Sess.load(out, d) for d in good}
    stats = {d: session_stats(sess[d]) for d in good}
    daily = pd.concat([pd.read_parquet(os.path.join(out, "daily", f"{d}.parquet")).assign(session=d) for d in good],
                      ignore_index=True)
    return good, sess, stats, daily


def dfeat_lookup(feat: pd.DataFrame) -> dict:
    x = feat[feat.symbol.isin(set(BTC_NAMES + ETH_NAMES))]
    res: dict = {}
    for r in x.itertuples(index=False):
        res.setdefault(r.session, {})[r.symbol] = (r.prev_close, r.atr14, r.dv_med20, r.prev_session)
    return res


def build_catalogue(out: str, st: pd.DataFrame, feat: pd.DataFrame, adv_floor: float = ADV_CAT) -> pd.DataFrame:
    res = []
    fx = feat.set_index(["session", "symbol"]).sort_index()
    listed = set(BTC_NAMES + ETH_NAMES)
    for r in st[st.good & (st.block != "warmup")].itertuples():
        c = pd.read_parquet(os.path.join(out, "catraw", f"{r.session}.parquet"))
        f = fx.loc[r.session].reindex(c.symbol)
        atr, pc, adv, nd = (f[k].to_numpy(float) for k in ("atr14", "prev_close", "adv20", "n_daily"))
        with np.errstate(invalid="ignore", divide="ignore"):
            in_cat = (pc >= 5) & (atr / pc >= 0.01) & (nd >= 20) & (adv >= adv_floor)
        for side in ("long", "short"):
            s = side[0]
            ok = in_cat & np.isfinite(c[f"mv_{s}"].to_numpy())
            df = pd.DataFrame({"split": r.block, "session": r.session, "tier": r.tier, "symbol": c.symbol[ok],
                               "side": side, "move_atr": c[f"mv_{s}"].to_numpy()[ok] / atr[ok],
                               "m_dec": c[f"mdec_{s}"].to_numpy()[ok], "m_ext": c[f"mext_{s}"].to_numpy()[ok],
                               "ext_px": c[f"extpx_{s}"].to_numpy()[ok], "dec_px": c[f"decpx_{s}"].to_numpy()[ok],
                               "atr14": atr[ok], "adv20": adv[ok]})
            df = df.sort_values(["move_atr", "symbol"], ascending=[False, True]).reset_index(drop=True)
            df["rank"] = np.arange(1, len(df) + 1)
            df["top25"] = df["rank"] <= 25
            df["thr25"] = float(df.move_atr.iloc[24]) if len(df) >= 25 else np.nan
            df["n_universe"] = len(df)
            df["listed"] = df.symbol.isin(listed)
            res.append(df[(df["rank"] <= 50) | df.listed])
    return pd.concat(res, ignore_index=True)


def write_split(out: str, stem: str, df: pd.DataFrame) -> None:
    df.to_parquet(os.path.join(out, f"{stem}.parquet"), index=False)
    for sp in ("dev", "holdout"):
        df[df.split == sp].to_parquet(os.path.join(out, f"{stem}_{sp}.parquet"), index=False)
    log(f"{stem}: rows {len(df)} " + json.dumps(df.split.value_counts().to_dict()))


def assemble(out: str) -> None:
    assets = list_assets(out)
    st = session_table(out, assets)
    st.to_csv(os.path.join(out, "sessions.csv"), index=False)        # written BEFORE any outcome is computed
    log("sessions: " + json.dumps(st.groupby(["block", "excluded"]).size().rename("n").reset_index()
                                  .to_dict("records")))
    etb = load_etb()
    good, sess, stats, daily = load_world(out, st)
    feat = daily_features(daily)
    dfl = dfeat_lookup(feat)
    spot = load_crypto(out, good)
    blk = dict(zip(st.session, st.block))
    tier = dict(zip(st.session, st.tier))
    priors, shocks = {}, {}
    for i, d in enumerate(good):
        P = build_priors(good, stats, dfl, i)
        if P is None:
            continue
        priors[d] = P
        shocks[d] = session_shocks(sess[d], P)
    # priors table (known before each open)
    pr_rows = []
    for d, P in priors.items():
        for f, rec in P["names"].items():
            pr_rows.append({"split": blk[d], "session": d, "symbol": f, "group": GROUP_OF[f],
                            **{k: v for k, v in rec.items()}})
    pri = pd.DataFrame(pr_rows)
    sg = pd.DataFrame([{"split": blk[d], "session": d, **{f"sigma_{s}": P["sigma"][s] for s in TRIGS + MKT},
                        **{f"sd1_{s}": stats[d]["sd1"].get(s, np.nan) for s in TRIGS + MKT}}
                       for d, P in priors.items()])
    write_split(out, "priors", pri)
    write_split(out, "sigma", sg)
    # shocks + follower rows
    scored = [d for d in good if blk[d] in ("dev", "holdout")]
    E, R, PL, PM = [], [], [], []
    for d in good:
        if blk[d] == "warmup" or d not in priors:
            continue
        meta = {"tier": tier[d], "session": d, "split": blk[d]}
        ev, rows = build_session(sess[d], priors[d], shocks[d], etb, spot, meta)
        E.append(ev)
        R.append(rows)
        if blk[d] not in ("dev", "holdout"):
            continue
        pm, pl = placebo_for(d, scored, sess, priors, shocks, etb, blk, tier)
        PM += pm
        PL += pl
        log(f"assemble {d} {blk[d]}: shocks {len(ev)} rows {len(rows)}")
    ev = pd.concat(E, ignore_index=True)
    rows = pd.concat(R, ignore_index=True)
    rows = rows.merge(ev[["event_id", "z", "ret_bp", "spot_eligible", "spot_confirm", "spy_z_t", "spy_z_tm1"]],
                      on="event_id", how="left")
    write_split(out, "shocks", ev)
    write_split(out, "rows", rows)
    write_split(out, "placebo", pd.concat(PL, ignore_index=True))
    write_split(out, "placebo_minutes", pd.DataFrame(PM))
    write_split(out, "catalogue", build_catalogue(out, st, feat))
    write_split(out, "catalogue_alt75", build_catalogue(out, st, feat, ADV_CAT_ALT))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["list", "crypto", "reduce", "assemble"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--days", default=None)
    ap.add_argument("--seed", default=None, help="crypto: folder with months already pulled (copied, not re-pulled)")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "meta"), exist_ok=True)
    if a.stage == "list":
        list_assets(a.out, refresh=True)
        return
    if a.stage == "crypto":
        pull_crypto(a.out, a.seed)
        return
    assets = list_assets(a.out)
    if a.stage == "reduce":
        days = pack_days(assets)
        if a.days:
            days = [dt.date.fromisoformat(x) for x in a.days.split(",")]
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
