"""Independent recount of B2, B3, B4, B7 (A12). Own code; imports nothing from score/, truth/ or rig/. Reads the prototype's closing files, replay outputs, truth list, A11 classes, Live journals.
Educational only - not financial advice."""
import sys, os, json, gzip, csv, re, sqlite3, collections as C
S="/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad"; X="/home/user/mcf-research/research/explorer/"; A12=X+"2026-12-26-A-silence-journal/"; A11=X+"2026-12-26-A-no-signal-day/"
sys.path.insert(0,S+"/run")
os.chdir(S+"/run")
from mcf.replay import harness
NINE=[("explore1","2026-12-04"),("testingf","2026-12-03"),("testinge","2026-12-09"),("testing","2026-12-10"),("testing2","2026-12-11"),("gen","2026-12-16"),("testingd","2026-12-18"),("livelab","2026-12-24"),("explore1","2026-12-14")]
THREE=[("testingf","2026-12-23"),("testinge","2026-12-24"),("testing","2026-12-08")]
REP=len(sys.argv)>1 and sys.argv[1]=="repaired"
SUF={("livelab","2026-12-24"):"_half",("testinge","2026-12-24"):"_half",("testing","2026-12-08"):"_daily",("testing","2026-12-10"):"_daily"} if REP else {}
rd=lambda p:list(csv.DictReader(gzip.open(p,"rt") if p.endswith("gz") else open(p)))
cls={(r["account"],r["date"],r["setup"]):r for r in rd(A11+"t1_classes/classes.csv.gz")}
idx={(r["account"],r["date"],r["setup"]):r for r in rd(A11+"t4_coded/idx_days.csv")}
missed=[r for r in rd(A11+"t2_trace/missed_days_final.csv") if (r["account"],r["date"]) in NINE+THREE]
truth=C.defaultdict(dict)
for r in rd(A12+"truth/truth.csv.gz"): truth[(r["account"],r["date"])][(r["setup"],r["symbol"],r["decision_minute"])]=(r["cause"],r["silent_seat"])
def cause11(c): return {"M2a":"before first poll","M2b":"thin minute","M2c":"no poll"}[c[:3]]
ids=re.compile(r'^(sim-\d+|[0-9a-f]{8}-[0-9a-f-]{27}|\d+)$')
def norm(d):
    """every output file as text with order ids renamed by first appearance"""
    out={}
    for f in ("signals","trades","whatif","generated"):
        rows=rd(f"{d}/{f}.csv.gz"); m={}
        for r in rows:
            for k in r:
                if k=="broker_order_id" and r[k]: r[k]=m.setdefault(r[k],f"o{len(m)}")
        out[f]=[tuple(r.items()) for r in rows]
    m={}
    txt=gzip.open(f"{d}/calls.jsonl.gz","rt").read()
    out["calls"]=re.sub(r"flatten-?[^\"]*\d{6,}|sim-\d+",lambda q:m.setdefault(q[0],f"o{len(m)}"),txt).splitlines()
    out["state"]=json.load(open(f"{d}/state.json")); out["polls"]=[p[0] for p in json.load(open(f"{d}/polls.json"))]
    return out
