import pandas as pd, numpy as np
from scipy.stats import binomtest
x=pd.read_csv('test_calls.csv').set_index('setup')
x=x[x.w25_good.notna()].copy()
x['y']=x.w40_good.fillna(x.w30_good).fillna(x.w25_good).astype(int)
x['win']=np.where(x.w40_good.notna(),40,np.where(x.w30_good.notna(),30,25))
out=[]
for k in ['a1','a2','a3','a4','a5','a6','a7','a8','a9','E1','E2','E3']:
    g=(x[k]=='GOOD').astype(int); r=x[k]=='BAD'; c=(g==x.y)
    ci=binomtest(int(c.sum()),len(x)).proportion_ci(method='exact')
    out.append(dict(approach=k,n=len(x),n_good=int(x.y.sum()),acc=c.mean(),trivial=(x.y==0).mean(),acc_ci=f'{ci.low:.2f}-{ci.high:.2f}',good_calls=int(g.sum()),
      rej_prec=(x.y[r]==0).mean() if r.any() else np.nan,rej_cov=r.mean(),undecided=(x[k]=='MIXED').mean()))
o=pd.DataFrame(out); o.to_csv('longest_window.csv',index=False); print(o.round(3).to_string()); print(x.win.value_counts())
