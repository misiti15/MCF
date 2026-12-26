import json,gzip,csv
S="/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad/"
a=S+"verify_score/rerun_testing2_2026-12-11/"; b=S+"score/out/testing2_2026-12-11/"; u=S+"rig/base/testing2_2026-12-11/"
rd=lambda p:[tuple(v for k,v in r.items() if k!="broker_order_id") for r in csv.DictReader(gzip.open(p,"rt"))]
for n,z in(("scorer's patched run",b),("unpatched",u)):
    print(n,{f:rd(a+f+".csv.gz")==rd(z+f+".csv.gz") for f in("signals","trades","whatif","generated")},gzip.open(a+"calls.jsonl.gz").read()==gzip.open(z+"calls.jsonl.gz").read())
print("closing file bytes equal",open(a+"sil/2026-12-11.json.gz","rb").read()==open(b+"sil/2026-12-11.json.gz","rb").read())
