"""STEADY-1201: the M4 low-cost-zone name list (rule in PREREG.md), from out/costmap_symbols.csv (FIT descriptive data).
Educational only - not financial advice."""
import os
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
T = pd.read_csv(HERE + "/out/costmap_symbols.csv")
fresh = {f[:-8] for f in os.listdir("/home/user/MCF/data/cache_fresh/1Min")}
T = T[T.symbol.isin(fresh) & (T.price >= 5) & (T.dollar_vol_m >= 20)].sort_values("livel_mkt_3.0")
z = T[T["livel_mkt_3.0"] <= 0.04]
pick = z if len(z) >= 40 else T.head(40)
open(HERE + "/lcz_names.txt", "w").write("\n".join(pick.symbol) + "\n")
print(len(z), "names at <= 0.04R;", len(pick), "used;", pick[["symbol", "price", "atr5_bps", "livel_mkt_3.0"]].head(10).to_string())
