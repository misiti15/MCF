"""SCAN3_1207 sliders: response curves (bins fixed on FIT) + FIT-only score tested on 2023-26. Educational only."""
import numpy as np, pandas as pd, json
E=pd.read_parquet('pool.parquet'); E=E[E.off==1].copy()
E['pop2']=(E.mfe2>=E.atr/E.px*1.0).astype(float)   # high within 2 sessions >= +1 ATR
E['pos5']=(E.f5>0).astype(float)
SL={'r250':'1-year change','r60_pct':'3-month change','r20_pct':'1-month change','r5_pct':'1-week change','drop':'drop from pre-earnings close',
    'surprise_pct':'EPS surprise %','prior_beats4':'prior beats (of 4)','react_rvol':'reaction-day volume (x normal)','react_clpos':'reaction-day close location (0 low-1 high)','atrp':'daily range size (ATR % of price)'}
OUT=['x5','pos5','pop2','up1atr_first3','mfe2']
FIT=E[E.era=='FIT 2019-22']; TST=E[E.era=='TEST 2023-26']
base={k:{'FIT':round(float(FIT[o].mean()),4),'TEST':round(float(TST[o].mean()),4)} for k,o in [(o,o) for o in OUT]}
res={}
def dclust_t(q,o):
    dm=q.groupby('edate')[o].mean(); return dm.mean()/(dm.std(ddof=1)/np.sqrt(len(dm)))
for k,name in SL.items():
    f=FIT[k].dropna()
    if k=='prior_beats4': edges=[-.5,1.5,2.5,3.5,4.5]
    else: edges=list(np.unique(np.quantile(f,[0,.2,.4,.6,.8,1])));edges[0]=-np.inf;edges[-1]=np.inf
    rows=[]
    for i in range(len(edges)-1):
        lo,hi=edges[i],edges[i+1]
        def part(D): return D[(D[k]>lo)&(D[k]<=hi)]
        rr={'lo':None if lo==-np.inf else float(lo),'hi':None if hi==np.inf else float(hi)}
        for nm,D in (('FIT',FIT),('TEST',TST)):
            q=part(D); rr[nm]={'n':int(len(q))}
            for o in OUT: rr[nm][o]=round(float(q[o].mean()),4) if len(q) else None
        rows.append(rr)
    # direction: correlation of slider with outcome (rank) per era
    cor={nm:{o:round(float(D[[k,o]].dropna().corr('spearman').iloc[0,1]),3) for o in OUT} for nm,D in (('FIT',FIT),('TEST',TST))}
    res[k]={'name':name,'bins':rows,'spearman':cor}
# FIT-only score: per outcome, sign = FIT spearman sign, keep sliders with |rho|>=0.03 on FIT
def score(D,o):
    s=np.zeros(len(D)); used=[]
    for k in SL:
        rho=res[k]['spearman']['FIT'][o]
        if abs(rho)<0.03: continue
        rk=FIT[k].rank(pct=True); # map D values to FIT percentile
        fv=np.sort(FIT[k].dropna().to_numpy()); p=np.searchsorted(fv,D[k].fillna(np.nanmedian(fv)).to_numpy())/len(fv)
        s+=np.sign(rho)*(p-.5); used.append((k,np.sign(rho)))
    return s,used
SC={}
for o in ['x5','pop2']:
    sF,used=score(FIT,o); sT,_=score(TST,o)
    cuts=np.quantile(sF,[.2,.4,.6,.8])
    def tab(D,s):
        b=np.digitize(s,cuts); return [{'q':int(i+1),'n':int((b==i).sum()),**{oo:round(float(D[oo][b==i].mean()),4) for oo in OUT}} for i in range(5)]
    top=TST[np.digitize(sT,cuts)==4]
    SC[o]={'used':[(k,int(s)) for k,s in used],'FIT':tab(FIT,sF),'TEST':tab(TST,sT),'test_top_t_x5':round(float(dclust_t(top,'x5')),2),'test_top_t_pop':round(float(dclust_t(top.assign(d=top.pop2-TST.pop2.mean()),'d')),2)}
json.dump({'base':base,'sliders':res,'score':SC,'n':{'FIT':len(FIT),'TEST':len(TST)}},open('sliders.json','w'),indent=1)
print('base',base)
for k,v in res.items():
    print('\n##',v['name'],'spearman FIT/TEST x5',v['spearman']['FIT']['x5'],v['spearman']['TEST']['x5'],'pop2',v['spearman']['FIT']['pop2'],v['spearman']['TEST']['pop2'])
    for b in v['bins']: print(f"  {b['lo']!s:>8.8}..{b['hi']!s:<8.8} FIT n{b['FIT']['n']:5d} x5 {b['FIT']['x5']:+.4f} pop {b['FIT']['pop2']:.3f} | TEST n{b['TEST']['n']:5d} x5 {b['TEST']['x5']:+.4f} pop {b['TEST']['pop2']:.3f}")
for o,v in SC.items():
    print('\n## SCORE for',o,'used',v['used'],'top-quintile TEST t x5',v['test_top_t_x5'],'t pop',v['test_top_t_pop'])
    for a_,b_ in zip(v['FIT'],v['TEST']): print(f"  Q{a_['q']} FIT n{a_['n']} x5 {a_['x5']:+.4f} pop {a_['pop2']:.3f} first {a_['up1atr_first3']:.3f} | TEST n{b_['n']} x5 {b_['x5']:+.4f} pop {b_['pop2']:.3f} first {b_['up1atr_first3']:.3f} pos5 {b_['pos5']:.3f}")
