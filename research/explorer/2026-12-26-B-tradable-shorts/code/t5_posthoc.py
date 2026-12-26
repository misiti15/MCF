"""B13 Part 5 POST HOC cuts (not in PREREG): without the April 2025 days; only names already down 10%+. Env as t5_delay.py. Educational only - not financial advice."""
import pandas as pd, numpy as np, lib, t5_delay as t
d=pd.read_parquet(t.TMP/'t5_trades.parquet'); O=[]
w=1/d.id.map(d.groupby('id').size())/111
for a,b in (('m1','m0'),('m2','m0')):
    z=((d[a+'_g']-d[b+'_g'])*w).groupby(d.date).sum(); s=z.reindex(z.abs().sort_values(ascending=False).index); print(a,b,round(z.sum(),4),s.head(6).round(4).to_dict())
    for i in ('POOL1222-158','POOL1222-067'):
        x=d[d.id==i]; z=(x[a+'_g']-x[b+'_g']).groupby(x.date).sum()/len(x); s=z.reindex(z.abs().sort_values(ascending=False).index); print(i,a,b,round(z.sum(),4),s.head(5).round(4).to_dict())
for cut,x in (('exApr',d[~d.date.between(*lib.APR)]),('down10only',d[d.chg<=-10])):
    for who in ('POOL111','POOL1222-158','POOL1222-067'):
        g=x if who=='POOL111' else x[x.id==who]
        if len(g)<30: print(cut,who,len(g)); continue
        for b in t.BASES:
            f=t.pool_stats if who=='POOL111' else (lambda a,c: lib.stats(a[c],a.date)); O.append(dict(cut=cut,who=who,rules=g.id.nunique(),basis=b,**f(g,b),gross=f(g,b+'_g')['avg'],gross_t=f(g,b+'_g')['t']))
O=pd.DataFrame(O); O.round(4).to_csv(lib.RES/'t5_posthoc.csv',index=False); print(O.drop(columns=['eq_t','eff_days']).round(3).to_string())
x=d[~d.date.between(*lib.APR)].copy(); W=[]
for a,b in (('m1','m0'),('m2','m0')):
    x['dg']=x[a+'_g']-x[b+'_g']
    P,B,_=lib.rule_boot(x,['dg'],min_n=1); W.append(dict(cut='exApr',who='POOL111',step=a+'-'+b,gross_diff=P[0],lo=np.nanpercentile(B,2.5),hi=np.nanpercentile(B,97.5),t=t.pool_stats(x,'dg')['t'],rules_down=int((x.groupby('id').dg.mean()<0).sum())))
W=pd.DataFrame(W); W.round(4).to_csv(lib.RES/'t5_posthoc_decay.csv',index=False); print(W.round(4).to_string())
