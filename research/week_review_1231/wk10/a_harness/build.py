"""WK-10 A build: per symbol-day open-window facts (09:30-09:44 / 09:49), the Move Hunt catalogue inputs (best 5-min decision
point per side, 09:35..15:00, 90-min forward window capped 15:55) and the after-09:50 excursions, from the 2-year 1-minute
history cache. Also the MOVEHUNT_1127 K6 raw inputs (for WK-10 B's FIT standardisation). Locked block never read.
Usage: python build.py <cache_hist/1Min dir> <out_dir> [workers]. Educational only - not financial advice."""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as pads

TZ = "America/New_York"; LOCK = ("2024-11-01", "2025-02-28")
DEC = np.arange(5, 331, 5)                     # decision bar closes 09:35..15:00 (minutes after 09:30)


def load(p):
    f = pads.field("__index_level_0__")
    flt = (f < pd.Timestamp(LOCK[0], tz=TZ)) | (f >= pd.Timestamp("2025-03-01", tz=TZ))
    b = pads.dataset(str(p), format="parquet").to_table(filter=flt).to_pandas()
    if "__index_level_0__" in b.columns:
        b = b.set_index("__index_level_0__")
    b.index = pd.DatetimeIndex(b.index).tz_convert(TZ)
    return b.sort_index()


def nmax(a):
    return np.where(np.isfinite(a).any(1), np.nanmax(np.where(np.isfinite(a), a, -np.inf), 1), np.nan)


def nmin(a):
    return np.where(np.isfinite(a).any(1), np.nanmin(np.where(np.isfinite(a), a, np.inf), 1), np.nan)


def job(p):
    sym = p.stem
    try:
        b = load(p)
        if len(b) < 1000:
            return None
        mm = (b.index.hour * 60 + b.index.minute).to_numpy() - 570
        k = (mm >= 0) & (mm < 390); b = b[k]; mm = mm[k]
        ds = b.index.date.astype(str)
        assert not ((ds >= LOCK[0]) & (ds <= LOCK[1])).any(), "locked block row found"
        days, di = np.unique(ds, return_inverse=True); nd = len(days)
        G = {}
        for c in ("open", "high", "low", "close", "volume"):
            g = np.full((nd, 390), np.nan); g[di, mm] = b[c].to_numpy(float); G[c] = g
        O, H, L, C, V = (G[c] for c in ("open", "high", "low", "close", "volume"))
        Cf = pd.DataFrame(C).ffill(axis=1).to_numpy()                     # last close at or before each minute
        first = np.argmax(np.isfinite(O), 1)
        r = pd.DataFrame({"symbol": sym, "date": days})
        r["open"] = O[np.arange(nd), first]; r["first_mm"] = first
        r["d_high"] = nmax(H); r["d_low"] = nmin(L); r["d_close"] = Cf[:, -1]
        r["dvol"] = np.nansum(C * V, 1); r["last_mm"] = 389 - np.argmax(np.isfinite(C[:, ::-1]), 1)
        r["n15"] = np.isfinite(C[:, :15]).sum(1); r["n20"] = np.isfinite(C[:, :20]).sum(1)
        r["p45"] = Cf[:, 14]; r["p50"] = Cf[:, 19]
        r["h10"] = nmax(H[:, :10]); r["l10"] = nmin(L[:, :10])
        r["h15"] = nmax(H[:, :15]); r["l15"] = nmin(L[:, :15]); r["v15"] = np.nansum(V[:, :15], 1)
        tp = (H[:, :15] + L[:, :15] + C[:, :15]) / 3
        r["vwap15"] = np.nansum(tp * V[:, :15], 1) / np.where(r.v15 > 0, r.v15, np.nan)
        r["h20"] = nmax(H[:, :20]); r["l20"] = nmin(L[:, :20]); r["v20"] = np.nansum(V[:, :20], 1)
        for e in (95, 100, 105, 110, 385):                                 # windows from the 09:50 bar
            r[f"hi_{e}"] = nmax(H[:, 20:e]); r[f"lo_{e}"] = nmin(L[:, 20:e])
        up = np.full((nd, len(DEC)), np.nan); dn = np.full((nd, len(DEC)), np.nan)
        for j, m in enumerate(DEC):
            e = min(m + 90, 385); dec = Cf[:, m - 1]
            up[:, j] = nmax(H[:, m:e]) - dec; dn[:, j] = dec - nmin(L[:, m:e])
        ok = np.isfinite(up).any(1) & np.isfinite(dn).any(1)
        ju = np.argmax(np.where(np.isfinite(up), up, -np.inf), 1); jd = np.argmax(np.where(np.isfinite(dn), dn, -np.inf), 1)
        r["up_move"] = np.where(ok, up[np.arange(nd), ju], np.nan); r["up_mm"] = DEC[ju]
        r["dn_move"] = np.where(ok, dn[np.arange(nd), jd], np.nan); r["dn_mm"] = DEC[jd]
        # MOVEHUNT daily feats (research/movehunt_1127/build.py daily_feats), reset across holes > 7 days
        dd = pd.to_datetime(r.date); seg = (dd.diff().dt.days.fillna(99) > 7).cumsum()
        pc = r.groupby(seg).d_close.shift(1)
        tr = (np.maximum(r.d_high, pc) - np.minimum(r.d_low, pc)).where(pc.notna(), r.d_high - r.d_low)
        g = lambda x: x.groupby(seg)  # noqa: E731
        r["prev_close"] = pc
        r["atr_mh"] = g(tr).transform(lambda x: x.shift(1).rolling(14, min_periods=14).mean())
        r["adv20_mh"] = g(r.dvol).transform(lambda x: x.shift(1).rolling(20, min_periods=20).mean())
        r["v20_med"] = g(r.v20).transform(lambda x: x.shift(1).rolling(20, min_periods=15).median())
        r["v15_med"] = g(r.v15).transform(lambda x: x.shift(1).rolling(20, min_periods=15).median())
        r["pdr_raw"] = g(r.d_high - r.d_low).shift(1)
        return r
    except Exception as ex:  # noqa: BLE001
        print("ERR", sym, ex, flush=True); return None


if __name__ == "__main__":
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    nw = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    with Pool(nw) as pool:
        parts = [x for x in pool.imap_unordered(job, sorted(src.glob("*.parquet")), chunksize=8) if x is not None]
    df = pd.concat(parts, ignore_index=True)
    assert not df.date.between(*LOCK).any()
    df.to_parquet(out / "days.parquet", index=False); print(len(df), df.symbol.nunique(), df.date.nunique(), df.date.min(), df.date.max())
