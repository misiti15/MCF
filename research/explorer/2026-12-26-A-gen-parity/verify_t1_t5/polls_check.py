"""Educational only — not financial advice. A13 verifier: Live poll logs, streaming."""
import gzip,glob,json,os
import pandas as pd
S="/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad"
A=["gen","primary","testing","testing2","explore1","livelab","testingd","testinge","testingf"]
R=[]
for a in A:
    for d in sorted(os.listdir(f"{S}/polls/{a}/polls")):
        if d<"2026-12-02": continue
        for f in sorted(glob.glob(f"{S}/polls/{a}/polls/{d}/*.jsonl.gz")):
            for ln in gzip.open(f,"rt"):
                q=json.loads(ln); R.append((a,d,q["t"],q["n"],q["ms"],q["lm"],bool(q["stale"]),q["got"],q["none_n"]))
p=pd.DataFrame(R,columns="a d t n ms lm stale got none".split()); p.to_csv("polls_min.csv.gz",index=False)
