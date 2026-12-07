import numpy as np, pandas as pd, json, importlib.util
spec=importlib.util.spec_from_file_location('sc','score.py')
import sys
src=open('score.py').read().split("R={'base'")[0]; exec(src)
a=pd.read_parquet('../swarm/C_earnings/cpanel.parquet',columns=['symbol','date','c','r60_pct','r20_pct'])
s=a[a.symbol=='SPY'].set_index('date')
s['ma200']=s.c.rolling(200,min_periods=150).mean()
E['spy_r60']=E.edate.map(s.r60_pct); E['spy_up200']=E.edate.map(s.c>s.ma200)
E['yr']=E.edate.astype(str).str[:4]
out={}
def pooled(q,H=5,label=''):
    f=q[f'f{H}'].dropna(); x=q.loc[f.index,f'x{H}']
    dm=q.loc[f.index].assign(v=x).groupby('edate').v.mean()
    t=dm.mean()/(dm.std(ddof=1)/np.sqrt(len(dm)))
    r=dict(n=len(f),hit=round((f>0).mean(),3),avg=round((f.mean()-COST)*100,2),xs=round(x.mean()*100,2),t=round(t,2),
      mae=round(q.loc[f.index].mae5.mean()*100,2),mfe=round(q.loc[f.index].mfe5.mean()*100,2),worst=round(f.min()*100,1),best=round(f.max()*100,1))
    # w/o best day
    dsum=q.loc[f.index].assign(v=f).groupby('edate').v.sum(); r['avg_wo_best_day']=round(((f.sum()-dsum.max())/(len(f)-(q.loc[f.index].edate==dsum.idxmax()).sum())-COST)*100,2)
    print(f'{label:34s}',r); return r
b=sel(BASE)
out['base_pooled']=pooled(b,label='BASE pooled 2019-26')
print('by year'); out['by_year']={y:pooled(g,label=y) for y,g in b.groupby('yr') if len(g)>=5}
print('SPY regime'); out['spy_above200']=pooled(b[b.spy_up200==True],label='SPY above 200d'); out['spy_below200']=pooled(b[b.spy_up200==False],label='SPY below 200d')
out['spy_r60_pos']=pooled(b[b.spy_r60>0],label='SPY 3m up'); out['spy_r60_neg']=pooled(b[b.spy_r60<=0],label='SPY 3m down')
ref=sel(dict(BASE,y1=-9,m3=-9,m1=-9,wk=.035,beat=False,prior='none'))
print('reference: any liquid report stock down 3.5%+ in the week, entry day+1')
out['ref_pooled']=pooled(ref,label='REF any dip pooled'); out['ref_above200']=pooled(ref[ref.spy_up200==True],label='REF SPY above 200d')
for H in (2,3,5,10): out[f'base_H{H}_above200']=pooled(b[b.spy_up200==True],H=H,label=f'BASE SPY>200d hold {H}d')
# list of 2024-26 events for owner
ev=b[b.win=='W3 2024-26'][['symbol','react_date','edate','surprise_pct','r250','r60_pct','r20_pct','r5_pct','f5','x5']].sort_values('edate')
ev.to_csv('events_2426.csv',index=False); b[['symbol','react_date','edate','win','surprise_pct','prior_beats4','r250','r60_pct','r20_pct','r5_pct','adv20','px','f1','f2','f3','f5','f10','x5','mae5','mfe5','spy_up200']].to_csv('events_base_all.csv',index=False)
json.dump(out,open('regime.json','w'),indent=1,default=float)
print(len(b), b.symbol.nunique())
