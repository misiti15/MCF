"""Independent check of A14 T3. Educational only - not financial advice."""
import sys,re,json,os
import numpy as np,pandas as pd
W,O=sys.argv[1:3]; R={}; rng=np.random.default_rng(7)
meta=pd.read_csv(W+'/meta.csv').set_index('setup'); sig=pd.read_parquet(W+'/sig.parquet').drop_duplicates(['setup','symbol','date'])
tr=pd.read_csv(W+'/trades.csv.gz',low_memory=False); tr=tr[tr.account!='graveyard']
ss=pd.read_csv(W+'/setup_sessions.csv.gz',low_memory=False); first=ss.groupby('setup').date.min(); seat=ss[ss.account!='graveyard']
n=sig.groupby('setup').size().reindex(meta.index,fill_value=0); drop=sorted(n[n<30].index); S=[s for s in meta.index if n[s]>=30]; ix={s:i for i,s in enumerate(S)}; N=len(S)
side=meta.side[S].values; new=(first[S]>='2026-12-07').values
def inc(x): # matrix setups x stock-days (dense by factor), plus date of col
    x=x[x.setup.isin(ix)].drop_duplicates(['setup','symbol','date']); k=x.symbol+'|'+x.date; c,u=pd.factorize(k); M=np.zeros((N,len(u)),'float32'); M[x.setup.map(ix),c]=1; return M,np.array([z.split('|')[1] for z in u])
M,_=inc(sig); G=M@M.T; X=G/np.minimum.outer(np.diag(G),np.diag(G))
P=pd.read_parquet(W+'/pairs.parquet'); p=P[P.a.isin(ix)&P.b.isin(ix)]; R['screen_overlap_max_diff_vs_pairs']=float(abs(X[p.a.map(ix),p.b.map(ix)]-p.overlap).max())
# clusters
lab=np.arange(N); st=[re.sub(r'-(WB\d+|FD|RQ[^-]*)(?=-|$)','',s) for s in S]; E=(X>.6)&np.equal.outer(side,side)|np.equal.outer(np.array(st),np.array(st))
for _ in range(N):
    l=np.array([lab[E[i]|(np.arange(N)==i)].min() for i in range(N)]); 
    if (l==lab).all(): break
    lab=l
cl=pd.factorize(lab)[0]; nc=cl.max()+1
def side_same_family(): 
    f=ss.drop_duplicates('setup').set_index('setup').family; return f
I,J=np.triu_indices(N,1); ssd=side[I]==side[J]
acc={d:g for d,g in seat[seat.setup.isin(ix)].groupby('date')}
SA=np.zeros((N,N))
def live(x,lo,hi,mode='traded',minn=10,skipdate=None):
    x=x[(x.date>=lo)&(x.date<=hi)]; A=np.zeros((N,N));C=A.copy();Dy=A.copy();sh=A.copy()
    for d,g in x.groupby('date'):
        if d==skipdate: continue
        m,_=inc(g); c=m@m.T; q=np.diag(c); se=np.zeros(N,bool); z=acc[d]; se[z.setup.map(ix)]=True
        ok=np.outer(q>0,q>0) if mode=='traded' else np.outer(se,se)
        C+=c*ok; A+=np.outer(q,np.ones(N))*ok; Dy+=ok
        B=np.zeros((N,12)); a=z.account.map({k:i for i,k in enumerate(sorted(seat.account.unique()))}); B[z.setup.map(ix),a]=1; sh+=((B@B.T)>0)*ok
    mn=np.minimum(A,A.T); return C[I,J]/np.maximum(mn[I,J],1),mn[I,J],Dy[I,J],sh[I,J]
xx=X[I,J]; co=lambda a,b:float(np.corrcoef(a,b)[0,1]); rk=lambda v:pd.Series(v).rank().values
old=~(new[I]|new[J])
def summ(y,k,B=1000):
    x=xx[k];v=y[k];i,j=cl[I[k]],cl[J[k]]
    e=rng.exponential(size=(nc,B)); w=e[i]*e[j]; w/=w.sum(0); mx,my=x@w,v@w; c=((x*v)@w-mx*my)/np.sqrt(((x*x)@w-mx**2)*((v*v)@w-my**2))
    return dict(pairs=int(k.sum()),setups=len(set(I[k])|set(J[k])),clusters=len(set(i)|set(j)),pearson=co(x,v),rank=co(rk(x),rk(v)),ci_cluster=np.percentile(c,[2.5,97.5]).tolist(),screen=x.mean(),live=v.mean(),slope=np.polyfit(x,v,1).tolist())
