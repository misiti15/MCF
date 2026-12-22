import pandas as pd, numpy as np
R0='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ifvg/robust/'
G=pd.read_pickle(R0+'out/grid.pkl'); F=['tf','rr','stop','be','entry','anchor','count','tcut']
G['k']=list(zip(*[G[f] for f in F])); idx={k:i for i,k in enumerate(G.k)}
LV={'tf':[5,15,30],'rr':[0.75,1.0,1.5,2.0],'stop':['swing','buf10','body'],'be':[0,1],'entry':['mkt','lim'],'anchor':['18:00','19:00','20:00','03:00','09:30'],'count':[1,2],'tcut':[0,1]}
C=['n','avgR','avgR_wo_best','day_t','R_per_hr','avgR_2020_22','avgR_2023_26','yrs_pos']
def nbrs(k):
    out=[]
    for j,f in enumerate(F):
        for v in LV[f]:
            if v!=k[j]:
                kk=list(k); kk[j]=v; out.append((f,v,G.iloc[idx[tuple(kk)]]))
    return out
BASE=(15,1.0,'swing',0,'mkt','18:00',1,0)
g=G[G.n>=300].sort_values('day_t',ascending=False)
pd.set_option('display.width',250)
for nm,k in [('BASE',BASE)]+[('TOP%d'%(i+1),r.k) for i,(_,r) in enumerate(g.head(3).iterrows())]:
    me=G.iloc[idx[k]]
    print('\n==',nm,k,'avgR %.3f t %.2f R/hr %.4f'%(me.avgR,me.day_t,me.R_per_hr))
    rows=[dict(change=f'{f}={v}',**{c:r[c] for c in C}) for f,v,r in nbrs(k)]
    D=pd.DataFrame(rows); D['d_avgR']=D.avgR-me.avgR; D['d_Rhr']=D.R_per_hr-me.R_per_hr
    D['both_halves_up']=(D.avgR_2020_22>me.avgR_2020_22)&(D.avgR_2023_26>me.avgR_2023_26)
    print(D.round(3).sort_values('d_avgR',ascending=False).to_string(index=False))
    print('neighbour avgR median %.3f, share of neighbours with avgR>0: %.2f'%(D.avgR.median(),(D.avgR>0).mean()))
# region test: 30m & RR2 & no BE & mkt
r=G[(G.tf==30)&(G.rr==2.0)&(G.be==0)&(G.entry=='mkt')]
print('\n30m/RR2/noBE/mkt region (%d cfgs): avgR median %.3f, share>0 %.2f'%(len(r),r.avgR.median(),(r.avgR>0).mean()))
print(r.groupby('anchor')[['avgR','day_t']].median().round(3))
print(r.groupby('tcut')[['avgR','day_t']].median().round(3))
print('configs with avgR>0:',(G.avgR>0).sum(),'of',len(G),'; avgR_wo_best>0 & day_t>2:',((G.avgR_wo_best>0)&(G.day_t>2)).sum())
