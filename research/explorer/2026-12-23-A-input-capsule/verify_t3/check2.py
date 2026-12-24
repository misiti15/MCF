"""Second pass: K3a/K3b re-derived, CAL re-scored, SIP cache re-fetched on a random sample, leak and significance stress tests.
Own code (track scripts were read by now; nothing imported). [added] throughout. Educational only - not financial advice."""
import json,glob,os,re,time
from bisect import bisect_left
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np,pandas as pd,requests
from scipy.stats import binomtest,t as td
S=Path('/tmp/claude-0/-home-user-MCF/eb9fdbf1-da90-55f4-a89d-075c91a83b7d/scratchpad'); W=S/'verify_t3'; V=Path(__file__).parent
FRESH=['2026-12-21','2026-12-22','2026-12-23']; H={"APCA-API-KEY-ID":os.environ["ALPACA_API_KEY"],"APCA-API-SECRET-KEY":os.environ["ALPACA_SECRET_KEY"]}
q=pd.read_pickle(W/'q.pkl'); r1=json.load(open(V/'results.json')); K1,s=r1['K1'],r1['s']; out={}
def gate(bid,ask,ref,stop):
    b=round((ask-bid)/((ask+bid)/2)*1e4,1); r=abs(ref-stop); return b<=30 and not(r>0 and (ask-bid)/r>.25)
sip={}
for f in glob.glob(str(S/'sip/*.jsonl')):
    for l in open(f):
        try:a,b,c=json.loads(l)
        except ValueError: continue
        sip[a,int(b)]=c
def get(k):
    sy,ns=k; e=pd.Timestamp(ns,tz='UTC')
    for back in (10,300,1800):
        for n in range(8):
            r=requests.get(f'https://data.alpaca.markets/v2/stocks/{sy}/quotes',headers=H,timeout=30,params=dict(start=(e-pd.Timedelta(seconds=back)).isoformat().replace('+00:00','Z'),end=e.isoformat().replace('+00:00','Z'),feed='sip',limit=50,sort='desc'))
            if r.status_code==429 or r.status_code>=500: time.sleep(2+2*n); continue
            r.raise_for_status(); break
        for x in r.json().get('quotes') or []:
            if x['bp']>0 and x['ap']>=x['bp']: return k,[float(x['bp']),float(x['ap']),x['t'],(x['ap']-x['bp'])/((x['ap']+x['bp'])/2)*1e4]
    return k,None
def need(keys):
    todo=[k for k in set(keys) if k not in sip]
    with ThreadPoolExecutor(12) as ex, open(S/'sip/verify_t3.jsonl','a') as fh:
        for k,v in ex.map(get,todo): sip[k]=v; fh.write(json.dumps([k[0],k[1],v])+'\n')
    return len(todo)
# scan model
f=sorted(glob.glob(str(S/'packs_all/*1min-2026-11-17*')))[0]; d=pd.read_parquet(f); sy=sorted(set(d['symbol'] if 'symbol' in d else d.index.get_level_values(0)))
q['pl']=[bisect_left(sy,x)/len(sy) for x in q.sym]; cal=q[~q.test]
par={a:np.polyfit(g.pl,g.lag,1)[::-1] for a,g in cal.groupby('account')}
q['k3a']=[max(1,par[a][0]+par[a][1]*p) for a,p in zip(q.account,q.pl)]
cor=lambda n:re.sub(r'\d+$','',n.split('-')[0]); q['cfam']=q.strat.map(cor)
def anchors(col,skip_same_sym=False,k3=False):
    r=pd.Series(np.nan,index=q.index)
    for _,g in q[q.use].groupby(['account','t']):
        R=[(p,x,y,k) for p,x,y,k in zip(g.pos,g[col],g.fetch,g.k3a)]
        for i,(p,x,_,k) in zip(g.index,R):
            o=sorted((a[0],a[2],a[3]) for a in R if a[1]!=x and not(skip_same_sym and a[0][0]==p[0]))
            if not o: continue
            t0=q.at[i,'ts']; lo=[a for a in o if a[0]<p]; hi=[a for a in o if a[0]>=p]; L=lambda a:a[1]-t0
            if k3:
                if lo and hi:
                    a,b=lo[-1],hi[0]; v=L(a)+(L(b)-L(a))*((k-a[2])/(b[2]-a[2]) if b[2]>a[2] else .5)
                else: a=(lo[-1:] or hi[:1])[0]; v=max(0,L(a)*k/a[2])
            else: v=(L(lo[-1])+L(hi[0]))/2 if lo and hi else L(lo[-1])+s if lo else max(0,L(hi[0])-s)
            r[i]=v
    return r
