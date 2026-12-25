"""Educational only - not financial advice. Independent rebuild of T3 from raw tables (no track code imported)."""
import json, sys, numpy as np, pandas as pd
D='/home/user/rx/research/explorer/2026-12-24-A-seat-use/data/'; K=5; START='2026-12-02'; LAST='2026-12-24'
SYS=lambda r: r.str.startswith('missed')|r.str.startswith('position mismatch')
def load(drop=None):
    ss=pd.read_csv(D+'setup_sessions.csv.gz'); sg=pd.read_csv(D+'signals_arena.csv.gz'); tr=pd.read_csv(D+'trades.csv.gz')
    if drop: ss,sg,tr=[x[x.date!=drop] for x in (ss,sg,tr)]
    return ss,sg,tr
def fam(s,f): 
    if f!='GEN': return f
    return 'GEN-L' if '-long' in s else 'GEN-S' if '-short' in s else 'GEN-?'
def grp(b):
    return np.select([b.reason.pipe(SYS),b.bucket.isin(['setup_daily_loss','burst_brake']),
      b.bucket.isin(['lot_cap','max_positions_setup','opposite_side','already_in_symbol','twin','slots','buying_power','shock'])|(b.reason=='daily loss limit')],
      ['system','own','account'],'setup')
def panel(ss):
    d=ss.groupby(['setup','date']).agg(trades=('trades','sum'),inf=('seat_inferred','min'),family=('family','first')).reset_index()
    return d
def simulate(own,pool,need_days,have,h=64,sims=4000,rng=None):
    v=np.unique(np.r_[own,pool]); a=np.array([(own==x).sum()+K*(pool==x).mean() for x in v],float)
    p=rng.dirichlet(a,size=sims); c=p.cumsum(1); c[:,-1]=1.0000001
    u=rng.random((sims,h)); idx=(u[:,:,None]>c[:,None,:]).sum(2)
    cum=have+v[idx].cumsum(1); ok=cum>=30
    ok[:, :max(need_days-1,0)]=False
    return ok.mean(0)
def cls(P,have,days):
    if have>=30 and days>=15: return 'READY',0
    w=np.nonzero(P>=.5)[0]; f=w[0]+1 if len(w) else 99
    return ('SOON' if f<=9 else 'ON THE WAY' if f<=23 else 'SLOW' if f<=64 else 'STUCK'),f
def classes(d,seated,extra=None,extra_pool=False,seed=1,owndays=None):
    rng=np.random.default_rng(seed); q=d[d.inf==0].copy(); q['t']=q.trades
    tot=d.groupby('setup').trades.sum()
    q=q.set_index(['setup','date']); base=q.t.copy()
    if extra is not None:
        e=extra.reindex(q.index).fillna(0).astype(int); lift=(base+e)
    else: lift=base
    q=q.assign(base=base,lift=lift).reset_index(); q['fk']=[fam(s,f) for s,f in zip(q.setup,q.family)]
    out={}
    for s in seated:
        o=q[q.setup==s]; p=q[(q.setup!=s)&(q.fk==(o.fk.iloc[0]))]
        if len(p)<100: p=q[q.setup!=s]
        own=o.lift.to_numpy(); pool=(p.lift if extra_pool else p.base).to_numpy()
        P=simulate(own,pool,15-len(o),tot[s],rng=rng); out[s]=cls(P,tot[s],len(o))+(P[63],)
    return out
