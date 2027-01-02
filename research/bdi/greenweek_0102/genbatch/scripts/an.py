import json,glob,math,sys,re
import numpy as np,pandas as pd
from scipy.stats import spearmanr
sys.path.insert(0,'/home/user/MCF')
from mcf.analytics.robust import by_day,wo_top_days,day_t_daily
df=pd.read_pickle('t.pkl'); df=df[(df.date>='2026-12-02')]
gen=df[df.acct=='Gen']; d=df[df.acct!='Gen']
d=d[d.strategy.str.startswith('GEN-')].copy()
def grp(s):
    b=s[4:10]
    if b=='261205': return '1205'
    if b.startswith('2610'): return 'OCT'
    if b>='261220': return 'FILL'
    return 'other'
d['grp']=d.strategy.map(grp)
def rob(x):
    day=x.groupby('date').R.agg(['sum','count'])
    bd=day['sum'].idxmax(); rest=x[x.date!=bd]
    top2=day['sum'].nlargest(2).index; r2=x[~x.date.isin(top2)]
    dd={k:[v.R.sum(),len(v)] for k,v in x.groupby('date')}
    means=(day['sum']/day['count'])
    t=means.mean()/(means.std(ddof=1)/math.sqrt(len(means))) if len(means)>2 and means.std()>0 else float('nan')
    # day t on daily totals as well
    tt=day['sum'].mean()/(day['sum'].std(ddof=1)/math.sqrt(len(day))) if len(day)>2 else float('nan')
    tot=x.R.sum()
    return dict(n=len(x),days=len(day),R=round(tot,1),avg=round(x.R.mean(),3),wobd=round(rest.R.mean(),3) if len(rest) else None,
        wotop2=round(r2.R.mean(),3) if len(r2) else None,bds=round(day['sum'].max()/tot,2) if tot>0 else None,
        day_t=round(t,2),day_t_tot=round(tt,2),best_day=bd,best_day_R=round(day['sum'].max(),1))
out={}
print('== Q1 batch rows (Live A-H 12-02..12-31, LR8)')
for g in ['1205','OCT','FILL']:
    x=d[d.grp==g]; r=rob(x)
    s=x.groupby('strategy').R.sum(); top=s.idxmax(); r['wo_top_setup_R']=round(s.sum()-s.max(),1); r['top_setup']=top[:14]; r['setups']=len(s)
    out[g]=r; print(g,r)
# 1205 per setup
rows=[]
for s,x in d[d.grp=='1205'].groupby('strategy'):
    r=rob(x); r['setup']=s; r['side']=x.side.iloc[0]; r['accts']=''.join(sorted(x.acct.unique())); rows.append(r)
ps=pd.DataFrame(rows).sort_values('R',ascending=False)
print(ps[['setup','side','accts','n','days','R','avg','wobd','wotop2','bds','day_t','best_day','best_day_R']].to_string(index=False))
elig=ps[ps.days>=5]; print('1205 setups >=5 days',len(elig),'positive wobd',(elig.wobd>0).sum())
ps.to_csv('res_1205_setups.csv',index=False)
# batch daily series
for g in ['1205','OCT','FILL']:
    x=d[d.grp==g].groupby('date').R.sum(); print(g,'daily', x.round(1).to_dict())
# R by side / window per group
d['win']=d.strategy.str.extract(r'-(OPEN|AM|LAM|MID|LUNCH|PM|LATE)-')[0]
print(d.groupby(['grp','side']).R.agg(['sum','count','mean']).round(3))
print(d.groupby(['grp','win']).R.agg(['sum','count','mean']).round(3))
# Gen account check
gen=gen[gen.strategy.str.startswith('GEN-')].copy(); gen['grp']=gen.strategy.map(grp)
print('Gen acct', gen.groupby('grp').R.agg(['sum','count','mean']).round(3))
# without GEN-261205-04
x=d[(d.grp=='1205')&(~d.strategy.str.startswith('GEN-261205-04'))]; print('1205 w/o -04', rob(x))
d.to_pickle('gen_ah.pkl'); json.dump(out,open('q1.json','w'),indent=1,default=str)
