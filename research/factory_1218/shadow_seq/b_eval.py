import pandas as pd, numpy as np
from scipy.stats import spearmanr
D=pd.read_csv('b_sequential_rows.csv')
def cls(x): return np.select([x>=0.10,x>=0,x>=-0.10],['amazing','viable','weak'],'kill')
P=['simple','c3','fam_prior','eb_iid','eb_cl']
out=[]
for (mode,k,H),g in D.groupby(['mode','k','H']):
    if len(g)<15: continue
    y=g.fut; yc=cls(y)
    rel=spearmanr(g.fut_a,g.fut_b)[0]
    ceil_cls=(cls(g.fut_a)==cls(g.fut_b)).mean(); ceil_sign=((g.fut_a>0)==(g.fut_b>0)).mean()
    for p in P:
        x=g[p]
        # for class accuracy of shrunk estimators the scale is compressed; use same cutoffs
        out.append(dict(mode=mode,k=k,H=H,setups=len(g),pred=p,spearman=round(spearmanr(x,y)[0],3),mae=round((x-y).abs().mean(),3),
            bias=round((x-y).mean(),3),sign_acc=round(((x>0)==(y>0)).mean(),3),cls4_acc=round((cls(x)==yc).mean(),3),
            future_pos_share=round((y>0).mean(),3),reliab_halves=round(rel,3),ceil_cls4=round(ceil_cls,3),ceil_sign=round(ceil_sign,3)))
R=pd.DataFrame(out); R.to_csv('b_predict_accuracy.csv',index=False)
pd.set_option('display.width',250)
print(R.to_string(index=False))
