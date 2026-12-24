"""Independent re-computation of T1 (seat ledger) and T3 (cause split). Own code. Live (paper, run 1), 12-07..12-24.
usage: python3 verify.py <scratchpad root>.  Educational only - not financial advice."""
import json, os, sqlite3, sys, collections
import pandas as pd
R=sys.argv[1]; H=os.path.dirname(os.path.abspath(__file__)); ST=os.path.dirname(H)
sys.path.insert(0,H)
from blind_labels import ACC,AUD,FREE,RESERVED
KEY=dict(H="primary",G="testing",A="testing2",B="explore1",C="livelab",D="testingd",E="testinge",F="testingf",Gen="gen")
D=list(AUD); HO=D[8:]; ALLD=["2026-11-30"]+[f"2026-12-{x:02d}" for x in (1,2,3,4)]+D
def snap(a,d): return json.load(open(f"{R}/data/tree/{KEY[a]}/setups/{d}.json"))
out={"note":"Live unless stated. Educational only - not financial advice"}
en={(a,d):{s for s,v in snap(a,d)["strategies"].items() if v.get("enabled")} for a in KEY for d in D+["2026-12-02","2026-12-03","2026-12-04"]}
bench=sum(len(snap(a,d).get("rotation",{}).get(k) or []) for a in KEY for d in D for k in("benched","away","family_benched"))
E={(d,a):25-len(en[a,d]) for d in D for a in ACC}
rows=[]
for d in D:
    for a,v,f in zip(ACC,AUD[d].split(),FREE[d]):
        e=E[d,a]
        if v=="N": st="not_audited"
        elif v=="P": st="free"
        else: st=v; assert f==0
        assert f<=e,(d,a,f,e)
        if v=="P" and e-f: rows.append((d,a,"borderline",e-f))
        n=f if v=="P" else e
        if n: rows.append((d,a,"reserved" if (d,a) in RESERVED else st,n))
L=pd.DataFrame(rows,columns="date account cause n".split())
def split(ds): return L[L.date.isin(ds)].groupby("cause").n.sum().to_dict()
W=dict(all=D,ex1224=D[:-1],holdout=HO,holdout_ex1224=HO[:-1],only1224=D[-1:])
out["empty"]={k:sum(E[d,a] for d in ds for a in ACC) for k,ds in W.items()}
out["empty_by_session"]={d:sum(E[d,a] for a in ACC) for d in D}
out["empty_by_account"]={a:sum(E[d,a] for d in D) for a in ACC}
out["bench_entries"]=bench; out["split_blind"]={k:split(v) for k,v in W.items()}
# their ledgers vs mine, per account-session
t1=pd.read_csv(f"{ST}/t1_ledger/ledger.csv"); t3=pd.read_csv(f"{ST}/t3_supply/seat_ledger.csv")
def m1(r):
    o={}
    for c,k in(("free_open","free"),("free_reserved","reserved"),("held_borderline","borderline"),("not_audited","not_audited")):
        if r[c]: o[k]=int(r[c])
    if r.not_free_fail: o[str(r.fail_type)[:2]]=int(r.not_free_fail)
    return o
mine={(d,a):{} for d in D for a in ACC}
for r in L.itertuples(): mine[r.date,r.account][r.cause]=int(r.n)
A1={(r.date,r.account):m1(r) for _,r in t1.iterrows() if r.account in ACC}
g={}
for (d,a),x in t3.groupby(["date","account"]):
    o=collections.Counter()
    for c in x.gate_cause: o["free" if c in("d1","d2","e","f") else "not_audited" if c=="a" else ("reserved" if (d,a) in RESERVED else "borderline") if c=="c" else c]+=1
    g[d,a]=dict(o)
ks=[k for k in mine if E[k]]
out["blind_label"]={"account_sessions_with_empty_seats":len(ks),
 "t1_state_agree":sum({("fail" if c in("b1","b2","b3") else c):n for c,n in mine[k].items()}=={("fail" if c in("b1","b2","b3") else c):n for c,n in A1[k].items()} for k in ks),
 "t1_diff_type":[[*k,mine[k],A1[k]] for k in ks if mine[k]!=A1[k]],"t3_diff":[[*k,mine[k],g.get(k,{})] for k in ks if mine[k]!=g.get(k,{})]}
# audit re-computation from the journals; symbol-halt rows reported apart
sg=[]
for a in KEY:
    c=sqlite3.connect(f"file:{R}/data/tree/{KEY[a]}/journal.db?mode=ro",uri=True)
    s=pd.read_sql("select day,strategy,status,coalesce(reason,'') reason from signals where run_id=1 and day>='2026-11-30'",c); s["a"]=a; sg.append(s)
sg=pd.concat(sg); lo=sg.reason.str.lower()
sg["res"]=lo.str.match(r"lot cap|opposite side|twin|max positions|max open|slots|no slot|buying power|insufficient|shock|daily loss limit|account halt")
chk=[]
for d in D:
    i=ALLD.index(d); w=sg[sg.day.isin(ALLD[i-5:i])]
    for a,v in zip(ACC,AUD[d].split()):
        x=w[w.a==a]; q=x.groupby("strategy").res.agg(["sum","size"]); sh=x.res.mean(); bad=q[q["sum"]/q["size"]>.05]
        m="b1" if sh>.01 else "b2" if (bad["size"]>=10).any() else "b3" if len(bad) else "P"
        if d>="2026-12-23" and m=="b3": m="P"
        chk.append(dict(date=d,a=a,pub=v,mine=m,skips=int(x.res.sum()),signals=len(x),bad=[(n[:26],int(r["sum"]),int(r["size"])) for n,r in bad.iterrows()]))
