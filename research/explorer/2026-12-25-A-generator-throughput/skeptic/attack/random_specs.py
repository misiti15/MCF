"""A10 skeptic 2: all distinct random specs, trade-weighted. 2-year screen. Educational only."""
import os, numpy as np, pandas as pd
P=os.environ["A10_PANEL"]; f=pd.read_parquet(P+"/specs.parquet"); z=np.load(P+"/forward.npz")
fl=pd.read_csv(P+"/days.csv",dtype=str,keep_default_na=False).set_index("date")["flag"]; c=(fl.loc[z["days"]]=="").to_numpy()
i=np.flatnonzero((f.in_registry&~f.lab_seed).to_numpy()); i=i[~f.key.iloc[i].duplicated().to_numpy()]
n=z["N"][i][:,c].sum(0,dtype=float)
for k in "SG":
    s=z[k][i][:,c].sum(0,dtype=float); d=s/n; o=np.argsort(-s); w=lambda j: np.delete(s,o[:j]).sum()/np.delete(n,o[:j]).sum()
    print(k,len(i),int(n.sum()),round(w(0),4),round(w(1),4),round(w(2),4),"day t",round(d.mean()/d.std(ddof=1)*7,2),"green days",int((s>0).sum()))
