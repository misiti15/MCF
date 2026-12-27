"""Independent power check. Educational only - not financial advice. Usage: after verify.py (uses only its kept dates + side correlation)."""
import json,os,numpy as np,pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); Y=pd.read_csv(H+"/sessions.csv",index_col=0); tag=pd.read_csv(H+"/../build/spy_tags.csv").set_index("date").loc[Y.index]
rho=Y.corr().iloc[0,1]; rng=np.random.default_rng(1); out={}
def sim(lab,f,mode,eff="random",n=1500,draws=999):
    N=len(lab);K=lab.max()+1; Z=np.eye(K)[lab]; cnt=Z.sum(0)
    B=np.concatenate([lab[None],np.array([np.roll(lab,s) for s in range(1,N)]),rng.permuted(np.tile(lab,(draws,1)),axis=1)])
    M=np.eye(K)[B]/np.sqrt(cnt) # b,N,K
    k=1 if mode=="one" else 2; c={"one":1,"indep":0,"rho":rho}[mode]
    C=np.eye(k) if k==1 else np.array([[1,c],[c,1]]); Lc=np.linalg.cholesky(C)
    hit=0; tot=0; Ss=np.zeros((n,len(B)))
    for j in range(k): pass
    e=rng.normal(size=(n,N,k))@Lc.T; a=rng.normal(size=(n,K,k))@Lc.T; m=a[:,lab,:]; m=m-m.mean(1,keepdims=True); m/=np.sqrt((m**2).mean(1,keepdims=True))
    y=np.sqrt(f)*m+np.sqrt(1-f)*e; y-=y.mean(1,keepdims=True); tt=(y**2).sum((1,2))
    for b0 in range(0,len(B),200):
        MM=M[b0:b0+200].transpose(0,2,1).reshape(-1,N)
        Q=sum((MM@y[:,:,j].T)**2 for j in range(k)).reshape(-1,K,n).sum(1); Ss[:,b0:b0+200]=(Q/tt).T
    o=Ss[:,:1]-1e-12; ps=(1+(Ss[:,1:N]>=o).sum(1))/N; pr=(1+(Ss[:,N:]>=o).sum(1))/(1+draws)
    return round(float((pr<.05).mean()),3), round(float((np.maximum(ps,pr)<.05).mean()),3)
nine=pd.factorize(tag.tag)[0]; up=(tag.after_0950_pct>0).astype(int).to_numpy()
for mode in ("one","indep","rho"):
    for f in (0,.1,.2,.25,.3,.35): out[f"nine|{mode}|{f}"]=sim(nine,f,mode); print(mode,f,out[f"nine|{mode}|{f}"],flush=True)
for f in (.1,.15,.2,.3): out[f"two_groups|rho|{f}"]=sim(up,f,"rho"); print("2grp",f,out[f"two_groups|rho|{f}"])
json.dump({"format":"[power shuffle only, power both p]","rho":rho,**out},open(H+"/power.json","w"),indent=1)
