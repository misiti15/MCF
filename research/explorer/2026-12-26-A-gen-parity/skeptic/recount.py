"""Educational only — not financial advice. A13 skeptic: own recount of the three numbers that matter (Live gap, capture, setup mix) and attacks. Live + Offline recompute; no R."""
import pandas as pd, numpy as np, glob, json
S='/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad'
D='/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/'
R={}
s=pd.read_csv(D+'setup_sessions.csv.gz',comment='#',low_memory=False)
ACC=['gen','primary','testing','testing2','explore1','livelab','testingd','testinge','testingf']
s=s[(s.seated==1)&(s.seat_inferred==0)&s.setup.str.startswith('GEN-')&s.account.isin(ACC)&s.date.between('2026-12-02','2026-12-22')].copy()
sig=pd.read_csv(D+'signals_arena.csv.gz',comment='#',low_memory=False); tr=pd.read_csv(D+'trades.csv.gz',comment='#',low_memory=False)
K=set(zip(sig.date,sig.account,sig.setup))|set(zip(tr.date,tr.account,tr.setup))
s['sd']=[k in K for k in zip(s.date,s.account,s.setup)]
h=pd.concat(pd.read_parquet(f) for f in glob.glob(S+'/t1/hits_2026-*')); h=h[h.emit]; h['date']=h.date.astype(str)
T=set(zip(h.date,h.account,h.setup)); s['td']=[k in T for k in zip(s.date,s.account,s.setup)]
PIN={'SPY','QQQ','IWM','DIA'}; hp=h[~h.symbol.isin(PIN)]; TP=set(zip(hp.date,hp.account,hp.setup)); s['td_nopin']=[k in TP for k in zip(s.date,s.account,s.setup)]
s['G']=s.account.eq('gen'); g,o=s[s.G],s[~s.G]
c=lambda d,x:f'{int(d[x].sum())}/{len(d)}'
R['live']=[c(g,'sd'),c(o,'sd'),100*(g.sd.mean()-o.sd.mean())]; R['offline']=[c(g,'td'),c(o,'td'),100*(g.td.mean()-o.td.mean())]
R['td_no_pinned']=[c(g,'td_nopin'),c(o,'td_nopin')]
R['capture']=[f"{int((g.sd&g.td).sum())}/{int(g.td.sum())}",f"{int((o.sd&o.td).sum())}/{int(o.td.sum())}",'sd without td',int((g.sd&~g.td).sum()),int((o.sd&~o.td).sum())]
p=pd.concat(pd.read_parquet(f) for f in glob.glob(S+'/t3/hits_primary_2026-*')); p=p[p.emit]; p['date']=p.date.astype(str); days=sorted(s.date.unique())
P=p[p.date.isin(days)].drop_duplicates(['date','setup']).groupby('setup').size()/len(days)
def mix(x,ps=None):
    ps=P if ps is None else ps; a=x[x.G].setup.map(ps).fillna(0).mean(); b=x[~x.G].setup.map(ps).fillna(0).mean(); return 100*(a-b)
R['setup_mix']=mix(s); R['mix_share_pct']=100*mix(s)/R['live'][2]
pod=s.setup.str.startswith('GEN-POD1022'); x=s[~pod]; R['no_pod']=[c(x[x.G],'sd'),100*(x[x.G].sd.mean()-x[~x.G].sd.mean()),mix(x)]
# Overlap test: predict each seat-day from the setup's OTHER days it was not seated in this account (out of seat)
PD=set(zip(p.date,p.setup)); seat=set(zip(s.date,s.setup))
def off(st): 
    v=[(d,st) in PD for d in days if (d,st) not in seat]; return (np.mean(v),len(v)) if v else (np.nan,0)
q=pd.DataFrame({st:off(st) for st in s.setup.unique()},index=['p','n']).T; y=s[s.setup.map(q.n)>0]; w=y.setup.map(q.p)
R['out_of_seat_days_only']=dict(gen_days=int(y.G.sum()),oth_days=int((~y.G).sum()),gen_setups=int(y[y.G].setup.nunique()),oth_setups=int(y[~y.G].setup.nunique()),gen_rate=float(100*w[y.G].mean()),oth_rate=float(100*w[~y.G].mean()),live_gap_same=100*float(y[y.G].sd.mean()-y[~y.G].sd.mean()))
rng=np.random.default_rng(13); st=s.groupby(['G','setup']).agg(n=('sd','size'),k=('sd','sum'),t=('td','sum')); st['pn']=st.n*st.index.get_level_values(1).map(P).fillna(0)
A=[st.loc[f][['n','k','t','pn']].to_numpy(float) for f in(True,False)]; B=[]
for _ in range(5000):
    u=[a[rng.integers(0,len(a),len(a))].sum(0) for a in A]; r=[v[1:]/v[0] for v in u]; z=100*(r[0]-r[1]); B.append([*z,z[2]/z[0]])
B=np.array(B); R['by_setup_95']={k:np.percentile(B[:,i],[2.5,97.5]).round(2).tolist() for i,k in enumerate(['live','offline','mix'])}; R['share_of_draws_mix_ge80pct_and_gap_negative']=float(np.mean((B[:,3]>=.8)&(B[:,0]<0))); R['P_gap_ge0']=float(np.mean(B[:,0]>=0))
dead=['GEN-261022-05','GEN-261220-02','GEN-261221-08','GEN-261221-14','GEN-261221-18']; m=s.setup.map(lambda z:any(z.startswith(a) for a in dead) and (not z.startswith('GEN-261022-05') or z.endswith('WB2'))); R['never_signalled_days']=[int((m&s.G).sum()),int((m&~s.G).sum()),'td among them',int(s[m].td.sum())]
O=o.td.sum()+int(m.sum()); gap=100*(g.td.mean()-O/len(o)); R['if_those_all_td']=dict(offline_gap=gap,ratio=100*gap/R['live'][2],diff=R['live'][2]-gap,capture_diff=100*(1-o.sd.sum()/O))
u={}
for a in ACC:
    for d in days:
        z=pd.read_csv(f'{S}/uni/{a}_{d}.csv.gz'); u[a,d]=sorted(PIN-set(z.symbol))
R['index_ETFs_missing_from_universe_files']={f'{a} {d}':v for (a,d),v in u.items() if v}
R['accounts_days_checked']=len(u)
print(json.dumps(R,indent=1,default=float)); json.dump({'note':'Educational only — not financial advice. Live gap; Offline recompute for triggers.',**R},open(__file__.replace('recount.py','results.json'),'w'),indent=1,default=float)
