"""FIT-only: single-feature balanced books per decision time. Sign of each feature fixed on FIT sessions <= 2025-06
(rank IC), evaluated on 2025-07..09 (pseudo out-of-sample) and, for reference, on all FIT. K = 6 (3 long + 3 short)
at one decision time, passive entry, stop 1.0 x ATR20, gate 0.05R. Counted as configs. Educational only - not financial advice."""
import sys, json
import numpy as np, pandas as pd
import common as C
from explore import STOCKF
d = pd.read_parquet(sys.argv[1]); d["ym"] = d.date.str[:7]
ic = pd.read_csv("out/ic_scan_fit.csv")
A = d[d.ym <= "2025-06"]; B = d[d.ym >= "2025-07"].copy()
rows = []
for t in range(5):
    a = A[A.t == t]; b = B[B.t == t]
    rk = a.groupby("date")[STOCKF + ["y"]].rank(pct=True)
    for f in STOCKF:
        sgn = np.sign(rk[f].corr(rk["y"]))
        T = C.book(b, sgn * b[f].to_numpy(float), 6, "P", "10", 0.05, [t])
        s = C.dstats(T, sorted(B.date.unique()))
        rows.append(dict(feat=f, slot=t, sign=sgn, **{k: s.get(k) for k in ("n", "r", "t", "gross", "cost", "green_days", "green_weeks", "sharpe", "r_L", "r_S")}))
R = pd.DataFrame(rows).sort_values("r", ascending=False)
pd.set_option("display.width", 250)
print("validation 2025-07..09 (sign from <= 2025-06), top 20 of", len(R)); print(R.head(20).round(3).to_string(index=False))
print("share with gross > 0:", (R.gross > 0).mean().round(3), " net > 0:", (R.r > 0).mean().round(3))
R.to_csv("out/feat_books_fit.csv", index=False)
