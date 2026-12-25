"""B12: 5-minute closes 09:50..15:55 (day x bar x symbol) and 20-day dollar volume known before the day, for lib.stock_excess. Output close5_<rg>.npy + close5_<rg>_meta.npz.
Usage: MCF_ROOT=.. B12_DATA=.. python stocks.py old|new. Educational only - not financial advice."""
import sys
import numpy as np, pandas as pd
import lib
rg = sys.argv[1]; T = pd.read_parquet(lib.DATA / f"bars_{rg}.parquet", columns=["day"]); days = np.sort(T.day.unique()); names = open(lib.Path(__file__).resolve().parents[4] / "research/lab_symbols.txt").read().split()
C = np.lib.format.open_memmap(lib.DATA / f"close5_{rg}.npy", "w+", np.float32, (len(days), 74, len(names))); C[:] = np.nan; A = np.full((len(days), len(names)), np.nan, np.float32)
for j, s in enumerate(names):
    f = lib.DATA / f"5Min_{rg}" / f"{s.replace('/', '_')}.parquet"
    if not f.exists(): continue
    d = pd.read_parquet(f, columns=["ts", "close", "volume"]).drop_duplicates("ts")
    if len(d) < 300: continue
    day = ((d.ts.dt.tz_localize(None).dt.normalize() - lib.D0).dt.days).to_numpy(); dv = pd.Series(d.close.to_numpy(float) * d.volume.to_numpy(float)).groupby(day).sum(); A[:, j] = dv.shift(1).rolling(20, min_periods=5).mean().reindex(days)
    b = ((d.ts.dt.hour * 60 + d.ts.dt.minute).to_numpy() + 5 - 590) // 5; r = np.searchsorted(days, day); ok = (b >= 0) & (b < 74) & (r < len(days)); ok[ok] &= days[r[ok]] == day[ok]; C[r[ok], b[ok], j] = d.close.to_numpy(np.float32)[ok]
    if j % 200 == 0: print(rg, j, flush=True)
C.flush(); np.savez(lib.DATA / f"close5_{rg}_meta.npz", days=days, adv=A); print(rg, C.shape)
