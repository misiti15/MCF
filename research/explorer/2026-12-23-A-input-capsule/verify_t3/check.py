"""Independent T3 verifier: own clock (K0/K1/K2/K*), own gate, own SIP fetch cross-check. No imports from the track.
Compares SIP-rebuilt gate with Live's recorded gate. Not lots, not R. Educational only - not financial advice."""
import json,re,os,glob,subprocess,time,sys
from bisect import bisect_left
from pathlib import Path
import numpy as np,pandas as pd
S=Path('/tmp/claude-0/-home-user-MCF/eb9fdbf1-da90-55f4-a89d-075c91a83b7d/scratchpad'); W=S/'verify_t3'; V=Path(__file__).parent
TEST=['2026-12-02','2026-12-15','2026-12-21','2026-12-22','2026-12-23']; FRESH=TEST[2:]
BR=dict(primary='mcf-data',testing='mcf-data-testing',testing2='mcf-data-testing2',gen='mcf-data-gen',livelab='mcf-data-livelab',explore1='mcf-data-explore1',testingd='mcf-data-testingd',testinge='mcf-data-testinge',testingf='mcf-data-testingf')
def fam(s):
    while True:
        r=re.sub(r'-(FD|WB\d+|RQ[A-Za-z0-9]*(-\d+)?)$','',s)
        if r==s: return s
        s=r
q=pd.read_parquet(S/'tables/quotes.parquet'); q['day']=q.t.str[:10]
q=q[(q.account!='graveyard')&q.bid.notna()].reset_index(drop=True)
q['tt']=pd.to_datetime(q.t,utc=True).dt.as_unit('ns'); q['qt']=pd.to_datetime(q.qts,utc=True,format='ISO8601').dt.as_unit('ns')
q['ts']=q.tt.astype('int64')/1e9; q['lag']=(q.qt.astype('int64')-q.tt.astype('int64'))/1e9+q.age_s
q['fam']=q.strat.map(fam); q['test']=q.day.isin(TEST)
def gate(bid,ask,ref,stop):
    if not(bid>0 and ask>0 and ask>=bid): return None
    b=round((ask-bid)/((ask+bid)/2)*1e4,1); r=abs(ref-stop)
    return b<=30 and not(r>0 and (ask-bid)/r>0.25)
q['live']=[gate(*x) for x in q[['bid','ask','ref','stop']].values]
# order: config order from the day's as-traded setups file (setup_order first)
O={}; LF={}
for a,b in BR.items():
    for d in sorted(q[q.account==a].day.unique()):
        p=subprocess.run(['git','-C','/home/user/MCF','show',f'origin/{b}:setups/{d}.json'],capture_output=True)
        if p.returncode: O[a,d]={}; continue
        j=json.loads(p.stdout); st=list(j['strategies']); so=(j.get('live') or {}).get('setup_order') or j.get('setup_order') or []
        o=[s for s in so if s in st]+[s for s in st if s not in so]; O[a,d]={s:i for i,s in enumerate(o)}
        LF[a,d]=(j.get('live') or {}).get('longs_first_on_ties',True)
q['pos']=[(s,(0 if sd==1 else 1) if LF.get((a,d),True) else 0,O[a,d].get(n,999)) for s,sd,n,a,d in zip(q.sym,q.side,q.strat,q.account,q.day)]
q['fetch']=q.ts+q.lag
cal=q[~q.test]; K1=float(cal.lag.median())
gaps=[]
for _,g in cal.groupby(['account','t']):
    f=np.sort(g.fetch.values); gaps+=list(np.diff(f))
s=float(np.median(gaps))
q['k2']=K1; q['anch']=False; q['own_near']=False
for _,g in q.groupby(['account','t']):
    R=g[['pos','fam','fetch']].values.tolist()
    for i,(p,f,_) in zip(g.index,R):
        oth=sorted((x[0],x[2]) for x in R if x[1]!=f)
        if not oth: continue
        t0=q.at[i,'ts']; lo=[x for x in oth if x[0]<p]; hi=[x for x in oth if x[0]>=p]
        if lo and hi: v=(lo[-1][1]+hi[0][1])/2-t0
        elif lo: v=lo[-1][1]+s-t0
        else: v=max(0,hi[0][1]-s-t0)
        q.at[i,'k2']=v; q.at[i,'anch']=True
        q.at[i,'ownbefore']=any(x[1]==f and x[0]<p for x in R)
q.to_pickle(W/'q.pkl')
sip={}
for f in glob.glob(str(S/'sip/*.jsonl')):
    for l in open(f):
        try: a,b,c=json.loads(l)
        except ValueError: continue
        sip[a,int(b)]=c
out=dict(K1=K1,s=s,n_cal=len(cal),n_test=int(q.test.sum()),anch_test=float(q[q.test].anch.mean()))
T=q[q.test].copy(); LAG=dict(K0=0*T.lag,K1=0*T.lag+K1,K2=T.k2,Kstar=T.lag)
miss=set()
for m,lg in LAG.items():
    k=[(a,int(np.floor(x+1e-6))*10**9) for a,x in zip(T.sym,T.ts+lg)]
    miss|={x for x in k if x not in sip}
    g=[gate(sip[x][0],sip[x][1],r,st) if sip.get(x) else None for x,r,st in zip(k,T.ref,T.stop)]
    T['g_'+m]=g; T['k_'+m]=[x[1] for x in k]; T['ok_'+m]=[a is not None and a==b for a,b in zip(g,T.live)]
out['cache_missing']=len(miss); json.dump(sorted(miss),open(W/'miss.json','w'))
M=list(LAG)
def tab(x): return {m:round(100*x['ok_'+m].mean(),2) for m in M}|{'n':len(x)}
def ci(a,b,x):
    d=(x.groupby('day')['ok_'+a].mean()-x.groupby('day')['ok_'+b].mean())*100
    from scipy.stats import t; h=t.ppf(.975,len(d)-1)*d.std()/len(d)**.5; return [round(v,2) for v in(d.mean(),d.mean()-h,d.mean()+h)]
out.update(test=tab(T),fresh=tab(T[T.day.isin(FRESH)]),daily={d:tab(g) for d,g in T.groupby('day')},anchored=tab(T[T.anch]),fallback=tab(T[~T.anch]),always_pass=round(100*T.live.mean(),2),
 ci_sess={f'{a}-{b}':ci(a,b,T) for a,b in(('K2','K0'),('K2','K1'),('K1','K0'))})
b,c=T.ok_K2&~T.ok_K1,~T.ok_K2&T.ok_K1; out['K2_vs_K1_flips']=[int(b.sum()),int(c.sum())]
b,c=T.ok_K2&~T.ok_K0,~T.ok_K2&T.ok_K0; out['K2_vs_K0_flips']=[int(b.sum()),int(c.sum())]
cl=T[T.anch&(T.ownbefore!=True)]; out['anchored_no_own_before']=tab(cl)
T.to_pickle(W/'T.pkl'); json.dump(out,open(V/'results.json','w'),indent=1); print(json.dumps(out,indent=1))
