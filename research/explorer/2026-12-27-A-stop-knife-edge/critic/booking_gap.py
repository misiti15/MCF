"""A16 critic: how often a closed lot is missing from V until booked. No shift applied. Educational only - not financial advice."""
import pandas as pd,numpy as np,json
D="/tmp/claude-0/-home-user-MCF/489e6e9e-3102-50b2-8dee-df5f315b49a9/scratchpad/data/"
p=pd.read_parquet(D+"paths.parquet");x=pd.read_parquet(D+"trades.parquet");q=pd.read_parquet(D+"polls.parquet").sort_values(["account","t"])
q["i"]=q.groupby(["account","date"]).cumcount();p=p.merge(q[["account","t","i"]],on=["account","t"])
# trades closed at time X whose booking in closed is delayed: count polls between exit and booking
x["xt"]=pd.to_datetime(x.exit_time,utc=True,format="ISO8601")
P={k:g.sort_values("t") for k,g in p.groupby(["account","date","setup"])}
Q={k:g.t.values.astype("datetime64[us]").astype("int64") for k,g in q.groupby(["account","date"])}
rows=[]
for k,g in x.sort_values("xt").groupby(["account","date","strategy"]):
    z=P.get(k)
    if z is None: continue
    g=g.assign(cum=g.r_lr8.cumsum())
    t=z.t.values.astype("datetime64[us]").astype("int64");c=z.closed.values;n=z.nlots.values
    for e,r in zip(g.xt,g.r_lr8):
        e=pd.Timestamp(e).value//1000
        a=t[t>=e]
        done=g.r_lr8[[pd.Timestamp(v).value//1000<=e for v in g.xt]].sum()
        m=np.where((t>=e)&(np.abs(c-done)<=.02))[0]
        if len(m)==0: rows.append((k[0],None,r,None));continue
        pl=Q[k[:2]];rows.append((k[0],((pl>=e)&(pl<t[m[0]])).sum(),r,(t[m[0]]-e)/1e6))
r=pd.DataFrame(rows,columns="a n r wait".split());print(r.n.value_counts(dropna=False).head(8),r.wait.describe(percentiles=[.5,.9]))
# direct: nlots fell while closed unchanged, V within .5 of -2
p=p.sort_values(["account","date","setup","i"]);g=p.groupby(["account","date","setup"])
p["dn"]=g.nlots.diff();p["dc"]=g.closed.diff();p["di"]=g.i.diff();p["v"]=p.closed+p.open;p["pv"]=g.v.shift()if 0 else p.groupby(["account","date","setup"]).v.shift()
gone=(p.dn<0)&(p.dc.abs()<1e-9)&(p.di==1);ah=(p.account!="gen")&(p.date>"2026-12-02")
print("lot falls",((p.dn<0)&(p.di==1)).sum(),"with closed unchanged",gone.sum(),"A-H & prev V in -2.5..-1.5",(gone&ah&p.pv.between(-2.5,-1.5)).sum(),"setup-days",p[gone&ah&p.pv.between(-2.5,-1.5)].drop_duplicates(["account","date","setup"]).shape[0])
print("size of |dV| there",(p.v-p.pv)[gone&ah].abs().describe().round(2).to_dict())
near=p.pv.between(-2.5,-1.5)&ah&(p.di==1);print("near polls",near.sum(),"setup-days",p[near].drop_duplicates(["account","date","setup"]).shape[0])
