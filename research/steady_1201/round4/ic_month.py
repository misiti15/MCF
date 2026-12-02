"""FIT-only: monthly stability of the rank IC (feature vs normalised return to the exit), per decision time.
Reports features whose IC keeps one sign in >= 7 of 8 FIT months. Counted as configs. Educational only - not financial advice."""
import sys
import numpy as np, pandas as pd
from explore import STOCKF
d = pd.read_parquet(sys.argv[1]); d["yc"] = d.y.clip(-3, 3); d["ym"] = d.date.str[:7]
rows = []
for t in range(5):
    x = d[d.t == t]
    rk = x.groupby("date")[STOCKF + ["yc"]].rank(pct=True); rk["date"] = x.date.values; rk["ym"] = x.ym.values
    for f in STOCKF:
        ic = rk.groupby("date").apply(lambda g: g[f].corr(g["yc"]))
        m = ic.groupby(ic.index.str[:7]).mean()
        rows.append(dict(feat=f, t=t, ic=ic.mean(), tstat=ic.mean() / ic.std() * np.sqrt(ic.count()), months_pos=int((m > 0).sum()), months=len(m),
                         **{k: round(v, 3) for k, v in m.items()}))
R = pd.DataFrame(rows)
R["consist"] = np.maximum(R.months_pos, R.months - R.months_pos)
pd.set_option("display.width", 250)
print(R[R.consist >= 7].sort_values("tstat").round(3).to_string(index=False))
print("configs:", len(R))
R.to_csv("out/ic_month_fit.csv", index=False)
