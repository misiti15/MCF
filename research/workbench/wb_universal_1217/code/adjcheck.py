"""WB-U-1217 copy of wb_top25_1216 adjcheck.py (reads the 1216 cache + WBT/m1x). Split-adjustment consistency between the lab frames and the 1-minute cache used by the walk: for every raw-hit row,
the 5-minute frame close (bar ending at tod) must equal the close of the last 1-minute bar inside it (minutes tod-5..tod-1).
Symbol-days that disagree by > 0.5% (a split / adjustment after the frames were built) are listed in WBT/adj_bad.parquet;
evalx.load_hits drops those raw hits for parent AND copy alike (same rule both sides, screen and scoring).
Usage: python adjcheck.py WBT [CACHE_DIR (default WBT/m1)] [MIN_DATE]. Educational only - not financial advice."""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
SP = Path(sys.argv[1])
H = pd.concat([pd.read_parquet(p, columns=["symbol", "date", "tod", "entry"]) for p in sorted(glob.glob(str(SP / "raw/raw_*.parquet")))])
H = H.drop_duplicates(["symbol", "date", "tod"])
C = Path(sys.argv[2]) if len(sys.argv) > 2 else SP / "m1"
if len(sys.argv) > 3:
    H = H[H.date >= sys.argv[3]]
bad = []; tot = 0
for s, g in H.groupby("symbol"):
    ps = [d / f"{s}.parquet" for d in (C, SP / "m1x") if (d / f"{s}.parquet").exists()]   # WB-U-1217: union with m1x
    if not ps:
        bad.append(g[["symbol", "date"]].drop_duplicates().assign(why="no 1-minute bars")); continue
    b = pd.concat([pd.read_parquet(p, columns=["close"]) for p in ps]); b = b[~b.index.duplicated()]
    b.index = pd.DatetimeIndex(b.index).tz_convert("America/New_York")
    m = (b.index.hour * 60 + b.index.minute).to_numpy()
    bk = pd.DataFrame({"date": b.index.date.astype(str), "m": m, "c": b.close.to_numpy(float)})
    q = g.assign(m=(g.tod // 100) * 60 + g.tod % 100 - 1)[["date", "m", "entry"]].reset_index(drop=True)
    q["date"] = q.date.astype(str)
    r = np.full(len(q), np.nan)
    for lag in range(5):   # last 1-minute bar inside the 5-minute bar
        z = q.assign(m=q.m - lag).merge(bk, on=["date", "m"], how="left").c.to_numpy()
        fill = np.isnan(r) & ~np.isnan(z)
        r[fill] = np.abs(z[fill] / q.entry.to_numpy(float)[fill] - 1)
    tot += len(g)
    x = g[(r > 0.005) | np.isnan(r)]
    if len(x):
        bad.append(x[["symbol", "date"]].drop_duplicates().assign(why="close mismatch > 0.5% or missing minute"))
B = pd.concat(bad, ignore_index=True) if bad else pd.DataFrame(columns=["symbol", "date", "why"])
B.to_parquet(SP / "adj_bad.parquet")
print("raw-hit rows checked", tot, "bad symbol-days", len(B), B.groupby("why").size().to_dict(), B.symbol.value_counts().head(15).to_dict())
