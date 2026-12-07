"""SWARM_1207 shared harness: point-in-time panels, forward outcomes and ONE evaluation standard for every lane.
Educational only - not financial advice. Research only: no orders, no live code paths.

Windows (mine on T3, confirm on T2, check on X):
  T3 = 2021-01-04..2022-12-30   (bench_cache t3, ~465 names)
  T2 = 2023-01-03..2024-09-13   (bench_cache t2, ~472 names)
  X  = 2024-09-16..2026-12-03   (wbt cache_hist, ~1,180 names) MINUS the locked block 2024-11-01..2025-02-28,
       which is filtered out BEFORE every load (pyarrow filter) and asserted absent afterwards.

Quick use (cwd anywhere; the module puts the repo root on sys.path):
    import sys; sys.path.insert(0, "<repo>/research/swarm_1207/harness"); import swarmlib as S
    snap = S.load_snap("T3", tods=[1000])                       # intraday panel (one row per symbol/date/tod)
    ev = snap[(snap.gap_pct <= -0.02) & (snap.r_open_atr > 0.3)]  # trigger known at t
    rec = S.evaluate_all(lambda w, P: P[(P.gap_pct <= -0.02) & (P.r_open_atr > 0.3)], lane="demo",
                         pattern_id="gapdown_reclaim", side=+1, horizon="rod", outcome="dir", tods=[1000],
                         n_tried=40, mechanism="...")
    S.write_result(rec)                                           # -> research/swarm_1207/<lane>/library.jsonl
Panels are built once by `python swarmlib.py build [T3 T2 X] [workers]`.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

BC = Path(os.environ.get("SWARM_BENCH", "/tmp/claude-0/s/804116598332/scratchpad/bench_cache"))
WBT1 = Path(os.environ.get("SWARM_WBT1", "/tmp/claude-0/s/804116598332/scratchpad/wbt/root/data/cache_hist/1Min"))
SCR = Path(os.environ.get("SWARM_SCRATCH", "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/swarm"))
PANEL = Path(os.environ.get("SWARM_PANEL", str(SCR / "panel")))
LOCK0, LOCK1 = "2024-11-01", "2025-02-28"
WINDOWS = {
    "T3": dict(cache=BC / "t3/cache/1Min", lo="2021-01-04", hi="2022-12-30"),
    "T2": dict(cache=BC / "t2/cache/1Min", lo="2023-01-03", hi="2024-09-13"),
    "X": dict(cache=WBT1, lo="2024-09-16", hi="2026-12-03"),
}
DEC_TODS = [1000, 1030, 1100, 1200, 1300, 1400, 1500]   # decision times (HHMM): bars that START before t are known
DAILY_TOD = 1600                                       # daily-panel decision = the close of the day
HORIZONS = ["rod", "60", "d1", "d2", "d3"]             # rod = t -> 15:55 ; 60 = next 60 min ; dK = close K days later
ETF3 = {"SPY", "QQQ", "IWM"}


# ----------------------------------------------------------------------------------------------- locked block
def no_locked(dates) -> None:
    d = pd.Series(np.asarray(dates).astype(str)).str[:10]
    bad = ((d >= LOCK0) & (d <= LOCK1)).sum()
    assert bad == 0, f"locked block rows present: {bad}"


def window_of(dates) -> np.ndarray:
    d = pd.Series(np.asarray(dates).astype(str)).str[:10]
    out = np.select([(d >= "2021-01-04") & (d <= "2022-12-30"), (d >= "2023-01-03") & (d <= "2024-09-13"),
                     (d >= "2024-09-16") & (d <= "2026-12-03") & ~((d >= LOCK0) & (d <= LOCK1))],
                    ["T3", "T2", "X"], "OUT")
    return out


def x_sub(dates) -> np.ndarray:
    """sub-label inside X: X_FIT 2024-09-16..2025-09-30, X_CHECK 2025-10-01..2026-10-08, X_LIVE 2026-10-09..12-03."""
    d = pd.Series(np.asarray(dates).astype(str)).str[:10]
    return np.select([d <= "2025-09-30", d <= "2026-10-08"], ["X_FIT", "X_CHECK"], "X_LIVE")


# ----------------------------------------------------------------------------------------------- raw loading
def load_1min(sym: str, win: str) -> pd.DataFrame:
    """RTH 1-minute bars (index tz America/New_York, bar START time) incl. warm-up before the window; the locked
    block is excluded inside the parquet read (never materialised)."""
    import pyarrow.dataset as pads
    p = Path(WINDOWS[win]["cache"]) / f"{sym}.parquet"
    if not p.exists():
        return pd.DataFrame()
    fld = pads.field("__index_level_0__")
    L0 = pd.Timestamp(LOCK0, tz="America/New_York")
    L1 = pd.Timestamp("2025-03-01", tz="America/New_York")
    hi = pd.Timestamp(WINDOWS[win]["hi"] + " 23:59", tz="America/New_York")
    t = pads.dataset(str(p), format="parquet").to_table(filter=((fld < L0) | (fld >= L1)) & (fld < hi)).to_pandas()
    if "__index_level_0__" in t.columns:
        t = t.set_index("__index_level_0__")
    if not len(t):
        return t
    t.index = pd.DatetimeIndex(t.index).tz_convert("America/New_York")
    hm = t.index.hour * 100 + t.index.minute
    t = t[(hm >= 930) & (hm <= 1559)]
    no_locked(t.index.strftime("%Y-%m-%d"))
    return t


def grid(b: pd.DataFrame):
    """(dates, O, H, L, C, V, Cf, lastbar) with arrays shaped (days, 390); Cf = close forward-filled along the day."""
    d = b.index.strftime("%Y-%m-%d").to_numpy()
    m = ((b.index.hour * 60 + b.index.minute) - 570).to_numpy()
    dates, di = np.unique(d, return_inverse=True)
    D = len(dates)
    arr = {}
    for c in ("open", "high", "low", "close", "volume"):
        a = np.full((D, 390), np.nan)
        a[di, m] = b[c].to_numpy(float)
        arr[c] = a
    Cf = pd.DataFrame(arr["close"]).ffill(axis=1).to_numpy()
    has = ~np.isnan(arr["close"])
    lastbar = np.where(has.any(1), 389 - np.argmax(has[:, ::-1], axis=1), -1)
    return dates, arr["open"], arr["high"], arr["low"], arr["close"], arr["volume"], Cf, lastbar


def _seg(dates) -> np.ndarray:
    """segment id: a new segment after any calendar gap > 7 days (the locked block, data holes): rolling stats and
    forward outcomes never cross a segment."""
    dt = pd.to_datetime(pd.Series(dates))
    return (dt.diff().dt.days.fillna(0) > 7).cumsum().to_numpy()


def _first_valid(a):
    ok = ~np.isnan(a)
    idx = np.argmax(ok, axis=1)
    v = a[np.arange(len(a)), idx]
    return np.where(ok.any(1), v, np.nan)


def _f32(df):
    for c in df.columns:
        if df[c].dtype == np.float64:
            df[c] = df[c].astype(np.float32)
    return df


def build_symbol(args):
    sym, win = args
    try:
        b = load_1min(sym, win)
    except Exception as e:  # noqa: BLE001
        return sym, None, None, f"load {e}"
    if len(b) < 2000:
        return sym, None, None, "short"
    dates, O, H, L, C, V, Cf, lastbar = grid(b)
    D = len(dates)
    seg = _seg(dates)
    o = _first_valid(O); h = np.nanmax(H, 1); lo = np.nanmin(L, 1)
    c = Cf[np.arange(D), np.clip(lastbar, 0, 389)]
    v = np.nansum(V, 1)
    dd = pd.DataFrame({"date": dates, "seg": seg, "o": o, "h": h, "l": lo, "c": c, "v": v})
    g = dd.groupby("seg", sort=False)
    sh = lambda col, k=1: g[col].shift(k)  # noqa: E731
    pc = sh("c"); ppc = sh("c", 2)
    tr = pd.concat([dd.h - dd.l, (dd.h - pc).abs(), (dd.l - pc).abs()], axis=1).max(axis=1)
    dd["tr"] = tr
    atr_c = dd.groupby("seg", sort=False).tr.transform(lambda s: s.rolling(14, min_periods=10).mean())  # incl today
    atr = atr_c.groupby(seg).shift(1)                                                                       # known at open
    dv = dd.c * dd.v
    dd["dv"] = dv
    adv20 = dd.groupby("seg", sort=False).dv.transform(lambda s: s.shift(1).rolling(20, min_periods=10).mean())
    v20 = dd.groupby("seg", sort=False).v.transform(lambda s: s.shift(1).rolling(20, min_periods=10).mean())
    rng = dd.h - dd.l
    r7 = rng.groupby(seg).transform(lambda s: s.rolling(7, min_periods=7).min())
    upd = (dd.c > pc).astype(float)
    streak = upd.groupby(seg).transform(lambda s: s.groupby((s != s.shift()).cumsum()).cumcount() + 1) * np.where(upd > 0, 1, -1)
    hi20c = dd.groupby("seg", sort=False).h.transform(lambda s: s.rolling(20, min_periods=10).max())
    lo20c = dd.groupby("seg", sort=False).l.transform(lambda s: s.rolling(20, min_periods=10).min())

    # ---------------- daily panel (decision at the close of `date`; everything about `date` is known)
    dp = pd.DataFrame({"symbol": sym, "date": dates, "tod": DAILY_TOD, "o": o, "h": h, "l": lo, "c": c, "v": v, "dv": dv,
                       "pc": pc, "atr": atr, "atr_c": atr_c, "adv20": adv20})
    dp["atr_pct"] = atr_c / dd.c
    dp["gap_pct"] = dd.o / pc - 1
    dp["gap_atr"] = (dd.o - pc) / atr
    dp["ret_pct"] = dd.c / pc - 1
    dp["ret_atr"] = (dd.c - pc) / atr
    dp["oc_atr"] = (dd.c - dd.o) / atr
    dp["range_atr"] = rng / atr
    dp["clpos"] = (dd.c - dd.l) / rng.replace(0, np.nan)
    dp["rvol"] = dd.v / v20
    dp["r5_pct"] = dd.c / sh("c", 5) - 1
    dp["r20_pct"] = dd.c / sh("c", 20) - 1
    dp["r60_pct"] = dd.c / sh("c", 60) - 1
    dp["hi20_atr"] = (dd.c - hi20c) / atr_c
    dp["lo20_atr"] = (dd.c - lo20c) / atr_c
    dp["nr7"] = (rng <= r7 + 1e-12).astype(float)
    dp["streak"] = streak
    dp["pd_ret_atr"] = (pc - ppc) / atr
    # forward from the close
    for k in (1, 2, 3):
        ck = sh("c", -k); same = (pd.Series(seg).shift(-k) == seg)
        ck = ck.where(same)
        dp[f"f_d{k}_pct"] = ck / dd.c - 1
        dp[f"f_d{k}_atr"] = (ck - dd.c) / atr_c
        hk = pd.concat([sh("h", -j).where(pd.Series(seg).shift(-j) == seg) for j in range(1, k + 1)], axis=1)
        lk = pd.concat([sh("l", -j).where(pd.Series(seg).shift(-j) == seg) for j in range(1, k + 1)], axis=1)
        okk = hk.notna().all(1)
        dp[f"mfe_d{k}_atr"] = ((hk.max(1) - dd.c) / atr_c).where(okk)
        dp[f"mae_d{k}_atr"] = ((lk.min(1) - dd.c) / atr_c).where(okk)
    o1 = sh("o", -1).where(pd.Series(seg).shift(-1) == seg)
    dp["f_gap1_atr"] = (o1 - dd.c) / atr_c
    dp["f_o1_atr"] = (sh("c", -1).where(pd.Series(seg).shift(-1) == seg) - o1) / atr_c

    # ---------------- intraday snapshots
    rows = []
    cumV = np.nancumsum(V, 1)
    TP = (H + L + C) / 3
    cumPV = np.nancumsum(np.nan_to_num(TP * V), 1)
    Hm = np.where(np.isnan(H), -np.inf, H); Lm = np.where(np.isnan(L), np.inf, L)
    runH = np.maximum.accumulate(Hm, 1); runL = np.minimum.accumulate(Lm, 1)
    orh, orl = runH[:, 29], runL[:, 29]
    atr_a, pc_a = atr.to_numpy(), pc.to_numpy()
    nxt = {k: (dd.c.shift(-k).where(pd.Series(seg).shift(-k) == seg)).to_numpy() for k in (1, 2, 3)}
    nxh = {k: pd.concat([dd.h.shift(-j).where(pd.Series(seg).shift(-j) == seg) for j in range(1, k + 1)], axis=1) for k in (1, 2, 3)}
    nxl = {k: pd.concat([dd.l.shift(-j).where(pd.Series(seg).shift(-j) == seg) for j in range(1, k + 1)], axis=1) for k in (1, 2, 3)}
    nxh = {k: np.where(x.notna().all(1), x.max(1), np.nan) for k, x in nxh.items()}
    nxl = {k: np.where(x.notna().all(1), x.min(1), np.nan) for k, x in nxl.items()}
    cumv_hist = {}
    for tod in DEC_TODS:
        k = (tod // 100) * 60 + tod % 100 - 570
        cumv_hist[tod] = pd.Series(cumV[:, k - 1]).groupby(seg).transform(lambda s: s.shift(1).rolling(20, min_periods=10).mean()).to_numpy()
    ar = np.arange(D)
    for tod in DEC_TODS:
        k = (tod // 100) * 60 + tod % 100 - 570
        valid = (lastbar >= k) & ~np.isnan(Cf[:, k - 1]) & ~np.isnan(atr_a) & (atr_a > 0)
        if not valid.any():
            continue
        px = Cf[:, k - 1]
        hod, lod = runH[:, k - 1], runL[:, k - 1]
        vw = cumPV[:, k - 1] / np.where(cumV[:, k - 1] > 0, cumV[:, k - 1], np.nan)
        ref30 = Cf[:, k - 31] if k >= 31 else o
        ref60 = Cf[:, k - 61] if k >= 61 else o
        ref30 = np.where(np.isnan(ref30), o, ref30); ref60 = np.where(np.isnan(ref60), o, ref60)
        hseg = Hm[:, :k]; lseg = Lm[:, :k]
        msh = (k - 1) - np.argmax(hseg[:, ::-1] == hod[:, None], axis=1)   # last bar at the high so far
        msl = (k - 1) - np.argmax(lseg[:, ::-1] == lod[:, None], axis=1)
        s = {"symbol": sym, "date": dates, "tod": tod, "px": px, "o": o, "pc": pc_a, "atr": atr_a,
             "adv20": adv20.to_numpy(), "atr_pct": atr_a / pc_a,
             "gap_pct": o / pc_a - 1, "gap_atr": (o - pc_a) / atr_a,
             "r_open_pct": px / o - 1, "r_open_atr": (px - o) / atr_a,
             "r_pc_pct": px / pc_a - 1, "r_pc_atr": (px - pc_a) / atr_a,
             "r30_atr": (px - ref30) / atr_a, "r60_atr": (px - ref60) / atr_a,
             "hod_atr": (hod - px) / atr_a, "lod_atr": (px - lod) / atr_a, "rng_atr": (hod - lod) / atr_a,
             "pos": (px - lod) / np.where(hod > lod, hod - lod, np.nan),
             "vwap_atr": (px - vw) / atr_a,
             "orh_atr": (px - orh) / atr_a, "orl_atr": (px - orl) / atr_a, "or_atr": (orh - orl) / atr_a,
             "cumdv": cumV[:, k - 1] * px, "rvol_t": cumV[:, k - 1] / cumv_hist[tod],
             "pd_ret_atr": dp.pd_ret_atr.to_numpy(), "pd_range_atr": (sh("h") - sh("l")).to_numpy() / atr_a,
             "pd_clpos": dp.clpos.shift(1).where(pd.Series(seg).shift(1) == seg).to_numpy(),
             "pd_rvol": dp.rvol.shift(1).where(pd.Series(seg).shift(1) == seg).to_numpy(),
             "r5_pct": (pc / sh("c", 6) - 1).to_numpy(), "r20_pct": (pc / sh("c", 21) - 1).to_numpy(),
             "nr7": dp.nr7.shift(1).where(pd.Series(seg).shift(1) == seg).to_numpy(),
             "streak": dp.streak.shift(1).where(pd.Series(seg).shift(1) == seg).to_numpy()}
        s["min_hod"] = (k - 1 - msh).astype(float)   # minutes since the (last) high of day
        s["min_lod"] = (k - 1 - msl).astype(float)
        # forward: rest of day (bars k..384, exit = close of the 15:54 bar = 15:55 price), next 60 min
        e_rod = np.minimum(384, lastbar)
        Hr, Lr = H[:, k:385], L[:, k:385]
        s["f_rod_pct"] = Cf[ar, e_rod] / px - 1
        s["f_rod_atr"] = (Cf[ar, e_rod] - px) / atr_a
        with np.errstate(all="ignore"):
            s["mfe_rod_atr"] = (np.nanmax(Hr, 1) - px) / atr_a
            s["mae_rod_atr"] = (np.nanmin(Lr, 1) - px) / atr_a
        e60 = min(k + 59, 384)
        e60r = np.minimum(e60, lastbar)
        s["f_60_pct"] = Cf[ar, e60r] / px - 1
        s["f_60_atr"] = (Cf[ar, e60r] - px) / atr_a
        with np.errstate(all="ignore"):
            s["mfe_60_atr"] = (np.nanmax(H[:, k:e60 + 1], 1) - px) / atr_a
            s["mae_60_atr"] = (np.nanmin(L[:, k:e60 + 1], 1) - px) / atr_a
        for thr, nm in ((0.5, "ft05"), (1.0, "ft10")):
            up = np.nan_to_num(Hr) >= (px + thr * atr_a)[:, None]
            dn = np.where(np.isnan(Lr), np.inf, Lr) <= (px - thr * atr_a)[:, None]
            iu = np.where(up.any(1), np.argmax(up, 1), 10**6); idn = np.where(dn.any(1), np.argmax(dn, 1), 10**6)
            s[nm] = np.select([(iu == 10**6) & (idn == 10**6), iu < idn, idn < iu], [0, 1, -1], 2).astype(np.int8)
        with np.errstate(all="ignore"):
            hrest = np.nanmax(H[:, k:], 1); lrest = np.nanmin(L[:, k:], 1)
        for kk in (1, 2, 3):
            s[f"f_d{kk}_pct"] = nxt[kk] / px - 1
            s[f"f_d{kk}_atr"] = (nxt[kk] - px) / atr_a
            s[f"mfe_d{kk}_atr"] = (np.fmax(hrest, nxh[kk]) - px) / atr_a + np.where(np.isnan(nxh[kk]), np.nan, 0)
            s[f"mae_d{kk}_atr"] = (np.fmin(lrest, nxl[kk]) - px) / atr_a + np.where(np.isnan(nxl[kk]), np.nan, 0)
        sf = pd.DataFrame(s)[valid]
        rows.append(sf)
    snap = pd.concat(rows, ignore_index=True) if rows else None
    lo_, hi_ = WINDOWS[win]["lo"], WINDOWS[win]["hi"]
    dp = dp[(dp.date >= lo_) & (dp.date <= hi_)]
    if snap is not None:
        snap = snap[(snap.date >= lo_) & (snap.date <= hi_)]
        no_locked(snap.date)
    no_locked(dp.date)
    return sym, _f32(dp.reset_index(drop=True)), (_f32(snap) if snap is not None else None), "ok"


def build_panels(win: str, workers: int = 4, limit: int | None = None):
    """writes PANEL/daily_<win>.parquet and PANEL/snap_<win>.parquet (+ breadth/SPY/QQQ context columns)."""
    PANEL.mkdir(parents=True, exist_ok=True)
    syms = sorted(p.stem for p in Path(WINDOWS[win]["cache"]).glob("*.parquet"))
    if limit:
        syms = syms[:limit]
    t0 = time.time()
    dps, sps, bad = [], [], {}
    with ProcessPoolExecutor(workers) as ex:
        for i, (sym, dp, sp, st) in enumerate(ex.map(build_symbol, [(s, win) for s in syms], chunksize=4)):
            if st != "ok":
                bad[sym] = st
                continue
            dps.append(dp)
            if sp is not None and len(sp):
                sps.append(sp)
            if i % 100 == 0:
                print(win, i, len(syms), round(time.time() - t0), flush=True)
    daily = pd.concat(dps, ignore_index=True)
    snap = pd.concat(sps, ignore_index=True)
    del dps, sps
    snap = add_context(snap)
    daily = add_context(daily)
    for f in (daily, snap):
        f["symbol"] = f["symbol"].astype("category")
    snap = snap.sort_values(["tod", "date", "symbol"], kind="mergesort").reset_index(drop=True)
    daily = daily.sort_values(["date", "symbol"], kind="mergesort").reset_index(drop=True)
    daily.to_parquet(PANEL / f"daily_{win}.parquet", index=False, compression="zstd")
    snap.to_parquet(PANEL / f"snap_{win}.parquet", index=False, compression="zstd", row_group_size=500_000)
    json.dump({"win": win, "symbols": len(syms), "skipped": bad, "daily_rows": len(daily), "snap_rows": len(snap),
               "secs": round(time.time() - t0)}, open(PANEL / f"build_{win}.json", "w"), indent=1)
    print("built", win, len(daily), len(snap), round(time.time() - t0), flush=True)


def add_context(f: pd.DataFrame) -> pd.DataFrame:
    """same-time context: SPY / QQQ rows (r_open_atr, r_pc_pct or ret_pct) and breadth = share of names above
    their open / VWAP at that (date, tod) - all known at t."""
    key = ["date", "tod"]
    f = f.copy()
    if "r_open_atr" in f:
        cols = ["r_open_atr", "r_pc_pct", "vwap_atr", "rng_atr"]
        f["br_open"] = (f.r_open_atr > 0).groupby([f.date, f.tod]).transform("mean").astype(np.float32)
        f["br_vwap"] = (f.vwap_atr > 0).groupby([f.date, f.tod]).transform("mean").astype(np.float32)
    else:
        cols = ["ret_pct", "ret_atr", "oc_atr", "gap_pct"]
        f["br_up"] = (f.ret_pct > 0).groupby(f.date).transform("mean").astype(np.float32)
    for e in ("SPY", "QQQ"):
        x = f[f.symbol.astype(str) == e][key + cols].rename(columns={c: f"{e.lower()}_{c}" for c in cols})
        if len(x):
            f = f.merge(x, on=key, how="left")
    return f


# ----------------------------------------------------------------------------------------------- panel loading
def load_snap(win: str, tods=None, cols=None, symbols=None) -> pd.DataFrame:
    import pyarrow.dataset as pads
    ds = pads.dataset(str(PANEL / f"snap_{win}.parquet"), format="parquet")
    flt = None
    if tods is not None:
        flt = pads.field("tod").isin([int(t) for t in tods])
    t = ds.to_table(columns=cols, filter=flt).to_pandas()
    if symbols is not None:
        t = t[t.symbol.astype(str).isin(set(symbols))]
    no_locked(t.date) if "date" in t else None
    return t


def load_daily(win: str, cols=None) -> pd.DataFrame:
    t = pd.read_parquet(PANEL / f"daily_{win}.parquet", columns=cols)
    no_locked(t.date) if "date" in t else None
    return t


def load_panel(win: str, tods) -> pd.DataFrame:
    """snapshot panel for intraday tods, daily panel when tods == [1600]."""
    if list(tods) == [DAILY_TOD]:
        return load_daily(win)
    return load_snap(win, tods=tods)


# ----------------------------------------------------------------------------------------------- research data
def research_data(name: str) -> Path:
    """a file from the research-data branch (git show), cached under SCR/rd. Locked-block files are refused."""
    assert "lockedblock" not in name, "locked-block files are never read"
    out = SCR / "rd" / name
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "-C", str(REPO), "fetch", "-q", "origin", "research-data"], check=False)
        with open(out, "wb") as fh:
            subprocess.run(["git", "-C", str(REPO), "show", f"origin/research-data:{name}"], stdout=fh, check=True)
    return out


def earnings() -> pd.DataFrame:
    """earnings_yf (symbol, report_dt_et, date, hour_et, session bmo/amc/dmh, eps_estimate, eps_reported,
    surprise_pct), locked block dropped. `react_date` = first session that trades on the news (bmo -> date,
    amc -> next weekday; dmh/unknown -> date)."""
    e = pd.read_parquet(research_data("earnings_yf.parquet"))
    e["date"] = pd.to_datetime(e.date).dt.strftime("%Y-%m-%d")
    e = e[~((e.date >= LOCK0) & (e.date <= LOCK1))].copy()
    nb = (pd.to_datetime(e.date) + pd.offsets.BDay(1)).dt.strftime("%Y-%m-%d")
    e["react_date"] = np.where(e.session == "amc", nb, e.date)
    e = e[~((e.react_date >= LOCK0) & (e.react_date <= LOCK1))]
    return e.reset_index(drop=True)


def finra_short(year: int) -> pd.DataFrame:
    d = pd.read_parquet(research_data(f"finra_shvol_{year}.parquet"))
    d["date"] = pd.to_datetime(d.date).dt.strftime("%Y-%m-%d")
    return d[~((d.date >= LOCK0) & (d.date <= LOCK1))].reset_index(drop=True)


# ----------------------------------------------------------------------------------------------- costs (LR8 basis)
def _lr8_model() -> dict:
    try:
        from mcf.costs import _report_cfg, live_model
        m = live_model(_report_cfg()) or {}
    except Exception:  # noqa: BLE001
        m = {}
    return {"stop_min": float(m.get("stop_min_per_share", 0.02)), "mkt_min": float(m.get("market_exit_min_per_share", 0.01)),
            "mkt_bps": float(m.get("market_exit_bps", 1.0)), "entry_bps": float(m.get("entry_bps", 1.0))}


LR8 = _lr8_model()
BORROW = 1.2e-4  # per short trade-day, fraction of entry


def tod_mult(tod) -> np.ndarray:
    from mcf.research.gates import tod_cost_mult
    return tod_cost_mult(np.asarray(tod, float))


def cost_per_share(px, side, tod, stopped, gap_pct=None, days_held=0):
    """LR8 research basis (same arithmetic as bench10 add_r, parameters from mcf.costs live_model): entry spread
    (mkt_min + entry_bps) x time-of-day multiplier; exit (mkt_min + mkt_bps) + stop_min extra on a stop; x3 tier for
    price < $5 or |gap| >= 20%; borrow 1.2 bp per short trade-day."""
    px = np.asarray(px, float)
    ec = (LR8["mkt_min"] + px * LR8["entry_bps"] / 1e4) * tod_mult(np.minimum(np.asarray(tod, float), 1559))
    xc = LR8["mkt_min"] + px * LR8["mkt_bps"] / 1e4 + np.where(stopped, LR8["stop_min"], 0.0)
    gp = np.zeros_like(px) if gap_pct is None else np.nan_to_num(np.asarray(gap_pct, float))
    tier = np.where((np.abs(gp) >= 0.20) | (px < 5), 3.0, 1.0)
    bor = np.where(np.asarray(side) < 0, BORROW * px * (1 + np.asarray(days_held)), 0.0)
    return tier * (ec + xc) + bor


def stock_r(ev: pd.DataFrame, side, horizon: str, stop_atr: float = 1.0) -> np.ndarray:
    """R after LR8 costs per event: enter at px (or the close c for daily rows) at t, stop at stop_atr ATR, exit at
    the horizon close. Stopped if the adverse excursion over the horizon reaches the stop (conservative: a stop touch
    counts even if the horizon close is better). 1R = stop_atr x ATR."""
    side = np.broadcast_to(np.asarray(side, float), (len(ev),))
    f, mfe, mae = (ev[f"f_{horizon}_atr"].to_numpy(float), ev[f"mfe_{horizon}_atr"].to_numpy(float),
                   ev[f"mae_{horizon}_atr"].to_numpy(float))
    adverse = np.where(side > 0, -mae, mfe)
    stopped = adverse >= stop_atr
    gross = np.where(stopped, -stop_atr, side * f) / stop_atr
    px = (ev["px"] if "px" in ev else ev["c"]).to_numpy(float)
    atr = (ev["atr"] if "px" in ev else ev["atr_c"]).to_numpy(float)
    days = {"rod": 0, "60": 0, "d1": 1, "d2": 2, "d3": 3}[horizon]
    cps = cost_per_share(px, side, ev["tod"].to_numpy(), stopped, ev.get("gap_pct"), days)
    return gross - cps / (stop_atr * atr)


# ----------------------------------------------------------------------------------------------- options view
_CH = None


def _chooser():
    global _CH
    if _CH is None:
        _CH = json.load(open(REPO / "research/options_hold_1206/charts.json"))
    return _CH


def option_breakeven(group="A", delta=0.5, H=0, expiry=7) -> float | None:
    """break-even favourable move (ATR14) after costs, options_hold_1206 chooser (H = nights held: 0 same day)."""
    c = _chooser()["c_breakeven_lines"].get(f"{group}|{delta}")
    if not c:
        return None
    i = c["x"].index(expiry)
    y = c["series"][H]["y"][i]
    return y


def option_ret_curve(group="A", delta=0.5, H=0, expiry=7):
    """(move_atr points, median after-cost % of premium) from the chooser cube for that expiry: wrong-way 1 ATR=-1,
    no move=0, +0.5, +1, +2, +3 (real where n>=30, else the cube's model value; labelled)."""
    cube = _chooser()["chooser"]["cube"]
    pts = []
    for mv, x in (("wrong-way 1 ATR", -1.0), ("no move", 0.0), ("+0.5 ATR", 0.5), ("+1 ATR", 1.0), ("+2 ATR", 2.0), ("+3 ATR", 3.0)):
        e = cube.get(f"{group}|{delta}|{H}|{mv}")
        if not e or expiry not in e["expiry"]:
            continue
        i = e["expiry"].index(expiry)
        y = e["ret_med"][i] if e["ret_med"][i] is not None else e["model"][i]
        if y is not None:
            pts.append((x, float(y)))
    return pts


def options_view(ev: pd.DataFrame, side, horizon: str, group: str = "A") -> dict:
    """for 0.50-delta 2/3-DTE and 7-DTE calls (side +1) or puts (side -1): share of events whose favourable
    horizon move clears the chooser break-even, and the interpolated median after-cost option return (% premium)."""
    H = {"rod": 0, "60": 0, "d1": 1, "d2": 2, "d3": 3}[horizon]
    fav = np.asarray(side, float) * ev[f"f_{horizon}_atr"].to_numpy(float)
    fav = fav[~np.isnan(fav)]
    out = {}
    for exp in (2, 3, 7):
        if exp < H:
            continue
        be = option_breakeven(group, 0.5, H, exp)
        pts = option_ret_curve(group, 0.5, H, exp)
        o = {"breakeven_atr": be}
        if be is not None and len(fav):
            o["share_clear_be"] = round(float((fav >= be).mean()), 3)
        if len(pts) >= 3 and len(fav):
            xs, ys = zip(*pts)
            est = np.interp(np.clip(fav, xs[0], xs[-1]), xs, ys)
            o["est_ret_mean_pct"] = round(float(est.mean()), 1)
            o["est_ret_median_pct"] = round(float(np.median(est)), 1)
            o["pays"] = bool(est.mean() > 0)
        out[f"{exp}dte"] = o
    out["note"] = f"chooser cube group {group}, 0.50 delta, H={H} nights; approximate (median-of-bucket interpolation)"
    return out


# ----------------------------------------------------------------------------------------------- statistics
def deflated_bar(n_tried: int) -> float:
    """expected max |z| of n_tried null patterns, the conservative sqrt(2 ln N) (>= 1.96 floor)."""
    return max(1.96, math.sqrt(2 * math.log(max(n_tried, 2))))


def day_z(values, dates) -> tuple[float, int]:
    """day-clustered t: mean of per-day means / (sd / sqrt(days))."""
    s = pd.Series(np.asarray(values, float)).groupby(np.asarray(dates)).mean().dropna()
    n = len(s)
    if n < 3 or s.std(ddof=1) == 0:
        return float("nan"), n
    return float(s.mean() / (s.std(ddof=1) / math.sqrt(n))), n


def outcome_fn(outcome: str, side: int, horizon: str):
    """standard outcomes -> f(frame) -> float array (1 hit / 0 miss / nan unknown):
       dir            side * f_<h>_atr > 0
       move:<x>       side * f_<h>_atr >= x   (ATR)
       pct:<x>        side * f_<h>_pct >= x   (fraction, e.g. pct:0.01)
       touch05/touch10  +-0.5 / +-1 ATR first touch in side's favour (rod only; ties count as misses)
       mfe:<x>        side-favourable excursion over the horizon >= x ATR"""
    def f(P):
        if outcome == "dir":
            v = side * P[f"f_{horizon}_atr"].to_numpy(float); return np.where(np.isnan(v), np.nan, v > 0)
        if outcome.startswith("move:"):
            v = side * P[f"f_{horizon}_atr"].to_numpy(float); return np.where(np.isnan(v), np.nan, v >= float(outcome[5:]))
        if outcome.startswith("pct:"):
            v = side * P[f"f_{horizon}_pct"].to_numpy(float); return np.where(np.isnan(v), np.nan, v >= float(outcome[4:]))
        if outcome in ("touch05", "touch10"):
            assert horizon == "rod", "first-touch outcomes are rest-of-day"
            v = P["ft05" if outcome == "touch05" else "ft10"].to_numpy()
            return (v == side).astype(float)
        if outcome.startswith("mfe:"):
            col = f"mfe_{horizon}_atr" if side > 0 else f"mae_{horizon}_atr"
            v = side * P[col].to_numpy(float); return np.where(np.isnan(v), np.nan, v >= float(outcome[4:]))
        raise ValueError(outcome)
    return f


def default_universe(P: pd.DataFrame) -> pd.Series:
    """base-rate universe: price >= $5, ATR known, adv20 >= $2M, ATR between 0.3% and 25% of price (drops bad
    prints / split glitches) - the same universe every lane uses unless stated."""
    px = P["px"] if "px" in P else P["c"]
    ap = P["atr"] / px
    return (px >= 5) & P["atr"].notna() & (P["adv20"].fillna(0) >= 2e6) & (ap >= 0.003) & (ap <= 0.25)


def evaluate(ev: pd.DataFrame, P: pd.DataFrame, side, horizon: str, outcome: str = "dir",
             universe_mask=None, group: str = "A", stop_atr: float = 1.0) -> dict:
    """metrics for ONE window. ev = event rows (subset of panel rows: symbol, date, tod + outcome columns);
    P = the panel (same window, same tods) defining the base universe. side = +1 / -1 (or a per-row array).
    base = unconditional hit rate in the universe at the same time slot(s), weighted by the events' tod mix;
    day-matched lift / z: per event hit - base(same date, same tod), clustered by day."""
    if universe_mask is None:
        universe_mask = default_universe
    U = P[universe_mask(P)]
    ev = ev[universe_mask(ev)] if len(ev) else ev
    sd = side if np.isscalar(side) else 1
    fn = outcome_fn(outcome, sd, horizon)
    if not np.isscalar(side):  # per-row side: hit computed per side group
        raise NotImplementedError("pass one side per call (split long / short events)")
    uh = fn(U); eh = fn(ev) if len(ev) else np.array([])
    U = U.assign(_h=uh)[~np.isnan(uh)]
    ev = ev.assign(_h=eh)[~np.isnan(eh)] if len(ev) else ev
    res = {"n": int(len(ev)), "days": int(ev.date.nunique()) if len(ev) else 0}
    if len(ev) < 5:
        return res
    slot = U.groupby("tod")._h.mean()
    w = ev.tod.value_counts(normalize=True)
    base = float((w * slot.reindex(w.index)).sum())
    hit = float(ev._h.mean())
    dbase = U.groupby(["date", "tod"])._h.mean().rename("_b")
    e2 = ev.join(dbase, on=["date", "tod"])
    z, nd = day_z(e2._h - e2._b, e2.date)
    fa = side * ev[f"f_{horizon}_atr"].to_numpy(float); fp = side * ev[f"f_{horizon}_pct"].to_numpy(float)
    r = stock_r(ev, side, horizon, stop_atr)
    rd = pd.Series(r).groupby(ev.date.to_numpy()).sum()
    tot = float(rd.sum())
    best = float(rd.max()) if len(rd) else float("nan")
    zr, _ = day_z(r, ev.date.to_numpy())
    top2 = rd.nlargest(2).index
    keep_top2 = ~ev.date.isin(top2).to_numpy()
    win = fa[fa > 0]; los = fa[fa <= 0]
    res.update({
        "base": round(base, 4), "hit": round(hit, 4), "lift": round(hit - base, 4),
        "lift_dm": round(float((e2._h - e2._b).mean()), 4), "z_dm": round(z, 2),
        "mean_atr": round(float(np.nanmean(fa)), 4), "median_atr": round(float(np.nanmedian(fa)), 4),
        "mean_pct": round(float(np.nanmean(fp)) * 100, 3), "median_pct": round(float(np.nanmedian(fp)) * 100, 3),
        "avg_win_atr": round(float(win.mean()), 3) if len(win) else None,
        "avg_loss_atr": round(float(los.mean()), 3) if len(los) else None,
        "stock_r": {"avg": round(float(np.nanmean(r)), 4), "total": round(tot, 1), "day_t": round(zr, 2),
                    "avg_wo_best_day": round(float(np.nanmean(r[ev.date.to_numpy() != rd.idxmax()])), 4) if len(rd) > 1 else None,
                    "avg_wo_top2_days": round(float(np.nanmean(r[keep_top2])), 4) if keep_top2.any() else None,
                    "best_day_share": round(best / tot, 3) if tot > 0 else None,
                    "stopped_share": round(float(((-side * ev[f"mae_{horizon}_atr"] if side > 0 else ev[f"mfe_{horizon}_atr"]) >= stop_atr).mean()), 3),
                    "basis": f"LR8 research basis, {stop_atr} ATR stop, exit at horizon close"},
        "options": options_view(ev, side, horizon, group),
    })
    if "date" in ev:
        sub = x_sub(ev.date) if window_of(ev.date[:1])[0] == "X" else None
        if sub is not None:
            res["x_sub_hit"] = {k: round(float(g.mean()), 4) for k, g in pd.Series(ev._h.to_numpy()).groupby(sub)}
    return res


def classify(wins: dict, n_tried: int) -> dict:
    bar = deflated_bar(n_tried)
    t3, t2, x = wins.get("T3", {}), wins.get("T2", {}), wins.get("X", {})
    t3ok = (t3.get("z_dm") or 0) >= bar and t3.get("n", 0) >= 100

    def check(w, ref_sign):
        return (w.get("n", 0) >= 100 and w.get("days", 0) >= 30 and np.sign(w.get("lift", 0)) == ref_sign
                and w.get("lift", 0) * ref_sign >= 0.05 and (w.get("z_dm") or 0) * ref_sign >= 2)
    sg = np.sign(t3.get("lift", 0)) or 1
    c2, cx = check(t2, sg), check(x, sg)
    verdict = "RELIABLE" if t3ok and c2 and cx else ("PROMISING" if t3ok and (c2 or cx) else "NOISE")
    hc = bool(x.get("hit", 0) >= 0.80 and x.get("n", 0) >= 100 and t2.get("hit") is not None and abs(x["hit"] - t2["hit"]) <= 0.05)
    return {"verdict": verdict, "deflated_bar": round(bar, 2), "t3_pass": bool(t3ok), "t2_check": bool(c2),
            "x_check": bool(cx), "high_confidence": hc, "headline_hit_X": x.get("hit"),
            "note": "RELIABLE also needs a stated mechanism (lane's responsibility)"}


def evaluate_all(trigger, lane: str, pattern_id: str, side: int, horizon: str, outcome: str = "dir",
                 tods=(1000,), n_tried: int = 1, family: str = "", desc: str = "", mechanism: str = "",
                 universe_mask=None, group: str = "A", stop_atr: float = 1.0, windows=("T3", "T2", "X"),
                 panels: dict | None = None) -> dict:
    """trigger(win, P) -> boolean mask or event frame on panel P (point-in-time columns only).
    panels: optional {win: P} cache to avoid reloading. Returns one library record."""
    wins = {}
    for w in windows:
        P = panels[w] if panels and w in panels else load_panel(w, tods)
        P = P[P.tod.isin(list(tods))]
        m = trigger(w, P)
        ev = P[m] if isinstance(m, (pd.Series, np.ndarray)) else m
        wins[w] = evaluate(ev, P, side, horizon, outcome, universe_mask, group, stop_atr)
    rec = {"lane": lane, "pattern_id": pattern_id, "family": family, "desc": desc, "side": int(side),
           "horizon": horizon, "outcome": outcome, "tods": [int(t) for t in tods], "n_tried_lane": int(n_tried),
           "mechanism": mechanism, "windows": wins, "ts": pd.Timestamp.utcnow().strftime("%Y-%m-%dT%H:%MZ"),
           "disclaimer": "Educational only - not financial advice."}
    rec.update(classify(wins, n_tried))
    return rec


def write_result(rec: dict, path: Path | None = None) -> Path:
    path = Path(path) if path else REPO / "research/swarm_1207" / rec["lane"] / "library.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "a") as fh:
        fh.write(json.dumps(_clean(rec)) + "\n")
    return path


def _clean(o):
    if isinstance(o, dict):
        return {k: _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, float) and (math.isnan(o) or math.isinf(o)):
        return None
    if isinstance(o, np.floating):
        return None if (np.isnan(o) or np.isinf(o)) else float(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


if __name__ == "__main__":
    if sys.argv[1] == "build":
        wl = [a for a in sys.argv[2:] if a in WINDOWS] or ["T3", "T2", "X"]
        nw = int(next((a for a in sys.argv[2:] if a.isdigit()), 4))
        lim = int(os.environ.get("SWARM_LIMIT", "0")) or None
        for w in wl:
            build_panels(w, nw, lim)
