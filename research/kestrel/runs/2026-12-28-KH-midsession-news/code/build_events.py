#!/usr/bin/env python3
"""KH-02 event / control / catalogue builder (PREREG.md sections 3-8).  Educational only - not financial advice.

Research only: reads public 1-minute / daily bar packs (GitHub Release assets) and the news table written by
build_news.py; writes ONLY to the scratch directory --out.  No orders, no config, no scoring: this file prints
COUNTS only, never a forward-return statistic.

Stages (each re-runnable)
  list      one `gh api` call per release tag -> <out>/meta/assets.json
  reduce    per session 2026-05-13..2026-12-24: download the 1day pack (footer check min(ts) >= 2025-03-01, the
            session's own daily bar excluded) and the 1min pack; write
              <out>/daily/<day>.parquet   per symbol: n_daily, prev_close, atr14, dv_med20, adv20, beta, n_beta
              <out>/bars/<day>.npz        dense 390-minute O/H/L/C/V of the kept symbols (universe floors or
                                          ADV >= $95M, plus SPY)
              <out>/symsum/<day>.parquet  per pack symbol: n_bars, m_first, m_last, last_close (split check)
              <out>/meta/<day>.json       session facts (FULL test inputs, footer check)
            then DELETE the raw packs.
  extras    list of catalogue-universe names outside the 1,021 (for the extra news pull) -> meta/extra_symbols.txt
  assemble  events / controls / pool / catalogue tables + dev / purge / holdout copies + sessions.csv

Bar tiers: sessions to 2026-10-05 = "2-year history bars" (bars2y-YYYY-MM); from 2026-10-06 = "Live session
bars" (bars-YYYY-MM).  The locked block 2024-11-01..2025-02-28 is never in range (first pack 2026-05-13, daily
packs footer-checked).

The one trade form T1 (PREREG section 6) is computed here because it needs 1-minute bars; engine label
"KH-02 bar-return event study with costs" (not the MCF backtest engine, not Live).
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "research", "earnings_cal_1222"))
sys.path.insert(0, ROOT)

REPO = "misiti15/mcf"
URL = "https://github.com/" + REPO + "/releases/download/{tag}/{name}"
LOCK_HI = dt.date(2025, 2, 28)
FOOTER_MIN = dt.date(2025, 3, 1)
NEWS_FIRST = dt.date(2026, 4, 29)
FIRST_DAY = dt.date(2026, 5, 13)          # first scored session (warm-up 04-29..05-12 is news-only)
LAST_DAY = dt.date(2026, 12, 24)
LIVE_FROM = dt.date(2026, 10, 6)
DEV = (dt.date(2026, 5, 13), dt.date(2026, 9, 30))
PURGE = (dt.date(2026, 10, 1), dt.date(2026, 10, 5))
HOLD = (dt.date(2026, 10, 6), dt.date(2026, 12, 24))
FIXED_EXCL = {"2026-11-27": "half-day", "2026-12-24": "half-day", "2026-12-02": "short pack",
              "2026-12-15": "short pack"}
NMIN = 390
M_CLOSE = 384                              # the 15:54 bar
ET = "America/New_York"
HORIZONS = [("5", 5), ("15", 15), ("30", 30), ("60", 60), ("close", None)]
DELAYS = (0, 5)
ADV_CAT = 95e6
CLASSES = [
    ("EARN", r"results|earnings|guidance|outlook|forecast|preliminary|raises full|lowers full|revenue|quarter"),
    ("MNA", r"acqui|merger|to be acquired|takeover|tender offer|buyout|stake in|divest|spin-off|spin off|to buy "),
    ("OFFER", r"offering|private placement|convertible|notes due|prices \$|pricing of|at-the-market|buyback|repurchase"),
    ("FDA", r"fda|phase [1-3i]|clinical|trial|topline|approval|clearance|ema |chmp|data readout|study"),
    ("LEGAL", r"lawsuit|class action|subpoena|investigation|probe|sec charges|recall|settle|antitrust|doj"),
    ("ANALYST", r"price target|upgrade|downgrade|initiates|coverage|maintains|reiterates|rating|outperform|overweight|underweight"),
    ("DEAL", r"contract|award|order|agreement|partnership|collaborat|launch|selected|wins|signs|license|supply|expands"),
]
CLASS_RX = [(n, re.compile(p, re.I)) for n, p in CLASSES]
CLASS_ORDER = [n for n, _ in CLASSES] + ["OTHER"]


def classify(headline: str) -> int:
    for i, (_, rx) in enumerate(CLASS_RX):
        if rx.search(headline or ""):
            return i
    return len(CLASS_RX)


def log(msg: str) -> None:
    print(f"[{dt.datetime.now():%H:%M:%S}] {msg}", flush=True)


def tier_tag(day: dt.date) -> tuple[str, str]:
    if day >= LIVE_FROM:
        return "live", f"bars-{day:%Y-%m}"
    return "2y", f"bars2y-{day:%Y-%m}"


def split_of(day: dt.date) -> str:
    if DEV[0] <= day <= DEV[1]:
        return "dev"
    if PURGE[0] <= day <= PURGE[1]:
        return "purge"
    if HOLD[0] <= day <= HOLD[1]:
        return "holdout"
    return "none"


def assert_ok_day(day: dt.date) -> None:
    assert NEWS_FIRST <= day <= LAST_DAY and day > LOCK_HI, f"{day} out of the allowed window"


# ----------------------------------------------------------------------------------------------------------
# Release assets
# ----------------------------------------------------------------------------------------------------------
def list_assets(out: str, refresh: bool = False) -> dict:
    path = os.path.join(out, "meta", "assets.json")
    if os.path.exists(path) and not refresh:
        return json.load(open(path))
    tags = [f"bars2y-2026-{m:02d}" for m in range(4, 11)] + [f"bars-2026-{m:02d}" for m in range(10, 13)]
    res = {}
    for tag in tags:
        r = subprocess.run(["gh", "api", f"repos/{REPO}/releases/tags/{tag}", "--jq",
                            '.assets[]|"\\(.name) \\(.size)"'], capture_output=True, text=True)
        assert r.returncode == 0, f"tag {tag}: {r.stderr[:200]}"
        res[tag] = {ln.split()[0]: int(ln.split()[1]) for ln in r.stdout.splitlines() if ln.strip()}
        log(f"list: {tag}: {len(res[tag])} assets")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(res, open(path + ".tmp", "w"))
    os.replace(path + ".tmp", path)
    return res


def pack_days(assets: dict, lo: dt.date = NEWS_FIRST) -> list[dt.date]:
    days, d = [], lo
    while d <= LAST_DAY:
        _, tag = tier_tag(d)
        if f"1min-{d}.parquet" in assets.get(tag, {}):
            days.append(d)
        d += dt.timedelta(days=1)
    return days


def download(assets: dict, kind: str, day: dt.date, dest: str) -> str:
    assert_ok_day(day)
    _, tag = tier_tag(day)
    name = f"{kind}-{day}.parquet"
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


# ----------------------------------------------------------------------------------------------------------
# Universe
# ----------------------------------------------------------------------------------------------------------
def load_classes() -> pd.DataFrame:
    lab = {ln.strip() for ln in open(os.path.join(ROOT, "research", "lab_symbols.txt")) if ln.strip()}
    c = pd.read_csv(os.path.join(ROOT, "research", "explorer", "2026-12-26-B-tradable-shorts", "results",
                                 "classes.csv"))
    c["symbol"] = c.symbol.astype(str)
    u = c[c.symbol.isin(lab) & (c.kind == "STOCK")].copy()
    assert len(u) == 1021
    return u


# ----------------------------------------------------------------------------------------------------------
# Daily features (prior daily bars only)
# ----------------------------------------------------------------------------------------------------------
def footer_min_date(path: str) -> dt.date:
    f = pq.ParquetFile(path)
    md = f.metadata
    i = f.schema_arrow.names.index("ts")
    mins = []
    for r in range(md.num_row_groups):
        st = md.row_group(r).column(i).statistics
        assert st is not None and st.has_min_max, "1day pack has no ts footer statistics"
        mins.append(st.min)
    return pd.Timestamp(min(mins)).tz_convert(ET).date()


def atr14_np(h, l, c):
    """mcf/features.py atr(daily, 14): TR = max(H-L, |H-prevC|, |L-prevC|), simple mean of the last 14 TR
    (first bar of the frame: H-L).  NaN with fewer than 14 bars."""
    if len(c) < 14:
        return np.nan
    tr = (h - l).copy()
    pc = c[:-1]
    tr[1:] = np.maximum(tr[1:], np.maximum(np.abs(h[1:] - pc), np.abs(l[1:] - pc)))
    return float(np.mean(tr[-14:]))


def daily_features(path: str, day: dt.date) -> pd.DataFrame:
    """Per symbol from the daily bars dated BEFORE `day` (the session's own bar is excluded)."""
    d = pd.read_parquet(path)
    d["date"] = d["ts"].dt.tz_convert(ET).dt.tz_localize(None).dt.normalize()
    assert d["date"].min().date() >= FOOTER_MIN, "daily rows before 2025-03-01 present: refused"
    d = d[d["date"] < pd.Timestamp(day)]
    assert len(d) and d["date"].max().date() < day
    d["symbol"] = d["symbol"].astype(str)
    d = d.sort_values(["symbol", "date"]).drop_duplicates(["symbol", "date"], keep="last").reset_index(drop=True)
    # beta: OLS slope of daily close-to-close returns on SPY's, all prior bars in the pack, same dates
    d["ret"] = d.groupby("symbol")["close"].pct_change()
    d["pdate"] = d.groupby("symbol")["date"].shift()
    spy = d.loc[d.symbol == "SPY", ["date", "pdate", "ret"]].rename(columns={"ret": "sret", "pdate": "spdate"})
    x = d.dropna(subset=["ret"]).merge(spy.dropna(subset=["sret"]), on="date")
    x = x[x.pdate == x.spdate]                              # the return spans the same two dates as SPY's
    x = x.assign(xy=x.ret * x.sret, xx=x.sret * x.sret)
    g = x.groupby("symbol").agg(n=("ret", "size"), sx=("sret", "sum"), sy=("ret", "sum"), sxy=("xy", "sum"),
                                sxx=("xx", "sum"))
    den = g.sxx - g.sx * g.sx / g.n
    beta_raw = (g.sxy - g.sx * g.sy / g.n) / den.where(den > 0)
    rows = []
    sym = d["symbol"].to_numpy()
    h, l, c, v = (d[k].to_numpy(float) for k in ("high", "low", "close", "volume"))
    cut = np.flatnonzero(sym[1:] != sym[:-1]) + 1
    starts = np.concatenate([[0], cut])
    ends = np.concatenate([cut, [len(sym)]])
    last_date = d["date"].to_numpy()
    for a, b in zip(starts, ends):
        n_all = b - a
        a2 = max(a, b - 30)
        hh, ll, cc, vv = h[a2:b], l[a2:b], c[a2:b], v[a2:b]
        dv = (cc * vv)[-20:]
        rows.append((sym[a], n_all, cc[-1], atr14_np(hh, ll, cc), float(np.median(dv)), float(np.mean(dv)),
                     last_date[b - 1]))
    out = pd.DataFrame(rows, columns=["symbol", "n_daily", "prev_close", "atr14", "dv_med20", "adv20",
                                      "last_daily_date"])
    out["n_beta"] = out.symbol.map(g.n).fillna(0).astype(int)
    out["beta_raw"] = out.symbol.map(beta_raw)
    out["beta"] = np.where((out.n_beta >= 30) & out.beta_raw.notna(), out.beta_raw.clip(0.2, 2.5), 1.0)
    return out


# ----------------------------------------------------------------------------------------------------------
# 1-minute pack -> dense grid
# ----------------------------------------------------------------------------------------------------------
def load_minute_grid(path: str, day: dt.date):
    m = pd.read_parquet(path)
    et = m["ts"].dt.tz_convert(ET)
    assert int((et.dt.date != day).sum()) == 0, f"bars not dated {day} in the 1min pack"
    mm = (et.dt.hour * 60 + et.dt.minute - 570).to_numpy()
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
             "n_badpx": int(badpx.sum())}
    return syms, arr, stats


