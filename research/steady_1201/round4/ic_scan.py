"""FIT-only: cross-sectional rank information coefficient (Spearman, per date x decision time) of every stock-level
feature with the normalised return to the 15:55 exit (y), by decision time; and, for market-level context features,
their correlation with the long-minus-short spread they would steer. Descriptive scan, counted as configs.
Usage: python ic_scan.py FIT.parquet. Educational only - not financial advice."""
import sys, json
import numpy as np, pandas as pd
d = pd.read_parquet(sys.argv[1])
STOCK = ['clv1','rexp1','ret1','ret2','ret5','intr1','on1','intr5','on5','gap','hi20','lo20','atr_pct','r_open','r_day','r15','r30',
         'vwd','rpos','drng','or_w','or_pos','upv','rvol','sea1','sea10','sec_rank','rs_sec_o','rs_sec_30','rs_spy_o','rs_peer_o','rs_peer_30']
d['yc'] = d.y.clip(-3, 3)
rows = []
for t in range(5):
    x = d[d.t == t]
    rk = x.groupby('date')[STOCK + ['yc']].rank(pct=True)
    rk['date'] = x.date.values
    for f in STOCK:
        ic = rk.groupby('date').apply(lambda g: g[f].corr(g['yc']))
        rows.append(dict(feat=f, t=t, ic=ic.mean(), tstat=ic.mean() / ic.std() * np.sqrt(ic.count()), pos=(ic > 0).mean()))
R = pd.DataFrame(rows)
P = R.pivot(index='feat', columns='t', values='tstat').round(2)
P['ic_mean_all'] = R.groupby('feat').ic.mean().round(4)
P = P.reindex(P.abs().max(axis=1).sort_values(ascending=False).index)
print("rank-IC t-stat by decision time (0=10:00 1=10:30 2=11:30 3=13:00 4=14:30), FIT 159 days")
print(P.to_string())
R.to_csv('out/ic_scan_fit.csv', index=False)
print("configs:", len(R))
