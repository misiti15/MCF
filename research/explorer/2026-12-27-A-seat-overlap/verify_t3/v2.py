"""Second pass: baselines, ceilings, same-day level check, skip attribution, error vs no-forecast. Educational only - not financial advice."""
import sys,io,contextlib
O=sys.argv[2]; src=open(O+'/v.py').read()
with contextlib.redirect_stdout(io.StringIO()): exec(src)
Q={}
par=lambda k,y,nm:Q.__setitem__(nm,[int(k.sum()),float(abs(y[k]-a-b*xx[k]).mean()),float(abs(y[k]-np.median(y[k])).mean()),float(np.sqrt(((y[k]-a-b*xx[k])**2).mean())),float(y[k].std())])
par(ko,yo,'err_older[n,mae,mae_median,rmse,sd]');par(ko&diff,yo,'err_older_nosame');par(kn,yn,'err_arr');par(kn&diff,yn,'err_arr_nosame')
LBm=np.zeros((N,N));ii,jj=p.a.map(ix),p.b.map(ix);LBm[ii,jj]=LBm[jj,ii]=p.label
RAW={"open","close","high","low","volume","atr_d","adv20"};cs={}
for s in S:
    c=set(str(meta.cols[s]).split('+'))-RAW-{'nan',''}
    if s.startswith(('CWT','LIQ')): z=s.split('-'); c|={z[0],z[0]+':'+'-'.join(z[1:3])}
    cs[s]=c
J3=np.array([len(cs[u]&cs[v])/len(cs[u]|cs[v]) if cs[u]|cs[v] else 0 for u,v in zip(p.a,p.b)])*p.window_jac.values
X3=np.zeros((N,N));X3[ii,jj]=X3[jj,ii]=J3
for nm,k,y in(('older',ko,yo),('arr',kn,yn),('older_nosame',ko&diff,yo),('arr_nosame',kn&diff,yn)): Q['pearson_label_x3_screen_'+nm]=[co(LBm[I,J][k],y[k]),co(X3[I,J][k],y[k]),co(xx[k],y[k])]
# ceilings
al=sorted(tr.date.unique()); od=[d for i,d in enumerate(al) if i%2==0]
def two(t1,t2,g):
    y1,m1,_,_=live(t1,'2026-10-06','2026-12-24');y2,m2,_,_=live(t2,'2026-10-06','2026-12-24');k=ssd&g&(m1>=10)&(m2>=10);return [int(k.sum()),co(y1[k],y2[k]),co(xx[k],y2[k])]
e1=tr[tr.date<='2026-12-04'];e2=tr[tr.date>='2026-12-07']
Q['odd_even_older']=two(e1[e1.date.isin(od)],e1[~e1.date.isin(od)],old);Q['odd_even_arr']=two(e2[e2.date.isin(od)],e2[~e2.date.isin(od)],~old);Q['early_late']=two(e1,e2,old)
# same-day level: signals counted only on pair-days both setups traded
def same(k):
    r=[]
    for d,g in tr[tr.date>='2026-12-02'].groupby('date'):
        M1,_=inc(g);M2,_=inc(sg[sg.date==d]);r.append((M1@M1.T,M2@M2.T))
    ct=cs_=mt_=0;m1a=m1b=m2a=m2b=0
    for t,s in r:
        q=np.diag(t);ok=np.outer(q>0,q>0);w=np.diag(s);ct=ct+t*ok;cs_=cs_+s*ok;m1a=m1a+np.outer(q,np.ones(N))*ok;m2a=m2a+np.outer(w,np.ones(N))*ok
    yt=ct/np.maximum(np.minimum(m1a,m1a.T),1);ys=cs_/np.maximum(np.minimum(m2a,m2a.T),1);return ys[I,J],yt[I,J]
y1,y2=same(None);kk=ssd&old&(mt>=10)&(mq>=10)
for nm,k in (('all',kk),('hi40',kk&(xx>=.4)),('nosame',kk&diff)): Q['same_day_'+nm+'[n,screen,signals,trades]']=[int(k.sum()),xx[k].mean(),y1[k].mean(),y2[k].mean()]
h=kk&(xx>=.4);cp=pd.Series([tuple(sorted(t)) for t in zip(cl[I[h]],cl[J[h]])]);Q['hi40_clusterpairs']=[len(set(cp)),cp.value_counts().iloc[:3].tolist(),*[float(pd.Series(v[h]).groupby(cp).mean().mean()) for v in (xx,yq,yt)]]
# shuffle inside side x new/old, near-copies excluded and included
Xm=X
for nm,k,y in(('arr',kn,yn),('arr_nosame',kn&diff,yn),('older_nosame',ko&diff,yo)):
    i,j=I[k],J[k];act=np.isin(np.arange(N),np.r_[i,j]);o=co(xx[k],y[k]);c=0
    for _ in range(1000):
        pm=np.arange(N)
        for u in range(4): g_=np.flatnonzero(act&((side>0)*2+new==u));pm[g_]=rng.permutation(g_)
        c+=co(Xm[pm[i],pm[j]],y[k])>=o
    Q['shuffle_p_'+nm]=(c+1)/1001
gg=g if 'mx' in getattr(g,'columns',[]) else A[(A.act>0)&A.mx.notna()]
Q['D4_ordinary_unweighted']=co(gg[gg.mx<=.6].mx,gg[gg.mx<=.6].fresh/gg[gg.mx<=.6].act)
lo=gg[gg.mx<=.6];q=sorted((round(d4(lo[lo.s!=s],1)['r'],3),s) for s in lo.s);Q['D4_ordinary_loo']=[q[0],q[-1]]
Q['D4_3plus']=d4(gg[gg.act>=3]);Q['newest20']=[int(A[A.d>='2026-12-17'].act.sum()),int(A[A.d>='2026-12-17'].fresh.sum())]
R['second_pass']=Q;json.dump(R,open(O+'/results.json','w'),indent=1,default=float)
for k,v in Q.items(): print(k,json.dumps(v,default=float))
