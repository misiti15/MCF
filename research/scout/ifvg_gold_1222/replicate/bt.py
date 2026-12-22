import numpy as np, pandas as pd, sys, json
D='../data/'
TICK=0.10; COMM=0.10
def load(f):
    df=pd.read_csv(D+f)
    t=pd.to_datetime(df.ts_et.str[:19])
    df['t']=t
    df['sess']=(t+pd.Timedelta(hours=6)).dt.normalize()
    return df
m15=load('gold_15m.csv'); m1=load('gold_1m.csv')
LOCK=(pd.Timestamp('2024-11-01'),pd.Timestamp('2025-02-28'))
for df in (m15,m1):
    bad=(df.sess>=LOCK[0])&(df.sess<=LOCK[1]); df.drop(df.index[bad],inplace=True); df.reset_index(drop=True,inplace=True)
# daily ATR14 from session ranges (prior sessions only)
sr=m15.groupby('sess').agg(h=('high','max'),l=('low','min'),c=('close','last'))
pc=sr.c.shift(1); tr=np.maximum(sr.h-sr.l,np.maximum((sr.h-pc).abs(),(sr.l-pc).abs()))
atr=tr.rolling(14).mean().shift(1)
T15=m15.t.values; O=m15.open.values;H=m15.high.values;L=m15.low.values;C=m15.close.values;S=m15.sess.values
T1=m1.t.values; H1=m1.high.values;L1=m1.low.values;C1=m1.close.values
H15=H;L15=L
def rnd_out(x,up): return (np.ceil(x/TICK-1e-9) if up else np.floor(x/TICK+1e-9))*TICK
def sim_exit(i0,side,entry_sig,stop,tgt,sess_end,opt=False,use15=False,risk=None):
    """returns R, exit_type"""
    fill=entry_sig+side*TICK
    if use15:
        TT,HH,LL,CC=T15,H15,L15,C
    else:
        TT,HH,LL,CC=T1,H1,L1,C1
    j=np.searchsorted(TT,i0)
    last=None
    thr=0 if opt else TICK
    while j<len(TT) and TT[j]<sess_end:
        h,l=HH[j],LL[j]
        if side==1:
            hs=l<=stop; ht=h>=tgt+thr-1e-9
        else:
            hs=h>=stop; ht=l<=tgt-thr+1e-9
        if hs and ht:
            if opt: ht,hs=True,False
            else: ht=False
        if hs:
            px=stop-side*TICK; return (side*(px-fill)-COMM)/risk,'stop'
        if ht:
            return (side*(tgt-fill)-COMM)/risk,'tgt'
        last=CC[j]; j+=1
    if last is None: return None,'nodata'
    px=last-side*TICK; return (side*(px-fill)-COMM)/risk,'time'
def sessions_idx():
    out={}
    s=S; b=np.r_[0,np.flatnonzero(s[1:]!=s[:-1])+1,len(s)]
    for a,e in zip(b[:-1],b[1:]): out[pd.Timestamp(s[a])]=(a,e)
    return out
SI=sessions_idx()
def run(var='P0'):
    rows=[]
    for sess,(a,e) in SI.items():
        if LOCK[0]<=sess<=LOCK[1]: continue
        start=sess-pd.Timedelta(hours=6); end=sess+pd.Timedelta(hours=17)
        fvgs=[]  # (c1idx,c3idx,kind,lo,hi)
        trade=None; first_only=(var=='V3'); seen_first=False
        for k in range(a,e):
            tk=pd.Timestamp(T15[k])
            # 1) check inversions on bar k (close) for existing fvgs
            if tk+pd.Timedelta(minutes=15)>end-pd.Timedelta(minutes=0): break
            if var=='V4' and not (tk.hour>=18 or tk.hour<3): break
            hit=None
            for f in fvgs:
                c1,c3,kind,lo,hi=f
                if k<=c3: continue
                if kind==1 and C[k]<lo: hit=(f,-1); break
                if kind==-1 and C[k]>hi: hit=(f,1); break
            if hit:
                f,side=hit; c1=f[0]
                if var=='V2':
                    sw=(np.max(np.maximum(O[c1:k+1],C[c1:k+1])) if side==-1 else np.min(np.minimum(O[c1:k+1],C[c1:k+1])))
                else:
                    sw=(H[c1:k+1].max() if side==-1 else L[c1:k+1].min())
                stop=rnd_out(sw-side*TICK, up=(side==-1))
                sig=C[k]; risk=abs(sig-stop)
                if side*(sig-stop)<=0 or risk<0.5:
                    trade=dict(sess=sess,skip='risk',t=tk); break
                tgt=round(round((sig+side*risk)/TICK)*TICK,2)
                t_entry=T15[k]+np.timedelta64(15,'m')
                R,ex=sim_exit(t_entry,side,sig,stop,tgt,np.datetime64(end),opt=(var=='V1'),use15=(var=='V5'),risk=risk)
                gap=f[4]-f[3]
                trade=dict(sess=sess,t=tk+pd.Timedelta(minutes=15),side=side,R=R,ex=ex,risk=risk,gap=gap,
                           atr=atr.get(sess,np.nan),mins=((tk+pd.Timedelta(minutes=15))-start).total_seconds()/60,
                           fvg_t=pd.Timestamp(T15[f[1]]),skip=None)
                break
            # 2) does bar k complete a new FVG (c3=k in session)?
            if tk>=start and k>=2 and not (first_only and seen_first):
                c1=k-2
                if (T15[k]-T15[c1])<=np.timedelta64(3,'h') and (T15[k]-T15[c1])>=np.timedelta64(30,'m'):
                    if L[k]>H[c1]: fvgs.append((c1,k,1,H[c1],L[k])); seen_first=True
                    elif H[k]<L[c1]: fvgs.append((c1,k,-1,H[k],L[c1])); seen_first=True
                    if first_only and seen_first and len(fvgs)>1: fvgs=fvgs[:1]
        rows.append(trade if trade else dict(sess=sess,skip='nosignal'))
    return pd.DataFrame(rows)
if __name__=='__main__':
    for v in sys.argv[1:]:
        df=run(v); df.to_pickle(f'trades_{v}.pkl'); print(v,len(df),(df.skip.isna()).sum())
