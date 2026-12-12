"""top20 1212 deep set: (1) live split by account and by rule era (before ARENA-U2 12-02 / from 12-02; HALT-SCALE-1202
from 12-03), (2) 2-year backtest second opinion from the round-5 engine base books (research/pockets_1205: r5lib / evalx /
bench10, T3 2021-01-04..2022-12-30 and T2 2023-01-03..2024-09-13, as-is parents, column r8 = LR8 cost basis). No new
simulator; the locked block 2024-11-01..2025-02-28 is outside both windows and is asserted absent.
Usage: python conditions_deep_1212.py <scratch> <basebook dir>. Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

S, BB = Path(sys.argv[1]), Path(sys.argv[2]); OUT = Path(__file__).resolve().parent
DEEP = ["ULT-HV1-etf-late-pop-fade-short-X", "MF3-open-flowsell-rsi5hi", "MF1-945-flowsell-vwapup",
        "RW6G1-ns2-up3-vwap2sd-short-FD", "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4", "L3-gap-slope-fromopen-FD",
        "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD"]
T = pd.read_parquet(S / "live_feat.parquet")
txt = ["Educational only - not financial advice. Live = paper trades 10-06..12-11 (LR8 basis); 2y = 2-year backtest, round-5 engine base book, LR8 (r8).", ""]
for s in DEEP:
    d = T[T.strategy == s]
    txt.append(f"=== {s}: live n {len(d)}, avg {d.r_multiple.mean():+.3f}R")
    era = np.where(d.date < "2026-12-02", "pre-ARENA (<12-02)", "ARENA (>=12-02)")
    txt.append(d.groupby(era).r_multiple.agg(["size", "mean", "sum"]).round(3).to_string())
    txt.append(d.groupby("acct").r_multiple.agg(["size", "mean", "sum"]).round(3).to_string())
    dd = d.groupby("date").r_multiple.sum().sort_values()
    txt.append("worst 3 days: " + ", ".join(f"{k} {v:+.1f}R" for k, v in dd.head(3).items()) +
               " | best 3: " + ", ".join(f"{k} {v:+.1f}R" for k, v in dd.tail(3)[::-1].items()))
    txt.append("")
rows = []
for w in ("t3", "t2"):
    B = pd.read_parquet(BB / f"{w}_basebook.parquet")
    B = B[B.setup.astype(str).isin(DEEP)].copy()
    assert not ((B.date >= "2024-11-01") & (B.date <= "2025-02-28")).any()
    B["spyb"] = np.where(B.spy_fo > 0.10, "above", np.where(B.spy_fo < -0.10, "below", "flat"))
    B["todb"] = pd.cut(B.tod, [0, 1030, 1130, 1300, 1400, 1700], right=False,
                       labels=["0950-1030", "1030-1130", "1130-1300", "1300-1400", "1400-1600"]).astype(str)
    g = B.gap * 100
    B["gapb"] = pd.cut(g, [-1e9, -3, -1, 1, 3, 1e9], labels=["<-3", "-3..-1", "-1..+1", "+1..+3", ">+3"]).astype(str)
    B["advb"] = pd.cut(B.adv20, [0, 1e8, 3e8, 1e9, 1e15], right=False, labels=["<100M", "100-300M", "300M-1B", ">=1B"]).astype(str)
    B["pxb"] = pd.cut(B.entry, [0, 20, 50, 150, 1e9], right=False, labels=["<20", "20-50", "50-150", ">=150"]).astype(str)
    B["atrb"] = pd.cut(B.atrp * 100, [0, 2, 3.5, 5, 1e9], right=False, labels=["<2", "2-3.5", "3.5-5", ">=5"]).astype(str)
    for s, x in B.groupby(B.setup.astype(str)):
        rows.append(dict(setup=s, win=w.upper(), dim="all", bucket="all", n=len(x), avg=x.r8.mean()))
        for dim in ("spyb", "todb", "gapb", "advb", "pxb", "atrb"):
            for k, y in x.groupby(dim):
                rows.append(dict(setup=s, win=w.upper(), dim=dim, bucket=k, n=len(y), avg=y.r8.mean()))
H = pd.DataFrame(rows)
P = H.pivot_table(index=["setup", "dim", "bucket"], columns="win", values=["n", "avg"]).round(3)
P.columns = [f"{a}_{b}" for a, b in P.columns]
P.to_csv(OUT / "hist_deep_buckets_1212.csv")
txt.append("2-year backtest (round-5 engine base book, LR8 r8) by bucket, T3 / T2:")
with pd.option_context("display.width", 200, "display.max_rows", 500):
    txt.append(P.to_string())
(OUT / "deep_out_1212.txt").write_text("\n".join(txt))
print("\n".join(txt))
