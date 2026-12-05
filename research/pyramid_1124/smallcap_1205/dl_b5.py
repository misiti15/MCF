"""5-minute bars (04:00-16:00 ET) for the selected in-play name-days, one parquet per session, plus a fixed random
control sample of NON-selected universe name-days (seed 1205, 3,000 name-days) for the superset check.
Order: T3, T2, P24, P25. Resumable. Educational only - not financial advice."""
import sys, time, shutil, pandas as pd, numpy as np, sclib as L
S = L.SCD; OUT = S / "b5"; OUT.mkdir(exist_ok=True)
a = pd.read_parquet(S / "dfeat.parquet", columns=["date", "sym", "uni", "sel", "win"])
a = a[a.uni & (a.win != "OUT")]
ctrl = a[~a.sel].sample(3000, random_state=1205)
ctrl[["date", "sym"]].to_parquet(S / "ctrl_sample.parquet", index=False)
need = pd.concat([a[a.sel][["date", "sym", "win"]], ctrl[["date", "sym", "win"]]])
order = {"T3": 0, "T2": 1, "P24": 2, "P25": 3}
days = sorted(need.date.unique(), key=lambda d: (order[need.loc[need.date == d, 'win'].iloc[0]] if False else 0, d))
by = need.groupby("date").sym.apply(lambda s: sorted(set(s)))
days = sorted(by.index, key=lambda d: (order[L.WIN and [k for k, (x, y) in L.WIN.items() if x <= d <= y][0]], d))
t0 = time.time(); n = 0
for d in days:
    p = OUT / f"{d}.parquet"
    if p.exists(): continue
    L.assert_open(d)
    if shutil.disk_usage("/").free < 6e9:
        print("DISK GUARD stop", flush=True); sys.exit(1)
    df = L.bars5(d, by[d])
    df["sym"] = df.sym.astype("category")
    df.to_parquet(p, index=False, compression="zstd")
    n += 1
    if n % 25 == 0:
        print(d, len(by[d]), len(df), f"{time.time()-t0:.0f}s", L.STATS, flush=True)
print("done", n, f"{time.time()-t0:.0f}s", L.STATS, flush=True)
