"""How often would a true share f give a raw share as low as the observed one? Simulated, normal noise, side correlation as observed. Educational only - not financial advice."""
import json,os,numpy as np,pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); Y=pd.read_csv(H+"/sessions.csv",index_col=0); tag=pd.read_csv(H+"/../build/spy_tags.csv").set_index("date").tag.loc[Y.index]
lab=pd.factorize(tag)[0];N=len(lab);Z=np.eye(9)[lab];P=Z/np.sqrt(Z.sum(0));rng=np.random.default_rng(3);rho=Y.corr().iloc[0,1]
o=json.load(open(H+"/results.json"))["nine"];o=float(o["raw"]);out={"observed_raw":o}
for name,r in (("sides correlated as observed",rho),("one side (worst case)",None)):
    k=1 if r is None else 2;L=np.eye(1) if k==1 else np.linalg.cholesky([[1,r],[r,1]])
    for f in (0,.025,.05,.1,.15,.2,.25,.3):
        n=20000;e=rng.normal(size=(n,N,k))@L.T;m=(rng.normal(size=(n,9,k))@L.T)[:,lab];m-=m.mean(1,keepdims=True);m/=m.std(1,keepdims=True)
        y=np.sqrt(f)*m+np.sqrt(1-f)*e;y-=y.mean(1,keepdims=True);s=(np.einsum('tg,ntk->ngk',P,y)**2).sum((1,2))/(y**2).sum((1,2))
        out[f"{name}|{f}"]=round(float((s<=o).mean()),4)
json.dump(out,open(H+"/bound.json","w"),indent=1);print(out)
