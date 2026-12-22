import numpy as np, numba as nb
R0='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ifvg/robust/'
import os
TICK=0.10; MINRISK=0.50
GROSS=os.environ.get('IFVG_GROSS')=='1'
COMM=0.0 if GROSS else 0.10
SLIP=0.0 if GROSS else 0.10
ANCH={'18:00':0,'19:00':60,'20:00':120,'03:00':540,'09:30':930}
def load():
    z=np.load(R0+'out/m1.npz'); return {k:z[k] for k in z.files}
def bars(d,tf):
    t=d['t']; g=t//tf
    st=np.r_[0,np.nonzero(np.diff(g))[0]+1]; en=np.r_[st[1:],len(t)]
    bt=g[st]*tf
    o=d['o'][st]; c=d['c'][en-1]
    h=np.maximum.reduceat(d['h'],st); l=np.minimum.reduceat(d['l'],st)
    return bt,o,h,l,c
@nb.njit(cache=True)
def find_events(bt,o,h,l,c,tf,t1m,sessd,aoff,K):
    S=len(sessd)
    ev_j=np.full((S,K),-1,np.int64); ev_jc=np.zeros((S,K),np.int64); ev_C=np.zeros((S,K)); ev_dir=np.zeros((S,K),np.int64)
    ev_sw=np.zeros((S,K)); ev_bd=np.zeros((S,K)); ev_lim=np.zeros((S,K)); ev_i0=np.zeros((S,K),np.int64); ev_k=np.zeros((S,K),np.int64)
    nev=np.zeros(S,np.int64)
    nb_=len(bt)
    tmpj=np.empty(4096,np.int64); tmpk=np.empty(4096,np.int64); tmpd=np.empty(4096,np.int64)
    for s in range(S):
        A=sessd[s]*1440-360+aoff
        dl=min(A+480, sessd[s]*1440+955)
        k0=np.searchsorted(bt,A)
        n=0
        k=max(k0,2)
        while k<nb_ and bt[k]<dl:
            d=0
            if l[k]>h[k-2]+1e-9 and l[k]-h[k-2]>=TICK-1e-9: d=-1   # bull FVG -> short on inversion
            elif h[k]<l[k-2]-1e-9 and l[k-2]-h[k]>=TICK-1e-9: d=1   # bear FVG -> long
            if d!=0:
                j=k+1
                while j<nb_ and bt[j]+tf<=dl:
                    if d==-1 and c[j]<h[k-2]-1e-9: break
                    if d==1 and c[j]>l[k-2]+1e-9: break
                    j+=1
                if j<nb_ and bt[j]+tf<=dl and n<4096:
                    tmpj[n]=j; tmpk[n]=k; tmpd[n]=d; n+=1
            k+=1
        # sort by j asc, k desc
        key=np.empty(n,np.int64)
        for q in range(n): key[q]=tmpj[q]*100000-tmpk[q]
        idx=np.argsort(key)
        m=0
        for q in idx:
            if m>=K: break
            j=tmpj[q]; k=tmpk[q]; d=tmpd[q]
            hi=-1e18; lo=1e18; bhi=-1e18; blo=1e18
            for r in range(k-2,j+1):
                hi=max(hi,h[r]); lo=min(lo,l[r]); bhi=max(bhi,max(o[r],c[r])); blo=min(blo,min(o[r],c[r]))
            ev_j[s,m]=j; ev_k[s,m]=k; ev_jc[s,m]=bt[j]+tf; ev_C[s,m]=c[j]; ev_dir[s,m]=d
            ev_sw[s,m]=hi if d==-1 else lo
            ev_bd[s,m]=bhi if d==-1 else blo
            ev_lim[s,m]=h[k-2] if d==-1 else l[k-2]
            ev_i0[s,m]=np.searchsorted(t1m,bt[j]+tf)
            m+=1
        nev[s]=m
    return ev_jc,ev_C,ev_dir,ev_sw,ev_bd,ev_lim,ev_i0,nev

