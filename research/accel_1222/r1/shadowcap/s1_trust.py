import sys, sqlite3, json
sys.path.insert(0, sys.argv[1] + "/lib")
import pandas as pd
from mcf.research import shadow_calib as SC
P = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/prim"
J = {"primary": "journal.db"} | {k: f"mcf-data-{k}.db" for k in
     ["testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]}
rows = []
for a, f in J.items():
    con = sqlite3.connect(f"file:{P}/{f}?mode=ro", uri=True)
    r = SC.journal_rows(con, a); con.close()
    rows += r; print(a, len(r), file=sys.stderr)
df = pd.DataFrame(rows)
df = df[(df.day >= "2026-11-17") & (df.day <= "2026-12-21")]
df.to_csv(sys.argv[1] + "/s1_calibration.csv", index=False)
