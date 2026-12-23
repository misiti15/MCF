# Per-symbol HIT/LOSTP/AMBIG for symbols with a Live run-1 signal THAT DAY (passed intake), held-out days. Read-only.
import subprocess,gzip,json,sqlite3,sys,numpy as np,pandas as pd
P="/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/prim/"
G=["git","-C","/home/user/MCF"]
hm=lambda s:int(s[:2])*60+int(s[3:5]) if ":" in s else int(s[:2])*60+int(s[2:4])
BARS=[m for m in range(589,900) if m%5==4]
tot={}
for a in sys.argv[1].split(","):
    c=sqlite3.connect(f"file:{P}mcf-data-{a}.db?mode=ro",uri=True)
    sd=pd.read_sql("select distinct day,symbol from signals where run_id=1 and day>='2026-12-08' and day<='2026-12-21'",c)
    SD={d:set(x.symbol) for d,x in sd.groupby("day")}
    ls=subprocess.run(G+["ls-tree","-r",f"origin/mcf-data-{a}","polls/"],capture_output=True,text=True).stdout.splitlines()
    objs=sorted([(l.split("\t")[1],l.split()[2]) for l in ls]); objs=[(p,o) for p,o in objs if p.split("/")[1] in SD]
    byday={}
    for p,o in objs:
        byday.setdefault(p.split("/")[1],[]).extend(gzip.decompress(subprocess.run(G+["cat-file","-p",o],capture_output=True).stdout).decode().splitlines())
    for day,lines in byday.items():
        S=SD[day]; recs={}
        for line in lines:
            try:j=json.loads(line)
            except: continue
            if j.get("stale") or not j.get("lm"): continue
            recs[j["t"]]=j
        seq={s:[] for s in S}
        for t in sorted(recs):
            j=recs[t];lm=hm(j["lm"]);exp=int(j.get("exp") or 0)
            Lof={s:hm(k) for k,ss in (j.get("late") or {}).items() for s in ss if s in S}
            kof={s:int(k) for k,ss in (j.get("miss") or {}).items() for s in ss if s in S}
            none=set(j.get("none") or [])
            for s in S:
                if s in none: continue
                L=Lof.get(s,lm);nb=exp-kof.get(s,0)
                if nb>0: seq[s].append((L,nb))
        for s,q in seq.items():
            if not q: continue
            Ls=np.array([x[0] for x in q]);Ns=np.array([x[1] for x in q]);setL=set(Ls.tolist())
            for b in BARS:
                if b in setL: k="HIT"
                else:
                    be=np.flatnonzero(Ls<b);af=np.flatnonzero(Ls>b)
                    if not len(be) or not len(af): k="UNK"
                    else:
                        dn,dm=Ns[af[0]]-Ns[be[-1]],Ls[af[0]]-Ls[be[-1]]
                        k="NOBAR" if dn<=0 else "LOSTP" if dn==dm else "ABSENT" if dn==1 else "AMBIG"
                tot[k]=tot.get(k,0)+1
    print(a,flush=True)
n=sum(tot.values());print({k:round(v/n,4) for k,v in tot.items()},n)
