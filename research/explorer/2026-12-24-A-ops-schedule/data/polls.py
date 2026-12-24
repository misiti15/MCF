import subprocess,json,sys,gzip,io,re
from concurrent.futures import ThreadPoolExecutor as T
S=sys.argv[1]
B={"H":"mcf-data","G":"mcf-data-testing","A":"mcf-data-testing2","B":"mcf-data-explore1","C":"mcf-data-livelab","D":"mcf-data-testingd","E":"mcf-data-testinge","F":"mcf-data-testingf","GEN":"mcf-data-gen","GY":"mcf-data-graveyard"}
def api(p,raw=False):
    for _ in range(4):
        r=subprocess.run(["gh","api",p]+(["-H","Accept: application/vnd.github.raw"] if raw else []),capture_output=True)
        if r.returncode==0: return r.stdout if raw else json.loads(r.stdout)
    raise RuntimeError(p+r.stderr.decode()[:200])
days=sys.argv[2].split(",")
fs=[]
for a,b in B.items():
    for d in api(f"repos/misiti15/MCF/git/trees/{b}:polls")["tree"]:
        if d["path"] in days: fs+=[(a,d["path"],x["path"],x["sha"]) for x in api(f"repos/misiti15/MCF/git/trees/{d['sha']}")["tree"]]
print(len(fs),flush=True)
def g(f):
    t=gzip.decompress(api(f"repos/misiti15/MCF/git/blobs/{f[3]}",True)).decode()
    return [f[0],f[1],f[2],[l[:160] for l in t.splitlines()]]
with T(10) as p: out=list(p.map(g,fs))
json.dump(out,open(f"{S}/raw/polls_{days[0]}.json","w"))
