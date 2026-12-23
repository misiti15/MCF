import subprocess, gzip, json, sys
import pandas as pd
B = {"primary":"mcf-data","testing":"mcf-data-testing","testing2":"mcf-data-testing2","explore1":"mcf-data-explore1","livelab":"mcf-data-livelab","testingd":"mcf-data-testingd","testinge":"mcf-data-testinge","testingf":"mcf-data-testingf","gen":"mcf-data-gen","graveyard":"mcf-data-graveyard"}
days = ["2026-11-10","2026-11-13","2026-11-18","2026-11-24","2026-12-03","2026-12-10","2026-12-17","2026-12-21"]
G = ["git","-C","/home/user/MCF"]
rows = []
for a, b in B.items():
    for d in days:
        ls = subprocess.run(G+["ls-tree","--name-only",f"origin/{b}",f"polls/{d}/"],capture_output=True,text=True).stdout.split()
        for f in ls:
            raw = subprocess.run(G+["show",f"origin/{b}:{f}"],capture_output=True).stdout
            try: txt = gzip.decompress(raw).decode()
            except Exception: continue
            for line in txt.splitlines():
                try: j = json.loads(line)
                except Exception: continue
                rows.append(dict(account=a, day=d, t=j.get("t"), fetch_ms=j.get("ms"), n=j.get("n")))
df = pd.DataFrame(rows).dropna(subset=["t"])
df["ts"] = pd.to_datetime(df.day+" "+df.t); df = df.sort_values(["account","day","ts"])
df["gap"] = df.groupby(["account","day"]).ts.diff().dt.total_seconds()
df = df[(df.t>="09:55:00")&(df.t<="15:45:00")]
df.to_csv(sys.argv[1]+"/s3_polls.csv", index=False)
s = df.groupby(["account","day"]).agg(polls=("gap","size"), gap_med=("gap","median"), gap_p90=("gap",lambda x:x.quantile(.9)), gt75=("gap",lambda x:(x>75).mean()), fetch_med=("fetch_ms","median"), n=("n","median")).round(2)
print(s.to_string())
