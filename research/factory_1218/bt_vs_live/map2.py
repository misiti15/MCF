import pandas as pd, numpy as np
from scipy import stats
W='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fac1218/work/bt_vs_live'
D=pd.read_csv(W+'/bt_vs_live.csv'); rng=np.random.default_rng(1218)
out=[]
for side in ['short','long']:
    q=D[D.side==side]; x=q.bt_avg.to_numpy(float); y=q.live_avg.to_numpy(float); s2=q.live_se.to_numpy(float)**2
    def fit(x,y,s2):
        X=np.c_[np.ones_like(x),x]; t=0.01
        for _ in range(500):
            w=1/(s2+t); b=np.linalg.solve(X.T@(X*w[:,None]),X.T@(w*y)); r=y-X@b
            tn=max(0,np.sum(w**2*(r**2-s2))/np.sum(w**2)); 
            if abs(tn-t)<1e-10: break
            t=0.5*t+0.5*tn
        return b,t
    b,t=fit(x,y,s2); BB=[]
    for _ in range(2000):
        i=rng.integers(0,len(q),len(q)); BB.append(fit(x[i],y[i],s2[i])[0])
    BB=np.array(BB)
    for g in [-0.10,-0.05,0.0,0.05,0.10,0.15]:
        mus=BB[:,0]+BB[:,1]*g; mu=b[0]+b[1]*g
        sd=np.sqrt(np.var(mus)+t)
        out.append(dict(side=side,setups=len(q),bt_avg=g,expected_live_avg=mu,ci95_lo=np.percentile(mus,2.5),ci95_hi=np.percentile(mus,97.5),
           tau=np.sqrt(t),pred80_lo=mu-1.2816*sd,pred80_hi=mu+1.2816*sd,p_true_live_pos=1-stats.norm.cdf(0,mu,sd),
           in_range=(x.min()<=g<=x.max())))
    print(side,'a=%.3f b=%.3f tau=%.3f'%(b[0],b[1],np.sqrt(t)),'bt range',x.min().round(3),x.max().round(3))
M=pd.DataFrame(out); print(M.round(3).to_string()); M.to_csv(W+'/bt_to_live_mapping_by_side.csv',index=False)
