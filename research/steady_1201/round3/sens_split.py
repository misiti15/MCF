"""ROUND 3 survivorship / reverse-split sensitivity (information only, scored after the one-shot score): bear 3x
funds were reverse-split many times, so split-adjusted T2 prices (e.g. SOXS median $17k) put them in LIVE-L's $100+
bucket. Re-cost each T2 trade at its vehicle's CHECK-era median price bucket. Educational only - not financial advice."""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c3 import MD, livel_cost, dstats
A = pd.read_parquet(f"{MD}/A_hold.parquet", columns=["sym", "split", "entry"])
px = A[A.split == "CHECK"].groupby("sym").entry.median()
for n in json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/finalists.json")):
    if n[0] != "A":
        continue
    t = pd.read_parquet(f"{MD}/trades_{n}_T2.parquet")
    c2 = livel_cost(t.sym.map(px), t.width_bps, t.kind)
    r2 = t.gross - c2
    s = dstats(r2, t.date)
    print(f"{n}: T2 LIVE-L as scored {t.net_livel.mean():+.3f} (cost {t.c_livel.mean():.3f}) -> re-costed {r2.mean():+.3f} (cost {c2.mean():.3f}) t={s.get('t')} gd={s.get('green_day')} gw={s.get('green_week')}")
