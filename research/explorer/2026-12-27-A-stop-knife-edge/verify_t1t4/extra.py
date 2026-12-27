"""Follow-ups: V above -2 at the latch, late touches, latent days with later own signals, entry-price changes with the same lots. usage: extra.py <data> <vtmp>. Educational only - not financial advice."""
import sys,json,gzip,glob,collections,numpy as np,pandas as pd
D,T=sys.argv[1:3]; K=["account","date","setup"]; o={}
U=pd.read_pickle(T+"/U.pkl"); q=pd.read_parquet(T+"/vpolls.parquet").sort_values(["account","date","t"]).reset_index(drop=True); q["i"]=q.groupby(["account","date"]).cumcount()
C=U.low<=-2; lat=C&~U.ref; o["latches_V_above_-2"]=[int((U.e.notna()&(U.e_V>-2)).sum()),int(U.e.notna().sum())]
h=U.x_t.dt.tz_convert("America/New_York").dt.hour; o["touch_after_15_unnoticed"]=[int((C&(h>=15)).sum()),int((lat&(h>=15)).sum())]
o["latent_recovery"]=[int((lat&(U.R>-2)).sum()),int((lat&(U.R>0)).sum())]; j=(U.low<=-2)&(U.low>-2.5); o["just_recovery"]=[int((j&(U.R>-2)).sum()),int((j&(U.R>0)).sum())]
a=U.ah&C; cl=U.x_closed<=-2; o["AH_closed_first"]=[int((a&cl).sum()),int((a&cl&(U.R>-2)).sum()),int((a&cl&(U.R>0)).sum()),int((a&~cl).sum())]; o["noticed_split"]=[int((C&cl&U.ref).sum()),int((C&~cl&U.ref).sum())]
s=pd.read_parquet(D+"/signals.parquet").rename(columns={"day":"date","strategy":"setup"}); s["t"]=pd.to_datetime(s.ts,utc=True,format="ISO8601").dt.floor("s").astype(q.t.dtype); s=s.merge(q[["account","t","i"]],on=["account","t"])
z=s.merge(U[lat&U.e.notna()][K+["e"]],on=K); z=z[z.i>=z.e]; o["latent_latched_with_later_own_signal"]=[len(z.drop_duplicates(K)),len(z),z.reason.str[:22].value_counts().to_dict()]
# T4: same symbols and size but another entry price between polls
r=pd.read_parquet(D+"/paths.parquet"); L=[]
hd=q[(q.lms==0)&(q.i>0)].set_index(["account","date"]).i.to_dict()
for a_ in U.account.unique():
    b=D+"/mcf-data"+("" if a_=="primary" else "-"+a_)
    for dd in sorted(glob.glob(b+"/polls/2026-12-*")):
        d=dd.split("/")[-1]
        if not "2026-12-02"<=d<="2026-12-24": continue
        prev={}; i=-1
        for f in sorted(glob.glob(dd+"/*.gz")):
            for l in gzip.open(f,"rt"):
                m=json.loads(l)["mtm"]; i+=1; cur=collections.defaultdict(list)
                for sy,k,sd,en,la,rr,left in m["pos"]: cur[k,sy].append((en,left,rr,la))
                for k,v in cur.items():
                    w=prev.get(k)
                    if w and len(w)==1==len(v) and w[0][1]==v[0][1] and w[0][0]!=v[0][0] and None not in (w[0][2],v[0][2]): L.append((a_,d,i,i-hd.get((a_,d),-99),*k,w[0][0],v[0][0]))
                prev=cur
L=pd.DataFrame(L,columns="account date i from_handover setup sym e0 e1".split()); o["entry_price_changed_same_lot"]=[len(L),L.from_handover.value_counts().head(4).to_dict()]
x=pd.read_parquet(D+"/trades.parquet").rename(columns={"strategy":"setup"}); g=L.merge(x[K+["symbol","entry","stop","signal_time"]],left_on=K+["sym"],right_on=K+["symbol"]); g=g[(g.entry-g.e1).abs()<.011]
g["shift"]=(g.e1-g.e0).abs()/(g.entry-g.stop).abs(); o["shift_R_per_lot_entry_change"]=[len(g),round(g["shift"].median(),3),round(g["shift"].quantile(.9),3)]
A=L.merge(U[U.ah][K+["e"]],on=K); o["setup_days_with_entry_change_AH"]=len(A.drop_duplicates(K)); o["e0_e1_examples"]=L.sample(5,random_state=1)[["e0","e1","from_handover"]].values.tolist()
v=lambda v:v.item() if hasattr(v,"item") else str(v); json.dump(o,open("extra.json","w"),indent=1,default=v); [print(k,json.dumps(w,default=v)) for k,w in o.items()]
