import subprocess,json,sys
from concurrent.futures import ThreadPoolExecutor as T
S=sys.argv[1]
r=[x for x in json.load(open(S+"/raw/runs.json")) if x["created_at"]>="2026-12-01" and x["name"] not in("pages build and deployment","setup-freeze")]
def f(x):
    for _ in range(3):
        o=subprocess.run(["gh","api",f"repos/misiti15/MCF/actions/runs/{x['id']}/jobs?per_page=100&filter=all"],capture_output=True,text=True)
        if o.returncode==0: break
    else: return {"run_id":x["id"],"error":o.stderr[:200]}
    return {"run_id":x["id"],"jobs":[{"id":j["id"],"name":j["name"],"status":j["status"],"conclusion":j["conclusion"],"created_at":j["created_at"],"started_at":j["started_at"],"completed_at":j["completed_at"],"attempt":j["run_attempt"],"steps":[[s["name"],s["conclusion"],s["started_at"],s["completed_at"]] for s in j["steps"]]} for j in json.loads(o.stdout)["jobs"]]}
with T(16) as p: out=list(p.map(f,r))
json.dump(out,open(S+"/raw/jobs.json","w")); print(len(out),sum("error" in o for o in out))
