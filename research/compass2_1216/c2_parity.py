"""COMPASS2 parity: (1) the vectorised W60 (c2_lib.w60 on c2_panel) vs mcf.report.compass_live.compute on the same bars
for 12 seeded random days; (2) vs every recorded live W60 row on origin/mcf-data-compass (live used 1-min bars for the
200 names; the panel uses 15-min bars, so this also measures that approximation).
    python c2_parity.py <datadir>  -> parity.csv (in this folder). Educational only - not financial advice."""
import csv
import random
import subprocess
import sys
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(HERE))
from mcf.report import compass_live as CL  # noqa: E402
import c2_lib as L  # noqa: E402

D = Path(sys.argv[1])
NAMES = {2: "UP-confirmed", 1: "leaning up", 0: "mixed", -1: "leaning down", -2: "DOWN-confirmed"}
p = pd.read_parquet(D / "panel.parquet")
days = sorted(p.date.unique())
vec = {}
for d, g in p.groupby("date"):
    g = g.sort_values("T")
    for T, l in zip(g["T"], L.w60(g)):
        vec[(d, int(T))] = NAMES[l]
out = []
ix = pd.read_parquet(D / "idx1m.parquet"); nm = pd.read_parquet(D / "names15.parquet")
U = CL.universe()
for d in sorted(random.Random(1216).sample(days, 12)):
    bars = {}
    for src in (ix, nm):
        x = src[src.ts.dt.strftime("%Y-%m-%d") == d]
        for s, g in x.groupby("symbol"):
            bars[str(s)] = g.set_index("ts")[["open", "high", "low", "close", "volume"]].astype(float).sort_index()
    for r in CL.compute(bars, d, pd.Timestamp(f"{d} 23:00", tz=CL.NY), U):
        T = int(r["T"][:2]) * 60 + int(r["T"][3:])
        out.append(dict(check="vec_vs_compute", date=d, T=r["T"], a=vec.get((d, T)), b=r["w60"]))
ls = subprocess.run(["git", "-C", "/home/user/MCF", "ls-tree", "--name-only", "origin/mcf-data-compass", "compass/"],
                    capture_output=True, text=True).stdout.split()
for f in ls:
    d = Path(f).stem
    if not d[:4].isdigit():
        continue
    raw = subprocess.run(["git", "-C", "/home/user/MCF", "show", f"origin/mcf-data-compass:{f}"], capture_output=True,
                         text=True).stdout
    for r in csv.DictReader(raw.splitlines()):
        T = int(r["T"][:2]) * 60 + int(r["T"][3:])
        if (d, T) in vec:
            out.append(dict(check="vec_vs_recorded_live", date=d, T=r["T"], a=vec[(d, T)], b=r["w60"]))
o = pd.DataFrame(out)
o["match"] = (o.a == o.b).astype(int)
o.to_csv(HERE / "parity.csv", index=False)
print(o.groupby("check").match.agg(["count", "mean"]))
print(o[o.match == 0].head(30).to_string())
