import numpy as np, pickle, numba as nb, pandas as pd
R0='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ifvg/robust/'
store=pickle.load(open(R0+'out/store.pkl','rb'))
keys=list(store); G=pd.read_pickle(R0+'out/grid.pkl')
Ra=np.concatenate([store[k][0] for k in keys]).astype(np.float64)
Rf=np.concatenate([store[k][1] for k in keys]).astype(np.float64)
S=np.concatenate([store[k][2] for k in keys]).astype(np.int64)
off=np.r_[0,np.cumsum([len(store[k][0]) for k in keys])]
@nb.njit(parallel=True,cache=True)
def draw(Ra,Rf,S,off,B,seed,minn):
    out=np.zeros((B,2)); C=len(off)-1
    for b in nb.prange(B):
        np.random.seed(seed+b)
        mx=-9.0; mt=-99.0
        for ci in range(C):
            a=off[ci]; e=off[ci+1]; n=e-a
            if n<minn: continue
            tot=0.0; sd=0.0; sq=0.0; nd=0; cur=0.0; cs=-1
            for i in range(a,e):
                slot=1 if (i>a and S[i]==S[i-1]) else 0
                hh=(S[i]*2654435761+slot*40503+b*2246822519+seed)%4294967296
                hh=(hh^(hh>>15))*2246822507%4294967296
                hh=hh^(hh>>13)
                r=Ra[i] if (hh&1)==0 else Rf[i]
                tot+=r
                if S[i]!=cs:
                    if cs>=0: sd+=cur; sq+=cur*cur; nd+=1
                    cs=S[i]; cur=0.0
                cur+=r
            sd+=cur; sq+=cur*cur; nd+=1
            m=tot/n
            if m>mx: mx=m
            dm=sd/nd; var=(sq-nd*dm*dm)/(nd-1)
            if var>0:
                tt=dm/np.sqrt(var/nd)
                if tt>mt: mt=tt
        out[b,0]=mx; out[b,1]=mt
    return out
o=draw(Ra,Rf,S,off,1000,12345,300)
np.save(R0+'out/null_fw.npy',o)
g=G[G.n>=300]
print('real max avgR %.4f  real max day_t %.3f'%(g.avgR.max(),g.day_t.max()))
for q in [50,90,95,99]: print(q, np.percentile(o[:,0],q).round(4), np.percentile(o[:,1],q).round(3))
print('p(max avgR)=',(o[:,0]>=g.avgR.max()).mean(),' p(max t)=',(o[:,1]>=g.day_t.max()).mean())
# also null of mean over random direction for base family: per-config single test p for best
