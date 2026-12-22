import sys, os, json; sys.path.insert(0,'/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ifvg/robust')
from grid import *
import pickle
G=pd.read_pickle(R0+'out/grid.pkl'); store=pickle.load(open(R0+'out/store.pkl','rb'))
F=['tf','rr','stop','be','entry','anchor','count','tcut']
def key(r): return tuple(r[f] for f in F)
BASE=(15,1.0,'swing',0,'mkt','18:00',1,0)
g=G[G.n>=300].sort_values('day_t',ascending=False)
top=[key(r) for _,r in g.head(3).iterrows()]
# also best non-twin alternatives: top by avgR
GRS=os.environ.get('IFVG_GROSS')=='1'
def runkey(k,optim=False,touch=False):
    tf,rr,stp,be,en,an,cn,cu=k
    bt,bo,bh,bl,bc=bars(d,tf)
    jc,C,dr,sw,bd,lim,i0,nev=find_events(bt,bo,bh,bl,bc,tf,t,sessd,ANCH[an],64)
    if stp=='swing': raw=sw
    elif stp=='body': raw=bd
    else: raw=sw+0.10*(sw-C)
    st=np.where(dr==-1,np.ceil(raw/TICK-1e-6)*TICK,np.floor(raw/TICK+1e-6)*TICK)
    out=run_cfg(h,l,o,c,t,sessd,ANCH[an],jc,C,dr,st,lim,i0,nev,rr,be,en=='lim',cn,cu,optim,touch,True)
    R,et,xt,dd_,ss,ok,risk,Rf,evq=out
    return R[ok],ss[ok],et[ok],xt[ok],dd_[ok],risk[ok],Rf[ok]
rng=np.random.default_rng(7)
def baseline(k,R,ss,et,dd_,risk,mode,reps=200,rr_override=None):
    tf,rr,stp,be,en,an,cn,cu=k
    rr=rr if rr_override is None else rr_override
    A=sessd*1440-360+ANCH[an]; end=sessd*1440+1015
    cutv=np.minimum(A+480,end) if cu else end
    offs=et-A[ss]
    res=[]
    for r_ in range(reps):
        Rs=[]
        if mode=='shuffle':
            sp=rng.integers(0,len(sessd),len(ss)); dirs=dd_; rk=risk; of=offs
        else:
            sp=np.arange(len(sessd)); n=len(sp)
            of=rng.choice(offs,n); dirs=rng.choice([-1,1],n); rk=rng.choice(risk,n)
        for q in range(len(sp)):
            s2=sp[q]; m=A[s2]+of[q]
            i0=np.searchsorted(t,m)
            if i0>=len(t) or t[i0]>=cutv[s2]: continue
            Cp=o[i0]; dq=int(dirs[q]); ent=Cp+dq*(0.0 if GRS else TICK); stop=ent-dq*rk[q]
            Rr,a,b,stt,rs=sim(h,l,o,c,t,i0,dq,Cp,stop,rr,be,False,0.0,cutv[s2],False,False)
            if stt==1: Rs.append(Rr)
        res.append(np.mean(Rs))
    res=np.array(res); return dict(mean=res.mean(),p95=np.percentile(res,95),p05=np.percentile(res,5))
out={}
yr=years
for nm,k,op,tc in [('BASE',BASE,0,0),('BASE_optimistic_intrabar',BASE,1,0),('BASE_touch_fill',BASE,0,1)]+[('TOP%d'%(i+1),k,0,0) for i,k in enumerate(top)]:
    R,ss,et,xt,dd_,risk,Rf=runkey(k,op,tc)
    s=stats(R,ss,et,xt); s['cfg']=dict(zip(F,k))
    s['longs']=dict(n=int((dd_==1).sum()),avgR=float(R[dd_==1].mean())); s['shorts']=dict(n=int((dd_==-1).sum()),avgR=float(R[dd_==-1].mean()))
    s['flip_avgR']=float(Rf.mean())
    dfd=pd.DataFrame({'s':ss,'d':R-Rf}).groupby('s').d.sum(); s['real_minus_flip']=dict(mean=float((R-Rf).mean()),day_t=float(dfd.mean()/(dfd.std()/np.sqrt(len(dfd)))))
    s['med_risk']=float(np.median(risk))
    dt=sessd[ss].astype('datetime64[D]')
    m=(dt>=np.datetime64('2026-10-01'))
    s['oct_dec_2026']=dict(n=int(m.sum()),totR=float(R[m].sum()),avgR=float(R[m].mean()) if m.any() else None,win=float((R[m]>0).mean()) if m.any() else None)
    if nm in ('BASE','TOP1','TOP2','TOP3') and op==0 and tc==0:
        s['shuffled_date_null']=baseline(k,R,ss,et,dd_,risk,'shuffle')
        s['random_entry_RR1']=baseline(k,R,ss,et,dd_,risk,'random',rr_override=1.0)
        s['random_entry_cfgRR']=baseline(k,R,ss,et,dd_,risk,'random')
    out[nm]=s; print(nm,flush=True)
fn='final_gross.json' if GRS else 'final.json'
json.dump(out,open(R0+'out/'+fn,'w'),indent=1,default=float)
