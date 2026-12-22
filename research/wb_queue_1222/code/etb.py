"""ETB rate for the short filter (shorts need >= 90%): per symbol, the share of recorded mornings (mcf-data-borrow
records, borrow/<date>.csv.gz) on which it was shortable AND easy to borrow, over the mornings it was recorded.
Same method as WB-TOP30-1204 (reproduces its etb_rate.parquet exactly on its 6 files 11-04..12-04); this round uses
every record through 2026-12-14 (10 files). Usage: python etb.py BORROWDIR OUT.parquet. Educational only."""
import glob, sys
import pandas as pd
xs = []
for p in sorted(glob.glob(sys.argv[1] + "/*.csv.gz")):
    x = pd.read_csv(p, usecols=["symbol", "shortable", "easy_to_borrow"])
    xs.append(x.assign(ok=((x.shortable == 1) & (x.easy_to_borrow == 1)).astype(float)).set_index("symbol").ok)
r = pd.concat(xs, axis=1).mean(axis=1).rename("rate").to_frame()
r.index.name = "symbol"
r.to_parquet(sys.argv[2]); print(len(xs), "files", len(r), "symbols")
