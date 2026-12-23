# per-poll busy time D[k-1] = t[k] - floor_min(t[k-1]) - 63 s (runner.run sleep rule); C = D - fetch. Educational only.
import pandas as pd, numpy as np
O = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r3/pollcost/out/"
df = pd.read_parquet(O + "polls_raw.parquet")
g = df.groupby(["account", "day"])
nxt = g.ts.shift(-1)
df["D"] = (nxt - df.ts.dt.floor("1min")).dt.total_seconds() - 63
df["C"] = df.D - df.ms / 1000
lmm = df.lm.fillna("00:00").str[-2:].astype(int)
df["dec"] = (lmm % 5 == 4).astype(int)
tt = df.t
keep = (tt >= "09:35:00") & (tt <= "15:50:00") & nxt.notna() & (nxt.dt.strftime("%H:%M:%S") <= "15:50:00") \
    & (df.D >= 0) & (df.D <= 600)
print("records", len(df), "kept", int(keep.sum()), "D<0", int((df.D < 0).sum()), "D>600", int((df.D > 600).sum()))
k = df[keep].copy()
k.to_parquet(O + "polls_D.parquet")
s = k.groupby(["account", "dec"]).agg(polls=("D", "size"), D_med=("D", "median"), C_med=("C", "median"),
                                      C_p90=("C", lambda x: x.quantile(.9)), fetch_med=("ms", "median")).round(1)
print(s.to_string())