yo,mo,do,so=live(tr,'2026-10-06','2026-12-04'); ko=ssd&old&(mo>=10); R['older']=summ(yo,ko)
yn,mn_,dn,sn=live(tr,'2026-12-07','2026-12-24'); kn=ssd&~old&(mn_>=10); R['arr']=summ(yn,kn)|dict(n_new=int(new[list(set(I[kn])|set(J[kn]))].sum()),med_days=float(np.median(dn[kn])))
b,a=np.polyfit(xx[ko],yo[ko],1); R['arr']['obs_on_pred_slope']=float(np.polyfit(a+b*xx[kn],yn[kn],1)[0]); R['arr']['mae_model_vs_const']=[float(abs(yn[kn]-a-b*xx[kn]).mean()),float(abs(yn[kn]-np.median(yn[kn])).mean())]
diff=cl[I]!=cl[J]
R['older_nosame']=summ(yo,ko&diff); R['arr_nosame']=summ(yn,kn&diff)
for c in (.6,.4,.2,.1): R[f'older_x<{c}']=summ(yo,ko&(xx<c)); R[f'arr_x<{c}']=summ(yn,kn&(xx<c))
bd=[0,.05,.2,.4,.6,1.01]; R['bands']=[(l,int(k.sum()),float(yo[k].mean()),len(set(cl[I[k]])|set(cl[J[k]])),int((k&(so==0)).sum()),float(yo[k&(so==0)].mean()),float(yo[k&(so>0)].mean()),np.percentile(yo[k],[10,90]).tolist()) for l,h in zip(bd,bd[1:]) for k in [ko&(xx>=l)&(xx<h)]]
R['arr_bands']=[(l,int(k.sum()),float(yn[k].mean())) for l,h in zip(bd,bd[1:]) for k in [kn&(xx>=l)&(xx<h)]]
R['older_x>=.4_by_clusterpair_equalweight']=None
# leave one cluster out / one setup out / one session out
def loo(y,k,g): return sorted((round(co(xx[z],y[z]),3),str(u)) for u in set(g[I[k]])|set(g[J[k]]) for z in [k&(g[I]!=u)&(g[J]!=u)])
for nm,y,k in (('older',yo,ko),('arr',yn,kn),('older_nosame',yo,ko&diff),('arr_nosame',yn,kn&diff)):
    q=loo(y,k,cl); q2=loo(y,k,np.array(S)); R['loo_'+nm]=dict(cluster=[q[0],S[list(cl).index(int(q[0][1]))],int((cl==int(q[0][1])).sum()),q[-1]],setup=[q2[:2],q2[-1]])
# top family check: label drop CWT14 etc
fam=np.array([s.split('-')[0] for s in S]); q=loo(yo,ko&diff,fam); R['loo_prefix_older_nosame']=[q[:3],q[-1]]
q=loo(yn,kn&diff,fam); R['loo_prefix_arr_nosame']=[q[:3],q[-1]]
r=[]
for d in sorted(tr[tr.date>='2026-12-07'].date.unique()):
    y,m,_,_=live(tr,'2026-12-07','2026-12-24',skipdate=d); k=ssd&~old&(m>=10); r.append((d,int(k.sum()),round(co(xx[k],y[k]),3),round(co(xx[k&diff],y[k&diff]),3)))
R['arr_leave_session']=r
# arrival composition
R['arr_types']={}
isg=np.array([s.startswith('GEN') for s in S]); wb=np.array(['-WB' in s for s in S])
R['new_in_pairs']=sorted({S[i] for i in np.r_[I[kn],J[kn]] if new[i]})
z=kn&~(wb[I]&new[I])&~(wb[J]&new[J]); R['arr_no_WB']=summ(yn,z)
R['arr_top']=[(S[I[k]][-60:],S[J[k]][-60:],round(xx[k],2),round(yn[k],2)) for k in sorted(np.flatnonzero(kn),key=lambda k:-xx[k])[:12]]
z=kn&(new[I]^new[J]); R['arr_new_vs_old_only']=summ(yn,z)
ys,ms,_,_=live(tr,'2026-10-06','2026-12-04','seated');R['seated_older']=summ(ys,ssd&old&(ms>=10)); ys,ms,_,_=live(tr,'2026-12-07','2026-12-24','seated');R['seated_arr']=summ(ys,ssd&~old&(ms>=10))
# signals vs trades
sg=pd.read_csv(W+'/signals_arena.csv.gz',low_memory=False); sg=sg[sg.account!='graveyard']; R['sig_dates']=[sg.date.min(),sg.date.max()]
yt,mt,dt,sht=live(tr,'2026-12-02','2026-12-24'); yq,mq,dq,_=live(sg[sg.date.isin(tr.date)],'2026-12-02','2026-12-24')
for nm,g in (('old',old),('new',~old)):
    k=ssd&g&(mt>=10)&(mq>=10); R['level_'+nm]=dict(all=[int(k.sum()),xx[k].mean(),yq[k].mean(),yt[k].mean()],bands=[(l,int(z.sum()),len({tuple(sorted(t)) for t in zip(cl[I[z]],cl[J[z]])}),xx[z].mean(),yq[z].mean(),yt[z].mean(),int((z&(sht==0)).sum()),yq[z&(sht==0)].mean(),yt[z&(sht==0)].mean()) for l,h in zip(bd,bd[1:]) for z in [k&(xx>=l)&(xx<h)]],hi40=[(int(z.sum()),len(set(cl[I[z]])|set(cl[J[z]])),xx[z].mean(),yq[z].mean(),yt[z].mean()) for z in [k&(xx>=.4)]],corr=[co(xx[k],yq[k]),co(xx[k],yt[k])])
