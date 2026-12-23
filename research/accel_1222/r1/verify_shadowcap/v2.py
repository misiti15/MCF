# independent shadow-only fidelity check, from the raw journals (decision minute, signals table)
import sys, sqlite3, json
import pandas as pd, numpy as np
V,T=sys.argv[1],sys.argv[2]
P="/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/prim"
J={"primary":"journal.db"}|{k:f"mcf-data-{k}.db" for k in ["testing","testing2","explore1","livelab","testingd","testinge","testingf","gen","graveyard"]}
def minute(info,ts):
    bt=str(info.get("bar_time") or "")
    if len(bt)==4 and bt.isdigit(): return int(bt[:2])*60+int(bt[2:])
    t=pd.Timestamp(ts); t=t.tz_convert("America/New_York") if t.tzinfo else t; return t.hour*60+t.minute-1
c=sqlite3.connect(f"file:{P}/mcf-data-testing2.db?mode=ro",uri=True)
s=pd.read_sql("select day,ts,symbol,strategy,side,status,reason,info from signals where run_id=3 and day<='2026-12-21'",c)
inf=[json.loads(i or '{}') for i in s['info']]; s['mode']=[i.get('mode','of_live') for i in inf]; s['min']=[minute(i,t) for i,t in zip(inf,s.ts)]
so=s[s['mode']=='only']
ent=so[so.status=='shadow_entered']
ses=so[['strategy','day']].drop_duplicates()
print("only rows",len(so),"entered",len(ent),"setup-sessions with any only row",len(ses), so.status.value_counts().to_dict())
keys=set(zip(ses.strategy,ses.day))
seats=pd.read_csv(T+"/seats.csv"); seats=seats[seats.seated==1]
live_seat=seats[seats.account!='testing2']
lk={}
for r in live_seat.itertuples(): lk.setdefault((r.setup,r.date),[]).append(r.account)
cov=[k for k in keys if k in lk]; print("only setup-sessions also seated live elsewhere:",len(cov),"/",len(keys))
multi=[k for k in cov if len(lk[k])>1]; print("seated live in >1 other account:",len(multi))
# also seated live in testing2 itself?
t2=seats[seats.account=='testing2']; t2k=set(zip(t2.setup,t2.date)); print("only also seated live in testing2 itself:",len(keys&t2k))
# live submitted signals of same setups/days, all accounts
L=[]
for a,f in J.items():
    con=sqlite3.connect(f"file:{P}/{f}?mode=ro",uri=True)
    x=pd.read_sql("select day,ts,symbol,strategy,side,status,reason,info from signals where run_id=1 and day>='2026-11-17' and day<='2026-12-21'",con); con.close()
    x=x[[k in keys for k in zip(x.strategy,x.day)]]; x['account']=a
    ii=[json.loads(i or '{}') for i in x['info']]; x['min']=[minute(i,t) for i,t in zip(ii,x.ts)]
    L.append(x)
L=pd.concat(L)
sub=L[L.status.isin(['submitted','dry_run'])]
print("live submitted",len(sub),"by acct",sub.account.value_counts().to_dict())
# dedupe same setup/symbol/side/min across accounts (if a setup runs in 2 accounts)
subd=sub.drop_duplicates(['strategy','day','symbol','side','min'])
print("dedup live submitted",len(subd))
# also live 'signals' of any status (= the setup fired at all), dedup
alld=L.drop_duplicates(['strategy','day','symbol','side','min'])
sp=json.load(open(T+"/split.json"))["by_setup"]; tst=set(sp["test"])
def match(A,B,tol):
    idx={}
    for j,y in enumerate(B.itertuples()): idx.setdefault((y.strategy,y.day,y.symbol,int(y.side)),[]).append((j,y.min))
    used=set(); n=0
    for x in A.itertuples():
        best=None
        for j,m in idx.get((x.strategy,x.day,x.symbol,int(x.side)),[]):
            if j in used: continue
            d=abs(m-x.min)
            if d<=tol and (best is None or d<best[0]): best=(d,j)
        if best: used.add(best[1]); n+=1
    return n
for tol in (1,2,5):
  for nm,f in [("all",lambda d:d),("TEST",lambda d:d[d.strategy.isin(tst)]),("OOT",lambda d:d[d.day>='2026-12-02'])]:
    A=f(subd); B=f(ent); m=match(A,B,tol)
    # shadow-only fired at all (entered or skipped) vs live submitted
    m2=match(A,f(so),tol)
    print(f"tol{tol} {nm}: live_sub {len(A)} only_entered {len(B)} matched {m} ({m/len(A):.3f}); any only signal {m2/len(A):.3f}; extra {(len(B)-m)/max(len(B),1):.3f}")
print(so[so.status!='shadow_entered'].reason.astype(str).str[:30].value_counts().head(12))
