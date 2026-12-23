import sys, sqlite3, json
V=sys.argv[1]; sys.path.insert(0, V+"/_code")
import pandas as pd, numpy as np
from mcf.research import shadow_calib as SC, effective as E
P="/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/prim"
J={"primary":"journal.db"}|{k:f"mcf-data-{k}.db" for k in ["testing","testing2","explore1","livelab","testingd","testinge","testingf","gen","graveyard"]}
rows=[]
for a,f in J.items():
    con=sqlite3.connect(f"file:{P}/{f}?mode=ro",uri=True); rows+=SC.journal_rows(con,a); con.close()
df=pd.DataFrame(rows); df.to_csv(V+"/v1_rows.csv",index=False)
print(df.day.min(), df.day.max(), df.day.nunique(), len(df))
