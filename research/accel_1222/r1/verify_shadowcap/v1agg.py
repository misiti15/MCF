import sys, json
V,T=sys.argv[1],sys.argv[2]; sys.path.insert(0, V+"/_code")
import pandas as pd, numpy as np
from mcf.research import shadow_calib as SC, effective as E
sp=json.load(open(T+"/split.json"))["by_setup"]; test=set(sp["test"]); fit=set(sp["fit"])
df=pd.read_csv(V+"/v1_rows.csv"); df=df[(df.day<="2026-12-21")]
df["part"]=df.setup.map(lambda s:"test" if s in test else ("fit" if s in fit else "none"))
print(df.part.value_counts())
cfg=E.load(); print(json.dumps(cfg)[:600])
def agg(d,n):
    a=SC._agg(d); a["opt"]=E.optimism(a["bias_r"],a["bias_t"],cfg)
    a["tier"]=E.tier(a["match"],a["extra_rate"],a["bias_r"],a["bias_t"],a["days"],a["live_entries"],cfg)
    print(n,a)
agg(df,"ALL"); agg(df[df.part=="test"],"TEST"); agg(df[df.part=="fit"],"FIT")
agg(df[df.day>="2026-12-02"],"OOT"); agg(df[df.day<="2026-12-01"],"preOOT")
agg(df[(df.day>="2026-12-02")&(df.part=="test")],"OOTxTEST")
# per-day bias variance & day-clustered t for bias
g=df.groupby("day").agg(n=("r_n","sum"),s=("r_sum","sum")); g["b"]=g.s/g.n
print(g.b.round(3).to_dict())
for nm,d in [("TEST",df[df.part=="test"]),("OOT",df[df.day>="2026-12-02"])]:
    x=d.groupby("day").agg(n=("r_n","sum"),s=("r_sum","sum")); b=x.s/x.n
    print(nm,"day-clustered bias mean",b.mean().round(4),"t",(b.mean()/(b.std()/len(b)**.5)).round(2))
    y=d.groupby("setup").agg(n=("r_n","sum"),s=("r_sum","sum")); y=y[y.n>0]; bs=y.s/y.n
    print(nm,"setup-level: n setups",len(bs),"median",bs.median().round(4),"share optimistic",(bs>0).mean().round(3))
