"""[added] target-charge check: is LR8b's 0.8 bp target charge robust? Educational only - not financial advice."""
import pandas as pd,numpy as np,json
S="/tmp/claude-0/-home-user-MCF/6e02829b-3d79-5608-9538-4a8abe63f237/scratchpad"
t=pd.read_pickle(S+"/tmp_verify_t4/lots.pkl");T=t[t.test&(t.kind=="target")&t.M.notna()].copy()
T["bp"]=1e-4*T.exit/T.rk;T["m"]=(T.c_ex-T["x0.25"])/T.rk;T["a"]=(T.c_ex-T.xat)/T.rk
R={}
for n,d in(("train",T[T.date<="2026-12-07"]),("test",T[T.date>"2026-12-07"])):
    p=lambda c:round(-d[c].sum()/d.bp.sum(),3)
    R[n]=dict(n=len(d),nofill=int((d.how=="nofill").sum()),breakeven_bp_incl_nofill=p("m"),breakeven_bp_at_limit=p("a"),own_M=round(d.m.mean(),4),M_with_0p8bp=round((d.m+.795*d.bp).mean(),4))
f="results.json";r=json.load(open(f));r["target_charge"]=R;json.dump(r,open(f,"w"),indent=1,default=str);print(R)
