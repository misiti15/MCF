"""SCAN2_1207 scoring. Educational only - not financial advice."""
import numpy as np, pandas as pd, json
E=pd.read_parquet('events.parquet')
W=['W0 2019-20','W1 2021-22','W2 2023-24','W3 2024-26']
COST=0.001  # ~0.10% round trip, liquid large caps (stock); options view separate
BASE=dict(off=1,y1=.048,m3=.048,m1=.03,wk=.035,beat=True,prior='3of4',adv=20e6,px=10,H=5,drop='r5')
def sel(p):
    q=E[E.off==p['off']]
    m=(q.r250>=p['y1'])&(q.r60_pct>=p['m3'])&(q.r20_pct>=p['m1'])&(q.adv20>=p['adv'])&(q.px>=p['px'])
    dv=q.r5_pct if p['drop']=='r5' else q.drop_since_pre
    m&=dv<=-p['wk']
    if p.get('wkmax') is not None: m&=dv>-p['wkmax']
    if p['beat']: m&=q.surprise_pct>0
    if p['prior']=='3of4': m&=q.prior_beats4>=3
    elif p['prior']=='4of4': m&=q.prior_beats4>=4
    return q[m]
def stats(q,H):
    f=q[f'f{H}'].dropna(); x=q.loc[f.index,f'x{H}']
    if len(f)<5: return dict(n=len(f))
    dm=q.loc[f.index].assign(v=x).groupby('edate').v.mean()
    t=dm.mean()/(dm.std(ddof=1)/np.sqrt(len(dm))) if len(dm)>2 and dm.std()>0 else np.nan
    return dict(n=int(len(f)),days=int(q.loc[f.index].edate.nunique()),hit=round(float((f>0).mean()),3),
        avg=round(float(f.mean()-COST)*100,2),med=round(float(f.median())*100,2),xs=round(float(x.mean())*100,2),
        t=round(float(t),2) if t==t else None, mae=round(float(q.loc[f.index].mae5.mean())*100,2) if H==5 else None)
def run(p):
    q=sel(p); return {w:stats(q[q.win==w],p['H']) for w in W}
R={'base':run(BASE)}; N=1
# reference sets
ref_all=dict(BASE,y1=-9,m3=-9,m1=-9,wk=-9,beat=False,prior='none',adv=0,px=0)
R['ref_all_reports']=run(ref_all); R['ref_drop_only']=run(dict(ref_all,wk=.035,adv=20e6,px=10))
R['ref_drop_quality_no_trend']=run(dict(BASE,y1=-9,m3=-9,m1=-9)); N+=3
SW={'y1':[.048,.06,.08,.10,.15,.20,.30,.50],'m3':[-9,.048,.06,.08,.10,.15,.20],'m1':[-9,0,.03,.05,.08],
    'wk':[.035,.05,.07,.10,.15],'off':[0,1,2],'prior':['none','3of4','4of4'],'beat':[False,True],'adv':[0,20e6,50e6,100e6],
    'H':[1,2,3,5,10],'drop':['r5','since_pre']}
S={}
for k,vals in SW.items():
    S[k]=[]
    for v in vals:
        S[k].append({'v':v,'res':run(dict(BASE,**{k:v}))}); N+=1
R['sweep']=S
# drop bands
R['wk_bands']=[{'v':f'{lo*100:.1f}-{hi*100:.0f}%' if hi else f'{lo*100:.0f}%+','res':run(dict(BASE,wk=lo,wkmax=hi))} for lo,hi in [(.035,.07),(.07,.12),(.12,None)]]; N+=3
# 2D y1 x m3
G=[]
for y in [.048,.10,.20,.35]:
    for m in [.048,.10,.20]:
        G.append({'y1':y,'m3':m,'res':run(dict(BASE,y1=y,m3=m))}); N+=1
R['grid']=G; R['configs_tried']=N
json.dump(R,open('results.json','w'),indent=1,default=str)
def show(name,res):
    print(f'{name:28s}'+' | '.join(f"{w[3:]}: n{s.get('n',0):4d} hit {s.get('hit','-')} avg {s.get('avg','-')}% xs {s.get('xs','-')} t {s.get('t','-')}" for w,s in res.items()))
for k in ['ref_all_reports','ref_drop_only','ref_drop_quality_no_trend','base']: show(k,R[k])
for k,lst in S.items():
    print('--',k)
    for it in lst: show(str(it['v']),it['res'])
print('-- wk bands');[show(it['v'],it['res']) for it in R['wk_bands']]
print('-- grid');[show(f"y1>={g['y1']} m3>={g['m3']}",g['res']) for g in G]
print('configs',N)
