# Independent re-extraction of poll lm per account-day (full JSON parse). Read-only git objects. Educational only.
import subprocess, gzip, json, pandas as pd
G=["git","-C","/home/user/MCF"]
ACC={"primary":"mcf-data",**{k:f"mcf-data-{k}" for k in ["testing","testing2","explore1","livelab","testingd","testinge","testingf","gen","graveyard"]}}
rows=[]
for a,br in ACC.items():
    ls=subprocess.run(G+["ls-tree","-r",f"origin/{br}","polls/"],capture_output=True,text=True).stdout.splitlines()
    objs=[(l.split()[2],l.split("\t")[1]) for l in ls]
    objs=[(o,p) for o,p in objs if "2026-10-06"<=p.split("/")[1]<="2026-12-21"]
    p=subprocess.Popen(G+["cat-file","--batch"],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    p.stdin.write(("\n".join(o for o,_ in objs)+"\n").encode());p.stdin.close()
    bad=0
    for o,path in objs:
        h=p.stdout.readline().split();n=int(h[2]);raw=p.stdout.read(n);p.stdout.read(1)
        try: txt=gzip.decompress(raw).decode()
        except Exception: bad+=1;continue
        for line in txt.splitlines():
            try:j=json.loads(line)
            except Exception: continue
            if "t" not in j: continue
            rows.append((a,path.split("/")[1],j["t"],j.get("lm",""),j.get("stale")))
    p.wait();print(a,len(objs),bad,len(rows),flush=True)
df=pd.DataFrame(rows,columns=["account","day","t","lm","stale"]).drop_duplicates(["account","day","t"])
df.to_csv("vpolls.csv.gz",index=False);print(len(df))
