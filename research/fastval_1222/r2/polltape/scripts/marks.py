"""1-minute closes (session packs) for every candidate symbol-day, for open-mark latch rebuild (B2). Small cache."""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import *
C = pd.read_parquet(HERE + "/data/cand.parquet")
out = []
for d, g in C.groupby("date"):
    f = f"{ROOT}/rstore/packs/1min-{d}.parquet"
    if not os.path.exists(f):
        print("missing pack", d); continue
    x = pd.read_parquet(f, columns=["symbol", "ts", "close"], filters=[("symbol", "in", sorted(set(g.symbol)))])
    x["date"] = d
    x["mm"] = x.ts.dt.tz_convert(NY).dt.hour * 60 + x.ts.dt.tz_convert(NY).dt.minute
    out.append(x[["date", "symbol", "mm", "close"]])
M = pd.concat(out, ignore_index=True)
M.to_parquet(HERE + "/data/marks_1min.parquet")
print(len(M), M.date.nunique())