ck=[c for c in chk if c["pub"]!="N"]
out["audit"]=dict(n=len(ck),passfail_agree=sum((c["pub"]=="P")==(c["mine"]=="P") for c in ck),type_mismatch=[c for c in ck if c["pub"]!=c["mine"]],not_audited=[c for c in chk if c["pub"]=="N"])
r7=sg[sg.day>="2026-12-07"]; cap=lo.str.contains("slots|buying power|insufficient|max positions reached|max open")
out["room_skips_since_1207"]=r7[cap.reindex(r7.index) if False else r7.reason.str.lower().str.contains("no slot|slots|buying power|insufficient|max open")].reason.value_counts().to_dict()
out["max_positions_this_setup_since_1207"]=r7[r7.reason.str.startswith("max positions")].groupby("a").size().to_dict()
# concurrent lots and notional from closed trades (entry inclusive, exit exclusive)
sl=pd.read_csv(f"{ST}/t1_ledger/slot_use.csv").set_index(["date","account"]); pk=[]
for a in KEY:
    c=sqlite3.connect(f"file:{R}/data/tree/{KEY[a]}/journal.db?mode=ro",uri=True)
    t=pd.read_sql("select date,entry_time e,exit_time x,entry p,shares n from trades where run_id=1 and date>='2026-12-07'",c)
    out.setdefault("open_or_missing_exit",{})[a]=int(t.x.isna().sum())
    for d in D:
        q=t[t.date==d].dropna(); ev=[]
        for r in q.itertuples():
            nt=abs(r.n)*r.p; e,x=pd.Timestamp(r.e).tz_localize(None) if pd.Timestamp(r.e).tzinfo else pd.Timestamp(r.e),pd.Timestamp(r.x).tz_localize(None) if pd.Timestamp(r.x).tzinfo else pd.Timestamp(r.x)
            ev+=[(e,1,1,nt),(x,0,-1,-nt)]
        ev.sort(key=lambda z:(z[0],z[1])); n=b=mn=mb=0
        for _,_,k,z in ev: n+=k;b+=z;mn=max(mn,n);mb=max(mb,b)
        eq=sl.equity_start.get((d,a)); pk.append((d,a,mn,mb/(2*eq)*100 if eq else None))
P=pd.DataFrame(pk,columns="d a lots bp".split()); 
for nm,q in(("A-H",P[P.a!="Gen"]),("A-H_ex1224",P[(P.a!="Gen")&(P.d!=D[-1])]),("Gen",P[P.a=="Gen"])):
    out["room_"+nm]=dict(lots_median=q.lots.median(),lots_max=int(q.lots.max()),bp_median=round(q.bp.median(),2),bp_max=round(q.bp.max(),1),argmax=q.loc[q.lots.idxmax(),["d","a"]].tolist())
# flow
SS=["2026-12-04"]+D; u={d:set().union(*[en[a,d] for a in ACC]) for d in SS}; fl={}
for p,d in zip(SS,SS[1:]): fl[d]=(len(u[d]-u[p]),len(u[p]-u[d]))
out["flow"]={"by_session":{k:v for k,v in fl.items() if any(v)},"in":sum(v[0] for v in fl.values()),"out":sum(v[1] for v in fl.values()),"seated":[len(u["2026-12-04"]),len(u[D[-1]])]}
# binding column under alternative readings of 'eligible candidate'. any=usable anywhere, ahe=only in A/H/E
def cap_run(pool,hold=None,ds=D):
    c=collections.Counter()
    for d in ds:
        any_,ahe=pool[d]; h=(hold or 0); fr=[];bl=[]
        for a in ACC: 
            for k,n in mine[d,a].items(): (fr if k=="free" else bl).extend([a]*n)
        for grp,lab in((fr,"cadence"),(bl,"audit_or_gate")):
            for a in sorted(grp,key=lambda a:a not in"AHE"):
                if a in"AHE" and ahe: ahe-=1;c[lab]+=1
                elif any_: any_-=1;c[lab]+=1
                elif lab=="cadence" and h: h-=1;c["hold"]+=1
                else: c["none"]+=1
    return dict(c)
z=lambda f:{d:f(d[8:]) for d in D}
B1=("07","08","09","10","11","14")
pools={
 "as_T3 (15 leftovers + unrun batch; 12-21 rejects reusable later)":z(lambda t:(20,0) if t in B1 else (5,0) if t in("15","16","17","18") else (0,0) if t=="21" else (6,5)),
 "leftovers only after a fill was approved: unrun weekly batch of 5 only":z(lambda t:(5,0) if t in B1 else (0,0)),
 "as_T3 without the 12-21 rejects (not registered, no longer placeable)":z(lambda t:(20,0) if t in B1 else (5,0) if t in("15","16","17","18") else (0,0)),
 "elastic generator (any audited-free seat could be filled on demand)":z(lambda t:(999,0))}
out["binding"]={n:{"all":cap_run(p,9 if "as_T3" in n else 0),"ex1224":cap_run(p,9 if "as_T3" in n else 0,D[:-1]),"holdout":cap_run(p,9 if "as_T3" in n else 0,HO),"holdout_ex1224":cap_run(p,9 if "as_T3" in n else 0,HO[:-1])} for n,p in pools.items()}
out["configurations"]=dict(planned=0,exploratory=len(pools)-1,note="three alternative candidate readings; the rest is re-computation")
p_=f"{H}/results.json"; old=json.load(open(p_)) if os.path.exists(p_) else {}; out.update({k:old[k] for k in('verdict','corrections') if k in old})
json.dump(out,open(p_,"w"),indent=1,default=str); print(json.dumps(out,indent=0,default=str))
