import subprocess, json, sys
import pandas as pd
B = {"primary":"mcf-data","testing":"mcf-data-testing","testing2":"mcf-data-testing2","explore1":"mcf-data-explore1","livelab":"mcf-data-livelab","testingd":"mcf-data-testingd","testinge":"mcf-data-testinge","testingf":"mcf-data-testingf","gen":"mcf-data-gen","graveyard":"mcf-data-graveyard"}
import os; os.environ["GIT_NO_LAZY_FETCH"]="1"
G = ["git","-C","/home/user/MCF"]
rows=[]
for a,b in B.items():
    print(a, flush=True); cs = subprocess.run(G+["log","--format=%H %cI",f"origin/{b}","--","status.json"],capture_output=True,text=True).stdout.split("\n")
    for c in cs[::3]:
        if not c: continue
        h, t = c.split()
        try: d = json.loads(subprocess.run(G+["show",f"{h}:status.json"],capture_output=True,text=True,timeout=20).stdout)
        except Exception: continue
        he = d.get("health") or {}; s = he.get("shadow") or {}
        rows.append(dict(account=a, commit_t=t, session=d.get("session_date"), asof=d.get("asof_et"), polls=he.get("polls"), last_poll_s=he.get("last_poll_s"),
                         sh_ms=s.get("avg_ms"), live_ms=s.get("live_avg_ms"), share=s.get("share_of_poll"), only=s.get("only_setups"),
                         every=s.get("only_every_n_polls"), deferred=s.get("extras_deferred"), cut=s.get("extras_cut"), entered=s.get("entered"),
                         quote_calls=s.get("quote_calls"), sh_polls=s.get("polls"), n_setups=len((d.get("rules") or {}).get("setups") or []) if isinstance((d.get("rules") or {}).get("setups"),list) else None))
df = pd.DataFrame(rows); df.to_csv(sys.argv[1]+"/s3_health.csv", index=False)
x = df[df.sh_ms.notna()]
x = x.sort_values("commit_t").groupby(["account","session"]).tail(1)   # last snapshot per session
print(x[["account","session","asof","polls","sh_ms","live_ms","share","only","every","deferred","cut","entered","quote_calls"]].to_string())
