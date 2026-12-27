"""Educational only — not financial advice. A13 verifier: own comparison of the raw Session-replay outputs with each other and with Live."""
import pandas as pd,json,collections
S="/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad";O=S+"/rig/out/"
def rd(p,f):
    try:return pd.read_csv(O+p+"/"+f)
    except Exception as e: return pd.DataFrame()
P=[("gen",d) for d in("2026-12-08","2026-12-10","2026-12-18","2026-12-22")]+[("testinge","2026-12-08"),("testinge","2026-12-22")]
L=pd.read_csv("/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/signals_arena.csv.gz",comment="#",low_memory=False)
tot=collections.Counter()
x=rd("gen_2026-12-10_own","signals.csv.gz");print(x.columns.tolist());print(x.iloc[0].to_dict());y=rd("gen_2026-12-10_own","generated.csv.gz");print(y.columns.tolist(),len(y));print(rd("gen_2026-12-10_own","trades.csv.gz").columns.tolist())
sc="strategy" if "strategy" in x else "setup"
for a,d in P:
    fz=json.load(open(f"{S}/live/{a}/setups/{d}.json"))["strategies"];seat=[k for k,b in fz.items() if b.get("enabled") and k.startswith("GEN-")];oth=[k for k,b in fz.items() if b.get("enabled") and not k.startswith("GEN-")]
    A,B=[rd(f"{a}_{d}_{z}","signals.csv.gz") for z in("own","other")];TA,TB=[rd(f"{a}_{d}_{z}","trades.csv.gz") for z in("own","other")];GA,GB=[rd(f"{a}_{d}_{z}","generated.csv.gz") for z in("own","other")]
    l=L[(L.account==a)&(L.date==d)]
    for nm,ss in(("GEN",seat),("oth",oth)):
        pa,pb=[set(map(tuple,z[z[sc].isin(ss)][[sc,"symbol"]].values)) for z in(A,B)];pl=set(map(tuple,l[l.setup.isin(ss)][["setup","symbol"]].values))
        sa,sb,sl=[{k[0] for k in z} for z in(pa,pb,pl)]
        if nm=="GEN":
            fa,fb=[z[z[sc].isin(ss)] for z in(A,B)];key=[sc,"symbol","ts"];m=fa.merge(fb,on=key,how="outer",suffixes=("","_b"),indicator=True)
            ch=m[(m._merge=="both")&((m.status!=m.status_b)|(m.reason.fillna("")!=m.reason_b.fillna("")))]
            la=l[l.setup.isin(ss)]
            r=dict(seats=len(ss),sd_diff=len(sa^sb),pairs=len(pa|pb),pair_diff=len(pa^pb),rows=len(m),row_one=int((m._merge!="both").sum()),changed=len(ch),live_seat_diff=len(sa^sl),live_pairs=len(pl),live_pair_diff=len(pa^pl),live_rows=len(la),trA=int((fa.status=="submitted").sum()),trB=int((fb.status=="submitted").sum()),live_sub=int((la.status=="submitted").sum()),actA=len(set(TA[sc])&set(ss)) if len(TA) else 0,actB=len(set(TB[sc])&set(ss)) if len(TB) else 0,gen_equal=GA.equals(GB),gen=len(GA))
            tot.update({k:v for k,v in r.items() if not isinstance(v,bool)});print(a,d,r)
            ra=lambda z:z.reason.fillna("").str.split(r"[ (]\d",regex=True).str[0].str[:28].value_counts().to_dict()
            print("   own",ra(fa),"\n   oth",ra(fb),"\n   live",ra(la));
            if len(ch):print("   from->to",ch.assign(f=ch.reason.str[:22],g=ch.reason_b.str[:22]).groupby(["f","g"]).size().sort_values(ascending=False).head(14).to_dict())
        else: print("   other seats",len(ss),"diff",len(sa^sb),"pairs",len(pa^pb),"live",len(sa^sl))
    for z in("own","other"):
        q=json.load(open(O+f"{a}_{d}_{z}/arm.json"));v=q["active"];print("  ",z,{k:v[k] for k in("account_name","latch_closed_r","latch_counts_open","fixed_halt_r","shock_v","shock_thresholds_r","watchlist")},v["scaled_halt"]["enabled"],v["scaled_halt"]["x_r"],q.get("blocks_that_differed"),"halted",q.get("halted"),"stopped",len(q["end"]["setup_stopped"]),"openhits",len(q["end"]["latch_open_hits"]),q["end"]["shock"].get("fired") if isinstance(q["end"]["shock"],dict) else "",q["end"]["kill"],json.load(open(O+f"{a}_{d}_{z}/rig.json")).get("hash_seed"))
print(dict(tot))
k=rd("gen_2026-12-10_kill","signals.csv.gz");print("kill rows",len(k),k[sc].nunique(),k.ts.max(),x[sc].nunique(),x.ts.min(),k.ts.min(),(x.ts<k.ts.max()).sum())
