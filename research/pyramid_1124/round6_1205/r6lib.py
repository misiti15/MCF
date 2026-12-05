"""Pyramid round 6 census helpers around round5_1205/r5lib.py (same WB-TOP30 pipeline, LIVE-L decides).
add_cols: point-in-time census columns (PREREG section 2). rv_table: rv10/rv15 from a 1-minute cache. secmap: stock ->
sector ETF by daily-return correlation on a given date range. raw_month6: raw hits of the census modules for one month.
cwd = engine root (this checkout), env WB_ONLY = a json list of the census ids (so the roster modules are not loaded).
Locked block 2024-11-01..2025-02-28 never read. Educational only - not financial advice."""
from __future__ import annotations
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "round5_1205"))
import r5lib as R  # noqa: E402
W, E, B = R.W, R.E, R.B
BLOCKS = json.load(open(HERE / "blocks.json"))
ETFS = json.load(open(HERE / "etfs.json"))["ETFS"]
SECTORS = "XLK XLF XLE XLV XLI XLY XLP XLU XLB XLRE XLC SMH XBI KRE GDX XOP ITB XRT JETS IGV".split()
NONMAP = set(ETFS) | set(SECTORS) | set("ARKG ARKK AVUV CIBR COPX GDXJ GDXU GLD IBB ICLN IHI IJH IJR IVW IWF IWN IWO IWP IWR IYR IYW JETS LABD MAGS MGK MTUM NUGT OIH PSQ QID QLD QQQM RWM SCHA SCHG SCHH SDOW SDS SILJ SOXL SOXQ SOXS SPDN SPMD SPMO SPSM SPXL SPXS SPXU SPYG SQQQ SSO TECL TLT TNA TQQQ TZA UDOW UPRO URA UVXY VB VDE VFH VGT VLUE VNQ VO VONG VOOG VTWO VUG VXX XHB ERY".split())
FOMC = set("""2021-01-27 2021-03-17 2021-04-28 2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15
2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14
2023-02-01 2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13
2024-01-31 2024-03-20 2024-05-01 2024-06-12 2024-07-31 2024-09-18
2025-03-19 2025-05-07 2025-06-18 2025-07-30 2025-09-17 2025-10-29 2025-12-10
2026-01-28 2026-03-18 2026-04-29 2026-06-17 2026-07-29 2026-09-16""".split())  # scheduled FOMC statement days (14:00 ET)
PREHOL = set("""2021-01-15 2021-02-12 2021-04-01 2021-05-28 2021-07-02 2021-09-03 2021-11-24 2021-12-23
2022-01-14 2022-02-18 2022-04-14 2022-05-27 2022-06-17 2022-07-01 2022-09-02 2022-11-23 2022-12-23 2022-12-30
2023-01-13 2023-02-17 2023-04-06 2023-05-26 2023-06-16 2023-09-01 2023-11-22 2023-12-22 2023-12-29
2024-01-12 2024-02-16 2024-03-28 2024-05-24 2024-06-18 2024-08-30
2025-04-17 2025-05-23 2025-06-18 2025-08-29 2025-11-26 2025-12-31
2026-01-16 2026-02-13 2026-04-02 2026-05-22 2026-06-18 2026-09-04""".split())  # full-session days before an NYSE holiday (half days excluded)
LOCK0, LOCK1 = "2024-11-01", "2025-02-28"


def register():
    R.add_extra(BLOCKS)


