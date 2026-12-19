"""UP1218 build: score the 24 pre-registered configs (PREREG.md) on the 2-year lab frames. Educational only - not financial advice."""
import sys, glob, numpy as np, pandas as pd, pyarrow.dataset as ds
sys.path.insert(0, "<scratch>/code")
from mcf.research.gates import lab_trades, prod_r, tod_cost_mult
D = "/home/user/MCF/research/history2y/data"
W = "<scratch>/work/build"
LOCKED = {"2024-11", "2024-12", "2025-01", "2025-02"}
COLS = ["symbol", "date", "tod", "close", "atr_d", "adv20", "gap", "fromOpen", "vwapDistPct", "rsi5", "sma20_slope_pct",
        "dist_hod_atr", "volumeRatio", "pricePosition", "dist_pdh_atr", "buyPressure", "flow3",
        "r_long_t1s1", "win_long_t1s1", "r_long_t1s05", "win_long_t1s05"]

def masks(df):
    c = lambda k: df[k].to_numpy(float)
    tod = df["tod"].to_numpy()
    key = df["symbol"].astype(str).to_numpy() + "|" + df["date"].astype(str).to_numpy()
    new = np.r_[True, key[1:] != key[:-1]]
    pp = np.r_[np.nan, c("dist_pdh_atr")[:-1]]; pp[new] = np.nan
    base = (c("adv20") >= 50e6) & (c("close") >= 5) & (np.abs(c("gap")) < 20) & (c("atr_d") > 0)
    w = lambda a, b: (tod >= a) & (tod <= b)
    with np.errstate(invalid="ignore"):
        M = {
         "UP-VWAPPB": (c("fromOpen") >= 1.0) & (c("gap") >= 0) & (c("vwapDistPct") >= 0) & (c("vwapDistPct") <= 0.25) & (c("rsi5") <= 40) & (c("sma20_slope_pct") > 0) & w(1030, 1400),
         "UP-HODBRK": (c("dist_hod_atr") <= 0.02) & (c("fromOpen") >= 1.0) & (c("volumeRatio") >= 1.5) & (c("vwapDistPct") >= 0.3) & (c("vwapDistPct") <= 2.5) & w(1030, 1300),
         "UP-RSDIP": (c("fromOpen") >= 1.5) & (c("rsi5") <= 30) & (c("vwapDistPct") > 0) & (c("pricePosition") <= 0.5) & w(1030, 1430),
         "UP-GAPHOLD": (c("gap") >= 2.0) & (c("fromOpen") >= 0) & (c("vwapDistPct") > 0) & (c("adv20") >= 100e6) & w(1030, 1100),
         "UP-PDHBRK": (c("dist_pdh_atr") <= 0) & (pp > 0) & (c("fromOpen") > 0) & (c("volumeRatio") >= 1.2) & w(1030, 1400),
         "UP-TRENDPM": (c("fromOpen") >= 1.0) & (c("vwapDistPct") >= 0.5) & (c("sma20_slope_pct") >= 0.1) & (c("buyPressure") > 0) & (c("flow3") > 0) & w(1200, 1400),
        }
    return {k: v & base for k, v in M.items()}, base & w(1030, 1430)

trades, rnd, ctxs = [], [], []
for p in sorted(glob.glob(D + "/frames/month=*")):
    m = p.split("=")[1]
    if m in LOCKED:
        continue
    df = ds.dataset(p, format="parquet").to_table(columns=COLS).to_pandas()
    df["date"] = pd.to_datetime(df["date"]).dt.date
    df = df.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    M, rb = masks(df)
    for g in ("t1s1", "t1s05"):
        for k, mk in M.items():
            tr = lab_trades(df, mk, "long", g); tr["setup"] = k; tr["geom"] = g; trades.append(tr)
        # random: every-name long at each (date, bar) - mean production R
        x = df[rb & np.isfinite(df[f"r_long_{g}"].to_numpy(float))]
        r = prod_r(x[f"r_long_{g}"].to_numpy(float), x[f"win_long_{g}"].to_numpy(float), x["close"].to_numpy(float),
                   x["atr_d"].to_numpy(float), g, tod=x["tod"].to_numpy(float))
        rr = pd.DataFrame({"date": x["date"].values, "tod": x["tod"].values, "r": r}).groupby(["date", "tod"])["r"].agg(["mean", "size"]).reset_index()
        rr["geom"] = g; rnd.append(rr)
    cp = f"{D}/context/month={m}.parquet"
    c = pd.read_parquet(cp, columns=["date", "tod", "spy_fo"]); c["date"] = pd.to_datetime(c["date"]).dt.date; ctxs.append(c)
    print(m, len(df), flush=True)
pd.concat(trades).to_parquet(f"{W}/trades.parquet")
pd.concat(rnd).to_parquet(f"{W}/random.parquet")
pd.concat(ctxs).to_parquet(f"{W}/spyfo.parquet")
