import pandas as pd, numpy as np, bt
from bt import *
b=pd.read_csv(OUT+'P_trades.csv',parse_dates=['sess'])
b['sess']=b.sess.dt.date
def g(r):
    risk=r.risk; side=r.side; tgt=rnd(r.entry+side*risk); e=end_ts(r.sess); a=s1i[r.sess][1]
    for k in range(r.i_start,a+1):
        if T1[k]>e: k-=1;break
        if (l1[k]<=r.stop) if side>0 else (h1[k]>=r.stop): return -1.
        if (h1[k]>=tgt+TICK) if side>0 else (l1[k]<=tgt-TICK): return 1.
    return side*(c1[min(k,a)]-r.entry)/risk
b['G']=[g(r) for _,r in b.iterrows()]
b['yr']=pd.to_datetime(b.sess).dt.year
print('gross (no costs, trade-through target) overall',b.G.mean().round(4),'t',(b.G.mean()/b.G.std()*np.sqrt(len(b))).round(2))
print(b.groupby('yr').agg(n=('G','size'),gross=('G','mean'),net=('R','mean'),risk=('risk','median')).round(3))
w=b.R.gt(0).rolling(60).mean(); print('60-trade rolling win: max',w.max().round(3),'p95',w.quantile(.95).round(3))
pf=b.R.rolling(60).apply(lambda x: x[x>0].sum()/-x[x<0].sum()); print('60-trade PF max',pf.max().round(2),'p95',pf.quantile(.95).round(2))
s=b.R.rolling(60).sum(); print('60-trade sum R max',s.max().round(1),'min',s.min().round(1))
b.to_csv(OUT+'P_trades.csv',index=False)
