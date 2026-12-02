"""FIT exploration grid: every (signal source x window x entry style x DTE x delta x exit rule) cell vs the random
entry control of the same window / style / contract / exit.   python explore.py [SPLIT] -> out/grid_SPLIT.csv.gz
Run on FIT only before the pre-registration.  Educational only - not financial advice."""
import sys
import numpy as np
import pandas as pd
import idlib as L
import stats as ST
import opts

sp = sys.argv[1] if len(sys.argv) > 1 else "FIT"
T = pd.read_parquet(L.DATA / f"trades_{sp}.parquet")
T = ST.add_returns(T[T.src != "MAP"].copy(), opts.RULES)
rows = []
for (w, st, b, dl), G in T.groupby(["win", "style", "dte_b", "dl"]):
    R = G[G.src == "RAND"]
    for src, S in G.groupby("src"):
        for rule in opts.RULES:
            s = ST.summ(S, rule)
            if s.get("n", 0) < 10:
                continue
            if src != "RAND":
                s.update(ST.vs_random(S, R, rule))
                Rm = R[(R.name + R.date).isin(set(S.name + S.date))]
                s.update({k + "_m": v for k, v in ST.vs_random(S, Rm, rule).items()})
            s.update(src=src, win=w, style=st, dte_b=b, dl=dl, rule=rule)
            rows.append(s)
Gd = pd.DataFrame(rows)
Gd.to_csv(L.HERE / "out" / f"grid_{sp}.csv.gz", index=False)
print("cells", len(Gd), "signal cells", (Gd.src != "RAND").sum())
