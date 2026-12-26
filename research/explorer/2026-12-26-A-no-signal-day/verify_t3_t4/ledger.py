"""Verifier: shadow 'evaluated' rows and enabled flags for the 96 silent coded days; IDX polls in the entry window. Educational only."""
from gates import *; from pop import d as P; import glob, sqlite3
C = P[P.type != "lab"]; print(C.groupby("setup").agg(n=("date", "size"), silent=("nosig", "sum")))
print("enabled all", all(b.get("enabled") for b in C.b), "archived/benched", sum(bool(b.get("archived") or b.get("benched")) for b in C.b))
for f in glob.glob(str(S / "t4/journal_*.db")):
    c = sqlite3.connect(f"file:{f}?mode=ro", uri=True); t = [r[0] for r in c.execute("select name from sqlite_master where type='table'")]; print(f[-20:], t)
    for x in t:
        k = [r[1] for r in c.execute(f"pragma table_info({x})")]
        if "strategy" in k and "status" in k: ts = "ts" if "ts" in k else k[1]; print(x, k, c.execute(f"select strategy, status, count(distinct substr({ts},1,10)) from {x} where (strategy like 'IDX%' or strategy like 'BEG%' or strategy like 'orb20%') and {ts} >= '2026-12-02' group by 1,2").fetchall()[:20])
