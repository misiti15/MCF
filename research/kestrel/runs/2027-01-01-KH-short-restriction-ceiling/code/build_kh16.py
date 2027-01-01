# Educational only — not financial advice
"""Educational only — not financial advice

KH-16 data builder (PREREG.md sections 2-5 and 9 "Builder"): the short-sale restriction proxy by minute on the
day's down-move lists, the crossing events of lane B, the 09:50 facts and trade form of lane C.

Research only.  Reads public bar packs (GitHub Release assets: "2-year history bars" bars2y-YYYY-MM to 2026-10-05,
"Live session bars" bars-YYYY-MM from 2026-10-06; the 1min pack AND the 1day pack of each session), two data
branches from a scratch clone (mcf-data universe.csv history, mcf-data-borrow) and writes ONLY to --out (scratch).
No orders, no config, 0 Alpaca requests, 0 MarcoFlow requests.  Prints COUNTS only, never an outcome statistic
(no restricted share of a list, no size share, no forward return, no R).

REUSE (ENG1-A, no new simulator): imported unchanged
  build_kh06.py (B6): reduce06 (anchored moves a950_ / a950p_ / a1030_, 10:29 facts, 10:31 entry),
                      build_universe06 (E950 = U-liq with the 09:50 / 10:30 facts the frozen rankers need, lists)
  build_kh05.py (B5): cat_raw, add_half_spread
  build_kh04.py (B4): reduce_arrays, session_table, load_world, daily_features, add_outcomes, add_costs_trades
                      (the 09:51 trade form; engine label "bar study" = KH-04 bar-return event study with costs)
  build_kh03.py (K3): asset listing, download, footer check, grid loader, LR8 helpers
New here: the reference close from the session's own 1day pack, the trip minute per line, carry-over, the
record-low table (trip minute for ANY line), crossing events with forward prices, matched pairs, list tables
with restriction state, dated borrow flags, the stored-catalogue join.

Stages (re-runnable / resume-safe)
  reduce    per pack session 2025-03-03..2026-12-23: download the 1min pack and the 1day pack, footer check BEFORE
            reading, write daily/ catraw/ r06/ spy/ win/ (KH-04 / KH-06 reduce; win/ trimmed to a loose superset
            of U-liq), r16/ (restriction facts, every pack name), cross/ lowrec/ paths/ (names passing a loose
            liquidity pre-filter), meta/, then DELETE the raw packs.
  borrow    dated borrow flags (universe.csv history) and the borrow files -> <out>/panel/
  assemble  the panel: <out>/panel/*.parquet (+ sessions.csv, build_counts.json).
  paths     minute paths of U-wide names -> panel (then the per-session path files are deleted).
  prune     delete reduce intermediates the panel no longer needs.

HOLDOUT discipline: every table is written as <name>_dev.parquet (DEV sessions) and
holdout_outcomes_<name>.parquet (HOLDOUT sessions; opened ONLY by code/holdout_kh16.py).  names_keys.parquet
holds both blocks but only facts known before the open.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import io
import json
import os
import subprocess
import sys
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
RUNS = os.path.join(ROOT, "research", "kestrel", "runs")
sys.path.insert(0, os.path.join(RUNS, "2026-12-31-KH-down-moves-up-days", "code"))
import build_kh06 as B6  # noqa: E402

B5, B4, K3 = B6.B5, B6.B4, B6.K3
log = B4.log
NMIN = B4.NMIN
ET = K3.ET
M950, M1030, M_CAP = 20, 60, B4.M_CAP90
LOCK = B6.LOCK
FOOTER_MIN_TS = pd.Timestamp("2025-03-01", tz="UTC")
SHARED_DAILY = dt.date(2025, 5, 20)            # sessions before this date read 1day-2025-05-20 (rows >= 2025-03-03)
PARTIAL = {"2026-12-02": "short pack (to 12:02 ET)", "2026-12-15": "short pack (to 10:43 ET)"}

# ---- lines (per cent from the reference close).  code = 4 digits of the line x 100 ----
DN_LINES = (4.90, 5.25, 5.60, 5.95, 6.30, 6.65, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0, 11.0, 12.0)
UP_LINES = (7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0)
CODE = lambda x: f"{int(round(x * 100)):04d}"  # noqa: E731
DN_MULT = {CODE(x): round(1.0 - x / 100.0, 6) for x in DN_LINES}
DN_MULT.update({"b995": 0.90 * 0.995, "b1005": 0.90 * 1.005})        # the ambiguous band around L = 0.90 x pc
UP_MULT = {CODE(x): round(1.0 + x / 100.0, 6) for x in UP_LINES}
assert DN_MULT["1000"] == 0.90 and UP_MULT["1000"] == 1.10
HS = (5, 15, 30, 60)
LOWREC_FLOOR = 0.97                            # record lows are kept at or under 0.97 x pc
PATH_DN, PATH_UP = 0.93, 1.07                  # minute paths kept for names with low <= 0.93 pc, high >= 1.07 pc, CARRY
PRE_ADV, PRE_PX = 10e6, 1.8                    # loose pre-filter (daily-pack $ volume, reference close): superset of U-wide
WIN_ADV, WIN_PX = 30e6, 4.0                    # loose pre-filter of win/: superset of U-liq
ADV_WIDE, PX_WIDE = 20e6, 2.0                  # U-wide floors (minute-built adv20, prior close), PREREG 4c
# U-liq names whose daily-pack dollar volume is far under their minute-built one (TMQ 2026-01, SATS 2026-11/12):
# the loose win/ pre-filter would drop their trade window, so these sessions keep every window
WIN_ALL_SESSIONS = ("2026-01-15", "2026-01-16", "2026-01-20", "2026-01-21", "2026-01-22", "2026-11-18", "2026-11-19",
                    "2026-11-20", "2026-11-23", "2026-11-25", "2026-11-30", "2026-12-03", "2026-12-04", "2026-12-07",
                    "2026-12-09")
CTL_DN = ("0700", "0750", "0800", "0850", "0900", "0950")
CTL_PLACEBO = ("0490", "0525", "0560", "0595", "0630", "0665")
CTL_UP = ("0700", "0750", "0800", "0850", "0900", "0950")
CLASSES = os.path.join(ROOT, "research", "explorer", "2026-12-26-B-tradable-shorts", "results", "classes.csv")
MOVES = os.path.join(ROOT, "research", "bdi", "moves", "moves.csv")
K6_COEF = os.path.join(RUNS, "2026-12-31-KH-down-moves-up-days", "frozen", "ranker_coefs.json")
K4_COEF = os.path.join(RUNS, "2026-12-30-KH-repeat-movers", "frozen", "ranker_coefs.json")
LAST_SESSION = "2026-12-23"


def assert_unlocked(dates) -> None:
    d = pd.Series(list(dates)).astype(str).str[:10]
    assert not ((d >= LOCK[0]) & (d <= LOCK[1])).any(), "a row dated inside the locked block 2024-11-01..2025-02-28"
    assert not (d < "2025-03-01").any(), "a row dated before 2025-03-01"
    assert not (d > LAST_SESSION).any(), "a row dated after 2026-12-23 (reserved sessions)"


# ----------------------------------------------------------------------------------------------------------
# the 1day pack: reference close, yesterday's trip
# ----------------------------------------------------------------------------------------------------------
def daily_pack_name(day: dt.date) -> tuple[str, str]:
    d = max(day, SHARED_DAILY)
    assert d >= SHARED_DAILY, "no 1day pack dated before 2025-05-20 is opened"
    return K3.tier_tag(d)[1], f"1day-{d}.parquet"


def download_asset(assets: dict, tag: str, name: str, dest: str) -> str:
    assert not tag.startswith("bars2y-2024") and name in assets.get(tag, {}), f"asset {tag}/{name} not usable"
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = f"{dest}.{os.getpid()}.tmp"
    r = None
    for attempt in range(5):
        r = subprocess.run(["curl", "-sSL", "--fail", "--retry", "5", "--retry-delay", "3", "-o", tmp,
                            K3.URL.format(tag=tag, name=name)], capture_output=True, text=True)
        if r.returncode == 0 and os.path.getsize(tmp) == assets[tag][name]:
            os.replace(tmp, dest)
            return dest
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"download failed: {tag}/{name}: {r.stderr[:200]}")


def daily_pack_facts(path: str, day: dt.date) -> tuple[pd.DataFrame, dict]:
    """Per symbol, from ONE 1day pack (one price basis): the reference close pc = close of the previous trading
    date (previous date on which SPY has a row), yesterday's low / high, the close before it, this session's own
    daily bar, a loose 20-day dollar volume.  Footer statistics are checked BEFORE any row is read; rows dated
    after the session are never loaded (matters for the shared 1day-2025-05-20 pack)."""
    lo, hi = K3.footer_range(path)
    assert lo >= FOOTER_MIN_TS, f"{path}: footer min {lo} before 2025-03-01 (refused)"
    assert hi.tz_convert(ET).date() <= dt.date.fromisoformat(LAST_SESSION)
    end = pd.Timestamp(day + dt.timedelta(days=1), tz=ET).tz_convert("UTC")
    t = pq.read_table(path, filters=[("ts", ">=", FOOTER_MIN_TS), ("ts", "<", end)]).to_pandas()
    t["date"] = t["ts"].dt.tz_convert(ET).dt.strftime("%Y-%m-%d")
    assert_unlocked(t.date)
    t["symbol"] = t.symbol.astype(str)
    t = t.drop_duplicates(["symbol", "date"], keep="last")
    s = str(day)
    assert t.date.max() <= s
    spy_dates = sorted(t.date[t.symbol == "SPY"].unique())
    prior = [x for x in spy_dates if x < s]
    dp = prior[-1] if prior else ""
    dpp = prior[-2] if len(prior) >= 2 else ""
    md = json.loads((pq.ParquetFile(path).schema_arrow.metadata or {}).get(b"mcf_pack", b"{}"))
    info = {"daily_pack": os.path.basename(path), "daily_prev_date": dp, "daily_prev2_date": dpp,
            "daily_has_session_row": bool(s in spy_dates), "daily_first_date": t.date.min(),
            "daily_n_prior_dates": len(prior), "daily_fetched_at": str(md.get("fetched_at", "")),
            "daily_adjustment": str(md.get("adjustment", ""))}
    byd = {d_: g.set_index("symbol") for d_, g in t[t.date.isin([dp, dpp, s])].groupby("date")}

    def on(d_, col):
        return byd[d_][col] if d_ in byd else pd.Series(dtype=float)
    f = pd.DataFrame({"pc": on(dp, "close"), "pd_low": on(dp, "low"), "pd_high": on(dp, "high"),
                      "pd_open": on(dp, "open"), "pc2": on(dpp, "close"), "dopen": on(s, "open"),
                      "dclose": on(s, "close"), "dlow": on(s, "low"), "dhigh": on(s, "high")})
    p20 = t[t.date.isin(prior[-20:])]
    g = (p20.close * p20.volume).groupby(p20.symbol).agg(["mean", "count"])
    f["adv_day"] = g["mean"].where(g["count"] >= 15)
    f["n_prior_day"] = t[t.date < s].groupby("symbol").size()
    f["n_prior_day"] = f.n_prior_day.fillna(0).astype(int)
    f.index.name = "symbol"
    return f, info


# ----------------------------------------------------------------------------------------------------------
# reduce
# ----------------------------------------------------------------------------------------------------------
def _at(A, rows, m):
    """A[row, m] where 0 <= m < NMIN, else NaN."""
    ok = (m >= 0) & (m < NMIN)
    return np.where(ok, A[rows, np.clip(m, 0, NMIN - 1)], np.nan)


def reduce16(syms: np.ndarray, arr: dict, daily: pd.DataFrame, r06: pd.DataFrame, cat: pd.DataFrame,
             dpf: pd.DataFrame):
    """Restriction facts of one session.  Every trip / crossing minute is the START minute of the FIRST bar whose
    low (high) reaches the line, so it never depends on a later bar.  Returns (r16, cross, lowrec, paths, keep_win)."""
    O, H, L, C = (arr[k] for k in ("open", "high", "low", "close"))
    pres = ~np.isnan(C)
    n = len(syms)
    rows = np.arange(n)
    cols = np.arange(NMIN)[None, :]
    last = K3.last_index(pres)
    Linf, Hinf = np.where(pres, L, np.inf), np.where(pres, H, -np.inf)
    f = dpf.reindex(pd.Index(syms.astype(str)))
    pc = f.pc.to_numpy(float)
    d = {"symbol": syms.astype(str)}
    for c in ("pc", "pc2", "pd_low", "pd_high", "pd_open", "dopen", "dclose", "dlow", "dhigh", "adv_day"):
        d[c] = f[c].to_numpy(float)
    d["n_prior_day"] = f.n_prior_day.fillna(0).to_numpy(int)
    adv = d["adv_day"]
    with np.errstate(all="ignore"):
        pre_ok = np.isfinite(pc) & ~(adv < PRE_ADV) & ~(pc < PRE_PX)
        keep_win = ~(adv < WIN_ADV) & ~(pc < WIN_PX)
    if os.environ.get("KH16_WIN_ALL") == "1" or str(r06.attrs.get("session", "")) in WIN_ALL_SESSIONS:
        keep_win = np.ones(n, bool)           # sessions where a U-liq name has a wrong daily-pack volume (BUILD.md)
        d["carry"] = (d["pd_low"] <= 0.90 * d["pc2"])
        d["carry_known"] = np.isfinite(d["pd_low"]) & np.isfinite(d["pc2"])
    d["pre_ok"] = pre_ok
    m_first = daily.m_first.to_numpy()
    d["m_first"], d["m_last"] = m_first.astype(np.int16), daily.m_last.to_numpy().astype(np.int16)
    d["o_first"] = daily.open.to_numpy(float)
    d["day_low"], d["day_high"] = daily.low.to_numpy(float), daily.high.to_numpy(float)
    d["c_last"] = daily.close.to_numpy(float)
    d["c1559"] = C[:, NMIN - 1]
    tdn, tup = {}, {}
    with np.errstate(all="ignore"):
        for code, mult in DN_MULT.items():
            hit = Linf <= (mult * pc)[:, None]
            t = np.where(hit.any(axis=1), hit.argmax(axis=1), -1)
            tdn[code] = t
            d[f"tdn_{code}"], d[f"odn_{code}"] = t.astype(np.int16), _at(O, rows, t)
        for code, mult in UP_MULT.items():
            hit = Hinf >= (mult * pc)[:, None]
            t = np.where(hit.any(axis=1), hit.argmax(axis=1), -1)
            tup[code] = t
            d[f"tup_{code}"], d[f"oup_{code}"] = t.astype(np.int16), _at(O, rows, t)
        # ---- after the trip of the main line (L = 0.90 x pc): "after the trip" starts at the bar T + 1 ----
        t10 = tdn["1000"]
        has = t10 >= 0
        d["o_aft10"] = np.where(has, _at(O, rows, t10 + 1), np.nan)            # open of the bar starting at T + 1
        aft = pres & (cols > t10[:, None]) & has[:, None]
        m_aft = np.where(aft.any(axis=1), aft.argmax(axis=1), -1)
        d["m_aft10_any"], d["o_aft10_any"] = m_aft.astype(np.int16), _at(O, rows, m_aft)   # first bar after T
        d["lo_aft10"] = np.where(aft.any(axis=1), np.min(np.where(aft, L, np.inf), axis=1), np.nan)
        for code, tt in (("1000", tup["1000"]),):
            hasu = tt >= 0
            aftu = pres & (cols > tt[:, None]) & hasu[:, None]
            d["oup_aft10"] = np.where(hasu, _at(O, rows, tt + 1), np.nan)
            d["hi_aft10"] = np.where(aftu.any(axis=1), np.max(np.where(aftu, H, -np.inf), axis=1), np.nan)
        # ---- clock facts ----
        d["o950x"] = O[:, M950]                                                # open of the bar starting 09:50
        for tag, k in (("c1019", 49), ("c1554", M_CAP)):
            li = last[:, k]
            d[tag] = np.where(li >= 0, C[rows, np.maximum(li, 0)], np.nan)
            d[f"m_{tag}"] = li.astype(np.int16)
        # ---- list rows: open of the bar starting at the decision minute t0 (the ideal entry) ----
        for tag, mdec in (("a950d", r06.a950_mdec_d), ("a950pd", r06.a950p_mdec_d), ("fd", cat.fmdec_d),
                          ("a1030d", r06.a1030_mdec_d), ("a950u", r06.a950_mdec_u), ("a950pu", r06.a950p_mdec_u)):
            d[f"eo_{tag}"] = _at(O, rows, mdec.to_numpy())
        fm = cat.fmdec_d.to_numpy()
        wend = np.minimum(fm + 89, M_CAP)
        w = pres & (cols >= M950) & (cols <= wend[:, None]) & ((fm >= 0) & (fm < M950))[:, None]
        d["f_lo950w"] = np.where(w.any(axis=1), np.min(np.where(w, L, np.inf), axis=1), np.nan)   # A6b
        # ---- lane C6 / C7 scalars at the 09:51 entry bar (descriptive bound; rule 26: never an entry rule) ----
        m_e = daily.m_e.to_numpy()
        he = m_e >= 0
        c_me = np.where(he, _at(C, rows, m_e), np.nan)
        thr = c_me + np.maximum(0.02, 0.0003 * c_me)
        d["c_me"], d["c6_thr"] = c_me, thr
        d["c6_hi1"] = np.where(he, _at(H, rows, m_e + 1), np.nan)
        w15 = pres & (cols > m_e[:, None]) & (cols <= (m_e + 15)[:, None]) & he[:, None] & (Hinf >= thr[:, None])
        mf = np.where(w15.any(axis=1), w15.argmax(axis=1), -1)
        d["c6_mfill15"] = mf.astype(np.int16)
        wl = pres & (cols > mf[:, None]) & (cols <= (m_e + 89)[:, None]) & (mf >= 0)[:, None]
        d["c6_lo_after_fill15"] = np.where(wl.any(axis=1), np.min(np.where(wl, L, np.inf), axis=1), np.nan)
        we = pres & (cols > m_e[:, None]) & (cols <= (m_e + 89)[:, None]) & he[:, None]
        d["lo_after_me90"] = np.where(we.any(axis=1), np.min(np.where(we, L, np.inf), axis=1), np.nan)
    r16 = pd.DataFrame(d)
    # ---- crossing events with forward prices (names passing the loose pre-filter) ----
    ev = []
    for side, T, mults, X in (("dn", tdn, DN_MULT, L), ("up", tup, UP_MULT, H)):
        for code in mults:
            if code.startswith("b"):
                continue
            t = T[code]
            ii = np.flatnonzero((t >= 0) & pre_ok)
            if not len(ii):
                continue
            m = t[ii]
            e = {"symbol": syms[ii].astype(str), "side": side, "line": code, "m": m.astype(np.int16),
                 "o_bar": O[ii, m], "x_bar": X[ii, m], "c_bar": C[ii, m],
                 "o_next": _at(O, ii, m + 1)}                                   # open of the bar starting at m + 1
            aft = pres[ii] & (cols > m[:, None])
            mn = np.where(aft.any(axis=1), aft.argmax(axis=1), -1)
            e["m_next_any"], e["o_next_any"] = mn.astype(np.int16), _at(O, ii, mn)
            e["nb5"] = (pres[ii] & (cols > m[:, None]) & (cols <= (m + 5)[:, None])).sum(axis=1).astype(np.int16)
            for h in HS:                                                       # close of the last bar starting <= m + h
                li = last[ii, np.minimum(m + h, NMIN - 1)]
                ok = m + h <= NMIN                              # h = 60 after a 15:00 event ends at the last bar
                e[f"c{h}"], e[f"mc{h}"] = np.where(ok, C[ii, li], np.nan), np.where(ok, li, -1).astype(np.int16)
            li = last[ii, M_CAP]
            ok = m < M_CAP
            e["ccl"], e["mccl"] = np.where(ok, C[ii, li], np.nan), np.where(ok, li, -1).astype(np.int16)
            ev.append(pd.DataFrame(e))
    cross = pd.concat(ev, ignore_index=True) if ev else pd.DataFrame()
    # ---- record lows at or under 0.97 x pc: the trip minute for ANY line / reference can be rebuilt from these ----
    with np.errstate(all="ignore"):
        run = np.minimum.accumulate(Linf, axis=1)
        prev = np.concatenate([np.full((n, 1), np.inf), run[:, :-1]], axis=1)
        rec = pres & (L < prev) & (L <= (LOWREC_FLOOR * pc)[:, None]) & pre_ok[:, None]
    i, m = np.nonzero(rec)
    lowrec = pd.DataFrame({"symbol": syms[i].astype(str), "m": m.astype(np.int16), "low": L[i, m], "open": O[i, m]})
    # ---- minute paths (float32) for names that fall 7% / rise 7% from pc, or are carried ----
    with np.errstate(all="ignore"):
        sel = pre_ok & ((r16.day_low.to_numpy() <= PATH_DN * pc) | (r16.day_high.to_numpy() >= PATH_UP * pc)
                        | r16.carry.to_numpy())
    paths = {"syms": syms[sel].astype("U")}
    for k in ("open", "high", "low", "close"):
        paths[k[0].upper()] = arr[k][sel].astype(np.float32)
    return r16, cross, lowrec, paths, keep_win


def reduce_session(day: dt.date, out: str, assets: dict, force: bool = False) -> None:
    meta_path = os.path.join(out, "meta", f"{day}.json")
    if os.path.exists(meta_path) and not force:
        return
    assert B4.FIRST_DAY <= day <= B4.LAST_DAY and day >= B4.FOOTER_MIN, f"{day} out of the allowed window"
    B6.assert_unlocked([str(day)])
    t0 = time.time()
    tier, tag = K3.tier_tag(day)
    assert not tag.startswith("bars2y-2024")
    for sub in ("daily", "catraw", "win", "spy", "r06", "r16", "cross", "lowrec", "paths", "raw"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    # ---- the 1day pack first (its footer is checked before any row is read) ----
    dtag, dname = daily_pack_name(day)
    shared = day < SHARED_DAILY
    pday = os.path.join(out, "raw", dname if shared else f"{os.getpid()}-{dname}")
    if not (shared and os.path.exists(pday)):
        download_asset(assets, dtag, dname, pday)
    dpf, dinfo = daily_pack_facts(pday, day)
    dinfo["daily_pack"] = f"{dtag}/{dname}"
    if not shared:
        os.remove(pday)
    p1m = K3.download(assets, day, os.path.join(out, "raw", f"1min-{day}.parquet"))
    syms, arr, stats = K3.load_minute_grid(p1m, day)     # footer check (min ts on the session date) before reading
    os.remove(p1m)
    daily, cat, win, spy = B4.reduce_arrays(syms, arr)
    r06 = B6.reduce06(syms, arr)
    r06.attrs["session"] = str(day)
    r16, cross, lowrec, paths, keep_win = reduce16(syms, arr, daily, r06, cat, dpf)
    kw = pd.Series(keep_win, index=syms.astype(str)).reindex(win["syms"].astype(str)).to_numpy(bool)
    win = {"syms": win["syms"][kw], "O": win["O"][kw], "H": win["H"][kw], "L": win["L"][kw]}
    daily.to_parquet(os.path.join(out, "daily", f"{day}.parquet"), index=False)
    cat.to_parquet(os.path.join(out, "catraw", f"{day}.parquet"), index=False)
    r06.attrs = {}
    r06.to_parquet(os.path.join(out, "r06", f"{day}.parquet"), index=False)
    r16.to_parquet(os.path.join(out, "r16", f"{day}.parquet"), index=False, compression="zstd")
    cross.to_parquet(os.path.join(out, "cross", f"{day}.parquet"), index=False, compression="zstd")
    lowrec.to_parquet(os.path.join(out, "lowrec", f"{day}.parquet"), index=False, compression="zstd")
    np.savez_compressed(os.path.join(out, "paths", f"{day}.npz"), **paths)
    np.savez_compressed(os.path.join(out, "win", f"{day}.npz"), **win)
    np.savez_compressed(os.path.join(out, "spy", f"{day}.npz"), **spy)
    pres = ~np.isnan(arr["close"])
    spy_bars = int(daily.n_bars[daily.symbol == "SPY"].sum())
    n_late = int(pres[:, 330:].any(axis=1).sum())
    meta = {"session": str(day), "tier": tier, "release_tag": tag, "full": bool(spy_bars >= 385 and n_late >= 2000),
            "spy_bars": spy_bars, "n_symbols": int(len(syms)), "n_late330": n_late, "n_win": int(len(win["syms"])),
            "n_with_pc": int(np.isfinite(r16.pc).sum()), "n_pre_ok": int(r16.pre_ok.sum()),
            "n_paths": int(len(paths["syms"])), "n_cross_rows": int(len(cross)), "n_lowrec_rows": int(len(lowrec)),
            **dinfo, **stats}
    json.dump(meta, open(meta_path + ".tmp", "w"))
    os.replace(meta_path + ".tmp", meta_path)
    log(f"reduce {day} {tier} full={meta['full']} syms={len(syms)} pc={meta['n_with_pc']} win={meta['n_win']} "
        f"paths={meta['n_paths']} {time.time() - t0:.1f}s")


# ----------------------------------------------------------------------------------------------------------
# borrow: dated flags (PREREG 4b)
# ----------------------------------------------------------------------------------------------------------
def _git(repo: str, *args: str) -> bytes:
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True)
    assert r.returncode == 0, f"git {' '.join(args[:2])} failed: {r.stderr[:200]!r}"
    return r.stdout


def borrow_stage(out: str, gitdata: str) -> None:
    """universe.csv as committed on each day 2026-10-07..2026-12-23 (one reading a day; PREREG 4b) and the borrow
    files (second source; PRIOR session's short / short-exempt volume for the validity check A15).  Read-only
    `git show` in scratch clones; commits dated after 2026-12-23 are never opened."""
    pan = os.path.join(out, "panel")
    os.makedirs(pan, exist_ok=True)
    repo = os.path.join(gitdata, "mcf-data")
    lines = _git(repo, "log", "--format=%H %cI", "--", "universe.csv").decode().split("\n")
    commits = {}
    for ln in lines:
        if not ln.strip():
            continue
        h, iso = ln.split()
        d = pd.Timestamp(iso).tz_convert(ET)
        day = d.strftime("%Y-%m-%d")
        if day > LAST_SESSION:
            continue
        if day not in commits or d > commits[day][1]:
            commits[day] = (h, d)
    rows, snaps = [], []
    for day in sorted(commits):
        h, d = commits[day]
        u = pd.read_csv(io.BytesIO(_git(repo, "show", f"{h}:universe.csv")),
                        usecols=["symbol", "shortable", "easy_to_borrow", "tier", "built_at"])
        b = pd.to_datetime(u.built_at, utc=True).dt.tz_convert(ET)
        snaps.append({"snap_date": day, "commit": h[:10], "committed_et": d.strftime("%Y-%m-%d %H:%M"),
                      "built_et_min": b.min().strftime("%Y-%m-%d %H:%M"), "built_et_max": b.max().strftime("%Y-%m-%d %H:%M"),
                      "built_same_day": bool((b.dt.strftime("%Y-%m-%d") == day).all()),
                      "built_after_0930": bool((b.dt.hour * 60 + b.dt.minute).max() >= 570), "rows": int(len(u)),
                      "shortable": int(u.shortable.astype(str).str.lower().eq("true").sum()),
                      "easy_to_borrow": int(u.easy_to_borrow.astype(str).str.lower().eq("true").sum())})
        u["snap_date"] = day
        u["shortable"] = u.shortable.astype(str).str.lower() == "true"
        u["easy_to_borrow"] = u.easy_to_borrow.astype(str).str.lower() == "true"
        rows.append(u[["snap_date", "symbol", "shortable", "easy_to_borrow", "tier"]])
    sn = pd.DataFrame(snaps)
    sn.to_csv(os.path.join(pan, "borrow_snapshots.csv"), index=False)
    allr = pd.concat(rows, ignore_index=True)
    allr["symbol"] = allr.symbol.astype(str)
    allr.rename(columns={"tier": "uni_tier"}).to_parquet(os.path.join(pan, "borrow_snapshots.parquet"), index=False)
    log(f"borrow: {len(sn)} universe snapshots {sn.snap_date.min()}..{sn.snap_date.max()}, rows {len(allr)}, "
        f"built after 09:30 ET: {int(sn.built_after_0930.sum())}, built on another day: {int((~sn.built_same_day).sum())}")
    # ---- borrow files ----
    repo = os.path.join(gitdata, "mcf-data-borrow")
    idx = [json.loads(x) for x in _git(repo, "show", "HEAD:borrow/index.jsonl").decode().split("\n") if x.strip()]
    idx = [x for x in idx if x["day"] <= LAST_SESSION]
    bf = []
    for x in idx:
        raw = _git(repo, "show", f"HEAD:borrow/{x['day']}.csv.gz")
        t = pd.read_csv(io.BytesIO(gzip.decompress(raw)),
                        usecols=["symbol", "shortable", "easy_to_borrow", "borrow_status", "in_universe",
                                 "short_volume", "short_exempt_volume", "total_volume"])
        t["day"], t["finra_date"] = x["day"], x.get("finra_date", "")
        t["fetched_at_et"], t["late"] = x.get("fetched_at_et", ""), x.get("timing", "") == "late"
        t["finra_status"] = x.get("finra_status", "")
        bf.append(t)
    bf = pd.concat(bf, ignore_index=True)
    bf["symbol"] = bf.symbol.astype(str)
    assert_unlocked(bf.day)
    bf.to_parquet(os.path.join(pan, "borrowfile_flags.parquet"), index=False)
    log(f"borrow: {bf.day.nunique()} borrow files {bf.day.min()}..{bf.day.max()}, rows {len(bf)}, "
        f"late files {int(bf.groupby('day').late.first().sum())}")


def dated_borrow(pan: str, sessions: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """For each Live-tier session: the snapshot committed that day, else the latest EARLIER one at most 5 calendar
    days back (stale); never a later one.  Returns (per session table, long flag table keyed session, symbol)."""
    sn = pd.read_csv(os.path.join(pan, "borrow_snapshots.csv"), dtype=str)
    days = sorted(sn.snap_date)
    ses, parts = [], []
    allr = pd.read_parquet(os.path.join(pan, "borrow_snapshots.parquet"))
    by = {k: g for k, g in allr.groupby("snap_date")}
    for s in sessions:
        prev = [x for x in days if x <= s]
        use = prev[-1] if prev else ""
        gap = (dt.date.fromisoformat(s) - dt.date.fromisoformat(use)).days if use else 99
        if not use or gap > 5:
            ses.append({"session": s, "borrow_snap_date": "", "borrow_stale": False, "borrow_snap_gap_days": -1})
            continue
        b_ = sn[sn.snap_date == use].iloc[0]
        ses.append({"session": s, "borrow_snap_date": use, "borrow_stale": use != s, "borrow_snap_gap_days": gap,
                    "borrow_built_et": b_.built_et_max, "borrow_built_after_0930": str(b_.built_after_0930) == "True",
                    "borrow_built_after_0950": use == s and b_.built_et_max[11:16] >= "09:50"})
        g = by[use]
        parts.append(pd.DataFrame({"session": s, "symbol": g.symbol.to_numpy(), "b_shortable": g.shortable.to_numpy(),
                                   "b_etb": g.easy_to_borrow.to_numpy()}))
    return pd.DataFrame(ses), pd.concat(parts, ignore_index=True)


# ----------------------------------------------------------------------------------------------------------
# assemble helpers
# ----------------------------------------------------------------------------------------------------------
def rfrom(carry, o_first, t, o_t, line_px):
    """Minute from which a sale at a bar's OPEN is restricted (PREREG 4a): 0 for CARRY and OPEN-UNDER; else the
    trip minute T when the trip bar's own open is at or under the line, else T + 1; -1 = never.
    restricted at minute m  <=>  rfrom >= 0 and m >= rfrom."""
    carry = np.asarray(carry, bool)
    t = np.asarray(t)
    with np.errstate(all="ignore"):
        ou = np.asarray(o_first, float) <= np.asarray(line_px, float)
        at = np.asarray(o_t, float) <= np.asarray(line_px, float)
    r = np.where(t >= 0, np.where(at, t, t + 1), -1)
    return np.where(carry | ou, 0, r).astype(np.int16)


def restricted_at(df: pd.DataFrame, m, col: str = "rfrom") -> np.ndarray:
    """True where a market short sold at the OPEN of the bar starting at minute m would be under the restriction."""
    r = df[col].to_numpy()
    return (r >= 0) & (np.asarray(m) >= r)


def rank_in(df: pd.DataFrame, val: str, ok: np.ndarray) -> np.ndarray:
    """B4.rank_desc per session (1 = largest, ties A-Z, 0 = unranked)."""
    r = np.zeros(len(df), int)
    v, sym = df[val].to_numpy(float), df.symbol.to_numpy().astype(str)
    for _, ix in df.groupby("gidx", sort=False).indices.items():
        r[ix] = B4.rank_desc(v[ix], sym[ix], ok[ix])
    return r


def rank0(df: pd.DataFrame, score: np.ndarray, ok: np.ndarray) -> np.ndarray:
    """KH-06 analyst C's add_rank: 0-based rank within the session, highest score first, ties A-Z; -1 outside ok."""
    t = pd.DataFrame({"session": df.session.to_numpy(), "symbol": df.symbol.to_numpy().astype(str),
                      "s": np.asarray(score, float)}, index=df.index)[ok]
    t = t.sort_values(["session", "s", "symbol"], ascending=[True, False, True], kind="mergesort")
    return t.groupby("session").cumcount().reindex(df.index).fillna(-1).astype(int).to_numpy()


def lr8_self_check() -> float:
    """K3's LR8 helper against mcf.costs.lot_costs (the module of the code branch; PREREG section 5)."""
    from mcf import costs as MC
    cb = subprocess.run(["git", "-C", ROOT, "show", "origin/claude/intraday-trading-system-witis4:mcf/costs.py"],
                        capture_output=True)
    same = cb.returncode == 0 and cb.stdout.decode() == open(os.path.join(ROOT, "mcf", "costs.py")).read()
    import yaml
    cy = subprocess.run(["git", "-C", ROOT, "show", "origin/claude/intraday-trading-system-witis4:config/default.yaml"],
                        capture_output=True)
    lm_same = cy.returncode == 0 and yaml.safe_load(cy.stdout)["costs"]["live_model"] == K3._cost_model()
    assert same and lm_same, "mcf/costs.py or costs.live_model differs from the code branch"
    worst = 0.0
    for day in (dt.date(2025, 4, 7), dt.date(2025, 12, 1), dt.date(2026, 6, 1), dt.date(2026, 12, 23)):
        for p in (5.5, 23.17, 99.0, 250.0, 1234.5):
            aa = float(K3.lr8_cost_per_share(np.array([p]), day)[0])
            bb = MC.lot_costs(1, p, 1.0, [(1.0, p, "timestop")], None, day, K3._cost_model())["total"]
            worst = max(worst, abs(aa - bb))
    assert worst < 1e-12, f"LR8 helper differs from mcf.costs.lot_costs by {worst}"
    return worst


def load_stored_catalogue() -> pd.DataFrame:
    """Stored Live catalogue rows dated <= 2026-12-23 (later rows are skipped unread)."""
    rows = []
    with open(MOVES, newline="") as f:
        rd = csv.reader(f)
        hd = next(rd)
        ix = {k: hd.index(k) for k in ("date", "side", "rank", "symbol", "decision", "extreme", "move_atr", "move_pct",
                                       "adv_musd", "blackout", "set")}
        for ln in rd:
            if ln[ix["date"]] > LAST_SESSION:
                continue
            rows.append({k: ln[i] for k, i in ix.items()})
    mv = pd.DataFrame(rows)
    assert_unlocked(mv.date)
    mm = lambda s: s.str[:2].astype(int) * 60 + s.str[3:5].astype(int) - 570  # noqa: E731
    mv["t0"], mv["t1"] = mm(mv.decision), mm(mv.extreme)
    for c in ("rank", "move_atr", "move_pct", "adv_musd"):
        mv[c] = pd.to_numeric(mv[c], errors="coerce")
    return mv.rename(columns={"date": "session"})


def match_pairs(ev: pd.DataFrame, kind: str, side: str, x_line: str, ctl_lines: tuple, uni: str,
                caliper: float = 0.25, k: int = 3, win: int = 30, m_lo: int = M950, m_hi: int = 330) -> pd.DataFrame:
    """PREREG section 5 lane B matcher.  X = first cross of x_line at a minute in 09:50..15:00 by a name of the
    universe `uni`, with a reference close, not carried, not an opening cross.  Control = another name of the same
    session, universe and class group (common / not), not carried, whose FIRST cross of one of ctl_lines is within
    `win` minutes of X and inside 09:50..15:00, and whose crossing bar does not itself reach the name's own 10%
    line.  Per control name the line whose fall in atr14 units is nearest X's; caliper 25%; the k nearest names
    (ties A-Z), with replacement across X.  No control is defined by a future fact.  ctl_rank 0 = X without a
    control (kept, counted)."""
    t10 = "t10" if side == "dn" else "tu10"
    cr = "carry" if side == "dn" else "carry_up"
    e = ev[(ev.side == side) & ev[uni] & ev.ref_ok & ~ev[cr] & (ev.m >= m_lo) & (ev.m <= m_hi)
           & ~ev.open_cross & np.isfinite(ev.fall_atr) & (ev.fall_atr > 0)]
    X = e[e.line == x_line]
    if x_line != "1000":
        X = X[X[t10] != X.m]                                  # placebo: nobody is restricted on either side
    Cn = e[e.line.isin(ctl_lines) & (e[t10] != e.m)]
    out = []
    cg = {key: g for key, g in Cn.groupby(["session", "common"], sort=False)}
    for (ses, com), gx in X.groupby(["session", "common"], sort=False):
        g = cg.get((ses, com))
        for x in gx.itertuples():
            base = {"kind": kind, "session": ses, "x_symbol": x.symbol, "x_m": int(x.m), "x_line": x_line,
                    "x_fall_atr": float(x.fall_atr), "common": bool(com)}
            c = None
            if g is not None:
                c = g[(g.symbol != x.symbol) & ((g.m - x.m).abs() <= win)]
                if len(c):
                    c = c.assign(_d=(c.fall_atr - x.fall_atr).abs())
                    c = c.sort_values(["symbol", "_d", "line"], kind="mergesort").drop_duplicates("symbol")
                    c = c[c._d <= caliper * x.fall_atr].sort_values(["_d", "symbol"], kind="mergesort").head(k)
            if c is None or not len(c):
                out.append({**base, "ctl_rank": 0, "ctl_symbol": "", "ctl_line": "", "ctl_m": -1,
                            "ctl_fall_atr": np.nan})
                continue
            for j, r in enumerate(c.itertuples(), 1):
                out.append({**base, "ctl_rank": j, "ctl_symbol": r.symbol, "ctl_line": r.line, "ctl_m": int(r.m),
                            "ctl_fall_atr": float(r.fall_atr)})
    return pd.DataFrame(out)


def fix_bools(df: pd.DataFrame) -> pd.DataFrame:
    """Object columns left by a left merge (True / False / missing) -> nullable boolean, so parquet can hold them."""
    for c in df.columns:
        if df[c].dtype == object:
            v = df[c].dropna()
            if len(v) == 0 or v.map(lambda x: isinstance(x, (bool, np.bool_))).all():
                df[c] = df[c].astype("boolean")
    return df


def write_pair(pan: str, stem: str, df: pd.DataFrame, counts: dict) -> None:
    """<stem>_dev.parquet = DEV sessions; holdout_outcomes_<stem>.parquet = HOLDOUT sessions (holdout script only)."""
    df = fix_bools(df)
    dev, ho = df[df.split == "dev"], df[df.split == "holdout"]
    dev.to_parquet(os.path.join(pan, f"{stem}_dev.parquet"), index=False, compression="zstd")
    ho.to_parquet(os.path.join(pan, f"holdout_outcomes_{stem}.parquet"), index=False, compression="zstd")
    counts["files"][stem] = {"dev_rows": int(len(dev)), "holdout_rows": int(len(ho)), "columns": int(df.shape[1]),
                             "dev_sessions": int(dev.session.nunique()), "holdout_sessions": int(ho.session.nunique())}
    log(f"{stem}: dev {len(dev)} rows / holdout {len(ho)} rows, {df.shape[1]} columns")


KEYS_COLS = ["session", "symbol", "split", "dev_part", "tier", "gidx", "in_uliq", "in_uwide", "pc", "pc2", "ref_ok",
             "basis_break", "pc_min", "atr14", "adv20", "n_daily", "hist_gap", "kind", "cls3", "class_known",
             "common", "lev_inv", "etb", "pd_low", "pd_high", "pd_low_ratio", "pd_high_ratio", "carry",
             "carry_known", "carry_up", "carry_from_partial", "ssr_prev", "borrow_known", "b_shortable", "b_etb",
             "borrow_ok", "borrow_snap_date", "borrow_stale", "bw_known", "bw_borrow_ok", "bf_known",
             "bf_borrow_ok"]


def assemble(out: str) -> None:
    pan = os.path.join(out, "panel")
    os.makedirs(pan, exist_ok=True)
    counts: dict = {"files": {}, "note": "COUNTS and coverage only; no outcome statistic"}
    counts["lr8_vs_mcf_costs_max_gap_per_share"] = lr8_self_check()
    assets = {t: v for t, v in K3.list_assets(out).items() if not t.startswith("bars2y-2024")}
    st = B4.session_table(out, assets)
    assert pd.to_datetime(st.footer_min_utc).min() >= FOOTER_MIN_TS
    B6.assert_unlocked(st.session)
    assert st.session.max() <= LAST_SESSION
    good = st[st.good].session.tolist()
    W = B4.load_world(out, good)
    R = B6.load_r06(out, good)
    allses = st.session.tolist()
    metas = {s: json.load(open(os.path.join(out, "meta", f"{s}.json"))) for s in allses}
    # ---- U-liq = KH-06's E950, unchanged code ----
    u, c06, u4_rep, fl = B6.build_universe06(W, R, st, B4.load_classes())
    counts["kh06_counts"] = {k: c06[k] for k in ("e950_rows", "base_rows", "base_dropped_break_hold",
                                                 "base_dropped_coverage", "kh04_rows_by_split")}
    B5.add_survival(u, W, good)
    B5.add_half_spread(u, u4_rep)
    B4.add_outcomes(u, W)
    B4.add_costs_trades(u, out)
    with np.errstate(all="ignore"):
        u["cost_quote_bp"] = u.cost_lr8_bp + 2 * u.hs_x_bp
        u["cost_quote_R"] = u.cost_quote_bp * u.p_e / 1e4 / u.one_r
        cross_r = 2 * u.hs_x_bp * u.p_e / 1e4 / u.one_r
    for t in ("tl", "ts"):
        u[f"{t}_R_quote"] = u[f"{t}_R_lr8"] - cross_r
    u["shortable950"] = u.common & u.etb.astype(bool) & ~u.ssr950.astype(bool)
    u["shortable1030"] = u.common & u.etb.astype(bool) & ~u.ssr1030.astype(bool)
    miss_win = int((~u.ts_valid & (u.m_e >= 0) & np.isfinite(u.px90) & u.split.isin(["dev", "holdout"])).sum())
    counts["uliq_rows_with_entry_and_exit_but_no_trade_window"] = miss_win
    # ---- frozen rankers (unrefit): scores and 0-based ranks (top 50 = rank < 50) ----
    k6 = json.load(open(K6_COEF))["rankers"]
    k4 = json.load(open(K4_COEF))["holdout"]["main"]["B"]
    allok = np.ones(len(u), bool)
    e2 = u.in_e1030.fillna(False).to_numpy(bool)
    for name, cf, ok in (("rdn950", k6["RDN950"], allok), ("rdn1030", k6["RDN1030"], e2),
                         ("kh04f", {"features": list(k4["coef"]), "coef": k4["coef"], "intercept": k4["intercept"]}, allok)):
        fc = cf["features"]
        assert list(cf["coef"]) == fc
        s = u[fc].to_numpy(float) @ np.asarray([cf["coef"][c] for c in fc]) + cf["intercept"]
        u[f"{name}_score"] = np.where(ok, s, np.nan)
        u[f"{name}_rk"] = rank0(u, s, ok)
    # ---- every pack name-session of the good sessions; U-wide ----
    d = B4.daily_features(W, good)
    d = d[d.gidx >= 20].copy()
    cover = (d.n20 >= 15) & d.has_late5
    with np.errstate(all="ignore"):
        wide = (d.n_daily >= 20) & (d.prev_close >= PX_WIDE) & (d.adv20 >= ADV_WIDE) & ~d.brk_hold & cover
    dcols = ["session", "symbol", "gidx", "n_daily", "prev_close", "prev_gidx", "span20", "atr14", "adv20", "low_prev",
             "close_prev2", "brk", "n_bars", "open", "high", "low", "close", "volume", "n20", "has_late5", "m_o930",
             "o930", "hi20", "lo20", "vol20", "c950", "m_e", "p_e", "lo_pre_e", "px90", "mx90", "pxcl", "mxcl"]
    nm = d.loc[wide, dcols].rename(columns={"prev_close": "pc_min", "open": "today_open", "high": "today_high",
                                            "low": "today_low", "close": "today_close", "volume": "today_volume"})
    blk, tier, dpart = (dict(zip(st.session, st[c])) for c in ("block", "tier", "dev_part"))
    nm["split"], nm["tier"], nm["dev_part"] = nm.session.map(blk), nm.session.map(tier), nm.session.map(dpart)
    nm["in_uwide"] = True
    nm["hist_gap"] = nm.span20 != 20
    ucols = ["session", "symbol", "shock", "elig95", "prev_is_lag1", "beta", "one_r", "atr_pct", "ssr_prev", "ssr_f",
             "ssr_f_1030", "ssr950", "ssr1030", "shortable950", "shortable1030", "in_e1030", "n_E950", "n_E1030",
             "lo60", "hi60", "dn950_rank", "up950_rank", "dn950p_rank", "up950p_rank", "dn1030_rank", "up1030_rank",
             "dn950_left_atr", "dn1030_left_atr", "spy_e", "valid90", "lr90", "raw90", "adj90", "cost_lr8_bp",
             "cost_strict_bp", "cost_quote_bp", "cost_lr8_R", "cost_strict_R", "cost_quote_R", "hs_x_bp", "px_bucket",
             "adv_t", "in_last20_packs", "rdn950_score", "rdn950_rk", "rdn1030_score", "rdn1030_rk", "kh04f_score",
             "kh04f_rk", "or20_q5", "atr_t3", "ladv_t3", "gap_signed", "fo20_signed", "spy_ret"] + \
            [f"{t}_{k}" for t in ("ts", "tl") for k in ("valid", "stopped", "gross_R", "R_lr8", "R_strict", "R_quote",
                                                         "stop_min", "fill")]
    nm = nm.merge(u[ucols].assign(in_uliq=True), on=["session", "symbol"], how="left", validate="one_to_one")
    nm["in_uliq"] = nm.in_uliq.fillna(False).astype(bool)
    assert int(nm.in_uliq.sum()) == len(u), "U-liq is not a subset of U-wide"
    del u, d
    cl = B4.load_classes()
    nm = nm.merge(cl, on="symbol", how="left")
    nm["class_known"] = nm.kind.notna()
    nm["etb"] = nm.etb.fillna(False).astype(bool)
    nm["kind"] = nm.kind.fillna("UNKNOWN")
    nm["common"] = nm.kind == "STOCK"
    nm["lev_inv"] = nm.kind.isin(["LEVLONG", "INVERSE"])
    nm["cls3"] = np.where(nm.common, "common", np.where(nm.lev_inv, "lev_inv", np.where(nm.class_known, "fund", "unknown")))
    # ---- this session's anchored moves (every name), CAT moves, restriction facts ----
    ses_rows = [s for s in good[20:]]
    r6c = ["symbol", "c1029", "b_m_e", "b_p_e", "b_lo_pre_e", "m_daylow"] + \
          [f"{a}_{k}_{s}" for a in ("a950", "a950p", "a1030") for k in ("mv", "mdec", "mext", "extpx", "decpx") for s in "ud"]
    rr = pd.concat([R[s][r6c].assign(session=s) for s in ses_rows], ignore_index=True)
    nm = nm.merge(rr, on=["session", "symbol"], how="left", validate="one_to_one")
    del rr
    fcols = ["symbol"] + [f"f{k}_{s}" for k in ("mv", "mdec", "mext", "extpx", "decpx") for s in "ud"]
    cc = pd.concat([W["cat"][s][fcols].assign(session=s) for s in ses_rows], ignore_index=True)
    nm = nm.merge(cc, on=["session", "symbol"], how="left", validate="one_to_one")
    del cc
    nm = nm.rename(columns={"b_m_e": "m_e_1030", "b_p_e": "p_e_1030", "b_lo_pre_e": "lo_pre_e_1030"})
    r16 = {s: pd.read_parquet(os.path.join(out, "r16", f"{s}.parquet")) for s in allses}
    x = pd.concat([r16[s].assign(session=s) for s in ses_rows], ignore_index=True)
    nm = nm.merge(x, on=["session", "symbol"], how="left", validate="one_to_one")
    del x
    nm = nm.sort_values(["gidx", "symbol"]).reset_index(drop=True)
    # ---- reference close, basis break, carry ----
    with np.errstate(all="ignore"):
        nm["dclose_vs_last_bp"] = (nm.dclose / nm.today_close - 1) * 1e4
        early = nm.session < str(SHARED_DAILY)
        nm["basis_break"] = (early & ((nm.dclose / nm.today_close - 1).abs() > 0.03)).fillna(False)
        nm["has_pc"] = np.isfinite(nm.pc) & (nm.pc > 0)
        nm["ref_ok"] = nm.has_pc & ~nm.basis_break
        nm["pd_low_ratio"] = nm.pd_low / nm.pc2
        nm["pd_high_ratio"] = nm.pd_high / nm.pc2
        nm["carry"] = nm.carry.fillna(False).astype(bool) & nm.carry_known.fillna(False).astype(bool)
        nm["carry_known"] = nm.carry_known.fillna(False).astype(bool)
        nm["carry_up"] = (nm.pd_high_ratio >= 1.10).fillna(False)
        L = 0.90 * nm.pc
        nm["line_px"] = L
        nm["open_under"] = (~nm.carry & (nm.o_first <= L)).fillna(False)
        nm["t10"] = nm.tdn_1000.fillna(-1).astype(np.int16)
        nm["tu10"] = nm.tup_1000.fillna(-1).astype(np.int16)
        nm["intraday"] = ~nm.carry & ~nm.open_under & (nm.t10 >= 0)
        nm["retrig"] = nm.carry & (nm.t10 >= 0)
        nm["state"] = np.where(~nm.ref_ok, "no_ref", np.where(nm.carry, "CARRY", np.where(nm.open_under, "OPEN-UNDER",
                               np.where(nm.t10 >= 0, "INTRADAY", "NONE"))))
        nm["amb_band"] = ((nm.day_low <= 1.005 * L) & (nm.day_low >= 0.995 * L)).fillna(False)
        # restricted-from minute: the main line, the band, the -8% / -12% lines (carry at the same line), see rfrom()
        nm["rfrom"] = rfrom(nm.carry, nm.o_first, nm.t10, nm.odn_1000, L)
        for tag, code in (("b995", "b995"), ("b1005", "b1005"), ("0800", "0800"), ("1200", "1200")):
            mult = DN_MULT[code]
            cv = (nm.pd_low_ratio <= mult).fillna(False)
            nm[f"rfrom_{tag}"] = rfrom(cv, nm.o_first, nm[f"tdn_{code}"].fillna(-1).astype(int), nm[f"odn_{code}"],
                                       mult * nm.pc)
        nm["open_over10"] = (nm.o_first >= 1.10 * nm.pc).fillna(False)
        nm["rfrom_up"] = rfrom(nm.carry_up, -nm.o_first, nm.tu10, -nm.oup_1000, -1.10 * nm.pc)   # +10% mirror (no rule exists)
    for c in ("rfrom", "rfrom_b995", "rfrom_b1005", "rfrom_0800", "rfrom_1200", "rfrom_up"):
        nm.loc[~nm.ref_ok, c] = -1
    partial_next = {allses[i + 1]: PARTIAL[s] for i, s in enumerate(allses[:-1]) if s in PARTIAL}
    nm["carry_from_partial"] = nm.session.isin(partial_next)
    nm["r950"] = restricted_at(nm, M950)                       # restricted for a sale at the 09:50 bar open
    nm["r_e"] = restricted_at(nm, nm.m_e.to_numpy()) & (nm.m_e >= 0)            # at the 09:51..09:55 entry bar open
    nm["r_e1030"] = restricted_at(nm, nm.m_e_1030.fillna(-1).to_numpy()) & (nm.m_e_1030 >= 0)
    # ---- the OLD flag (A11): reference = last minute bar of the prior good session, no re-trigger (KH-04 `ssr`) ----
    lr = pd.concat([pd.read_parquet(os.path.join(out, "lowrec", f"{s}.parquet")).assign(session=s) for s in ses_rows],
                   ignore_index=True)
    key = nm[["session", "symbol", "pc", "pc_min", "today_low"]]
    j = lr.merge(key, on=["session", "symbol"], how="inner")
    j = j[j.low <= 0.90 * j.pc_min]
    told = j.groupby(["session", "symbol"], sort=False).m.min().rename("t_old").reset_index()
    nm = nm.merge(told, on=["session", "symbol"], how="left")
    with np.errstate(all="ignore"):
        reach = nm.today_low <= 0.90 * nm.pc_min                 # the old line is reached at some minute today
        unseen = reach & nm.t_old.isna()                         # ... but the record-low table does not hold it
    nm["t_old"] = np.where(unseen, -2, nm.t_old.fillna(-1)).astype(np.int16)    # -2 = reached, minute not recoverable
    sp = nm.ssr_prev.fillna(False).astype(bool)
    nm["rfrom_old"] = np.where(sp, 0, np.where(nm.t_old >= 0, nm.t_old + 1, -1)).astype(np.int16)
    counts["old_flag"] = {"uliq_rows_t_old_unrecoverable": int(((nm.t_old == -2) & nm.in_uliq).sum()),
                          "uliq_rows_ssr_prev_without_class_of_flag": int(nm.ssr_prev.isna().sum())}
    del j, key
    # ---- dated borrow flags (Live tier), the 2026-10-07 snapshot applied backward (labelled), the borrow files ----
    live = sorted(s for s in ses_rows if tier[s] == "live")
    bs, bl = dated_borrow(pan, live)
    nm = nm.merge(bs, on="session", how="left").merge(bl, on=["session", "symbol"], how="left")
    nm["borrow_known"] = nm.b_shortable.notna()
    nm["borrow_ok"] = (nm.b_shortable.fillna(False).astype(bool) & nm.b_etb.fillna(False).astype(bool))
    nm["borrow_snap_date"] = nm.borrow_snap_date.fillna("")
    nm["borrow_stale"] = nm.borrow_stale.fillna(False).astype(bool)
    allr = pd.read_parquet(os.path.join(pan, "borrow_snapshots.parquet"))
    first = allr[allr.snap_date == allr.snap_date.min()]
    assert first.snap_date.iloc[0] == "2026-10-07"
    bw = first.assign(bw_borrow_ok=first.shortable & first.easy_to_borrow)[["symbol", "bw_borrow_ok"]]
    nm = nm.merge(bw, on="symbol", how="left")
    nm["bw_known"] = nm.bw_borrow_ok.notna()
    nm["bw_borrow_ok"] = nm.bw_borrow_ok.fillna(False).astype(bool)          # NOT a dated flag: 2026-10-07 applied backward
    bf = pd.read_parquet(os.path.join(pan, "borrowfile_flags.parquet"))
    b2 = bf.assign(session=bf.day, bf_borrow_ok=(bf.shortable == 1) & (bf.easy_to_borrow == 1))[["session", "symbol", "bf_borrow_ok"]]
    nm = nm.merge(b2, on=["session", "symbol"], how="left")
    nm["bf_known"] = nm.bf_borrow_ok.notna()
    nm["bf_borrow_ok"] = nm.bf_borrow_ok.fillna(False).astype(bool)
    nm["takeable_e"] = ~nm.r_e & nm.borrow_ok & nm.ref_ok                    # TAKEABLE at the 09:51 entry minute (Live tier)
    sc = nm.split.isin(["dev", "holdout"])
    lv = (nm.tier == "live") & sc
    counts["borrow"] = {
        "live_sessions": len(live), "sessions_without_a_snapshot": bs[bs.borrow_snap_date == ""].session.tolist(),
        "stale_sessions": bs[bs.borrow_stale].session.tolist(),
        "uliq_live_rows": int((lv & nm.in_uliq).sum()), "uliq_live_rows_flag_known": int((lv & nm.in_uliq & nm.borrow_known).sum()),
        "uwide_live_rows": int(lv.sum()), "uwide_live_rows_flag_known": int((lv & nm.borrow_known).sum()),
        "two_sources_rows_compared": int((lv & nm.borrow_known & nm.bf_known).sum()),
        "two_sources_rows_agree": int((lv & nm.borrow_known & nm.bf_known & (nm.borrow_ok == nm.bf_borrow_ok)).sum()),
        "borrow_file_sessions_in_panel": int(nm.session[lv & nm.bf_known].nunique())}
    # ---- lists (PREREG 4c) ----
    ul = nm.in_uliq.to_numpy()
    ok_ref = nm.ref_ok.to_numpy()
    with np.errstate(all="ignore"):
        nm["f_mv_d_atr"] = nm.fmv_d / nm.atr14
        nm["a950_mv_d_atr"], nm["a950_mv_u_atr"] = nm.a950_mv_d / nm.atr14, nm.a950_mv_u / nm.atr14
        nm["a1030_mv_d_atr"] = nm.a1030_mv_d / nm.atr14
        nm["daydn"] = (nm.pc - nm.today_low)
        nm["daydn_atr"], nm["daydn_pct"] = nm.daydn / nm.atr14, nm.daydn / nm.pc
    nm["cat_rank"] = rank_in(nm, "f_mv_d_atr", ul)
    nm["w950p_rank"] = rank_in(nm, "a950p_mv_d", np.ones(len(nm), bool))
    nm["daydn_rank"] = rank_in(nm, "daydn_atr", ul & ok_ref)
    nm["daydnp_rank"] = rank_in(nm, "daydn_pct", ul & ok_ref)
    for c in ("dn950_rank", "up950_rank", "dn950p_rank", "up950p_rank", "dn1030_rank", "up1030_rank"):
        nm[c] = nm[c].fillna(0).astype(int)
    LISTS = (("D950", "dn950_rank", "a950", "d", "a950d"), ("CAT", "cat_rank", "f", "d", "fd"),
             ("D950pct", "dn950p_rank", "a950p", "d", "a950pd"), ("W950pct", "w950p_rank", "a950p", "d", "a950pd"),
             ("DAYDN", "daydn_rank", None, "d", None), ("DAYDNpct", "daydnp_rank", None, "d", None),
             ("U950", "up950_rank", "a950", "u", "a950u"), ("D1030", "dn1030_rank", "a1030", "d", "a1030d"))
    keep = ["split", "session", "tier", "gidx", "symbol", "in_uliq", "kind", "cls3", "common", "lev_inv",
            "class_known", "etb", "atr14", "adv20", "pc", "pc_min", "ref_ok", "basis_break", "carry", "carry_known",
            "carry_from_partial", "open_under", "intraday", "retrig", "state", "amb_band", "t10", "odn_1000",
            "o_aft10", "o_aft10_any", "m_aft10_any", "lo_aft10", "rfrom", "rfrom_b995", "rfrom_b1005", "rfrom_0800",
            "rfrom_1200", "rfrom_old", "t_old", "rfrom_up", "tu10", "carry_up", "open_over10", "o_first", "m_first",
            "today_low", "today_high", "c950", "f_lo950w", "r950", "borrow_known", "borrow_ok", "borrow_snap_date",
            "borrow_stale", "bw_known", "bw_borrow_ok", "bf_known", "bf_borrow_ok", "rdn950_rk", "dn950_rank"]
    parts = []
    for name, rk, pfx, s, eo in LISTS:
        m = nm[rk].between(1, 25).to_numpy() & sc.to_numpy()
        g = nm.loc[m, keep].copy()
        g.insert(3, "list", name)
        g.insert(4, "rank", nm.loc[m, rk].to_numpy())
        if pfx is None:                                       # whole-day fall: prior close -> session low
            g["t0"], g["t1"] = -1, nm.loc[m, "m_daylow"].to_numpy()
            g["dec_px"], g["ext_px"] = g.pc.to_numpy(), g.today_low.to_numpy()
            g["eo"] = np.nan
        else:
            for a, b in (("t0", "mdec"), ("t1", "mext"), ("dec_px", "decpx"), ("ext_px", "extpx")):
                g[a] = nm.loc[m, f"{pfx}{'' if pfx == 'f' else '_'}{b}_{s}"].to_numpy()
            g["eo"] = nm.loc[m, f"eo_{eo}"].to_numpy()
        sgn = -1.0 if s == "u" else 1.0
        with np.errstate(all="ignore"):
            g["S"] = sgn * (g.dec_px - g.ext_px) / g.atr14
            g["S_pct"] = sgn * (g.dec_px - g.ext_px) / g.dec_px
        t0 = g.t0.to_numpy()
        if pfx is None:
            g["blocked"] = False                              # BLK is not defined for the whole-day lists
        elif s == "d":
            g["blocked"] = restricted_at(g, t0)
            for v in ("b995", "b1005", "0800", "1200", "old"):
                g[f"blocked_{v}"] = restricted_at(g, t0, f"rfrom_{v}")
        else:
            g["blocked"] = restricted_at(g, t0, "rfrom_up")   # the +10% mirror state at the ideal entry (no rule there)
        parts.append(g)
    li = pd.concat(parts, ignore_index=True)
    li["window_end"] = np.where(li.t0 >= 0, np.minimum(li.t0 + 89, M_CAP), NMIN - 1)
    dn = ~li.list.eq("U950")
    t10 = li.t10.to_numpy()
    with np.errstate(all="ignore"):
        st_ = li.carry | li.open_under
        # the size lying after the trip (PREREG 4c): S if BLOCKED; else, for a trip at T with t0 <= T < t1,
        # max(0, min(decision price, open of the bar at T + 1) - the lowest low from T + 1 to the window end) / atr14
        trip_in = dn & ~li.blocked & (t10 >= li.t0) & (t10 < li.t1) & (t10 >= 0) & ~li.list.str.startswith("DAYDN")
        part = np.maximum(0.0, np.minimum(li.dec_px, li.o_aft10) - li.ext_px) / li.atr14
        part_any = np.maximum(0.0, np.minimum(li.dec_px, li.o_aft10_any) - li.ext_px) / li.atr14
        li["trip_in_move"] = trip_in
        li["S_after"] = np.where(li.blocked, li.S, np.where(trip_in, part, 0.0))
        li["S_after_any"] = np.where(li.blocked, li.S, np.where(trip_in, part_any, 0.0))
        # whole-day lists: S if CARRY or OPEN-UNDER, else the part of the fall below the open of the bar at T + 1
        dd = li.list.str.startswith("DAYDN").to_numpy()
        stn = st_.to_numpy()
        has = t10 >= 0
        lit = np.where(has, np.maximum(0.0, np.minimum(li.pc, li.o_aft10) - li.today_low) / li.atr14, 0.0)
        lit_any = np.where(has, np.maximum(0.0, np.minimum(li.pc, li.o_aft10_any) - li.today_low) / li.atr14, 0.0)
        fwd = np.where(has, np.maximum(0.0, np.minimum(li.pc, li.o_aft10_any) - li.lo_aft10) / li.atr14, 0.0)
        S_ = li.S.to_numpy()
        li["S_after"] = np.where(dd, np.where(stn, S_, lit), li.S_after)
        li["S_after_any"] = np.where(dd, np.where(stn, S_, lit_any), li.S_after_any)
        # whole-day lists only: the fall still AHEAD of the bar at T + 1 (first bar after T -> the lowest later low)
        li["S_after_fwd"] = np.where(dd, np.where(stn, S_, np.nan_to_num(fwd)), np.nan)
        li.loc[~dn, ["S_after", "S_after_any"]] = np.nan
        li["S_after_missing_open"] = (trip_in | (dd & ~stn & has)) & ~np.isfinite(li.o_aft10)   # no bar starts at T + 1
    li["takeable"] = ~li.blocked & li.borrow_ok & li.ref_ok
    # ---- crossing events of U-wide names (lane B) ----
    ekeys = ["session", "symbol", "split", "tier", "gidx", "in_uliq", "in_uwide", "pc", "atr14", "adv20", "ref_ok",
             "kind", "cls3", "common", "class_known", "carry", "carry_known", "carry_up", "open_under", "open_over10",
             "state", "t10", "tu10", "m_first", "o_first", "rfrom", "pd_low_ratio", "pd_high_ratio"]
    cx = pd.concat([pd.read_parquet(os.path.join(out, "cross", f"{s}.parquet")).assign(session=s) for s in ses_rows],
                   ignore_index=True)
    ev = cx.merge(nm.loc[sc, ekeys], on=["session", "symbol"], how="inner")
    del cx
    ev["in_wide_only"] = ev.in_uwide & ~ev.in_uliq
    pct = ev.line.astype(int) / 10000.0
    with np.errstate(all="ignore"):
        ev["fall_atr"] = pct * ev.pc / ev.atr14                                # the line's distance in atr14 units
        ev["line_px"] = np.where(ev.side == "dn", 1 - pct, 1 + pct) * ev.pc
        ev["open_cross"] = (ev.m == ev.m_first) & np.where(ev.side == "dn", ev.o_bar <= ev.line_px, ev.o_bar >= ev.line_px)
        ev["possible_halt"] = ev.nb5 == 0
    ev = ev.sort_values(["gidx", "symbol", "side", "line"]).reset_index(drop=True)
    pr = pd.concat([match_pairs(ev, "main", "dn", "1000", CTL_DN, "in_uliq"),
                    match_pairs(ev, "placebo", "dn", "0700", CTL_PLACEBO, "in_uliq"),
                    match_pairs(ev, "mirror", "up", "1000", CTL_UP, "in_uliq"),
                    match_pairs(ev, "wide", "dn", "1000", CTL_DN, "in_wide_only")], ignore_index=True)
    pr["split"], pr["tier"] = pr.session.map(blk), pr.session.map(tier)
    px = pr.drop_duplicates(["kind", "session", "x_symbol"])
    counts["pairs"] = {f"{k}_{sp}": {"x_events": int(len(g)), "x_without_control": int((g.ctl_rank == 0).sum()),
                                     "sessions_with_x": int(g.session.nunique())}
                       for (k, sp), g in px.groupby(["kind", "split"])}
    hx = px[(px.kind == "main") & (px.split == "holdout") & (px.ctl_rank > 0)]
    counts["pairs"]["main_holdout_with_control_by_tier"] = {k: int(v) for k, v in hx.tier.value_counts().items()}
    # ---- B2 / B14 group sizes (coverage only): sessions with >= 2 names in each group ----
    g2 = nm[sc & nm.in_uliq & nm.ref_ok]
    a = g2[g2.carry].groupby("session").size()
    b = g2[~g2.carry & (g2.pd_low_ratio > 0.90) & (g2.pd_low_ratio <= 0.93)].groupby("session").size()
    both = pd.concat([a.rename("a"), b.rename("b")], axis=1).fillna(0)
    both["split"] = both.index.map(blk)
    counts["b2_sessions_with_2_in_each_group"] = {k: int(((g.a >= 2) & (g.b >= 2)).sum()) for k, g in both.groupby("split")}
    a3 = g2[g2.tier == "live"].groupby("session").carry.sum()
    counts["a3_live_sessions_with_3_carried_uliq_names"] = int((a3 >= 3).sum())
    # ---- the stored Live catalogue (P-live) and the overlap check (names only) ----
    mv = load_stored_catalogue()
    mv = mv[mv.side != "long"]
    xx = pd.concat([r16[s].assign(session=s) for s in sorted(set(mv.session)) if s in r16], ignore_index=True)
    xc = ["session", "symbol", "pc", "pc2", "pd_low", "carry", "carry_known", "o_first", "m_first", "tdn_1000",
          "odn_1000", "o_aft10", "o_aft10_any", "lo_aft10", "day_low", "dclose", "c_last"]
    pl = mv.merge(xx[xc], on=["session", "symbol"], how="left", indicator="in_pack")
    pl["in_pack"] = pl.in_pack == "both"
    pl["good_session"] = pl.session.isin(good)
    pl["carry"] = pl.carry.fillna(False).astype(bool) & pl.carry_known.fillna(False).astype(bool)
    with np.errstate(all="ignore"):
        pl["open_under"] = (~pl.carry & (pl.o_first <= 0.90 * pl.pc)).fillna(False)
        pl["t10"] = pl.tdn_1000.fillna(-1).astype(int)
        pl["rfrom"] = rfrom(pl.carry, pl.o_first, pl.t10, pl.odn_1000, 0.90 * pl.pc)
    pl.loc[~np.isfinite(pl.pc), "rfrom"] = -1
    pl["blocked"] = restricted_at(pl, pl.t0.to_numpy())
    pl["before_0950"] = pl.t0 < M950
    pl = pl.merge(nm[["session", "symbol", "in_uliq", "in_uwide", "atr14", "kind", "common", "dn950_rank", "cat_rank",
                      "borrow_known", "borrow_ok", "borrow_snap_date"]], on=["session", "symbol"], how="left")
    pl["split"], pl["tier"] = pl.session.map(blk), pl.session.map(tier)
    ov = {}
    for sname, g in list(pl.groupby("set")) + [("all + lite-1m", pl[pl["set"].isin(["all", "lite-1m"])])]:
        g = g[g.good_session]
        late = g[~g.before_0950]
        ov[sname] = {"sessions": int(g.session.nunique()), "stored_down_rows": int(len(g)),
                     "decided_before_0950": int(g.before_0950.sum()), "decided_at_or_after_0950": int(len(late)),
                     "of_them_in_uliq": int(late.in_uliq.fillna(False).astype(bool).sum()),
                     "of_them_in_D950": int(late.dn950_rank.between(1, 25).sum()),
                     "share_in_D950": round(float(late.dn950_rank.between(1, 25).mean()), 4) if len(late) else None,
                     "rows_without_reference_close": int((~np.isfinite(g.pc)).sum())}
    counts["stored_catalogue_overlap"] = ov
    fix_bools(pl).to_parquet(os.path.join(pan, "holdout_outcomes_plive.parquet"), index=False, compression="zstd")
    assert (pl.split.dropna() == "holdout").all()
    counts["files"]["plive"] = {"holdout_rows": int(len(pl)), "sessions": int(pl.session.nunique()), "columns": int(pl.shape[1])}
    # ---- A15 validity table: PRIOR session's short / short-exempt volume against the proxy on that session ----
    a15 = bf[bf.finra_status == "ok"][["day", "finra_date", "symbol", "short_volume", "short_exempt_volume",
                                       "total_volume", "in_universe", "late"]].rename(columns={"finra_date": "session"})
    a15 = a15[a15.session.isin(r16)]
    xx = pd.concat([r16[s].assign(session=s) for s in sorted(set(a15.session))], ignore_index=True)
    a15 = a15.merge(xx[["session", "symbol", "pc", "carry", "carry_known", "o_first", "tdn_1000", "day_low", "adv_day",
                        "pre_ok"]], on=["session", "symbol"], how="left", indicator="in_pack")
    a15["in_pack"] = a15.in_pack == "both"
    with np.errstate(all="ignore"):
        a15["proxy_restricted"] = (a15.carry.fillna(False).astype(bool) & a15.carry_known.fillna(False).astype(bool)) | \
                                  (a15.tdn_1000.fillna(-1) >= 0)
    a15["good_session"] = a15.session.isin(good)
    a15 = a15.merge(nm[["session", "symbol", "in_uliq", "in_uwide"]], on=["session", "symbol"], how="left")
    fix_bools(a15).to_parquet(os.path.join(pan, "holdout_outcomes_a15_shortvol.parquet"), index=False, compression="zstd")
    counts["a15"] = {"borrow_files_with_finra_ok": int(a15.day.nunique()), "finra_sessions_in_packs": int(a15.session.nunique()),
                     "finra_sessions_good": int(a15.session[a15.good_session].nunique()),
                     "rows": int(len(a15)), "rows_in_pack": int(a15.in_pack.sum())}
    counts["files"]["a15_shortvol"] = {"holdout_rows": int(len(a15)), "columns": int(a15.shape[1])}
    # ---- coverage counts (no outcome) ----
    s_ul = nm[sc & nm.in_uliq]
    per = s_ul.groupby("session")
    ss = st.copy()
    ss["prev_pack_partial"] = ss.session.map(partial_next).fillna("")
    for c in ("daily_pack", "daily_prev_date", "daily_prev2_date", "daily_has_session_row", "daily_fetched_at",
              "n_with_pc", "n_pre_ok", "n_paths"):
        ss[c] = ss.session.map({s: metas[s].get(c) for s in allses})
    pos = {s: i for i, s in enumerate(allses)}
    ss["prev_date_is_prev_pack"] = [bool(pos[s] > 0 and allses[pos[s] - 1] == metas[s]["daily_prev_date"]) for s in ss.session]
    spy = fl[fl.symbol == "SPY"].set_index("session")
    r950 = (spy.c950 / spy.o930 - 1).reindex(ss.session)
    ss["spy_ret_950"] = r950.to_numpy()
    ss["S950"] = np.where(r950.isna().to_numpy(), "", np.where(r950 > B6.S950_THR, "up", np.where(r950 < -B6.S950_THR, "down", "flat")))
    ss = ss.merge(bs, on="session", how="left")
    ss["n_uliq"] = ss.session.map(per.size()).fillna(0).astype(int)
    ss["n_uwide"] = ss.session.map(nm[sc].groupby("session").size()).fillna(0).astype(int)
    ss["n_uliq_ref_ok"] = ss.session.map(per.ref_ok.sum()).fillna(0).astype(int)
    ss["n_uliq_carry"] = ss.session.map(per.carry.sum()).fillna(0).astype(int)
    ss["n_uliq_trip_today"] = ss.session.map(s_ul[s_ul.t10 >= 0].groupby("session").size()).fillna(0).astype(int)
    ss["n_pack_trip_today"] = [int((r16[s].tdn_1000 >= 0).sum()) for s in ss.session]
    ss["n_pack_carry"] = [int((r16[s].carry.fillna(False).astype(bool) & r16[s].carry_known).sum()) for s in ss.session]
    d950 = li[li.list == "D950"].groupby("session").size()
    ss["n_d950_rows"] = ss.session.map(d950).fillna(0).astype(int)
    ss.to_csv(os.path.join(pan, "sessions.csv"), index=False)
    scs = ss[ss.scored]
    counts["sessions"] = {"packs": int(len(ss)), "good": int(ss.good.sum()),
                          "by_block_good": {k: int(v) for k, v in ss[ss.good].block.value_counts().items()},
                          "holdout_by_tier": {k: int(v) for k, v in scs[scs.block == "holdout"].tier.value_counts().items()},
                          "S950_by_block_tier": {f"{b}_{t}": g.S950.value_counts().to_dict() for (b, t), g in scs.groupby(["block", "tier"])},
                          "scored_sessions_without_25_D950_rows": int((scs.n_d950_rows != 25).sum()),
                          "min_footer_utc": str(pd.to_datetime(ss.footer_min_utc).min()),
                          "prev_date_not_the_prev_pack": ss[~ss.prev_date_is_prev_pack].session.tolist()[:20]}
    by = lambda m: {f"{a_}_{b_}": int(v) for (a_, b_), v in nm[m].groupby(["split", "tier"]).size().items()}  # noqa: E731
    counts["rows"] = {"uwide": by(sc), "uliq": by(sc & nm.in_uliq), "uliq_ref_ok": by(sc & nm.in_uliq & nm.ref_ok),
                      "uliq_no_pc": by(sc & nm.in_uliq & ~nm.has_pc), "uliq_basis_break": by(sc & nm.in_uliq & nm.basis_break),
                      "uwide_ref_ok": by(sc & nm.ref_ok), "uliq_carry": by(sc & nm.in_uliq & nm.carry),
                      "uliq_carry_unknown": by(sc & nm.in_uliq & nm.ref_ok & ~nm.carry_known),
                      "uliq_open_under": by(sc & nm.in_uliq & nm.open_under & nm.ref_ok),
                      "uliq_intraday_trip": by(sc & nm.in_uliq & nm.intraday & nm.ref_ok),
                      "uliq_retrigger": by(sc & nm.in_uliq & nm.retrig & nm.ref_ok),
                      "uliq_trip_0950_to_1500_not_carry_not_open_under": by(sc & nm.in_uliq & nm.intraday & nm.ref_ok & (nm.t10 >= 20) & (nm.t10 <= 330)),
                      "uliq_ambiguous_band": by(sc & nm.in_uliq & nm.amb_band & nm.ref_ok),
                      "uliq_class_unknown": by(sc & nm.in_uliq & ~nm.class_known), "uwide_class_unknown": by(sc & ~nm.class_known),
                      "uliq_common": by(sc & nm.in_uliq & nm.common),
                      "uliq_dclose_vs_last_bar_over_25bp": by(sc & nm.in_uliq & (nm.dclose_vs_last_bp.abs() > 25)),
                      "uwide_not_pre_ok": by(sc & ~nm.pre_ok.fillna(False).astype(bool)),
                      "uliq_no_entry_bar": by(sc & nm.in_uliq & (nm.m_e < 0))}
    sl = s_ul
    counts["ref_close_coverage_uliq"] = round(float(sl.ref_ok.mean()), 5)
    counts["entry_minute_min_uliq"] = int(sl.m_e[sl.m_e >= 0].min())
    counts["list_rows"] = {f"{k[0]}_{k[1]}": int(v) for k, v in li.groupby(["list", "split"]).size().items()}
    counts["list_rows_without_reference_close"] = {f"{a_}_{b_}_{c_}": int(v) for (a_, b_, c_), v in
                                                   li[~li.ref_ok].groupby(["list", "split", "tier"]).size().items()}
    counts["list_rows_trip_in_move_without_bar_at_T_plus_1"] = {f"{a_}_{b_}": int(v) for (a_, b_), v in
                                                               li[li.S_after_missing_open].groupby(["list", "split"]).size().items()}
    counts["list_t0_min"] = {k: int(v) for k, v in li[li.t0 >= 0].groupby("list").t0.min().items()}
    counts["lane_c"] = {f"{sp}_{ti}": {"top50_rdn950_rows": int(len(g)),
                                       "no_entry_bar": int((g.m_e < 0).sum()), "no_valid_trade": int((~g.ts_valid.fillna(False).astype(bool)).sum()),
                                       "sessions": int(g.session.nunique())}
                        for (sp, ti), g in sl[(sl.rdn950_rk >= 0) & (sl.rdn950_rk < 50)].groupby(["split", "tier"])}
    # ---- carry: the session's own daily pack against the previous session's own minute pack ----
    agree = []
    for i, s in enumerate(allses):
        if i == 0 or metas[s]["daily_prev_date"] != allses[i - 1]:
            continue
        a_, b_ = r16[s], r16[allses[i - 1]]
        with np.errstate(all="ignore"):
            pm = b_.assign(prev_trip=(b_.day_low <= 0.90 * b_.pc) & np.isfinite(b_.pc))[["symbol", "prev_trip", "pc"]].rename(columns={"pc": "pc_prev"})
        m_ = a_[a_.carry_known][["symbol", "carry"]].merge(pm[np.isfinite(pm.pc_prev)], on="symbol")
        agree.append({"session": s, "n": len(m_), "agree": int((m_.carry.astype(bool) == m_.prev_trip).sum()),
                      "daily_only": int((m_.carry.astype(bool) & ~m_.prev_trip).sum()),
                      "minute_only": int((~m_.carry.astype(bool) & m_.prev_trip).sum()), "prev_partial": allses[i - 1] in PARTIAL,
                      "block": blk[s]})
    ag = pd.DataFrame(agree)
    ag.to_csv(os.path.join(pan, "carry_agreement.csv"), index=False)
    full = ag[~ag.prev_partial]
    counts["carry_agreement"] = {"sessions": int(len(ag)), "name_sessions": int(ag.n.sum()), "agree": int(ag.agree.sum()),
                                 "share": round(float(ag.agree.sum() / ag.n.sum()), 6),
                                 "daily_only": int(full.daily_only.sum()), "minute_only": int(full.minute_only.sum()),
                                 "after_partial_packs": ag[ag.prev_partial][["session", "n", "agree", "daily_only", "minute_only"]].to_dict("records")}
    # ---- cross-pack price basis: this pack's pc against the previous pack's own daily close (1.5x screen) ----
    jumps = []
    for i, s in enumerate(allses):
        if i == 0 or metas[s]["daily_prev_date"] != allses[i - 1]:
            continue
        a_ = r16[s][["symbol", "pc", "pre_ok"]].merge(r16[allses[i - 1]][["symbol", "dclose", "c_last"]], on="symbol")
        with np.errstate(all="ignore"):
            r1 = np.log(a_.pc / a_.dclose).abs()
            r2 = np.log(a_.pc / a_.c_last).abs()
        jumps.append({"session": s, "n": int(np.isfinite(r1).sum()), "vs_prev_pack_daily_close_ge_1p5x": int((r1 >= B4.LN_BREAK).sum()),
                      "vs_prev_pack_daily_close_gt_3pct": int((r1 > 0.03).sum()), "vs_prev_pack_daily_close_gt_25bp": int((r1 > 0.0025).sum()),
                      "vs_prev_pack_last_bar_ge_1p5x": int((r2 >= B4.LN_BREAK).sum()), "vs_prev_pack_last_bar_gt_25bp": int((r2 > 0.0025).sum()),
                      "names_ge_1p5x": ",".join(a_.symbol[r1 >= B4.LN_BREAK].astype(str).head(12))})
    jp = pd.DataFrame(jumps)
    jp.to_csv(os.path.join(pan, "basis_jumps.csv"), index=False)
    counts["basis"] = {"sessions": int(len(jp)), "name_sessions": int(jp.n.sum()),
                       "pc_vs_prev_pack_daily_close_ge_1p5x": int(jp.vs_prev_pack_daily_close_ge_1p5x.sum()),
                       "pc_vs_prev_pack_daily_close_gt_3pct": int(jp.vs_prev_pack_daily_close_gt_3pct.sum()),
                       "pc_vs_prev_pack_daily_close_gt_25bp": int(jp.vs_prev_pack_daily_close_gt_25bp.sum()),
                       "pc_vs_prev_pack_last_bar_gt_25bp": int(jp.vs_prev_pack_last_bar_gt_25bp.sum()),
                       "seam_2026-10-06": jp[jp.session == "2026-10-06"].to_dict("records"),
                       "shared_pack_sessions_before_2025-05-20": int((jp.session < str(SHARED_DAILY)).sum()),
                       "shared_pack_ge_1p5x": int(jp[jp.session < str(SHARED_DAILY)].vs_prev_pack_daily_close_ge_1p5x.sum())}
    # ---- write the panel ----
    nm["pre_ok"] = nm.pre_ok.fillna(False).astype(bool)
    drop = ["n_prior_day", "adv_day", "brk", "has_pc"]
    nm = nm.drop(columns=[c for c in drop if c in nm.columns])
    assert all(c in nm.columns for c in KEYS_COLS), [c for c in KEYS_COLS if c not in nm.columns]
    nm = fix_bools(nm)
    nm[KEYS_COLS].to_parquet(os.path.join(pan, "names_keys.parquet"), index=False, compression="zstd")
    counts["files"]["names_keys"] = {"rows": int(len(nm)), "columns": len(KEYS_COLS),
                                     "by_split": {k: int(v) for k, v in nm.split.value_counts().items()}}
    write_pair(pan, "names", nm, counts)
    write_pair(pan, "lists", li, counts)
    write_pair(pan, "events", ev, counts)
    write_pair(pan, "pairs", pr, counts)
    lr["split"] = lr.session.map(blk)
    lr = lr.merge(nm[["session", "symbol"]], on=["session", "symbol"], how="inner")
    write_pair(pan, "lowrec", lr, counts)
    del lr
    counts["columns"] = {"names": list(nm.columns), "lists": list(li.columns), "events": list(ev.columns),
                         "pairs": list(pr.columns), "plive": list(pl.columns), "a15_shortvol": list(a15.columns),
                         "names_keys": KEYS_COLS}
    json.dump(counts, open(os.path.join(pan, "build_counts.json"), "w"), indent=1, default=str)
    log("assemble: done " + json.dumps({k: counts[k] for k in ("sessions", "ref_close_coverage_uliq", "carry_agreement")}, default=str)[:1500])


def paths_stage(out: str) -> None:
    """Minute paths of U-wide names (float32 lists of 390 minutes from 09:30; NaN = no bar): paths_dev.parquet and
    holdout_outcomes_paths.parquet.  Run after assemble; the per-session npz files are deleted once both exist."""
    import shutil
    pan = os.path.join(out, "panel")
    cj = os.path.join(pan, "build_counts.json")
    counts = json.load(open(cj))
    have_npz = os.path.isdir(os.path.join(out, "paths")) and len(os.listdir(os.path.join(out, "paths"))) >= 457
    for sp, src, fn in (("dev", "names_dev.parquet", "paths_dev.parquet"),
                        ("holdout", "holdout_outcomes_names.parquet", "holdout_outcomes_paths.parquet")):
        if not have_npz:                                      # already built and the npz files deleted: count only
            p = pd.read_parquet(os.path.join(pan, fn), columns=["session"])
            counts["files"].setdefault("paths", {})[f"{sp}_rows"] = int(len(p))
            counts["files"]["paths"][f"{sp}_sessions"] = int(p.session.nunique())
            continue
        k = pd.read_parquet(os.path.join(pan, src), columns=["session", "symbol"])
        rows = []
        for s, g in k.groupby("session", sort=True):
            z = np.load(os.path.join(out, "paths", f"{s}.npz"))
            sy = z["syms"].astype(str)
            m = np.isin(sy, g.symbol.to_numpy().astype(str))
            rows.append(pd.DataFrame({"session": s, "symbol": sy[m], "O": list(z["O"][m]), "H": list(z["H"][m]),
                                      "L": list(z["L"][m]), "C": list(z["C"][m])}))
        p = pd.concat(rows, ignore_index=True)
        p["split"] = sp
        p.to_parquet(os.path.join(pan, fn), index=False, compression="zstd")
        counts["files"].setdefault("paths", {})[f"{sp}_rows"] = int(len(p))
        counts["files"]["paths"][f"{sp}_sessions"] = int(p.session.nunique())
        log(f"paths {sp}: {len(p)} name-sessions")
        del p, rows
    json.dump(counts, open(cj, "w"), indent=1, default=str)
    if have_npz:
        shutil.rmtree(os.path.join(out, "paths"), ignore_errors=True)


def prune(out: str) -> None:
    """Disk: drop the reduce intermediates the panel already holds (kept: daily, catraw, r06, r16, spy, meta, and
    win/ trimmed to U-liq names, which the check script and a re-assemble need)."""
    import shutil
    el = pd.read_parquet(os.path.join(out, "panel", "names_dev.parquet"), columns=["session", "symbol", "in_uliq"])
    eh = pd.read_parquet(os.path.join(out, "panel", "holdout_outcomes_names.parquet"), columns=["session", "symbol", "in_uliq"])
    el = pd.concat([el, eh])
    by = {s: set(g.symbol.astype(str)) for s, g in el[el.in_uliq].groupby("session")}
    for f in sorted(os.listdir(os.path.join(out, "win"))):
        p = os.path.join(out, "win", f)
        s = f[:10]
        if s not in by:
            continue                                          # warm-up 2 / purge sessions: a re-assemble needs them
        z = np.load(p)
        keep = np.isin(z["syms"].astype(str), sorted(by[s]))
        if keep.all():
            continue
        tmp = p + ".tmp.npz"
        np.savez_compressed(tmp, syms=z["syms"][keep], O=z["O"][keep], H=z["H"][keep], L=z["L"][keep])
        os.replace(tmp, p)
    for sub in ("raw",):
        shutil.rmtree(os.path.join(out, sub), ignore_errors=True)
    log("prune: done")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["reduce", "borrow", "assemble", "paths", "prune"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--gitdata", default="")
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--month", default="")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "meta"), exist_ok=True)
    if a.stage == "reduce":
        assets = K3.list_assets(a.out)
        assets = {t: v for t, v in assets.items() if not t.startswith("bars2y-2024")}
        days = K3.pack_days(assets)
        if a.month:
            days = [d for d in days if f"{d:%Y-%m}" == a.month]
        i, n = map(int, a.shard.split("/"))
        days = [d for k, d in enumerate(days) if k % n == i]
        log(f"reduce: {len(days)} sessions (shard {a.shard} {a.month})")
        for d in days:
            reduce_session(d, a.out, assets, a.force)
        log("reduce: shard finished")
    elif a.stage == "borrow":
        borrow_stage(a.out, a.gitdata or os.path.join(a.out, "gitdata"))
    elif a.stage == "assemble":
        assemble(a.out)
    elif a.stage == "paths":
        paths_stage(a.out)
    else:
        prune(a.out)


if __name__ == "__main__":
    main()