# CAL sample with the pre-registered seed, same row order
rng=np.random.default_rng(20261223); ix=[]
for _,x in cal.groupby(['account','day'],sort=True): ix+=list(rng.choice(x.index.values,size=min(120,len(x)),replace=False))
q['samp']=False; q.loc[ix,'samp']=True
polls=q[q.samp|q.test].groupby(['account','t']).size().index; q['use']=pd.MultiIndex.from_frame(q[['account','t']]).isin(polls)
q['k3b']=anchors('fam',k3=True).fillna(q.k3a)
q['c2']=anchors('cfam').fillna(K1); q['k2ns']=anchors('fam',skip_same_sym=True).fillna(K1)
def score(X,lags):
    X=X.copy(); tot={}
    for m,l in lags.items():
        # same rounding as the frozen parameter file (K1 to 0.01 s) so that boundary seconds match
        k=[(a,int(np.floor(v+1e-6))*10**9) for a,v in zip(X.sym,X.ts+l)]; tot[m]=need(k)
        X['ok_'+m]=[bool(sip[a]) and gate(*sip[a][:2],r,st)==lv for a,r,st,lv in zip(k,X.ref,X.stop,X.live)]; X['key_'+m]=k
    return X,tot
A={'K0':0*q.lag,'K1':0*q.lag+54.05,'K2':q.k2.where(q.anch,54.05),'Kstar':q.lag,'K3a':q.k3a,'K3b':q.k3b}
pt=lambda x,ms:{m:round(100*x['ok_'+m].mean(),2) for m in ms}|{'n':len(x)}
C,n1=score(q[q.samp],{k:v[q.samp] for k,v in A.items()}); out['CAL']=pt(C,A)|{'newly_fetched':n1}
B=A|{'K2_coarse_family':q.c2.where(q.c2!=K1,54.05),'K2_no_same_symbol_anchor':q.k2ns.where(q.k2ns!=K1,54.05)}
T,n2=score(q[q.test],{k:v[q.test] for k,v in B.items()}); out['TEST']=pt(T,B)|{'newly_fetched':n2}
out['TEST_FRESH']=pt(T[T.day.isin(FRESH)],B); out['TEST_wo_1202']=pt(T[T.day!='2026-12-02'],B)
out['daily']={d:pt(g,B) for d,g in T.groupby('day')}
out['anchored']=pt(T[T.anch],B); out['fallback']=pt(T[~T.anch],B)
out['share_anchored_coarse']=round((T.index.isin(T.index[q.c2[T.index]!=K1])).mean(),3)
def stat(a,b,X=None):
    X=T if X is None else X; z=100*(X['ok_'+a].astype(float)-X['ok_'+b].astype(float)); g=z.groupby(X.day).agg(['sum','size']); n=len(g); e=z.mean()
    se=np.sqrt(n/(n-1)*((g['sum']-e*g['size'])**2).sum())/g['size'].sum(); h=td.ppf(.975,n-1)*se
    w,l=int((z>0).sum()),int((z<0).sum()); r=np.random.default_rng(1); u=z.groupby([X.day,X.sym]).agg(['sum','size']).values; i=r.integers(0,len(u),(4000,len(u)))
    bs=u[i,0].sum(1)/u[i,1].sum(1)
    return dict(diff=round(e,2),ci_day=[round(e-h,2),round(e+h,2)],wins=w,losses=l,sign_p=round(binomtest(w,w+l).pvalue,4) if w+l else None,ci_symday_boot=np.round(np.quantile(bs,[.025,.975]),2).tolist(),days_better=int((g['sum']>0).sum()),by_day=(g['sum']/g['size']).round(2).tolist())
