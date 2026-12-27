"""One shift applied to every setup-day at once, scored like B2/B3 (max rule trivial: one figure). Uncovered setups shown apart."""
import json, os, numpy as np, pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); D=pd.read_csv(H+"/../t2_sim/days.csv.gz"); M=pd.read_csv(H+"/setups_skeptic.csv").set_index("setup")
D=D[D.setup.isin(M.index)]; out={}
def st(h):
    s,n=h.s.sum(),h.n.sum(); i=h.s.idxmax(); n2=n-h.n[i]
    return pd.Series(dict(a=s/n, ab=(s-h.s[i])/n2 if n2 else np.nan))
for v in ["S1-","S1+","S2-","S2+","S3-","S3+","S4-","S4+"]:
    x=D[D.version==v]; bad=set(x[x.covered==0].setup); x=x[~x.setup.isin(bad)]
    z=x.assign(s=x.total_r,n=x.n_trades).groupby(["setup","date"])[["s","n"]].sum()
    z=z[z.n>0].reset_index().groupby("setup")[["s","n"]].apply(lambda h: st(h)).join(M[["m","mb","se","k"]])
    miss=(z.a-z.m).abs()/z.se>.25; fl=(z.a*z.m<0)|(z.ab*z.mb<0); mv=(z.a-z.m).abs()>1e-9
    out[v]=dict(scored=len(z),uncovered_setups=len(bad),b2=int((~miss).sum()),pct=round(100*(~miss).mean(),1),knife=int((z.k>0).sum()),b2_knife=int((~miss&(z.k>0)).sum()),knife_pct=round(100*(~miss&(z.k>0)).sum()/(z.k>0).sum(),1),flips=int(fl.sum()),flip_pct=round(100*fl.mean(),1),flip_names=sorted(z.index[fl]),
      worst_case_pass_if_uncovered_all_miss=f"{int((~miss).sum())}/{len(z)+len(bad)}")
    print(v,out[v])
r=json.load(open(H+"/results.json")); r["common_shift_scored_like_bars"]=out; json.dump(r,open(H+"/results.json","w"),indent=1)
