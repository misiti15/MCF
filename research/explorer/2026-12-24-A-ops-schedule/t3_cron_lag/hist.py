import subprocess,re,json
def g(*a): return subprocess.run(["git","-C","m.git",*a],capture_output=True,text=True).stdout
br=g("symbolic-ref","--short","HEAD").strip()
out={}
files=g("ls-tree","--name-only",br,".github/workflows/").split()
for f in files:
    L=g("log","--first-parent","--format=%H %ct",br,"--",f).split("\n"); prev=None;h=[]
    for l in [x for x in L if x][::-1]:
        s,t=l.split(); t=int(t)
        c=re.findall(r'^\s*-\s*cron:\s*["\']([^"\']+)["\']',g("show",f"{s}:{f}"),re.M)
        if c!=prev and (c or prev): h.append({"sha":s[:9],"from_utc":t,"cron":c})
        prev=c
    if h: out[f.split("/")[-1][:-4]]=h
json.dump(out,open("cron_history.json","w"),indent=1)
import datetime as d
for k,v in out.items():
    print(k,[(x["sha"],d.datetime.utcfromtimestamp(x["from_utc"]).isoformat(),x["cron"]) for x in v])
