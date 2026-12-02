"""STEADY_1201/model round-2 scouting on FIT ONLY (train 2024-10 + 2025-03..07, validate 2025-08..09). Not a test:
no CHECK/T2 row is read. Question: does adding cross-sectional breadth (share of the universe above VWAP / up on the
day / mean 15-min speed, at the same decision bar) lift the validation top-q GROSS and NET R of a simple LR?
Usage: python explore_fit.py FIT_PARQUET. Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
from build import FEATS  # noqa: E402
from models import LR  # noqa: E402

df = pd.read_parquet(sys.argv[1]); C.no_locked(df.date.unique())
df = df[~df.date.isin(C.HALF)].reset_index(drop=True)
df = C.add_net(df)
g = df.groupby(["date", "slot"])
df["br_vwap"] = g.vwap_dist.transform(lambda x: (x > 0).mean()).astype(np.float32)
df["br_up"] = g.dpct.transform(lambda x: (x > 0).mean()).astype(np.float32)
df["br_speed"] = g.speed3.transform("mean").astype(np.float32)
df["br_rsi2"] = g.rsi2.transform("mean").astype(np.float32)
NEW = ["br_vwap", "br_up", "br_speed", "br_rsi2"]
tr = (df.date < "2025-08-01").to_numpy(); va = ~tr
rows = []
for fs_name, fs in (("R1", FEATS), ("R1+breadth", FEATS + NEW)):
    X = df[fs].to_numpy(np.float32)
    for b in C.BR:
        for d in ("L", "S"):
            for tgt in ("gross", "net"):
                y = df[f"{'g' if tgt == 'gross' else 'n'}_{b}_{d}"].to_numpy(float); ok = np.isfinite(y)
                m = LR().fit(X[tr & ok], y[tr & ok])
                s = m.score(X[va & ok]); yg = df[f"g_{b}_{d}"].to_numpy(float)[va & ok]; yn = df[f"n_{b}_{d}"].to_numpy(float)[va & ok]
                for q in (0.01, 0.001):
                    thr = np.quantile(s, 1 - q); k = s >= thr
                    rows.append(dict(feats=fs_name, bracket=b, dir=d, target=tgt, q=q, n=int(k.sum()),
                                     val_gross=round(float(yg[k].mean()), 3), val_net=round(float(yn[k].mean()), 3),
                                     days=int(df.date[va & ok][k].nunique())))
out = pd.DataFrame(rows)
print(out.to_string(index=False))
