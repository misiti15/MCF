"""Which setups were enabled in which account each faithful session (frozen setups/<day>.json, read-only git show).
Educational only - not financial advice."""
import json, subprocess, os
from pathlib import Path
import pandas as pd
W = Path(__file__).resolve().parent
ACC = ["primary","testing","testing2","gen","graveyard","livelab","explore1","testingd","testinge","testingf"]
BR = {"primary":"origin/mcf-data"}
days = sorted(p.name.split(".")[0] for p in (W.parent.parent.parent/"rstore/priors").glob("*.live.pkl.gz"))
rows = []
for a in ACC:
    br = BR.get(a, f"origin/mcf-data-{a}")
    for d in days:
        r = subprocess.run(["git","--git-dir=/home/user/MCF/.git","show",f"{br}:setups/{d}.json"],capture_output=True,text=True)
        if r.returncode: rows.append(dict(account=a,day=d,setup=None,module=None)); continue
        s = json.loads(r.stdout).get("strategies",{})
        for k,v in s.items():
            if (v or {}).get("enabled"):
                rows.append(dict(account=a,day=d,setup=k,module=(v or {}).get("module")))
df = pd.DataFrame(rows); df.to_parquet(W/"enabled_map.parquet")
print(df.groupby("account").day.nunique(), len(df))