res={"b4":{}, "days":{}}; seats=[]; claims=[]
for a,d in NINE+THREE:
    g="nine" if (a,d) in NINE else "three"; suf=SUF.get((a,d),""); p=f"{S}/score/out/{a}_{d}{suf}"; b=f"{p}_base" if suf else f"{S}/rig/base/{a}_{d}"
    P,Q=norm(p),norm(b); diff={k:(sum(x!=y for x,y in zip(P[k],Q[k]))+abs(len(P[k])-len(Q[k])) if isinstance(P[k],list) else int(P[k]!=Q[k])) for k in P}
    res["b4"][f"{a} {d}"]={"diff":diff,"n":{k:len(P[k]) for k in P},"checkouts":[json.load(open(q+"/rig.json"))["checkout"].split("/")[-1] for q in (p,b)],"mode":json.load(open(p+"/rig.json"))["mode"]}
    raw=[json.loads(x) for x in gzip.open(f"{p}/sil/{d}.json.gz","rt") if x.strip()]
    assert raw==json.load(open(p+"/lines.json"))
    L=[x for x in raw if "seat" in x]; low=[x for x in raw if x.get("k")=="lost"][0]["rows"]
    cfg=harness.account_config(a,d,as_live=True); en={n for n,v in cfg["strategies"].items() if (v or {}).get("enabled",True)}
    con=sqlite3.connect(f"{S}/verify_score/db/{a}.db"); run=[r[0] for r in con.execute("select id from runs where kind='paper'")]
    live={r[0] for r in con.execute(f"select distinct strategy from signals where day=? and run_id in ({','.join(map(str,run))})",(d,))}
    rep={r["strategy"] for r in rd(p+"/signals.csv.gz")}
    names=[x["seat"] for x in L]; assert len(names)==len(set(names))
    dd=res["days"][f"{a} {d}"]={"group":g,"seats":len(en),"seats_in_file":len(names),"seat_list_equal":set(names)==en,"missing_modules":cfg.get("_replay_missing_modules"),"live_silent":len(en-live),"replay_silent":len(en-rep),"silent_only_live":sorted(en-live-(en-rep)),"silent_only_replay":sorted((en-rep)-(en-live)),"live_rows_no_seat":sorted(live-en)}
    lost_seats={r[0] for r in low}
    for x in L:
        s=x["seat"]; k=cls.get((a,d,s)); ix=idx.get((a,d,s)); q=[m for m in missed if (m["account"],m["date"],m["setup"])==(a,d,s)]
        A=(k["cls"] if k else "1 MISSED" if q else "IDX" if ix else None)
        n=x["n"]; ag=None; c0=A[0] if A else None
        if (s not in live) and (s not in rep) and A and c0!="5":
            ok={"0":n==2,"1":n==5,"2":n==11 or (n in(8,10) and s not in lost_seats),"3":n==11 or (n in(8,10) and s not in lost_seats),"4":n==11 or (n in(8,10) and s not in lost_seats),"I":n==11}
            ag=ok[c0]
        seats.append(dict(account=a,date=d,group=g,seat=s,live_silent=s not in live,replay_silent=s not in rep,n=n,why=x["why"],detail=x.get("detail"),ex=x.get("ex"),watched=x.get("watched"),bars=x.get("bars"),missed=x.get("missed"),flags=x.get("flags"),a11=A,kind="lab" if k else "coded/other",agree=ag))
    T=truth[(a,d)]; cl={(r[0],r[1],r[2]):r[3] for r in low if r[3]!="born later"}; claims+=[(a,d,*k,v) for k,v in cl.items()]
    # truth decision_minute against the file's own minute
    hit=set(T)&set(cl); dd["b7"]={"truth":len(T),"claimed":len(cl),"hit":len(hit),"cause_ok":sum(T[k][0]==cl[k] for k in hit),"wrong_cause":[(k,T[k][0],cl[k]) for k in hit if T[k][0]!=cl[k]],"missed":[k for k in T if k not in cl],"false":[k for k in cl if k not in T],"born":sum(r[3]=="born later" for r in low),"silent_truth":sum(v[1]=="yes" for v in T.values()),"silent_hit":sum(T[k][1]=="yes" for k in hit)}
    m8=[]
    for q in missed:
        if (q["account"],q["date"])!=(a,d): continue
        c=[k for k in cl if k[0]==q["setup"]]; want=cause11(q["code"])
        same=[k for k in c if k[1]==q["symbol"] and k[2] in (q["deciding_minute"],q["bar_close"])]
        s=[z for z in seats if (z["account"],z["date"],z["seat"])==(a,d,q["setup"])][0]
        m8.append(dict(setup=q["setup"],a11=[q["symbol"],q["bar_close"],q["deciding_minute"],want],proto=[(k[1:],cl[k]) for k in c],reason=s["n"],ok=bool(same) and cl[same[0]]==want and s["n"]==5))
    dd["a11_missed"]=m8
def summ(z):
    o={}; sil=[s for s in z if s["replay_silent"]]; o["b2_silent"]=len(sil); o["b2_one_reason"]=sum(1<=s["n"]<=12 for s in sil); o["b2_unknown"]=sum(s["n"]==12 for s in sil); o["with_rows_but_reason"]=sum(bool(s["n"]) for s in z if not s["replay_silent"])
    j=[s for s in z if s["agree"] is not None]; o["b3"]=[sum(s["agree"] for s in j),len(j),round(100*sum(s["agree"] for s in j)/len(j),1)]
    l=[s for s in j if s["kind"]=="lab"]; o["b3_lab"]=[sum(s["agree"] for s in l),len(l)]
    o["not_scored"]=[(s["account"],s["date"],s["seat"],s["a11"]) for s in z if s["live_silent"] and s["replay_silent"] and s["agree"] is None]
    o["confusion"]=dict(C.Counter(f"{s['a11']} -> {s['n']} {s['why']}" for s in j)); o["disagree"]=[(s["account"],s["date"],s["seat"],s["a11"],s["n"],s["detail"]) for s in j if not s["agree"]]
    pl=[s for s in j if s["a11"][0] in "234"]; o["false_lost"]=[sum(s["n"]==5 for s in pl),len(pl)]
    o["lowwatched_looked"]=sum(s["n"]==11 and (s["watched"] or 0)<.9 for s in sil)
    return o
for g,z in (("nine",[s for s in seats if s["group"]=="nine"]),("three",[s for s in seats if s["group"]=="three"]),("all",seats)): res[g]=summ(z)
T=C.Counter()
for v in res["days"].values():
    for k in ("truth","claimed","hit","cause_ok","born","silent_truth","silent_hit"): T[k]+=v["b7"][k]
res["b7"]=dict(T); m=[x for v in res["days"].values() for x in v["a11_missed"]]; res["a11_missed"]=[sum(x["ok"] for x in m),len(m)]
json.dump(res,open(A12+f"verify_score/recount{'_repaired' if REP else ''}.json","w"),indent=1,default=str)
json.dump({"seats":seats,"claims":claims},open(f"{S}/verify_score/raw{'_rep' if REP else ''}.json","w"),default=str)
for k in ("nine","three","all"): print(k,json.dumps(res[k],indent=0,default=str))
print(res["b7"],res["a11_missed"]); print({k:v["diff"] for k,v in res["b4"].items()}); print({k:(v["checkouts"],v["mode"]) for k,v in res["b4"].items()})
for k,v in res["days"].items(): print(k,{q:w for q,w in v.items() if q not in("a11_missed",)}); [print("    ",x) for x in v["a11_missed"]]
