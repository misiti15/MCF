"""Educational only - not financial advice. Stress tests: 20,000 paths (Monte Carlo noise), other bases for the ceiling, pace-gap split, groups."""
import json, sys, numpy as np, pandas as pd
sys.dont_write_bytecode=True
import verify as V
T='/home/user/rx/research/explorer/2026-12-25-A-verdict-clock/'
def fast(own,pool,need,have,h=64,sims=20000,rng=None):
    if have>=30 and need<=0: return np.ones(h)
    v=np.unique(np.r_[own,pool]); a=np.array([(own==x).sum()+V.K*((pool==x).mean() if len(pool) else 0) for x in v],float); a=np.maximum(a,1e-12)
    c=rng.dirichlet(a,size=sims).cumsum(1); c[:,-1]=1; r=np.arange(sims)[:,None]
    i=np.searchsorted((c+r).ravel(),(rng.random((sims,h))+r).ravel()).reshape(sims,h)-r*len(v)
    ok=have+v[np.clip(i,0,len(v)-1)].cumsum(1)>=30; ok[:,:max(need-1,0)]=False; return ok.mean(0)
V.simulate=fast; SL=('SLOW','STUCK')
ss,sg,tr=V.load(); d=V.panel(ss); st=pd.read_csv(T+'t1_status/status.csv').set_index('setup')['class']; ac=pd.read_csv(T+'t3_slow/all_classes.csv').set_index('setup')
seated=list(st.index); O={'t1_vs_t3_class_diffs':int((st!=ac.cls.reindex(st.index)).sum())}
C=V.classes(d,seated); slow=[s for s in seated if C[s][0] in SL]; t3=[s for s in seated if st[s] in SL]
O['20k']=dict(slow=len(slow),diff_vs_t1={s:[C[s][:2],st[s]] for s in seated if C[s][0]!=st[s]})
O['p50_19_28_or_60_70']={s[:30]:int(C[s][1]) for s in seated if C[s][1] in(22,23,24,25)}
key=['setup','date','symbol','side']; tk=set(map(tuple,tr[key].drop_duplicates().to_numpy()))
b=sg[sg.status!='submitted'].assign(reason=lambda x:x.reason.fillna('')); b=b[[t not in tk for t in map(tuple,b[key].to_numpy())]]; b['g']=V.grp(b)
E=lambda x:x.drop_duplicates(key).groupby(['setup','date']).size()
lv=lambda c:dict(leave=sum(c[s][0] not in SL for s in t3),from_stuck=sum(c[s][0] not in SL for s in t3 if st[s]=='STUCK'))
al=V.classes(d,t3,E(b)); O['ceil_all_20k']=lv(al); O['ceil_all_names']={s[:40]:int(al[s][1]) for s in t3 if al[s][1]<=26}
O['ceil_pool_20k']=lv(V.classes(d,t3,E(b),True)); O['ceil_account_20k']=lv(V.classes(d,t3,E(b[b.g=='account'])))
# old days (before 12-02) carry no block record, so they are never lifted: use post-12-02 days only, count so far unchanged
q=d.copy(); q['inf']=np.where(q.date<V.START,1,q.inf)
def cl2(extra,pool,names=None):  # days so far kept from the full record
    rng=np.random.default_rng(5); z=q[q.inf==0].set_index(['setup','date']); z['b']=z.trades; z['l']=z.b+(extra.reindex(z.index).fillna(0).astype(int) if extra is not None else 0); z=z.reset_index()
    z['fk']=[V.fam(s,f) for s,f in zip(z.setup,z.family)]; tot=d.groupby('setup').trades.sum(); nd=d[d.inf==0].groupby('setup').size(); o={}
    for s in (names or seated):
        m=z.setup==s; p=z[~m&(z.fk==z.fk[m].iloc[0])]; p=p if len(p)>=100 else z[~m]
        o[s]=V.cls(fast(z.l[m].to_numpy(),(p.l if pool else p.b).to_numpy(),15-nd[s],tot[s],rng=rng),tot[s],nd[s])
    return o
B=cl2(None,0); O['arena_days_base_slow']=sum(v[0] in SL for v in B.values()); O['arena_days_t3set_already_out']=lv(B)
O['arena_days_ceiling_own']=lv(cl2(E(b),0,t3)); O['arena_days_ceiling_pool']=lv(cl2(E(b),1,t3))
bs=[s for s in seated if B[s][0] in SL]; c=cl2(E(b),0,bs); O['arena_days_own_set']=dict(n=len(bs),leave=sum(c[s][0] not in SL for s in bs))
old=d[(d.inf==0)&d.setup.isin(t3)]; O['share_of_slow_days_before_1202']=round(float((old.date<V.START).mean()),3)
# without 12-24
q3,_,_=V.load(V.LAST); C2=V.classes(V.panel(q3),seated); s2=[s for s in seated if C2[s][0] in SL]; O['no1224_20k']=dict(n=len(s2),added=[(s[:30],int(C[s][1]),int(C2[s][1])) for s in s2 if s not in slow],dropped=[(s[:30],int(C[s][1]),int(C2[s][1])) for s in slow if s not in s2])
# split and gap on T1's set
a=d[(d.date>=V.START)&d.setup.isin(seated)&(d.inf==0)].merge(sg.drop_duplicates(key).groupby(['setup','date']).size().rename('n').reset_index(),how='left',on=['setup','date']).fillna({'n':0})
a['c']=np.where(a.trades>0,'traded',np.where(a.n>0,'blocked','none'))
def f(x): sd=(x.c!='none').sum(); return np.array([sd/len(x),x.n.sum()/sd,x.trades.sum()/x.n.sum()])
m=a.setup.isin(t3); O['split_t3set']=dict(days=int(m.sum()),**(100*a[m].c.value_counts(normalize=True)).round(1)); g=np.log(f(a[m])/f(a[~m])); O['gap']=(100*g/g.sum()).round(1).tolist()
O['traded_but_no_signal_row']=int(((a.trades>0)&(a.n==0)&m).sum()); O['signal_symbol_days']=int(a[m].n.sum())
O['by_date_none_pct']={k:round(100*float((x.c=='none').mean())) for k,x in a[m].groupby('date')}
u=b.drop_duplicates(key); u=u[u.setup.isin(t3)]; O['blocked']=len(u)
O['reasons']=b[b.setup.isin(t3)].drop_duplicates(key+['bucket']).bucket.value_counts().to_dict(); O['on1224']=int((u.date==V.LAST).sum())
x=a[m].assign(gen=a.family=='GEN',side=ac.side.reindex(a.setup[m]).to_numpy())
for k in('gen','side'): O['grp_'+k]={str(n):dict(setups=int(y.setup.nunique()),leave=sum(al[s][0] not in SL for s in y.setup.unique()),**(100*y.c.value_counts(normalize=True)).round(0)) for n,y in x.groupby(k)}
# sensitivity of the split when low-weight setups count equally
pp=a[m].groupby('setup').c.value_counts(normalize=True).unstack(fill_value=0).mean(); O['split_setup_equal_weight']=(100*pp).round(1).to_dict()
json.dump(O,open('stress.json','w'),indent=1,default=str); print(json.dumps(O,indent=1,default=str))
