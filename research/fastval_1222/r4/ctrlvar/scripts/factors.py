"""Build daily market factors F1-F6 (+ day-type dummies). Educational only - not financial advice."""
import os, numpy as np, pandas as pd
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = pd.read_parquet(W + "/data/daily.parquet")
D["date"] = pd.to_datetime(D.t, utc=True).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
assert not ((D.date >= "2024-11-01") & (D.date <= "2025-02-28")).any()
D = D.sort_values(["symbol", "date"])
D["pc"] = D.groupby("symbol").c.shift(1)
D["pdate"] = D.groupby("symbol").date.shift(1)
# no prior-close across the locked gap
D.loc[(D.pdate <= "2024-10-31") & (D.date >= "2025-03-01"), "pc"] = np.nan
D["gap"] = D.o / D.pc - 1; D["c2c"] = D.c / D.pc - 1; D["o2c"] = D.c / D.o - 1
SEC = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC"]
ETF = SEC + ["SPY", "QQQ", "IWM"]
U = D[~D.symbol.isin(ETF) & D.pc.notna()]
br = U.groupby("date").agg(F4=("gap", lambda g: (g > .01).mean() - (g < -.01).mean()),
                           F5=("c2c", lambda g: (g > 0).mean() - (g < 0).mean()), nU=("gap", "size"))
F6 = D[D.symbol.isin(SEC)].groupby("date").o2c.std().rename("F6") * 100
spy = D[D.symbol == "SPY"].set_index("date")
S5 = pd.read_parquet(W + "/data/spy5.parquet")
S5["ts"] = pd.to_datetime(S5.t, utc=True).dt.tz_convert("America/New_York")
S5["date"] = S5.ts.dt.strftime("%Y-%m-%d"); S5["hm"] = S5.ts.dt.strftime("%H:%M")
o930 = S5[S5.hm == "09:30"].set_index("date").o; c945 = S5[S5.hm == "09:45"].set_index("date").c
F = pd.DataFrame({"F1": spy.gap * 100, "F2": (c945 / o930 - 1) * 100, "F3": (spy.c / c945 - 1) * 100}).join(br).join(F6)
F["dt_gapup"] = (F.F1 > .30).astype(float); F["dt_gapdn"] = (F.F1 < -.30).astype(float)
F["dt_up"] = (F.F2 > .20).astype(float); F["dt_dn"] = (F.F2 < -.20).astype(float)
F = F.dropna(subset=["F1", "F2", "F3", "F4", "F5", "F6"])
F.index.name = "date"
F.to_parquet(W + "/data/factors.parquet")
hist = F[F.index <= "2026-10-05"]
print(len(F), len(hist), F.index.min(), F.index.max())
print(hist.describe().T.round(3))
print(F[F.index >= "2026-10-06"].describe().T.round(3))