def run(drop=None):
    ss,sg,tr=load(drop); d=panel(ss); last=ss.date.max(); R={}
    seated=sorted(ss[(ss.date==last)&(ss.account!='graveyard')&(ss.seated==1)&(ss.seat_inferred==0)].setup.unique()) 
    if drop: seated=run.seated
    else: run.seated=seated
    C=classes(d,seated); slow={s for s in seated if C[s][0] in('SLOW','STUCK')}
    sg=sg.assign(reason=sg.reason.fillna(''))
    # day split
    a=d[(d.date>=START)&d.setup.isin(seated)].copy()
    ns=sg.groupby(['setup','date']).agg(n=('symbol','size'),sent=('status',lambda x:(x=='submitted').any())).reset_index()
    a=a.merge(ns,how='left',on=['setup','date']); a.n=a.n.fillna(0); a.sent=a.sent.fillna(False).astype(bool)
    a['c']=np.select([a.trades>0,a.sent,a.n>0],['traded','sent_no_trade','blocked'],'none')
    a['slow']=a.setup.isin(slow); a['cl']=a.setup.map(lambda s:C[s][0])
    sp=lambda x:dict(setups=int(x.setup.nunique()),days=len(x),**(100*x.c.value_counts(normalize=True)).round(1).to_dict())
    R['split']={'slowset':sp(a[a.slow]),'SLOW':sp(a[a.cl=='SLOW']),'STUCK':sp(a[a.cl=='STUCK']),'rest':sp(a[~a.slow])}
    pn=a[a.slow].groupby('setup').c.apply(lambda c:(c=='none').mean()); R['median_none']=round(100*pn.median(),1); R['no_signal_at_all']=int((pn==1).sum())
    # distinct blocked signals not traded that day
    key=['setup','date','symbol','side']; tk=set(map(tuple,tr[key].drop_duplicates().to_numpy()))
    b=sg[sg.status!='submitted'].copy(); b=b[[t not in tk for t in map(tuple,b[key].to_numpy())]]
    b['g']=grp(b); u=b.drop_duplicates(key)
    R['sent_but_untraded_keys_in_blocked']=int(u.merge(sg[sg.status=='submitted'][key].drop_duplicates(),on=key).setup.isin(slow).sum())
    us=u[u.setup.isin(slow)]; bs=b[b.setup.isin(slow)]
    R['blocked']=len(us); R['blocked_groups_any']=bs.drop_duplicates(key+['g']).g.value_counts().to_dict()
    pr={'setup':0,'account':1,'own':2,'system':3}
    R['blocked_first_group']=us.g.value_counts().to_dict()
    R['reasons']=bs.drop_duplicates(key+['bucket']).bucket.value_counts().to_dict()
    vc=us.setup.value_counts(); R['top3_share']=round(100*vc.head(3).sum()/len(us)); R['top3']=vc.head(3).to_dict(); R['setups_no_block']=len(slow)-vc.size
    R['blocked_0n_1224']=int((us.date=='2026-12-24').sum())
    sigd=sg.drop_duplicates(key).groupby('setup').size()
    for n,m in(('slow',a.slow),('rest',~a.slow)):
        x=a[m]; R['sig_per_day_'+n]=round(sigd.reindex(x.setup.unique()).fillna(0).sum()/len(x),2); R['tr_per_day_'+n]=round(x.trades.sum()/len(x),2)
    cnt=lambda z:z.groupby(['setup','date']).size()
    keyset=lambda gs:cnt(b[b.g.isin(gs)].drop_duplicates(key))
    ceil={}
    for n,e,pl in(('all',cnt(u),0),('account',keyset(['account']),0),('setup',keyset(['setup']),0),('own',keyset(['own']),0),('all_pool',cnt(u),1)):
        c=[classes(d,seated,e,pl,seed=s) for s in((1,2,3) if n in('all','account') and not drop else (1,))]
        ceil[n]=[dict(leave=sum(x[s][0] not in('SLOW','STUCK') for s in slow),stuck_leave=sum(x[s][0] not in('SLOW','STUCK') for s in slow if C[s][0]=='STUCK'),into_other=sum(x[s][0] in('SLOW','STUCK') for s in seated if s not in slow)) for x in c]
        if n=='all': ALL=c[0]
    R['ceiling']=ceil; R['class_counts']=pd.Series([C[s][0] for s in seated]).value_counts().to_dict()
    R['seed_slow_sizes']=[sum(v[0] in('SLOW','STUCK') for v in classes(d,seated,seed=s).values()) for s in(2,3,4)]
    return R,C,ALL,a,us
if __name__=='__main__':
    R,C,ALL,a,us=run(); R2,C2,_,_,_=run(LAST)
    T='/home/user/rx/research/explorer/2026-12-25-A-verdict-clock/'
    st=pd.read_csv(T+'t1_status/status.csv').set_index('setup')['class']; sl=pd.read_csv(T+'t3_slow/slow_setups.csv')
    mine={s for s in C if C[s][0] in('SLOW','STUCK')}; t1=set(st[st.isin(['SLOW','STUCK'])].index); t3=set(sl.setup)
    cmp=dict(n=len(C),t1_vs_t3_symdiff=sorted(t1^t3),mine_vs_t1={s:[C[s][0],st.get(s)] for s in C if C[s][0]!=st.get(s)},mine_slow_minus=sorted(mine-t3),t3_minus=sorted(t3-mine))
    s2={s for s in C2 if C2[s][0] in('SLOW','STUCK')}; cmp['no1224_in_out']=[len(s2-mine),len(mine-s2)]
    cmp['few_days_since_1202']=int((a[a.setup.isin(t3)].groupby('setup').size()<5).sum())
    n0=a[a.slow].groupby('setup').c.apply(lambda c:(c=='none').mean()); cmp['none_at_all']=sorted(n0[n0==1].index)
    m=pd.DataFrame({'days':a[a.slow].groupby('setup').size(),'traded':a[a.slow&(a.c=='traded')].groupby('setup').size(),'sig_dayshare':1-n0}).fillna(0)
    m['leave']=[ALL[s][0] not in('SLOW','STUCK') for s in m.index]; m['blk']=us.setup.value_counts(); m['cls']=[C[s][0] for s in m.index]
    m['p_all64']=[round(ALL[s][2],2) for s in m.index]; m.to_csv('mine_slow.csv')
    json.dump(dict(full=R,no1224=R2,compare=cmp,configs_tried=8),open('results.json','w'),indent=1,default=int); print(json.dumps(dict(full=R,no1224=R2,compare=cmp),indent=1,default=int))
