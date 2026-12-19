"""SPY/QQQ early-state table (UP1218 Study B). Market-only statistics. Educational only - not financial advice."""
import sys, pandas as pd, numpy as np
H = "/tmp/claude-0/s/804116598332/scratchpad/wbt/root/data/cache_hist/1Min"
out = []
for sym in ("SPY", "QQQ"):
    df = pd.read_parquet(f"{H}/{sym}.parquet")
    if not isinstance(df.index, pd.DatetimeIndex):
        df = df.set_index(df.columns[0])
    idx = df.index.tz_convert("America/New_York") if df.index.tz is not None else df.index.tz_localize("UTC").tz_convert("America/New_York")
    df.index = idx
    hm = idx.hour * 100 + idx.minute
    rth = df[(hm >= 930) & (hm < 1600)].copy()
    rth["d"] = rth.index.date; rth["hm"] = rth.index.hour * 100 + rth.index.minute
    s = str
    rth = rth[(rth.d.astype(s) < "2024-11-01") | (rth.d.astype(s) > "2025-02-28")] if False else rth
    g = rth.groupby("d")
    close = g["close"].last()
    rows = []
    for d, x in g:
        x = x.set_index("hm")
        rows.append(dict(date=d, open=x["open"].iloc[0],
            c0949=x.loc[x.index <= 949, "close"].iloc[-1], minc20=x.loc[x.index <= 949, "close"].min(),
            minc30=x.loc[x.index <= 959, "close"].min(), maxh30=x.loc[x.index <= 959, "high"].max(),
            minc60=x.loc[x.index <= 1029, "close"].min(), close=x["close"].iloc[-1]))
    t = pd.DataFrame(rows).sort_values("date")
    t["pc"] = t["close"].shift(1)
    t = t.dropna()
    t[f"S1"] = (t.open > t.pc) & (t.minc30 > t.pc)
    t["S2"] = t.c0949 > t.pc
    t["S3"] = t.minc20 > t.pc
    t["S4"] = t.maxh30 > t.pc
    t["S5"] = (t.open > t.pc) & (t.minc60 > t.pc)
    t["S6"] = (t.c0949 > t.pc) & (t.c0949 > t.open)
    t["sym"] = sym
    out.append(t)
T = pd.concat(out)
# never keep the locked block
ds = T.date.astype(str)
T = T[((ds < "2024-11-01") | (ds > "2025-02-28")) & (ds >= "2024-10-01")]
T.to_csv(sys.argv[1], index=False)
print(T.groupby("sym")[["S1","S2","S3","S4","S5","S6"]].mean().round(3), T.groupby("sym").size(), T.date.min(), T.date.max())
