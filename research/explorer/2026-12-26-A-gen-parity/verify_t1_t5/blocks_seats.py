"""Educational only — not financial advice. A13 verifier: GEN blocks, seats, status days (Live tables)."""
exec(open("frozen_check.py").read().split("c=collections")[0].replace("print(","(lambda *a:None)("))
import pandas as pd
v=collections.defaultdict(lambda: collections.defaultdict(list)); seats={};rf=set();multi=0;fam=collections.Counter()
for (a,d),x in D.items():
    r=x["rotation"]; fam[json.dumps({k:(v2 if k!='priority' else '..') for k,v2 in r.items()},sort_keys=True)[:200]]+=1
    en=[k for k,b in x["strategies"].items() if b.get("enabled")]
    seats[a,d]=[k for k in en if k.startswith("GEN-")]
    for k in seats[a,d]:
        b=x["strategies"][k]; v[k][json.dumps(b,sort_keys=True)].append((a,d)); rf.add(str(b.get("refire","<abs>")))
print("GEN setups",len(v),"refire",rf)
for k,w in v.items():
    if len(w)>1:
        L=[fl(json.loads(z)) for z in w]; ks=set().union(*L)
        print(k[:16],[(q,[sh(l.get(q,'<abs>')) for l in L]) for q in ks if len({str(l.get(q,'<abs>')) for l in L})>1],[ (z[0],z[-1],len(z)) for z in w.values()])
for d in days:
    n=collections.Counter(k for a in A for k in seats[a,d]); multi+=sum(z>1 for z in n.values())
print("double",multi); print("resource",{a:D[a,days[5]]["rotation"].get("family_caps_off") for a in A}); print({k for x in D.values() for k in x["rotation"]})
print("enabled",[(a,min(len([1 for b in D[a,d]["strategies"].values() if b.get("enabled")]) for d in days),max(len([1 for b in D[a,d]["strategies"].values() if b.get("enabled")]) for d in days)) for a in A])
for i,d in enumerate(days):
    s=set(seats["gen",d]); 
    if i: 
        p=set(seats["gen",days[i-1]]); 
        if s!=p: print(d,len(s),"in",[z[:13] for z in s-p],"out",[(z[:13],[a for a in A if z in seats[a,d]]) for z in p-s])
T="/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/"
ss=pd.read_csv(T+"setup_sessions.csv.gz",comment="#");sg=pd.read_csv(T+"signals_arena.csv.gz",comment="#",low_memory=False);tr=pd.read_csv(T+"trades.csv.gz",comment="#",low_memory=False)
print(ss.columns.tolist(),sg.columns.tolist(),tr.columns.tolist(),sep="\n");print(ss.head(2).T,sg.head(2).T)
