import sys, os, json
import pandas as pd, numpy as np
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, B); os.chdir(B)
import score_method as SM
L=SM.load_live(); L=L[L.setup.isin(SM.setups_for("calibration"))]
days=sorted(L.date.unique()); rank={d:i for i,d in enumerate(days)}
L["k"]=L.date.map(rank)
out={}
for lab,mask in [("odd vs even sessions",L.k%2==0),("first half vs second half (by date)",L.date<days[len(days)//2])]:
    a=L[mask].groupby("setup").r.mean(); b=L[~mask].groupby("setup").r.mean(); j=pd.concat([a,b],axis=1,keys=["a","b"]).dropna()
    out[lab]={"n":len(j),"pearson":round(float(np.corrcoef(j.a,j.b)[0,1]),3),"spearman":round(float(j.a.rank().corr(j.b.rank())),3),"sign_agree":round(float((np.sign(j.a)==np.sign(j.b)).mean()),3)}
# day-clustered SE of avg R per setup
se=[]
for s,g in L.groupby("setup"):
    d=g.groupby("date").r.agg(["sum","count"]); m=g.r.mean(); G=len(d)
    v=((d["sum"]-m*d["count"])**2).sum()*G/(G-1)/len(g)**2; se.append(np.sqrt(v))
out["median day-clustered SE of a setup's live avg R"]=round(float(np.median(se)),3)
out["sd of setup avg R across calibration setups"]=round(float(L.groupby("setup").r.mean().std()),3)
print(json.dumps(out,indent=1)); json.dump(out,open("tools/live_noise_ceiling.json","w"),indent=1)