def rv_table(cache_1min: Path, lo: str, hi: str) -> pd.DataFrame:
    """per (symbol, date): rv10 = vol 09:30-10:00 / mean of prior 20 sessions; rv15 = vol 09:30-15:00 / same."""
    out = []
    for p in sorted(Path(cache_1min).glob("*.parquet")):
        import pyarrow.dataset as pads
        fld = pads.field("__index_level_0__")
        L0, L1 = pd.Timestamp(LOCK0, tz="America/New_York"), pd.Timestamp("2025-03-01", tz="America/New_York")
        b = pads.dataset(str(p), format="parquet").to_table(columns=["volume", "__index_level_0__"],
                                                           filter=(fld < L0) | (fld >= L1)).to_pandas()
        if "__index_level_0__" in b.columns:
            b = b.set_index("__index_level_0__")
        b.index = pd.DatetimeIndex(b.index).tz_convert("America/New_York")
        d = b.index.date.astype(str)
        keep = ~((d >= LOCK0) & (d <= LOCK1))
        b = b[keep]; d = d[keep]
        hm = b.index.hour * 100 + b.index.minute
        v950 = b.volume[hm < 950].groupby(d[hm < 950]).sum()
        v10 = b.volume[hm < 1000].groupby(d[hm < 1000]).sum()
        v15 = b.volume[hm < 1500].groupby(d[hm < 1500]).sum()
        x = pd.DataFrame({"v950": v950, "v10": v10, "v15": v15}).sort_index()
        x["rv950"] = x.v950 / x.v950.shift(1).rolling(20, min_periods=10).mean()
        x["rv10"] = x.v10 / x.v10.shift(1).rolling(20, min_periods=10).mean()
        x["rv15"] = x.v15 / x.v15.shift(1).rolling(20, min_periods=10).mean()
        x = x[(x.index >= lo) & (x.index <= hi)]
        out.append(pd.DataFrame({"symbol": p.stem, "date": x.index, "rv10": x.rv10.to_numpy(np.float32), "rv15": x.rv15.to_numpy(np.float32), "rv950": x.rv950.to_numpy(np.float32)}))
    return pd.concat(out, ignore_index=True)


def read_daily(path) -> pd.DataFrame:
    """daily table read THROUGH the locked-block filter (the 2024-26 daily.parquet holds locked rows; never loaded)."""
    import pyarrow.dataset as pads, pyarrow as pa
    ds = pads.dataset(str(path), format="parquet")
    f = pads.field("date")
    typ = ds.schema.field("date").type
    if pa.types.is_string(typ) or pa.types.is_large_string(typ):
        lo, hi = LOCK0, LOCK1
    else:
        lo, hi = pd.Timestamp(LOCK0), pd.Timestamp(LOCK1)
        if pa.types.is_date(typ):
            lo, hi = lo.date(), hi.date()
    d = ds.to_table(filter=(f < lo) | (f > hi)).to_pandas()
    ds_ = pd.to_datetime(d.date).dt.strftime("%Y-%m-%d")
    assert not ((ds_ >= LOCK0) & (ds_ <= LOCK1)).any()
    return d


def pers_table(cache_1min: Path, lo: str, hi: str) -> pd.DataFrame:
    """per (symbol, date): pcorr60 = correlation, over the PRIOR 60 sessions (min 40), between the open->10:30 return and
    the 10:30->15:55 return of the same day (a stock's intraday momentum / reversal 'personality'; known before today)."""
    import pyarrow.dataset as pads
    out = []
    fld = pads.field("__index_level_0__")
    L0, L1 = pd.Timestamp(LOCK0, tz="America/New_York"), pd.Timestamp("2025-03-01", tz="America/New_York")
    for p in sorted(Path(cache_1min).glob("*.parquet")):
        b = pads.dataset(str(p), format="parquet").to_table(columns=["open", "close", "__index_level_0__"],
                                                           filter=(fld < L0) | (fld >= L1)).to_pandas()
        if "__index_level_0__" in b.columns:
            b = b.set_index("__index_level_0__")
        b.index = pd.DatetimeIndex(b.index).tz_convert("America/New_York")
        d = b.index.date.astype(str); hm = b.index.hour * 100 + b.index.minute
        o = b.open.groupby(d).first()
        c1030 = b.close[hm < 1030].groupby(d[hm < 1030]).last()
        c1555 = b.close[hm < 1555].groupby(d[hm < 1555]).last()
        x = pd.DataFrame({"o": o, "a": c1030, "z": c1555}).dropna().sort_index()
        x["fh"] = x.a / x.o - 1; x["rd"] = x.z / x.a - 1
        x["pcorr60"] = x.fh.rolling(60, min_periods=40).corr(x.rd).shift(1)
        x = x[(x.index >= lo) & (x.index <= hi)]
        out.append(pd.DataFrame({"symbol": p.stem, "date": x.index, "pcorr60": x.pcorr60.to_numpy(np.float32)}))
    return pd.concat(out, ignore_index=True)


