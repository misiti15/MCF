import sys,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
import bt
seed=int(sys.argv[1]); reps=int(sys.argv[2]); rng=np.random.default_rng(seed)
t=pd.read_pickle('trades_P0.pkl'); t=t[t.skip.isna()&t.R.notna()]
mins=t.mins.values; ra=(t.risk/t.atr).dropna().values; rd=t.risk.values
T1=bt.T1;C1=bt.C1
out=[]
for r in range(reps):
    Rs=[]
    for _,row in t.iterrows():
        sess=row.sess; start=sess-pd.Timedelta(hours=6); end=sess+pd.Timedelta(hours=17)
        m=rng.choice(mins); te=np.datetime64(start+pd.Timedelta(minutes=float(m)))
        j=np.searchsorted(T1,te)-1
        if j<0 or T1[j]<np.datetime64(start): continue
        sig=C1[j]; side=rng.choice([-1,1])
        risk=rng.choice(ra)*row.atr if not np.isnan(row.atr) else rng.choice(rd)
        risk=max(0.5,round(risk/0.1)*0.1)
        stop=round(sig-side*risk,2); tgt=round(sig+side*risk,2)
        R,ex=bt.sim_exit(te,side,sig,stop,tgt,np.datetime64(end),risk=risk)
        if R is not None: Rs.append(R)
    out.append(np.mean(Rs)); print(r,np.mean(Rs),flush=True)
np.save(f'rnd_{seed}.npy',np.array(out))