FR=T[T.day.isin(FRESH)]
out['paired']={f'{a}-{b}':stat(a,b) for a,b in(('K1','K0'),('K2','K0'),('K2','K1'),('K3a','K2'),('K3b','K2'),('K3b','K3a'),('K2_coarse_family','K1'),('K2_no_same_symbol_anchor','K1'))}
out['paired_FRESH']={f'{a}-{b}':stat(a,b,FR) for a,b in(('K2','K0'),('K2','K1'),('K3a','K2'),('K3b','K3a'))}
# never-seated: no other own-family row anywhere in the poll
nown=q.groupby(['account','t','fam']).fam.transform('size'); T['alone']=nown[T.index]==1
out['anchored_only_own_row_in_poll']=pt(T[T.anch&T.alone],B); out['anchored_with_other_own_rows']=pt(T[T.anch&~T.alone],B); out['same_symbol_other_family_anchor_share']=round(float((q.k2ns[T.index]!=q.k2[T.index]).mean()),3)
out['lag_abs_err_median']={m:round(float((T.lag-B[m][T.index]).abs().median()),1) for m in B if m!='Kstar'}
# clock structure on CAL
cal=q[~q.test]; out['lag_CAL']={'median':round(cal.lag.median(),1),'q05_95':cal.lag.quantile([.05,.95]).round(1).tolist(),'R2_place':round(np.corrcoef(cal.pl,cal.lag)[0,1]**2,3)}
dm=lambda c:c-c.groupby([cal.account,cal.t]).transform('mean'); x,y=dm(cal.pl),dm(cal.lag); out['lag_CAL']['R2_place_within_poll']=round(np.corrcoef(x,y)[0,1]**2,3)
out['lag_CAL']['R2_place_plus_poll_effect_total']=round(1-((y-x*(x@y)/(x@x))**2).sum()/((cal.lag-cal.lag.mean())**2).sum(),3)
rows=[]
O=json.load(open(V.parent/'t3_clock/order.json'))['order']   # input only: number of enabled setups per account-day
for (a,d),g in cal.groupby(['account','day']):
    if len(g)>=30: m,c=np.polyfit(g.pl,g.lag,1); rows.append((a,d,m,c,len(O[f'{a}|{d}'])))
F=pd.DataFrame(rows,columns=['a','d','scan','c','n']); out['scan_s']=F.scan.quantile([.1,.5,.9]).round(1).tolist()
out['scan_s_per_extra_enabled_setup']={'pooled':round(np.polyfit(F.n,F.scan,1)[0],2),'within_account':round(float(np.polyfit(F.n-F.groupby('a').n.transform('mean'),F.scan-F.groupby('a').scan.transform('mean'),1)[0]),2)}
g=cal.sort_values('fetch').groupby(['account','t']); D=cal.sort_values('fetch').assign(gap=g.fetch.diff(),ps=g.status.shift(),psym=g.sym.shift(),dp=g.pl.diff())
D=D[D.gap.notna()]; same=D[(D.psym==D.sym)&(D.ps=='submitted')].gap; out['order_cost_same_symbol']={'n':len(same),'median':round(same.median(),2),'p90':round(same.quantile(.9),2)}
M=np.column_stack([np.ones(len(D)),D.dp,(D.ps=='submitted')]).astype(float); out['order_cost_regression_s']=round(float(np.linalg.lstsq(M,D.gap,rcond=None)[0][2]),3)
# SIP cache re-fetch and look-ahead
r=np.random.default_rng(7); ks=sorted({k for m in('K0','K1','K2','Kstar') for k in T['key_'+m]}); pick=[ks[i] for i in r.choice(len(ks),400,replace=False)]
with ThreadPoolExecutor(12) as ex: re_={k:v for k,v in ex.map(get,pick)}
out['refetch']={'n':len(pick),'same_bid_ask':sum(1 for k in pick if (re_[k] or [0,0])[:2]==(sip[k] or [0,0])[:2])}
out['quotes_after_key']=sum(1 for k in ks if sip[k] and pd.Timestamp(sip[k][2]).value>k[1]); out['no_quote_keys']=sum(1 for k in ks if not sip[k])
json.dump(out|{'first_pass':r1},open(V/'results.json','w'),indent=1); T.drop(columns=[c for c in T if c.startswith('key_')]).to_pickle(W/'T2.pkl')
# comparison with the track's own rows, after everything above
X=pd.read_csv(V.parent/'t3_clock/test_rows.csv'); X['t']=pd.to_datetime(X.t,utc=True,format='ISO8601').dt.as_unit('ns'); Y=T.assign(t=T.tt).merge(X,on=['account','t','sym','strat','side'],suffixes=('','_tr'))
cmp={m:int((Y['ok_'+m]!=Y[m+'_ok']).sum()) for m in A}|{'joined':len(Y),'K2_lag_maxdiff':round(float((q.k2.where(q.anch,54.05)[T.index].values-Y.K2_lag.values).__abs__().max()),3) if len(Y)==len(T) else None}
out['row_diffs_vs_track']=cmp; json.dump(out|{'first_pass':r1},open(V/'results.json','w'),indent=1); print(json.dumps(out))