def daily_feats(daily: pd.DataFrame) -> pd.DataFrame:
    d = daily.copy(); d["symbol"] = d.symbol.astype(str); d["date"] = pd.to_datetime(d.date).dt.strftime("%Y-%m-%d")
    d = d[~((d.date >= LOCK0) & (d.date <= LOCK1))]
    d = d.sort_values(["symbol", "date"]).reset_index(drop=True)
    g = d.groupby("symbol", sort=False)
    pc = g.close.shift(1); ppc = g.close.shift(2); ph = g.high.shift(1); pl = g.low.shift(1); pv = g.volume.shift(1)
    tr = pd.concat([d.high - d.low, (d.high - g.close.shift(1)).abs(), (d.low - g.close.shift(1)).abs()], axis=1).max(axis=1)
    atr_prev = tr.groupby(d.symbol).transform(lambda s: s.shift(1).rolling(14, min_periods=5).mean())  # ATR known before today
    rng = (d.high - d.low)
    out = pd.DataFrame({"symbol": d.symbol, "date": d.date})
    out["pd_ret_atr"] = (pc - ppc) / atr_prev
    out["hi120"] = g.high.transform(lambda s: s.shift(1).rolling(120, min_periods=60).max())
    out["lo120"] = g.low.transform(lambda s: s.shift(1).rolling(120, min_periods=60).min())
    out["pd3_ret_atr"] = (pc - g.close.shift(4)) / atr_prev
    out["pd_range_atr"] = (ph - pl) / atr_prev
    vm = g.volume.transform(lambda s: s.shift(2).rolling(20, min_periods=10).mean())
    out["pd_rvol"] = pv / vm
    out["pd_clpos"] = (pc - pl) / (ph - pl).replace(0, np.nan)
    r7 = rng.groupby(d.symbol).transform(lambda s: s.shift(1).rolling(7, min_periods=7).min())
    out["nr7"] = ((ph - pl) <= r7 + 1e-12).astype(np.float32)
    return out


def secmap(daily: pd.DataFrame, lo: str, hi: str) -> dict:
    d = daily.copy(); d["symbol"] = d.symbol.astype(str); d["date"] = pd.to_datetime(d.date).dt.strftime("%Y-%m-%d")
    d = d[(d.date >= lo) & (d.date <= hi) & ~((d.date >= LOCK0) & (d.date <= LOCK1))]
    px = d.pivot(index="date", columns="symbol", values="close").sort_index()
    r = px.pct_change(fill_method=None)
    secs = [s for s in SECTORS if s in r.columns]
    m = {}
    for s in r.columns:
        if s in NONMAP:
            continue
        ok = r[s].notna()
        c = r.loc[ok, secs].corrwith(r.loc[ok, s]) if ok.sum() >= 60 else None
        if c is not None and c.notna().any():
            m[s] = c.idxmax()
    return m