# same as hi40 but own days (mechanism): thin the signals at random at same per-setup keep rate -> expected trade overlap
key=['setup','date','symbol']; sq=sg[sg.setup.isin(ix)].drop_duplicates(key); sub=sg[(sg.status=='submitted')&sg.setup.isin(ix)].drop_duplicates(key); R['sent_share']=len(sub)/len(sq)
tt=tr[(tr.date>='2026-12-02')&tr.setup.isin(ix)].drop_duplicates(key); R['traded_in_signals']=[len(tt),len(tt.merge(sq[key],on=key))]
th=[]
cnt=tt.groupby(['setup','date']).size()
k0=ssd&old&(mt>=10)&(mq>=10)&(xx>=.4)
for _ in range(5):
    q=sq.sample(frac=1,random_state=int(rng.integers(1e9))); q['c']=q.groupby(['setup','date']).cumcount(); q=q[q.c<cnt.reindex(pd.MultiIndex.from_frame(q[['setup','date']])).fillna(0).values]
    y,m,_,_=live(q,'2026-12-02','2026-12-24'); th.append(float(y[k0].mean()))
R['random_skip_overlap_hi40']=th
# D4
AH="primary testing testing2 explore1 livelab testingd testinge testingf".split()
arr=sorted(set(seat[(seat.date>='2026-12-07')&seat.account.isin(AH)].setup)&set(first[first>='2026-12-07'].index)); T=tr[tr.date>='2026-12-07']
by=T.groupby(['date','symbol','side']).setup.agg(lambda s:frozenset(s)); f={(d,next(iter(v))) for (d,_,_),v in by.items() if len(v)==1}; ac=set(zip(T.date,T.setup)); rows=[]
for s in arr:
    d=first[s]; bk=set(seat[seat.date==d].setup)-{s}; na=sum(k[1]==s for k in ac); fr=sum(k[1]==s for k in f); e=dict(s=s,d=d,act=na,fresh=fr,sig=int(n.get(s,0)),trades=int((T.setup==s).sum()),ndays=seat[(seat.setup==s)&(seat.date>='2026-12-07')].date.nunique())
    if s in ix: v={b:X[ix[s],ix[b]] for b in bk if b in ix and side[ix[b]]==side[ix[s]]}; e['mx']=max(v.values()); e['near']=max(v,key=v.get); e['cl']=int(cl[ix[s]])
    e['nr']=len([b for b in bk if b not in ix]); rows.append(e)
A=pd.DataFrame(rows); A.to_csv(O+'/arrivals.csv',index=False); g=A[(A.act>0)&A.mx.notna()]; 
def wc(x,y,w): w=w/w.sum(); x=x-(w*x).sum(); y=y-(w*y).sum(); return float((w*x*y).sum()/np.sqrt((w*x*x).sum()*(w*y*y).sum()))
def d4(g,B=2000):
    x,y,w=g.mx.values,(g.fresh/g.act).values,g.act.values.astype(float); u=pd.factorize(g.cl)[0]; b=[]
    for _ in range(B): e=rng.exponential(size=u.max()+1)[u]; b.append(wc(x,y,w*e))
    return dict(n=len(g),clusters=int(u.max()+1),r=wc(x,y,w),rank=co(rk(x),rk(y)),ci_cluster=np.percentile(b,[2.5,97.5]).tolist(),act=int(w.sum()),fresh=int(g.fresh.sum()),all_fresh=int((y==1).sum()))
R['D4']=dict(all=d4(g),low=d4(g[g.mx<=.6]),hi=[int((g.mx>.6).sum()),int(g[g.mx>.6].act.sum()),int(g[g.mx>.6].fresh.sum())],arr=len(A),traded=int((A.act>0).sum()),act=int(A.act.sum()),fresh=int(A.fresh.sum()),n3=int((g.act>=3).sum()),n5=int((g.act>=5).sum()),usable3_all=int((A.act>=3).sum()),
 bydate=A.groupby('d').agg(n=('s','size'),tr=('act',lambda v:(v>0).sum()),act=('act','sum'),fr=('fresh','sum'),mx=('mx','median'),nr=('nr','first')).reset_index().values.tolist(),loo=sorted((round(d4(g[g.s!=s],1)['r'],3),s) for s in g.s)[::len(g)-1],nodate={d:round(d4(g[g.d!=d],1)['r'],3) for d in g.d.unique()})
R['D4_hi_list']=A[A.mx>.6][['s','d','act','fresh','mx','near']].values.tolist()
R['drop']=len(drop);R['N']=N;R['nc']=int(nc)
json.dump(R,open(O+'/results.json','w'),indent=1,default=float); 
for k,v in R.items(): print(k,json.dumps(v,default=lambda z:float(z)))
