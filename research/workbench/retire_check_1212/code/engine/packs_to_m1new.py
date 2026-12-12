"""Session packs (GitHub Release bars-2026-12, RTH 1-minute SIP, one file per session) -> WBT/m1new/<SYM>.parquet for the
lab universe (format of fetch_new.py). Usage: cwd = engine root; python packs_to_m1new.py PACKDIR. Educational only."""
import os, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path.cwd()))
from mcf.data.bars import normalize, rth  # noqa
W = Path(os.environ["WBT"]); OUT = W / "m1new"; OUT.mkdir(exist_ok=True)
U = set(Path(W, "universe.txt").read_text().split())
x = pd.concat([pd.read_parquet(p) for p in sorted(Path(sys.argv[1]).glob("1min-*.parquet"))], ignore_index=True)
x = x[x.symbol.isin(U)]
n = 0
for s, g in x.groupby("symbol"):
    df = g.set_index(pd.DatetimeIndex(pd.to_datetime(g.ts, utc=True)))[["open", "high", "low", "close", "volume"]].sort_index()
    df = rth(normalize(df)).astype("float32")
    df.to_parquet(OUT / f"{s}.parquet", compression="zstd"); n += 1
print("symbols", n, "of", len(U), "rows", len(x), x.ts.min(), x.ts.max())