@nb.njit(cache=False)
def sim(h,l,o,c,t,i0,d,C,stop,rr,be,limit,lim,cut,optim,touch):
    # returns R, entry_t, exit_t, status(1 traded,0 none), risk
    n=len(t)
    if i0>=n or t[i0]>=cut: return 0.0,0,0,0,0.0
    if limit:
        ent=lim
        risk=abs(ent-stop)
        if risk<MINRISK-1e-9: return 0.0,0,0,0,0.0
        efm=C+d*SLIP; rm=abs(efm-stop); tgm=efm+d*rr*rm
        fill_until=t[i0]+120
        i=i0; f=-1
        while i<n and t[i]<cut and t[i]<fill_until:
            if (d==-1 and h[i]>=lim+TICK-1e-9) or (d==1 and l[i]<=lim-TICK+1e-9):
                f=i; break
            if (d==-1 and l[i]<=tgm) or (d==1 and h[i]>=tgm): break
            i+=1
        if f<0: return 0.0,0,0,0,0.0
        tgt=ent+d*rr*risk; et=t[f]
        if (d==-1 and h[f]>=stop) or (d==1 and l[f]<=stop):
            ex=stop-d*SLIP
            return (d*(ex-ent)-COMM)/risk,et,t[f]+1,1,risk
        i=f+1
    else:
        ent=C+d*SLIP; risk=abs(ent-stop)
        if risk<MINRISK-1e-9: return 0.0,0,0,0,0.0
        tgt=ent+d*rr*risk; et=t[i0]; i=i0
    sc=stop; moved=False; trig=ent+0.68*(tgt-ent)
    thr=0.0 if (touch or GROSS) else TICK
    while True:
        if i>=n or t[i]>=cut:
            j=i-1
            ex=(o[i] if (i<n and t[i]==cut) else c[j])-d*SLIP
            xt=t[i] if i<n else t[j]+1
            return (d*(ex-ent)-COMM)/risk,et,xt,1,risk
        hs=(d==1 and l[i]<=sc) or (d==-1 and h[i]>=sc)
        ht=(d==1 and h[i]>=tgt+thr-1e-9) or (d==-1 and l[i]<=tgt-thr+1e-9)
        if hs and not (optim and ht):
            px=sc
            if d==1: px=min(o[i],sc)
            else: px=max(o[i],sc)
            ex=px-d*SLIP
            return (d*(ex-ent)-COMM)/risk,et,t[i]+1,1,risk
        if ht:
            return (d*(tgt-ent)-COMM)/risk,et,t[i]+1,1,risk
        if be and not moved:
            if (d==1 and h[i]>=trig) or (d==-1 and l[i]<=trig):
                moved=True; sc=ent
        i+=1

@nb.njit(cache=False)
def run_cfg(h,l,o,c,t,sessd,aoff,ev_jc,ev_C,ev_dir,ev_stop,ev_lim,ev_i0,nev,rr,be,limit,cnt,tcut,optim,touch,flip):
    S=len(sessd); M=S*2
    oR=np.zeros(M); oet=np.zeros(M,np.int64); oxt=np.zeros(M,np.int64); od=np.zeros(M,np.int64); os_=np.zeros(M,np.int64); ok=np.zeros(M,np.bool_); orisk=np.zeros(M); oRf=np.zeros(M); oev=np.zeros(M,np.int64)
    for s in range(S):
        A=sessd[s]*1440-360+aoff
        end=sessd[s]*1440+1015
        cut=min(A+480,end) if tcut else end
        q=0; last=-1
        for slot in range(cnt):
            # pick event
            while q<nev[s] and ev_jc[s,q]<=last: q+=1
            if q>=nev[s]: break
            m=s*2+slot
            d=ev_dir[s,q]; C=ev_C[s,q]; st=ev_stop[s,q]; lm=ev_lim[s,q]; i0=ev_i0[s,q]
            Rr,et,xt,status,risk=sim(h,l,o,c,t,i0,d,C,st,rr,be,limit,lm,cut,optim,touch)
            os_[m]=s; oev[m]=q
            if status==1:
                ok[m]=True; oR[m]=Rr; oet[m]=et; oxt[m]=xt; od[m]=d; orisk[m]=risk
                if flip:
                    Rf,a,b,st2,r2=sim(h,l,o,c,t,i0,-d,C,2*C-st,rr,be,limit,2*C-lm,cut,optim,touch)
                    oRf[m]=Rf if st2==1 else 0.0
                last=xt
            else:
                last=ev_jc[s,q]
            q+=1
    return oR,oet,oxt,od,os_,ok,orisk,oRf,oev
