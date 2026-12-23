import subprocess, json, pandas as pd
G=["git","-C","/home/user/MCF"]
ACC={"primary":"mcf-data",**{k:f"mcf-data-{k}" for k in ["testing","testing2","explore1","livelab","testingd","testinge","testingf","gen","graveyard"]}}
rows=[]
for a,br in ACC.items():
    ls=subprocess.run(G+["ls-tree",f"origin/{br}","setups/"],capture_output=True,text=True).stdout.splitlines()
    for l in ls:
        o,p=l.split()[2],l.split("\t")[1]
        if not p.endswith(".json") or not("2026-10-06"<=p[7:17]<="2026-12-21"): continue
        j=json.loads(subprocess.run(G+["cat-file","-p",o],capture_output=True).stdout)
        for s,v in (j.get("strategies") or {}).items():
            if isinstance(v,dict):
                w=v.get("window") or [None,None]
                rows.append((a,p[7:17],s,v.get("type"),w[0],w[1],bool(v.get("refire"))))
pd.DataFrame(rows,columns=["account","day","setup","type","lo","hi","refire"]).to_csv("vsnaps.csv.gz",index=False);print(len(rows))
