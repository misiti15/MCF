"""A2 summary: per-name spread table by DTE bucket x delta bucket from the 12-04 snapshot + liquidity lists.
Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
D = Path(sys.argv[1]); live = pd.read_parquet(sys.argv[2])
R = pd.read_parquet(D / "snap_contracts_20261204.parquet")
R["ad"] = R.delta.abs()
R["db"] = pd.cut(R.ad, [0.08, 0.22, 0.40, 0.60, 0.80], labels=["0.15", "0.3", "0.5", "0.7"]).astype(str)
R["eb"] = np.where(R.dte <= 7, "W", np.where((R.dte >= 14) & (R.dte <= 28), "M", "other"))
R = R[R.eb != "other"]
ETF = set(pd.read_csv("/home/user/MCF/data/universe.csv").query("is_etf == True").symbol) if "is_etf" in pd.read_csv("/home/user/MCF/data/universe.csv", nrows=1).columns else set()
tab = R[R.db != "nan"].groupby(["under", "eb", "db"]).agg(spr=("spr", "median"), n=("spr", "size"), vol=("vol", "sum")).reset_index()
tab.to_csv(D / "spread_table.csv", index=False)
atm = tab[(tab.db == "0.5")].pivot(index="under", columns="eb", values="spr")
volw = R[R.eb == "W"].groupby("under").vol.sum()
spot = R.groupby("under").spot.first(); dv = R.groupby("under").dvol_stock.first()
S = pd.DataFrame({"atm_W": atm.get("W"), "atm_M": atm.get("M"), "optvol_W_pm5": volw, "spot": spot, "stock_dvol": dv})
S["has_weekly"] = S.atm_W.notna()
lt = live.groupby("symbol").size(); S["live_trades"] = lt.reindex(S.index).fillna(0).astype(int)
S["etf"] = S.index.isin(ETF)
def cls(r):
    x = r.atm_W if pd.notna(r.atm_W) else np.nan
    if pd.isna(x): return "no weekly"
    return "A (<=3%)" if x <= 3 else "B (3-6%)" if x <= 6 else "C (6-10%)" if x <= 10 else "D (>10%: don't)"
S["list"] = S.apply(cls, axis=1)
S["pxb"] = pd.cut(S.spot, [0, 10, 20, 50, 100, 250, 1e9], labels=["<10", "10-20", "20-50", "50-100", "100-250", "250+"])
S.sort_values("atm_W").to_csv(D / "liquidity_by_name.csv")
print("names", len(S), "ETF flagged", S.etf.sum()); print(S.list.value_counts())
print(S.groupby(["pxb", "etf"], observed=True).agg(n=("atm_W", "size"), med_atm_W=("atm_W", "median"), A=("list", lambda x: (x == "A (<=3%)").sum())))
print(S.sort_values("atm_W").head(60)[["atm_W", "atm_M", "optvol_W_pm5", "spot", "live_trades"]].round(2).to_string())
