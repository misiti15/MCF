import subprocess,json,sys
import datetime as dt
out=sys.argv[1]; rows={}
d=dt.date(2026,11,1)
while d<=dt.date(2026,12,24):
    n=0;tot=None
    for p in range(1,11):
        r=subprocess.run(["gh","api",f"repos/misiti15/MCF/actions/runs?per_page=100&page={p}&created={d}"],capture_output=True,text=True)
        j=json.loads(r.stdout); tot=j["total_count"]
        for x in j["workflow_runs"]:
            n+=1; rows[x["id"]]={k:x[k] for k in("id","name","path","event","status","conclusion","created_at","run_started_at","updated_at","run_attempt","run_number","head_branch","head_sha","display_title")}|{"actor":x["actor"]["login"],"trig":x["triggering_actor"]["login"]}
        if n>=tot or not j["workflow_runs"]:break
    print(d,tot,n,flush=True); d+=dt.timedelta(1)
json.dump(sorted(rows.values(),key=lambda r:r["created_at"]),open(out,"w"),indent=0)