def reduce_session(day: dt.date, out: str, assets: dict, U: set, force: bool = False) -> None:
    meta_path = os.path.join(out, "meta", f"{day}.json")
    if os.path.exists(meta_path) and not force:
        return
    assert_ok_day(day)
    t0 = time.time()
    tier, tag = tier_tag(day)
    for sub in ("daily", "bars", "symsum", "raw"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    p1d = download(assets, "1day", day, os.path.join(out, "raw", f"1day-{day}.parquet"))
    fmin = footer_min_date(p1d)
    assert fmin >= FOOTER_MIN, f"1day-{day}: footer min {fmin} < 2025-03-01 (refused, not opened)"
    daily = daily_features(p1d, day)
    os.remove(p1d)
    p1m = download(assets, "1min", day, os.path.join(out, "raw", f"1min-{day}.parquet"))
    syms, arr, stats = load_minute_grid(p1m, day)
    os.remove(p1m)
    pres = ~np.isnan(arr["close"])
    n_bars = pres.sum(axis=1)
    m_first = np.where(n_bars > 0, pres.argmax(axis=1), NMIN)
    m_last = np.where(n_bars > 0, NMIN - 1 - pres[:, ::-1].argmax(axis=1), -1)
    last_close = arr["close"][np.arange(len(syms)), np.maximum(m_last, 0)]
    first_open = arr["open"][np.arange(len(syms)), np.minimum(m_first, NMIN - 1)]
    pd.DataFrame({"symbol": syms, "n_bars": n_bars, "m_first": m_first, "m_last": m_last,
                  "first_open": first_open, "last_close": last_close,
                  "volume": np.nansum(arr["volume"], axis=1)}).to_parquet(
        os.path.join(out, "symsum", f"{day}.parquet"), index=False)
    # FULL test (KQ-01): SPY >= 385 one-minute bars and >= 2,000 symbols with a bar after 15:00
    i_spy = int(np.flatnonzero(syms == "SPY")[0]) if "SPY" in syms else -1
    spy_bars = int(n_bars[i_spy]) if i_spy >= 0 else 0
    n_late = int((pres[:, 330:].any(axis=1)).sum())
    full = spy_bars >= 385 and n_late >= 2000
    d = daily.set_index("symbol")
    floors = (d.prev_close >= 5) & (d.atr14 / d.prev_close >= 0.01) & (d.n_daily >= 21)
    keep_set = set(d.index[floors & (((d.dv_med20 >= 25e6) & d.index.isin(list(U))) | (d.adv20 >= ADV_CAT))])
    keep = np.array([(s in keep_set) or s == "SPY" for s in syms])
    np.savez_compressed(os.path.join(out, "bars", f"{day}.npz"), syms=syms[keep].astype("U"),
                        O=arr["open"][keep], H=arr["high"][keep], L=arr["low"][keep], C=arr["close"][keep],
                        V=arr["volume"][keep].astype(np.float32))
    daily.to_parquet(os.path.join(out, "daily", f"{day}.parquet"), index=False)
    meta = {"session": str(day), "tier": tier, "release_tag": tag, "full": bool(full), "spy_bars": spy_bars,
            "n_symbols": int(len(syms)), "n_late330": n_late, "n_kept": int(keep.sum()),
            "n_daily_symbols": int(len(daily)), "daily_footer_min": str(fmin),
            "daily_last_prior_date": str(pd.Timestamp(daily.last_daily_date.max()).date()),
            "median_daily_bars": float(daily.n_daily.median()), **stats}
    json.dump(meta, open(meta_path + ".tmp", "w"))
    os.replace(meta_path + ".tmp", meta_path)
    log(f"reduce {day} {tier} full={full} syms={len(syms)} kept={int(keep.sum())} {time.time() - t0:.1f}s")


# ----------------------------------------------------------------------------------------------------------
# Session structure and the per-window frame (features at the decision minute + outcomes after it)
# ----------------------------------------------------------------------------------------------------------
class Sess:
    """Bars and prior-day features of one session, aligned on the kept symbols (SPY separate)."""

    def __init__(self, out: str, day: dt.date, U: pd.DataFrame, bars: dict | None = None):
        self.day = day
        z = bars if bars is not None else dict(np.load(os.path.join(out, "bars", f"{day}.npz"),
                                                       allow_pickle=False))
        syms = z["syms"].astype(str)
        i_spy = int(np.flatnonzero(syms == "SPY")[0])
        self.spy = {k: z[k][i_spy].astype(float) for k in "OHLC"}
        sp = ~np.isnan(self.spy["C"])
        idx = np.where(sp, np.arange(NMIN), -1)
        self.spy_last = np.maximum.accumulate(idx)
        self.spy_first_open = self.spy["O"][int(sp.argmax())]
        d = pd.read_parquet(os.path.join(out, "daily", f"{day}.parquet")).set_index("symbol")
        ok = np.array([s in d.index for s in syms])
        self.syms = syms[ok]
        self.O, self.H, self.L, self.C = (z[k][ok].astype(float) for k in "OHLC")
        self.V = np.nan_to_num(z["V"][ok].astype(float))
        n = len(self.syms)
        self.rows = np.arange(n)
        self.pres = ~np.isnan(self.C)
        idx = np.where(self.pres, np.arange(NMIN)[None, :], -1)
        self.last = np.maximum.accumulate(idx, axis=1)
        self.m_first = np.where(self.pres.any(axis=1), self.pres.argmax(axis=1), NMIN)
        self.first_open = self.O[self.rows, np.minimum(self.m_first, NMIN - 1)]
        self.cumbars = np.cumsum(self.pres, axis=1)
        self.cumvol = np.cumsum(self.V, axis=1)
        dd = d.loc[self.syms]
        self.prev_close = dd.prev_close.to_numpy(float)
        self.atr = dd.atr14.to_numpy(float)
        self.dv = dd.dv_med20.to_numpy(float)
        self.adv = dd.adv20.to_numpy(float)
        self.beta = dd.beta.to_numpy(float)
        self.n_daily = dd.n_daily.to_numpy(int)
        self.atr_pct = self.atr / self.prev_close
        floors = (self.prev_close >= 5) & (self.atr_pct >= 0.01) & (self.n_daily >= 21)
        inlist = np.isin(self.syms, U.symbol.to_numpy())
        self.in_u = floors & inlist & (self.dv >= 25e6)                    # static part of U (section 3)
        self.in_cat = floors & (self.adv >= ADV_CAT)                       # catalogue universe (section 8)
        etb = dict(zip(U.symbol, U.etb.astype(bool)))
        self.etb = np.array([bool(etb.get(s, False)) for s in self.syms])
        # per-session terciles over the static U
        self.dv_terc = self._terc(self.dv, self.in_u)
        self.atr_terc = self._terc(self.atr_pct, self.in_u)

    @staticmethod
    def _terc(v, mask):
        t = np.full(len(v), -1, dtype=np.int8)
        if mask.sum() >= 3:
            q1, q2 = np.quantile(v[mask], [1 / 3, 2 / 3])
            t[mask] = (v[mask] > q1).astype(np.int8) + (v[mask] > q2).astype(np.int8)
        return t

    def ref_close(self, k: int):
        """Close of the last actual bar with m <= k (NaN if none)."""
        if k < 0:
            return np.full(len(self.syms), np.nan)
        idx = self.last[:, min(k, NMIN - 1)]
        return np.where(idx >= 0, self.C[self.rows, np.maximum(idx, 0)], np.nan)

    def spy_close(self, k):
        """SPY close of the last actual bar with m <= k; SPY's first open when k is before its first bar."""
        k = np.minimum(np.asarray(k), NMIN - 1)
        idx = np.where(k >= 0, self.spy_last[np.maximum(k, 0)], -1)
        return np.where(idx >= 0, self.spy["C"][np.maximum(idx, 0)], self.spy_first_open)

    def spy_open_at(self, m):
        """SPY price at the start of minute m: that bar's open, else the last close before it."""
        m = np.asarray(m)
        o = self.spy["O"][np.minimum(m, NMIN - 1)]
        return np.where(np.isnan(o), self.spy_close(m - 1), o)


FEATURE_COLS = ["symbol", "session", "m_s", "m_d", "delay", "m_ent", "p_dec", "p_0", "p_s", "p0_is_open",
                "spy_0", "spy_s", "spy_dec", "beta", "atr14", "prev_close", "atr_pct", "dv_med20", "adv20",
                "n_daily", "px_atr", "X", "D", "R", "side", "absX", "X_raw_bp", "X10", "fresh_share",
                "n_bars_before", "ln_from_prev_close", "turnover", "spread_proxy_bp", "busy5_start",
                "maxret1_min", "dv_terc", "atr_terc", "turn_terc", "in_u_static", "in_u", "in_cat", "etb",
                "cost_lr8_bp", "cost_strict_bp", "cost_lr8_R", "cost_strict_R", "cost_lr8_atr",
                "cost_strict_atr", "one_r", "stop_px"]
OUTCOME_COLS = ([f"{a}_{h}" for h, _ in HORIZONS for a in ("raw", "adj", "raw_atr", "adj_atr")]
                + [f"p_{h}" for h, _ in HORIZONS] + ["mins_avail"]
                + ["fwd90_up_atr", "fwd90_dn_atr", "fwd90_up_min", "fwd90_dn_min", "fwd90_bars"]
                + ["t1_stop_min", "t1_fill"] + [f"t1_{a}_{h}" for h, _ in HORIZONS
                                               for a in ("stopped", "gross_R", "R")])


def lr8_cost_per_share(p: np.ndarray, day: dt.date) -> np.ndarray:
    """LR8 round trip, market in and market out, per share at price p (mcf.costs.lot_costs formulas, rates
    from config costs.live_model): entry 1 bp + market exit max($0.01, 1 bp) + SEC (one sale) + TAF (one sale)
    + CAT (two sides).  Checked against mcf.costs.lot_costs in check_build.py."""
    m = _cost_model()
    from mcf.costs import rate_on
    f = m.get("fees") or {}
    sec = rate_on(f.get("sec_per_million"), day).get("rate", 0.0) / 1e6
    taf = float(rate_on(f.get("taf"), day).get("per_share", 0.0))
    cat = float(rate_on(f.get("cat"), day).get("per_share_side", 0.0))
    return (float(m.get("entry_bps", 1.0)) * p / 1e4
            + np.maximum(float(m.get("market_exit_min_per_share", 0.01)),
                         float(m.get("market_exit_bps", 1.0)) * p / 1e4)
            + sec * p + taf + 2 * cat)


_CM: dict = {}


def _cost_model() -> dict:
    if "m" not in _CM:
        import yaml
        cfg = yaml.safe_load(open(os.path.join(ROOT, "config", "default.yaml")))
        _CM["m"] = cfg["costs"]["live_model"]
    return _CM["m"]


def window_frame(S: Sess, m_s: int, m_d0: int, delay: int = 0) -> pd.DataFrame:
    """One row per kept symbol with a decision price at this clock window.
    m_s = stamp minute, m_d0 = decision minute (first bar start >= created_at + 60 s), delay in minutes.
    FEATURE_COLS use only bars before m_d plus the OPEN of the entry bar; OUTCOME_COLS use later bars."""
    m_d = m_d0 + delay
    n = len(S.syms)
    assert 0 <= m_s < m_d <= NMIN - 5
    sub = S.pres[:, m_d:m_d + 5]
    has = sub.any(axis=1)
    m_ent = m_d + sub.argmax(axis=1)
    p_dec = np.where(has, S.O[S.rows, m_ent], np.nan)
    # reference prices
    first_ok = S.m_first <= m_s - 1
    p_s = S.ref_close(m_s - 1)
    p_0c = S.ref_close(m_s - 36)
    p0_is_open = np.isnan(p_0c) & first_ok
    p_0 = np.where(p0_is_open, S.first_open, p_0c)
    spy_0 = np.where(p0_is_open | (m_s - 36 < 0), S.spy_first_open, S.spy_close(m_s - 36))
    spy_0 = np.broadcast_to(spy_0, (n,)).astype(float)
    spy_s = np.full(n, float(S.spy_close(m_s - 1)))
    spy_dec = S.spy_open_at(m_ent).astype(float)
    px_atr = p_dec / S.atr
    with np.errstate(divide="ignore", invalid="ignore"):
        D = (np.log(p_s / p_0) - S.beta * np.log(spy_s / spy_0)) * px_atr
        R = (np.log(p_dec / p_s) - S.beta * np.log(spy_dec / spy_s)) * px_atr
        X = (np.log(p_dec / p_0) - S.beta * np.log(spy_dec / spy_0)) * px_atr
        p_10 = S.ref_close(m_d - 11)
        X10 = (np.log(p_dec / p_10) - S.beta * np.log(spy_dec / S.spy_close(m_d - 11))) * px_atr
        ln_pc = np.log(p_dec / S.prev_close)
    with np.errstate(divide="ignore", invalid="ignore"):
        fresh = X10 / X
        x_raw_bp = np.log(p_dec / p_0) * 1e4
    side = np.sign(X)
    n_before = S.cumbars[:, m_d - 1]
    turnover = S.cumvol[:, m_d - 1] * p_dec / S.dv
    # spread proxy: median (H - L) / C of the actual bars m_d-10..m_d-1, in bp
    a = max(m_d - 10, 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        rng = np.where(S.pres[:, a:m_d], (S.H[:, a:m_d] - S.L[:, a:m_d]) / S.C[:, a:m_d], np.nan)
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            spread = np.nanmedian(rng, axis=1) * 1e4
    # stamp-honesty inputs (no forward data): busiest full 5-minute volume bin ended before m_d; minute of
    # the largest 1-minute |return| among bars before m_d
    nb5 = m_d // 5
    v5 = S.V[:, :nb5 * 5].reshape(n, nb5, 5).sum(axis=2)
    busy5 = v5.argmax(axis=1) * 5
    Cb, Ob = S.C[:, :m_d], S.O[:, :m_d]
    prevc = np.concatenate([np.full((n, 1), np.nan), Cb[:, :-1]], axis=1)
    lastc = np.where(np.concatenate([np.full((n, 1), -1), S.last[:, :m_d - 1]], axis=1) >= 0,
                     S.C[S.rows[:, None], np.maximum(np.concatenate([np.full((n, 1), -1),
                                                                    S.last[:, :m_d - 1]], axis=1), 0)], np.nan)
    del prevc
    base = np.where(np.isnan(lastc), Ob, lastc)
    with np.errstate(invalid="ignore", divide="ignore"):
        r1 = np.abs(np.log(Cb / base))
    r1 = np.where(np.isnan(r1), -1.0, r1)
    maxret = r1.argmax(axis=1)
    # costs at the decision price
    c_lr8 = lr8_cost_per_share(p_dec, S.day)
    c_strict = 2 * (0.01 + 1e-4 * p_dec) + 1.4e-4 * p_dec
    one_r = 0.25 * S.atr
    stop_px = p_dec - side * one_r
    u_dec = (n_before >= 30) & (np.abs(ln_pc) <= np.log(3.0))
    f = {
        "symbol": S.syms, "session": str(S.day), "m_s": m_s, "m_d": m_d, "delay": delay, "m_ent": m_ent,
        "p_dec": p_dec, "p_0": p_0, "p_s": p_s, "p0_is_open": p0_is_open, "spy_0": spy_0, "spy_s": spy_s,
        "spy_dec": spy_dec, "beta": S.beta, "atr14": S.atr, "prev_close": S.prev_close, "atr_pct": S.atr_pct,
        "dv_med20": S.dv, "adv20": S.adv, "n_daily": S.n_daily, "px_atr": px_atr, "X": X, "D": D, "R": R,
        "side": side, "absX": np.abs(X), "X_raw_bp": x_raw_bp, "X10": X10,
        "fresh_share": fresh, "n_bars_before": n_before, "ln_from_prev_close": ln_pc, "turnover": turnover,
        "spread_proxy_bp": spread, "busy5_start": busy5, "maxret1_min": maxret, "dv_terc": S.dv_terc,
        "atr_terc": S.atr_terc, "turn_terc": np.int8(-1), "in_u_static": S.in_u, "in_u": S.in_u & u_dec,
        "in_cat": S.in_cat, "etb": S.etb, "cost_lr8_bp": c_lr8 / p_dec * 1e4,
        "cost_strict_bp": c_strict / p_dec * 1e4, "cost_lr8_R": c_lr8 / one_r, "cost_strict_R": c_strict / one_r,
        "cost_lr8_atr": c_lr8 / S.atr, "cost_strict_atr": c_strict / S.atr, "one_r": one_r, "stop_px": stop_px,
    }
    # ------------------------------------------------------------------ outcomes (bars at / after m_d)
    o = {}
    for h, mins in HORIZONS:
        k = M_CLOSE if mins is None else min(m_d + mins - 1, M_CLOSE)
        p_h = S.ref_close(k)
        spy_h = float(S.spy_close(k))
        with np.errstate(divide="ignore", invalid="ignore"):
            raw = side * np.log(p_h / p_dec)
            adj = side * (np.log(p_h / p_dec) - S.beta * np.log(spy_h / spy_dec))
        o[f"raw_{h}"], o[f"adj_{h}"] = raw, adj
        o[f"raw_atr_{h}"], o[f"adj_atr_{h}"] = raw * px_atr, adj * px_atr
        o[f"p_{h}"] = p_h
    o["mins_avail"] = M_CLOSE - m_d + 1
    k90 = min(m_d + 89, M_CLOSE)
    mm = np.arange(m_d, k90 + 1)[None, :]
    w = S.pres[:, m_d:k90 + 1] & (mm >= m_ent[:, None])
    hi = np.where(w, S.H[:, m_d:k90 + 1], -np.inf)
    lo = np.where(w, S.L[:, m_d:k90 + 1], np.inf)
    o["fwd90_up_atr"] = (hi.max(axis=1) - p_dec) / S.atr
    o["fwd90_dn_atr"] = (p_dec - lo.min(axis=1)) / S.atr
    o["fwd90_up_min"] = m_d + hi.argmax(axis=1)
    o["fwd90_dn_min"] = m_d + lo.argmin(axis=1)
    o["fwd90_bars"] = w.sum(axis=1)
    # T1: stop at 1R on 1-minute highs / lows from the entry bar, stop first, gaps through at the bar open
    mm = np.arange(m_d, M_CLOSE + 1)[None, :]
    w = S.pres[:, m_d:M_CLOSE + 1] & (mm >= m_ent[:, None])
    Lw, Hw, Ow = S.L[:, m_d:M_CLOSE + 1], S.H[:, m_d:M_CLOSE + 1], S.O[:, m_d:M_CLOSE + 1]
    with np.errstate(invalid="ignore"):
        hit = w & np.where(side[:, None] > 0, Lw <= stop_px[:, None], Hw >= stop_px[:, None])
    any_hit = hit.any(axis=1)
    j = hit.argmax(axis=1)
    o_hit = Ow[S.rows, j]
    fill = np.where(side > 0, np.minimum(o_hit, stop_px), np.maximum(o_hit, stop_px))
    fill = np.where(any_hit, fill, np.nan)
    stop_min = np.where(any_hit, m_d + j, np.nan)
    o["t1_stop_min"], o["t1_fill"] = stop_min, fill
    stop_extra = np.maximum(0.02, 4e-4 * fill)
    for h, mins in HORIZONS:
        k = M_CLOSE if mins is None else min(m_d + mins - 1, M_CLOSE)
        stopped = any_hit & (stop_min <= k)
        gross = np.where(stopped, side * (fill - p_dec), side * (o[f"p_{h}"] - p_dec))
        net = gross - c_strict - np.where(stopped, stop_extra, 0.0)
        o[f"t1_stopped_{h}"] = stopped
        o[f"t1_gross_R_{h}"] = gross / one_r
        o[f"t1_R_{h}"] = net / one_r
    df = pd.DataFrame({**f, **o})
    ok = has & np.isfinite(X) & np.isfinite(D) & (S.atr > 0)
    df = df[ok].reset_index(drop=True)
    # per-session, per-window tercile of the turnover ratio over the U rows at this window (D14)
    mu = df.in_u.to_numpy()
    if mu.sum() >= 3:
        q1, q2 = np.quantile(df.turnover.to_numpy()[mu], [1 / 3, 2 / 3])
        t = np.full(len(df), -1, dtype=np.int8)
        t[mu] = (df.turnover.to_numpy()[mu] > q1).astype(np.int8) + (df.turnover.to_numpy()[mu] > q2).astype(np.int8)
        df["turn_terc"] = t
    assert set(df.columns) == set(FEATURE_COLS + OUTCOME_COLS) and len(df.columns) == len(FEATURE_COLS + OUTCOME_COLS)
    df = df[FEATURE_COLS + OUTCOME_COLS]
    return df


# ----------------------------------------------------------------------------------------------------------
# News -> events
# ----------------------------------------------------------------------------------------------------------
class News:
    def __init__(self, out: str, U: pd.DataFrame):
        from build_calendar import name_ok, name_tokens
        df = pd.read_parquet(os.path.join(out, "news_all.parquet"))
        df = df.sort_values(["symbol", "created_at", "id"]).reset_index(drop=True)
        toks = {s: name_tokens(n) for s, n in zip(U.symbol, U.name)}
        df["in_list"] = df.symbol.isin(set(U.symbol))
        df["name_ok"] = [bool(il and name_ok(h or "", s, toks[s]))
                         for il, h, s in zip(df.in_list, df.headline, df.symbol)]
        df["clean"] = df.name_ok & (df.n_symbols == 1)
        df["ns"] = df.created_at.astype("datetime64[ns, UTC]").astype("int64")
        self.df = df
        self.by_sym = {s: g for s, g in df.groupby("symbol", sort=False)}
        self.ns = {s: g.ns.to_numpy() for s, g in self.by_sym.items()}
        self.pulled = set(json.load(open(os.path.join(out, "news_raw", "x_symbols.json")))) \
            if os.path.exists(os.path.join(out, "news_raw", "x_symbols.json")) else set()
        self.pulled |= set(U.symbol)

    def count(self, sym: str, lo_ns: int, hi_ns: int) -> int:
        """Items tagged to sym with lo < created_at <= hi."""
        a = self.ns.get(sym)
        if a is None:
            return 0
        return int(np.searchsorted(a, hi_ns, "right") - np.searchsorted(a, lo_ns, "right"))


def et_ns(day: dt.date, hh: int, mm: int = 0) -> int:
    return int(pd.Timestamp(dt.datetime.combine(day, dt.time(hh, mm)), tz=ET).tz_convert("UTC").value)


def news_ok(news: News, day: dt.date) -> dict:
    """NEWS-OK (section 3), from news only: >= 1 universe item stamped 09:00-10:05 ET and >= 20 universe items
    stamped 10:00-14:35 ET in >= 3 half-hour batches.  'Universe item' = clean item (single symbol, in the
    1,021 list, company-name match)."""
    d = news.df
    lo, hi = et_ns(day, 9, 0), et_ns(day, 14, 35)
    x = d[d.clean & (d.ns >= lo) & (d.ns <= hi)]
    early = int(((x.ns >= et_ns(day, 9, 0)) & (x.ns <= et_ns(day, 10, 5))).sum())
    mid = x[(x.ns >= et_ns(day, 10, 0)) & (x.ns <= et_ns(day, 14, 35))]
    batches = int(((mid.ns - et_ns(day, 9, 30)) // (30 * 60 * 10 ** 9)).nunique())
    return {"news_early": early, "news_mid": int(len(mid)), "news_batches": batches,
            "news_ok": bool(early >= 1 and len(mid) >= 20 and batches >= 3)}


def find_events(news: News, day: dt.date, prev_day: dt.date, in_list_syms: set, earn: set) -> pd.DataFrame:
    """First-headline events of one session (section 4), before any price data is used."""
    lo, hi = et_ns(prev_day, 16, 0), et_ns(day, 16, 0)
    w_lo, w_hi = et_ns(day, 9, 50), et_ns(day, 15, 0)
    open_ns = et_ns(day, 9, 30)
    ten = 10 * 60 * 10 ** 9
    d = news.df
    x = d[(d.ns >= lo) & (d.ns <= hi) & d.in_list]
    rows = []
    for sym, g in x.groupby("symbol", sort=True):
        cl = g[g.clean]
        if not len(cl):
            continue
        c1 = int(cl.ns.iloc[0])
        t0 = int(g.ns.iloc[0])
        if t0 <= c1 - ten:                     # another tagged item between prev 16:00 and c - 10 minutes
            continue
        if not (w_lo <= c1 <= w_hi):
            continue
        merged = cl[cl.ns <= c1 + ten]
        cls = min(classify(h) for h in merged.headline)
        sec = (c1 - open_ns) / 1e9
        m_s = int(sec // 60)
        m_d = int(-(-(sec + 60) // 60))        # first bar start >= created_at + 60 s
        rows.append({"symbol": sym, "session": str(day), "created_at": pd.Timestamp(c1, tz="UTC"),
                     "created_et": pd.Timestamp(c1, tz="UTC").tz_convert(ET).strftime("%H:%M:%S"),
                     "m_s": m_s, "m_d0": m_d, "headline": merged.headline.iloc[0], "news_id": int(merged.id.iloc[0]),
                     "news_ids": ",".join(str(i) for i in merged.id), "n_items": int(len(merged)),
                     "n_tagged_before_10m": int(((g.ns < c1) & (g.ns > c1 - ten)).sum()),
                     "url": merged.url.iloc[0], "hclass": CLASS_ORDER[cls], "hclass_rank": cls + 1,
                     "is_earn": (sym, str(day)) in earn,
                     "n_items_day": int(len(g)), "n_clean_day": int(len(cl))})
    return pd.DataFrame(rows)


def match_controls(ev_row, W: pd.DataFrame, elig: np.ndarray, turn: bool) -> np.ndarray:
    """Section 5: indices into W of the <= 5 nearest eligible controls."""
    ax = W.absX.to_numpy()
    ratio = ax / ev_row.absX
    m = (elig & (W.symbol.to_numpy() != ev_row.symbol) & (W.side.to_numpy() == ev_row.side)
         & (ratio >= 0.8) & (ratio <= 1.25) & (W.dv_terc.to_numpy() == ev_row.dv_terc)
         & (W.atr_terc.to_numpy() == ev_row.atr_terc))
    if turn:
        m &= W.turn_terc.to_numpy() == ev_row.turn_terc
    idx = np.flatnonzero(m)
    if not len(idx):
        return idx
    dist = np.abs(ax[idx] - ev_row.absX)
    order = np.lexsort((W.symbol.to_numpy()[idx], dist))       # ties: symbol A-Z
    return idx[order[:5]]


def build_session(out: str, day: dt.date, prev_day: dt.date, U: pd.DataFrame, news: News, earn: set,
                  bars: dict | None = None, want_pool: bool = True):
    """Events, matched controls and the pool of one session.  Returns (events, controls, pool, drops)."""
    S = Sess(out, day, U, bars)
    ev0 = find_events(news, day, prev_day, set(U.symbol), earn)
    drops = {"candidates": int(len(ev0))}
    lo, hi = et_ns(prev_day, 16, 0), et_ns(day, 16, 0)
    cov_lo = et_ns(day - dt.timedelta(days=30), 0, 0)
    open_ns = et_ns(day, 9, 30)
    n_day = np.array([news.count(s, lo - 1, hi) for s in S.syms])
    feed_cov = np.array([news.count(s, cov_lo - 1, lo - 1) > 0 for s in S.syms])
    pulled = np.array([s in news.pulled for s in S.syms])
    is_earn = np.array([(s, str(day)) in earn for s in S.syms])
    sym_info = pd.DataFrame({"symbol": S.syms, "n_tag_day": n_day, "feed_cov": feed_cov, "news_pulled": pulled,
                             "is_earn": is_earn})
    E, Cn, P = [], [], []
    if not len(ev0):
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), drops
    for delay in DELAYS:
        for (m_s, m_d0), ge in ev0.groupby(["m_s", "m_d0"]):
            W = window_frame(S, int(m_s), int(m_d0), delay)
            W = W.merge(sym_info, on="symbol", how="left")
            md_ns = open_ns + (int(m_d0) + delay) * 60 * 10 ** 9
            W["n_tag_to_md"] = [news.count(s, lo - 1, md_ns) for s in W.symbol]
            base = (W.in_u & ~W.is_earn & W.feed_cov).to_numpy()
            W["elig_ctrl"] = base & (W.n_tag_day == 0).to_numpy()
            W["elig_ctrl_s4"] = base & (W.n_tag_to_md == 0).to_numpy()
            wi = W.set_index("symbol")
            for e in ge.itertuples(index=False):
                key = f"drop_d{delay}_"
                if e.symbol not in wi.index:
                    in_static = bool(S.in_u[S.syms == e.symbol].any())
                    drops[key + ("no_price" if in_static else "not_in_U_static")] = \
                        drops.get(key + ("no_price" if in_static else "not_in_U_static"), 0) + 1
                    continue
                r = W.iloc[wi.index.get_loc(e.symbol)]
                if not r.in_u_static:
                    drops[key + "not_in_U_static"] = drops.get(key + "not_in_U_static", 0) + 1
                    continue
                if not r.in_u:
                    drops[key + "U_decision_fail"] = drops.get(key + "U_decision_fail", 0) + 1
                    continue
                if r.side == 0:
                    drops[key + "X_zero"] = drops.get(key + "X_zero", 0) + 1
                    continue
                eid = f"{day}_{e.symbol}"
                row = r.to_dict()
                row.update({k: getattr(e, k) for k in ("created_at", "created_et", "headline", "news_id",
                                                       "news_ids", "n_items", "n_tagged_before_10m", "url",
                                                       "hclass", "hclass_rank", "n_items_day", "n_clean_day")})
                row["event_id"] = eid
                row["m_d0"] = int(m_d0)
                for var, elig, turn in (("P", W.elig_ctrl.to_numpy(), False),
                                        ("D14", W.elig_ctrl.to_numpy(), True),
                                        ("S4", W.elig_ctrl_s4.to_numpy(), False)):
                    idx = match_controls(r, W, elig, turn)
                    row[f"n_ctrl_{var}"] = len(idx)
                    if len(idx):
                        c = W.iloc[idx].copy()
                        c["event_id"], c["event_symbol"], c["variant"] = eid, e.symbol, var
                        c["ctrl_rank"] = np.arange(1, len(idx) + 1)
                        c["event_absX"], c["event_hclass"] = r.absX, e.hclass
                        Cn.append(c)
                if row["n_ctrl_P"] == 0:
                    drops[key + "unmatched_P"] = drops.get(key + "unmatched_P", 0) + 1
                E.append(row)
            if delay == 0 and want_pool:
                P.append(W[(W.in_u | W.in_cat)])
    ev = pd.DataFrame(E)
    ct = pd.concat(Cn, ignore_index=True) if Cn else pd.DataFrame()
    pool = pd.concat(P, ignore_index=True) if P else pd.DataFrame()
    return ev, ct, pool, drops


# ----------------------------------------------------------------------------------------------------------
# Move Hunt catalogue rebuild (section 8; definition research/bdi/moves/moves.py v1, decisions from 09:50)
# ----------------------------------------------------------------------------------------------------------
def catalogue_session(out: str, day: dt.date, U: pd.DataFrame, bars: dict | None = None) -> pd.DataFrame:
    S = Sess(out, day, U, bars)
    n = len(S.syms)
    best = {s: (np.full(n, -np.inf), np.zeros(n, int), np.zeros(n, int), np.full(n, np.nan), np.full(n, np.nan))
            for s in ("long", "short")}
    for m0 in range(20, 331, 5):                              # 5-minute bar closes 09:50 .. 15:00
        c = S.ref_close(m0 - 1)                               # decision price = that close
        k = min(m0 + 89, M_CLOSE)
        w = S.pres[:, m0:k + 1]
        ok = (w.sum(axis=1) >= 5) & np.isfinite(c) & S.in_cat
        hi = np.where(w, S.H[:, m0:k + 1], -np.inf)
        lo = np.where(w, S.L[:, m0:k + 1], np.inf)
        for side, mv, tx, px in (("long", (hi.max(axis=1) - c) / S.atr, m0 + hi.argmax(axis=1), hi.max(axis=1)),
                                 ("short", (c - lo.min(axis=1)) / S.atr, m0 + lo.argmin(axis=1), lo.min(axis=1))):
            b = best[side]
            upd = ok & (mv > b[0])
            b[0][upd], b[1][upd], b[2][upd], b[3][upd], b[4][upd] = mv[upd], m0, tx[upd], px[upd], c[upd]
    out_rows = []
    for side, b in best.items():
        ok = np.isfinite(b[0])
        df = pd.DataFrame({"session": str(day), "symbol": S.syms[ok], "side": side, "move_atr": b[0][ok],
                           "m_dec": b[1][ok], "m_ext": b[2][ok], "ext_px": b[3][ok], "dec_px": b[4][ok],
                           "atr14": S.atr[ok], "adv20": S.adv[ok], "in_u_static": S.in_u[ok]})
        df = df.sort_values(["move_atr", "symbol"], ascending=[False, True]).reset_index(drop=True)
        df["rank"] = np.arange(1, len(df) + 1)
        df["top25"] = df["rank"] <= 25
        df["thr25"] = float(df.move_atr.iloc[24]) if len(df) >= 25 else np.nan
        df["n_universe"] = len(df)
        out_rows.append(df)
    return pd.concat(out_rows, ignore_index=True)


# ----------------------------------------------------------------------------------------------------------
# Assemble
# ----------------------------------------------------------------------------------------------------------
def load_earn() -> set:
    e = pd.read_csv(os.path.join(ROOT, "research", "earnings_cal_1222", "earnings_calendar.csv"))
    return set(zip(e.symbol.astype(str), e.reaction_date.astype(str)))


def session_table(out: str, assets: dict, news: News | None) -> pd.DataFrame:
    days = pack_days(assets)
    rows = []
    for i, d in enumerate(days):
        r = {"session": str(d), "split": split_of(d) if d >= FIRST_DAY else "warmup",
             "prev_session": str(days[i - 1]) if i else "", "tier": tier_tag(d)[0]}
        mp = os.path.join(out, "meta", f"{d}.json")
        if os.path.exists(mp):
            m = json.load(open(mp))
            r.update({k: m[k] for k in ("full", "spy_bars", "n_symbols", "n_late330", "n_kept")})
        if news is not None:
            r.update(news_ok(news, d))
        reason = ""
        if r["split"] == "warmup":
            reason = "warm-up"
        elif str(d) in FIXED_EXCL:
            reason = FIXED_EXCL[str(d)]
        elif not r.get("full", False):
            reason = "not FULL"
        elif news is not None and not r["news_ok"]:
            reason = "not NEWS-OK"
        elif r["split"] == "purge":
            reason = "purge"
        r["excluded"] = reason
        r["scored"] = reason == ""
        rows.append(r)
    return pd.DataFrame(rows)


def assemble(out: str, only: list[str] | None = None) -> None:
    assets = list_assets(out)
    U = load_classes()
    news = News(out, U)
    earn = load_earn()
    st = session_table(out, assets, news)
    st.to_csv(os.path.join(out, "sessions.csv"), index=False)     # written BEFORE any outcome is computed
    log("sessions: " + json.dumps(st.groupby(["split", "excluded"]).size().rename("n").reset_index()
                                  .to_dict("records")))
    for sub in ("ev", "ct", "pool", "cat"):
        os.makedirs(os.path.join(out, "parts", sub), exist_ok=True)
    drops_all = {}
    todo = st[(st.split != "warmup") & ~st.excluded.isin(["half-day", "short pack", "not FULL", "not NEWS-OK"])]
    for r in todo.itertuples():
        if only and r.session not in only:
            continue
        day, prev = dt.date.fromisoformat(r.session), dt.date.fromisoformat(r.prev_session)
        t0 = time.time()
        ev, ct, pool, drops = build_session(out, day, prev, U, news, earn)
        cat = catalogue_session(out, day, U)
        for name, df in (("ev", ev), ("ct", ct), ("pool", pool), ("cat", cat)):
            p = os.path.join(out, "parts", name, f"{r.session}.parquet")
            if len(df):
                df.insert(0, "split", r.split)
                df.to_parquet(p, index=False)
            elif os.path.exists(p):
                os.remove(p)
        drops_all[r.session] = drops
        log(f"assemble {r.session} {r.split}: events {len(ev)} controls {len(ct)} pool {len(pool)} "
            f"cat {len(cat)} {time.time() - t0:.1f}s")
    if only:
        return
    json.dump(drops_all, open(os.path.join(out, "meta", "drops.json"), "w"), indent=0)
    # final files: all + dev-only + holdout-only (+ purge kept only in the all-file)
    for name, stem in (("ev", "events"), ("ct", "controls"), ("cat", "catalogue"), ("pool", "pool")):
        parts = sorted(glob.glob(os.path.join(out, "parts", name, "*.parquet")))
        df = pd.concat([pd.read_parquet(p) for p in parts], ignore_index=True)
        for c in df.columns:
            if df[c].dtype == np.float64 and c not in ("p_dec", "p_0", "p_s", "atr14", "prev_close", "stop_px",
                                                        "t1_fill", "ext_px", "dec_px", "spy_0", "spy_s",
                                                        "spy_dec", "one_r") and not c.startswith("p_"):
                df[c] = df[c].astype(np.float32) if name == "pool" else df[c]
        df.to_parquet(os.path.join(out, f"{stem}.parquet"), index=False)
        for sp in ("dev", "holdout"):
            df[df.split == sp].to_parquet(os.path.join(out, f"{stem}_{sp}.parquet"), index=False)
        log(f"{stem}: rows {len(df)} " + json.dumps(df.split.value_counts().to_dict()))
        del df


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["list", "reduce", "extras", "assemble"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--days", default=None)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "meta"), exist_ok=True)
    if a.stage == "list":
        list_assets(a.out, refresh=True)
        return
    assets = list_assets(a.out)
    if a.stage == "reduce":
        U = set(load_classes().symbol)
        days = [d for d in pack_days(assets) if d >= FIRST_DAY]
        if a.days:
            days = [dt.date.fromisoformat(x) for x in a.days.split(",")]
        i, n = map(int, a.shard.split("/"))
        days = [d for k, d in enumerate(days) if k % n == i]
        log(f"reduce: {len(days)} sessions (shard {a.shard})")
        for d in days:
            reduce_session(d, a.out, assets, U, a.force)
        log("reduce: shard finished")
    elif a.stage == "extras":
        U = set(load_classes().symbol)
        ex = set()
        for f in sorted(glob.glob(os.path.join(a.out, "daily", "*.parquet"))):
            d = pd.read_parquet(f)
            ok = (d.prev_close >= 5) & (d.atr14 / d.prev_close >= 0.01) & (d.n_daily >= 21) & (d.adv20 >= ADV_CAT)
            ex |= set(d.symbol[ok]) - U
        open(os.path.join(a.out, "meta", "extra_symbols.txt"), "w").write("\n".join(sorted(ex)) + "\n")
        log(f"extras: {len(ex)} catalogue-universe names outside the 1,021")
    else:
        assemble(a.out, a.days.split(",") if a.days else None)


if __name__ == "__main__":
    main()
