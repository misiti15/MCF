"""Pipeline placebo: same B1/B2 FIT selection + VALIDATE/Live pass bar, but the 9 features replaced by noise of the
same level (trade / symbol-day / day). Counts PASS / NEAR per run across all setups."""
from lib import *
import sys
bt=pd.read_pickle('bt.pkl'); lv=pd.read_pickle('lv.pkl')
bt=bt[bt.r_lr8.notna()]
LEV={'tod':'t','gap_pct':'sd','atrp':'sd','adv20_usd':'sd','vwap_dist_pct':'t','from_open_pct':'t','or_range_atr':'sd','spy_from0930_pct':'d','spy_rv20':'d'}
setups=sorted(set(bt.setup))
def prep(D):
    D=D.reset_index(drop=True); return D
F=bt[bt.sim_split=='FIT'].reset_index(drop=True); V=bt[bt.sim_split=='VALIDATE'].reset_index(drop=True); L=lv.reset_index(drop=True)
F['half']=np.where(F.date<'2025-06-01',0,1)
keys={}
for nm,D in [('F',F),('V',V),('L',L)]:
    keys[nm]=dict(d=pd.factorize(D.date)[0], sd=pd.factorize(D.symbol.astype(str)+D.date.astype(str))[0], t=np.arange(len(D)))
idx={nm:{s:np.flatnonzero(D.setup.to_numpy()==s) for s in setups} for nm,D in [('F',F),('V',V),('L',L)]}
R={nm:D.r_lr8.to_numpy(float) for nm,D in [('F',F),('V',V),('L',L)]}
DC={nm:keys[nm]['d'] for nm in keys}
def noise(rng):
    out={}
    for nm in keys:
        cols={}
        for f,l in LEV.items():
            k=keys[nm][l]; u=rng.random(k.max()+1); cols[f]=u[k]
        out[nm]=cols
    return out
def run(seed, realcols=None):
    rng=np.random.default_rng(seed); X=realcols or noise(rng)
    res=[]
    for s in setups:
        i=idx['F'][s]
        if len(i)==0: continue
        r=R['F'][i]; d=DC['F'][i]; h=F.half.to_numpy()[i]; base=st(r,d)
        hb=[r[h==k].mean() if (h==k).any() else np.nan for k in (0,1)]
        def ev(conds):
            m=np.ones(len(i),bool)
            for f,op,c in conds:
                x=X['F'][f][i]; m&=(x>=c) if op=='>=' else (x<=c)
            q=st(r[m],d[m])
            ok=q['n']>=40 and q['ses']>=10 and q['avg']>base['avg']
            for k in (0,1):
                mk=m&(h==k); ok&= mk.any() and r[mk].mean()>hb[k]
            obj=q['wob']-base['wob'] if q['n'] else np.nan
            ok&= obj==obj and obj>0
            return dict(c=conds,ok=bool(ok),obj=obj)
        cfg=[]
        for f in LEV:
            x=X['F'][f][i]; x=x[~np.isnan(x)]
            if len(x)==0: continue
            lo,hi=np.quantile(x,1/3),np.quantile(x,2/3)
            if lo==hi: continue
            cfg+=[[(f,'>=',lo)],[(f,'<=',hi)]]
        rows=[ev(c) for c in cfg[:18]]
        el=sorted([q for q in rows if q['ok']],key=lambda q:-q['obj'])
        dist=[]
        for q in el:
            if q['c'][0][0] not in [z['c'][0][0] for z in dist]: dist.append(q)
        pairs=[]
        if len(dist)>=2: pairs.append(dist[0]['c']+dist[1]['c'])
        if len(dist)>=3: pairs.append(dist[0]['c']+dist[2]['c'])
        pr=[ev(c) for c in pairs]
        if not el: res.append((s,'FAIL (no fit)')); continue
        best=el[0]; pe=[q for q in pr if q['ok'] and q['obj']>=best['obj']+0.01]
        if pe: best=max(pe,key=lambda q:q['obj'])
        out=[]
        for nm in ('V','L'):
            j=idx[nm].get(s,np.array([],int)); r2=R[nm][j]; d2=DC[nm][j]
            ok=~np.isnan(r2); j=j[ok]; r2=r2[ok]; d2=d2[ok]
            m=np.ones(len(j),bool)
            for f,op,c in best['c']:
                x=X[nm][f][j]; m&=(x>=c) if op=='>=' else (x<=c)
            out+= [st(r2,d2), st(r2[m],d2[m])]
        res.append((s,verdict(*out)))
    return res
if __name__=='__main__':
    N=int(sys.argv[1]); allr=[]
    for k in range(N):
        rr=run(1000+k); v=pd.Series([x[1] for x in rr])
        allr.append(dict(run=k,PASS=(v=='PASS').sum(),PASS_thin=(v=='PASS (live thin)').sum(),NEAR=(v=='NEAR').sum(),nsetups=len(v)))
        if k%10==0: print(allr[-1],flush=True)
    A=pd.DataFrame(allr); A.to_csv('placebo_pipe.csv',index=False)
    print(A.describe().round(2).to_string())
    print('P(PASS+thin >= obs)', {o:((A.PASS+A.PASS_thin)>=o).mean() for o in (5,6,7,8)}, 'P(PASS>=6)',(A.PASS>=6).mean())