def add_cols(f: pd.DataFrame, dfe: pd.DataFrame, rv: pd.DataFrame, smap: dict, pers=None) -> pd.DataFrame:
    f = f.merge(dfe, on=["symbol", "date"], how="left").merge(rv, on=["symbol", "date"], how="left")
    if pers is not None:
        f = f.merge(pers, on=["symbol", "date"], how="left")
    else:
        f["pcorr60"] = np.nan
    from mcf.research.arena.indicators import compute
    x = compute(f, names=["ret3", "new_hod", "new_lod", "from_pc_atr"], context=False)
    f["_ret3"] = x["ret3"].to_numpy(float)
    et = f[f.symbol.isin(SECTORS)][["symbol", "date", "tod", "_ret3", "fromOpen"]].rename(columns={"symbol": "_sec", "_ret3": "sec_ret3", "fromOpen": "sec_fo"})
    f["_sec"] = f.symbol.map(smap)
    f = f.merge(et, on=["_sec", "date", "tod"], how="left")
    sg = f[f.symbol.isin(SECTORS)].groupby(["symbol", "date"]).gap.first().rename("sec_gap").reset_index().rename(columns={"symbol": "_sec"})
    f = f.merge(sg, on=["_sec", "date"], how="left")
    f = f.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    x = compute(f, names=["new_hod", "new_lod", "from_pc_atr"], context=False)
    tod = f.tod.to_numpy()
    k10 = f.loc[tod == 1000, ["symbol", "date"]].assign(fp10=x["from_pc_atr"].to_numpy(float)[tod == 1000])
    f = f.merge(k10, on=["symbol", "date"], how="left")
    f.loc[f.tod < 1000, "fp10"] = np.nan
    f.loc[f.tod < 1000, "rv10"] = np.nan
    f.loc[f.tod != 1500, "rv15"] = np.nan
    vr = f.volumeRatio.to_numpy(float)
    bo = ((x["new_hod"].to_numpy(float) == 1) & (vr >= 2) & (tod > 1000)).astype(int)
    bd = ((x["new_lod"].to_numpy(float) == 1) & (vr >= 2) & (tod > 1000)).astype(int)
    key = f.symbol + "|" + f.date
    f["bo_seen"] = pd.Series(bo).groupby(key.values).transform(lambda s: s.cummax().shift(1).fillna(0)).to_numpy()
    f["bd_seen"] = pd.Series(bd).groupby(key.values).transform(lambda s: s.cummax().shift(1).fillna(0)).to_numpy()
    f["is_etf"] = f.symbol.isin(ETFS).astype(np.float32)
    ds = pd.Series(sorted(f.date.unique()))
    # turn of month: last trading day of the month + first 3 (calendar known in advance; frame month = full month)
    first3 = set(ds[:3]) if len(ds) and ds.iloc[0][8:] <= "05" else set()
    bme = (pd.Timestamp(ds.iloc[-1]) + pd.offsets.BMonthEnd(0)) if len(ds) else None
    last1 = {ds.iloc[-1]} if len(ds) and pd.Timestamp(ds.iloc[-1]) >= bme - pd.Timedelta(days=4) else set()
    f["tom"] = f.date.isin(first3 | last1).astype(np.float32)
    f["prehol"] = f.date.isin(PREHOL).astype(np.float32)
    f["fomc"] = f.date.isin(FOMC).astype(np.float32)
    f["is_lev"] = f.symbol.isin(["SPY", "QQQ", "IWM", "DIA", "SMH", "SOXX", "XLF", "XLE", "XBI"]).astype(np.float32)
    f["is_ix"] = f.symbol.isin(["SPY", "QQQ", "IWM", "DIA"]).astype(np.float32)
    return f.drop(columns=["_ret3", "_sec"])


def raw_month6(month, setups, data, dfe, rv, smap, lo, hi, pers=None):
    import research.history2y.lib as lib
    lib.DATA = Path(data)
    inv = [E.INV[s] for s in setups]
    mods = {st["setup"]: W.load_mod(st["setup"], st["module"]) for st in inv}
    f = lib.load_month(month, context=True)
    f = f[[c for c in f.columns if not c.startswith(("win_", "r_long", "r_short"))]]
    f["symbol"] = f["symbol"].astype(str); f["date"] = f["date"].astype(str)
    f = f[(f.date >= lo) & (f.date <= hi)]
    B.no_locked(f["date"].unique())
    if not len(f):
        return pd.DataFrame()
    f = f.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    f = add_cols(f, dfe, rv, smap, pers)
    return W.raw_hits(f, f, inv, mods)
