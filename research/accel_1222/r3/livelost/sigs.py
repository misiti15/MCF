# Live (run 1) and shadow of_live (run 3) signal rows with decision minute, all accounts, read-only. Educational only.
import sqlite3, json, pandas as pd
S = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad"
P = S + "/prim"; OUT = S + "/accel/r3/livelost/"
J = {"primary": "journal.db", **{k: f"mcf-data-{k}.db" for k in ["testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]}}
def minute(info, ts):
    bt = str(info.get("bar_time") or "")
    if len(bt) == 4 and bt.isdigit(): return int(bt[:2]) * 60 + int(bt[2:]), 1
    t = pd.Timestamp(ts); t = t.tz_convert("America/New_York") if t.tzinfo else t
    return t.hour * 60 + t.minute - 1, 0
out = []
for a, f in J.items():
    c = sqlite3.connect(f"file:{P}/{f}?mode=ro", uri=True)
    x = pd.read_sql("select run_id,day,ts,symbol,strategy,side,status,reason,entry_type,info from signals "
                    "where run_id in (1,2,3) and day>='2026-10-06' and day<='2026-12-21'", c)
    inf = [json.loads(i or "{}") for i in x["info"]]
    mm = [minute(i, t) for i, t in zip(inf, x.ts)]
    x["min"] = [m[0] for m in mm]; x["has_bt"] = [m[1] for m in mm]
    x["mode"] = [i.get("mode", "") for i in inf]
    pt = pd.to_datetime(x.ts.str[:19], utc=True, errors="coerce")
    x["poll_et"] = pt.dt.tz_convert("America/New_York").dt.strftime("%H:%M:%S")
    x["account"] = a
    out.append(x.drop(columns="info")); print(a, len(x), flush=True)
pd.concat(out).to_csv(OUT + "sigs.csv.gz", index=False)
