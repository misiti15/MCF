"""Every-name long entries at fixed times from the 2-year lab frames (existing lab outcomes), LR8 per-share costs.
Writes one row per (date, time) with the day-mean R for G1 and G2 and n names. Locked months never read.
Educational only - not financial advice."""
import sys, glob, numpy as np, pandas as pd, pyarrow.dataset as ds
F = "/tmp/claude-0/s/804116598332/scratchpad/wbt/root/research/history2y/data/frames"
LOCKED = {"2024-11", "2024-12", "2025-01", "2025-02"}
TIMES = [1000, 1030, 1100, 1300]
cols = ["symbol", "date", "tod", "close", "atr_d", "adv20", "win_long_t1s1", "r_long_t1s1"]
rows = []
DLY = pd.read_parquet("/tmp/claude-0/s/804116598332/scratchpad/wbt/root/research/history2y/data/daily.parquet", columns=["symbol", "date", "close"]).rename(columns={"close": "c1555"})
DLY["date"] = pd.to_datetime(DLY["date"]).dt.date
for p in sorted(glob.glob(F + "/month=*")):
    m = p.split("=")[1]
    if m in LOCKED:
        continue
    t = ds.dataset(p, format="parquet").to_table(columns=cols, filter=ds.field("tod").isin(TIMES)).to_pandas()
    t["date"] = pd.to_datetime(t["date"]).dt.date
    e = t.merge(DLY, on=["symbol", "date"], how="inner")
    e = e[(e.adv20 >= 20e6) & (e.close >= 5) & (e.atr_d > 0)].dropna(subset=["r_long_t1s1"])
    P = e.close.values; R = 0.25 * e.atr_d.values
    # G1: lab t1s1 gross (add back the lab's 1c/side), then LR8 per-share costs
    gross = e.r_long_t1s1.values + 0.02 / R
    win = e.win_long_t1s1.values == 1
    stop = (~win) & (gross <= -0.999)
    exitc = np.where(win, 0.0, np.where(stop, np.maximum(0.02, 4e-4 * P), np.maximum(0.01, 1e-4 * P)))
    e["g1"] = gross - (1e-4 * P + exitc) / R
    # G2: hold to the session close (daily close; frames stop at 15:00), R = 1 daily ATR
    A = e.atr_d.values
    e["g2"] = (e.c1555.values - P) / A - (1e-4 * P + np.maximum(0.01, 1e-4 * P)) / A
    g = e.groupby(["date", "tod"]).agg(n=("g1", "size"), g1=("g1", "mean"), g2=("g2", "mean"), g1w=("g1", lambda s: (s > 0).mean()))
    rows.append(g.reset_index())
    print(m, len(e), flush=True)
D = pd.concat(rows)
D.to_csv(sys.argv[1], index=False)
