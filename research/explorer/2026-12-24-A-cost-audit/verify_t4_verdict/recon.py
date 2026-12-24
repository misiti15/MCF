"""Second pass: reconcile with the shared build table (compare only) + extra checks. Educational only - not financial advice."""
import pandas as pd,numpy as np,json,math
S="/tmp/claude-0/-home-user-MCF/6e02829b-3d79-5608-9538-4a8abe63f237/scratchpad"
t=pd.read_pickle(S+"/tmp_verify_t4/lots.pkl");b=pd.read_parquet(S+"/data/table.parquet")
am={a:x for a,x in zip(t.acct,t.acct)}
b["k"]=b.acct.astype(str)+"|"+b.id.astype(str);t["k"]=t.acct+"|"+t.id.astype(str)
j=t.merge(b[["k","M","usable","excl","testing","target_how","cf_kind","cf_px","stop_case","ms_checked","ms_minutes","ms_first_min"]],on="k",suffixes=("","_b"));print(len(j))
R={}
u=j[j.test&j.M.notna()]
x=u[~u.usable];R["left_out_by_track"]=dict(n=len(x),why=x.excl.value_counts().to_dict(),M=round(x.M.mean(),4),sumM=round(x.M.sum(),2),how=x.how.value_counts().to_dict(),kinds=x.kind.value_counts().to_dict(),grave=int((j.M.notna()&~j.test&~j.usable).sum()))
c=u[u.usable];R["M_match"]=dict(n=len(c),M=round(c.M.mean(),5),Mb=round(c.M_b.mean(),5),maxdiff=float((c.M-c.M_b).abs().max()),ndiff=int(((c.M-c.M_b).abs()>1e-4).sum()))
print(c[(c.M-c.M_b).abs()>1e-4][["k","symbol","strategy","date","kind","how","target_how","cf_kind","cf_px","case","stop_case","M","M_b"]].to_string())
T=c[c.kind=="target"];mt=(T.c_ex-T["x0.25"])/T.rk;at=(T.c_ex-T.xat)/T.rk
R["target_track_sample"]=dict(n=len(T),M=round(mt.mean(),5),at_limit=round(at.mean(),5),nofill_n=int((T.how=="nofill").sum()),nofill_part=round((mt-at).mean(),5))
c=c.copy()
c["n1"]=1e-4*(c.entry/c.rk+np.where(c.kind!="target",c.exit/c.rk,0))
be=lambda d:round(d.M.sum()/d.n1.sum(),2)
R["breakeven_cells"]={k:be(d) for key in("acct","sc","tc") for k,d in c.groupby(key)}
pc=pd.cut(c.entry,[0,10,20,50,100,1e9]).astype(str);R["breakeven_price"]={k:[len(d),be(d),round(d.M.mean(),4)] for k,d in c.groupby(pc)}
sp=c.ewd*1e4;R["entry_spread_bp"]=dict(mean=round(sp.mean(),2),median=round(sp.median(),2),half_mean=round(sp.mean()/2,2))
q=pd.cut(c.ewd*1e4,[-1,3,10,25,1e9]).astype(str);R["by_spread_bp"]={k:[len(d),round(d.M.mean(),4),be(d)] for k,d in c.groupby(q)}
R["M_neg_share"]=round((c.M<0).mean(),3);R["by_side"]={int(k):round(v,4) for k,v in c.groupby("side").M.mean().items()}
# day t on per-session means for flips
c["rl"]=c.pnl_adj/(c.rk*c.shares);c["rt"]=c.rl+c.M;fl=[];n=0
for k,d in c.groupby("strategy"):
    if len(d)<30:continue
    n+=1
    if (d.rl.mean()>0)!=(d.rt.mean()>0):
        v=d.groupby("date").rt.mean();s=d.groupby("date").rt.sum()
        fl.append([k,len(d),round(d.rl.mean(),4),round(d.rt.mean(),4),round(v.mean()/(v.std()/math.sqrt(len(v))),2),round(s.max()/s.sum(),2),round(d[d.date!=s.idxmax()].rt.mean(),4)])
R["flips"]=dict(n=n,k=len(fl),rows=fl)
# aggregated same-minute orders vs display (testing accounts)
z=c.copy();z["m"]=z.signal_time.dt.floor("min");z["agx"]=z.groupby(["symbol","side","m"]).shares.transform("sum")
R["agg_exceeds_display"]=[round((z.shares>z.edisp).mean(),4),round((z.agx>z.edisp).mean(),4),round((z.agx>z.edisp)[z.sc=="S4 50+"].mean(),4)]
# reproduced independence: unique (symbol,side,minute)
R["unique_orders"]=int(z.groupby(["symbol","side","m"]).ngroups)
one=z.groupby(["symbol","side","m"]).M.mean();R["M_dedup_signals"]=round(one.mean(),4)
w=j[(j.test)&(j.kind!="stop")&j.M.notna()&(j.ms_minutes>0)];R["missed_track"]=dict(n=len(w),first=sorted(w.ms_first_min.dropna().astype(int).tolist()))
f=S+"/rb/research/explorer/2026-12-24-A-cost-audit/verify_t4_verdict/results.json"
r=json.load(open(f));r["recon"]=R;json.dump(r,open(f,"w"),indent=1,default=str)
for k,v in R.items():print(k,":",v)
