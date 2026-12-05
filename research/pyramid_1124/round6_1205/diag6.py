"""Round 6 DIAGNOSTIC (PREREG_DIAG.md, no selection): every census config on 2024-26 (FIT+CHECK), gross / LIVE-L split by
names IN the T2/T3 bench list vs NOT. python diag6.py OUT -> OUT/diag_universe.json. Educational only - not financial advice."""
import json, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
out = Path(sys.argv[1])
HERE = Path(__file__).resolve().parent
inl = set((HERE.parent / "round5_1205/prep/t2_symbols.txt").read_text().split())
res = {}
for tag in ("dA", "dB"):
    p = out / f"books_{tag}_X.pkl"
    if not p.exists():
        continue
    for v, bk in pickle.load(open(p, "rb")).items():
        x = bk["L"]
        x = x[(x.date <= "2026-10-08")]
        o = {}
        for nm, g in (("ALL", x), ("IN", x[x.symbol.isin(inl)]), ("OUT", x[~x.symbol.isin(inl)])):
            o[nm] = dict(n=int(len(g)), gross=round(float(g.rg.mean()), 4) if len(g) else None, liveL=round(float(g.rl.mean()), 4) if len(g) else None)
        for nm, g in (("FIT", x[x.date <= "2025-09-30"]), ("CHECK", x[x.date >= "2025-10-01"])):
            o[nm] = dict(n=int(len(g)), gross=round(float(g.rg.mean()), 4) if len(g) else None, liveL=round(float(g.rl.mean()), 4) if len(g) else None)
        res[v] = o
json.dump(res, open(out / "diag_universe.json", "w"), indent=1)
df = pd.DataFrame({v: {f"{a}_{b}": o[a][b] for a in o for b in ("n", "gross", "liveL")} for v, o in res.items()}).T
pd.set_option("display.width", 250)
print(df[["ALL_n", "ALL_gross", "ALL_liveL", "IN_n", "IN_gross", "OUT_n", "OUT_gross", "OUT_liveL", "FIT_gross", "CHECK_gross"]].to_string())
for c in ("ALL_gross", "IN_gross", "OUT_gross"):
    s = pd.to_numeric(df[c], errors="coerce")
    print(c, "median", round(float(s.median()), 4), ">=0.15:", int((s >= 0.15).sum()))
