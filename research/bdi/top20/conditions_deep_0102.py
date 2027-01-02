"""top20 0102 deep set (copy of conditions_deep_1226.py; live 10-06..12-31, all nine non-GEN accounts; eras pre-ARENA / 12-02..12-20 / 12-21..12-27 (FRIDAY-1218, ROT-B7, GEN fills) / 12-28..12-31 (ROT-B8, GEN-WEEKLY-1227, GY-MOVE-1228, GEN-EXTRA); WB copies have no own 2y list (parent book shown under the parent); 1226 header: live 10-06..12-24, non-Graveyard accounts; eras pre-ARENA / 12-02..12-14 / 12-15..12-20 / 12-21..12-24 (FRIDAY-1218, ROT-B7, GEN-WEEKLY-1220 / GEN-FILL-1221 seat changes; 12-24 half day). 1219 header: live 10-06..12-18; adds rule eras 12-15 GENMOVE-1214/ROT-B6 and 12-17 ST1-REVIVE/WBDEPLOY-1216/BAR-LEVELS/MARKS-DROP3, and the last-5-session split): (1) live split by account and by rule era (before ARENA-U2 12-02 / from 12-02; HALT-SCALE-1202
from 12-03), (2) 2-year backtest second opinion from the round-5 engine base books (research/pockets_1205: r5lib / evalx /
bench10, T3 2021-01-04..2022-12-30 and T2 2023-01-03..2024-09-13, as-is parents, column r8 = LR8 cost basis). No new
simulator; the locked block 2024-11-01..2025-02-28 is outside both windows and is asserted absent.
Usage: python conditions_deep_1212.py <scratch> <basebook dir>. Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

S, BB = Path(sys.argv[1]), Path(sys.argv[2]); OUT = Path(__file__).resolve().parent
DEEP = ["RW5-heat30-flowsell-rsi5pop-gapdn-short-FD", "L3-gap-slope-fromopen-FD", "ULT-HV1-etf-late-pop-fade-short-X",
        "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4", "CWT05-flush-m05-v5-long", "ST3-rsi5up-short-pm-t1s1-FD",
        "NM-RWN5-ns3-mon-weakrs-short", "NM-RWN5-ns3-mon-weakrs-short-WB3"]  # 0102: oldest deep reads (12-12) + the two positive w/o top 2 days + the never-deep WB3 copy
T = pd.read_parquet(S / "live_feat.parquet")
txt = ["Educational only - not financial advice. Live = paper trades 10-06..12-31, all nine non-GEN accounts (LR8 basis); 2y = 2-year backtest, round-5 engine base book, LR8 (r8).", ""]
for s in DEEP:
    d = T[T.strategy == s]
    txt.append(f"=== {s}: live n {len(d)}, avg {d.r_multiple.mean():+.3f}R")
    era = np.where(d.date < "2026-12-02", "a pre-ARENA (<12-02)", np.where(d.date < "2026-12-21", "b ARENA 12-02..12-20", np.where(d.date < "2026-12-28", "c 12-21..12-27 (FRIDAY-1218/ROT-B7/GEN fills)", "d 12-28..12-31 (ROT-B8/GEN-1227/GY-MOVE-1228)")))
    txt.append(d.groupby(era).r_multiple.agg(["size", "mean", "sum"]).round(3).to_string())
    txt.append(d.groupby("acct").r_multiple.agg(["size", "mean", "sum"]).round(3).to_string())
    last5 = sorted(T.date.unique())[-5:]
    txt.append(f"last 5 sessions ({last5[0]}..{last5[-1]}): n {d.date.isin(last5).sum()}, avg {d[d.date.isin(last5)].r_multiple.mean():+.3f}R")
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
P.to_csv(OUT / "hist_deep_buckets_0102.csv")
txt.append("2-year backtest (round-5 engine base book, LR8 r8) by bucket, T3 / T2:")
with pd.option_context("display.width", 200, "display.max_rows", 500):
    txt.append(P.to_string())
(OUT / "deep_out_0102.txt").write_text("\n".join(txt))
print("\n".join(txt))
