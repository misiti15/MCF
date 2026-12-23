import sys, sqlite3, re
sys.path.insert(0, sys.argv[1] + "/lib")
import pandas as pd
from mcf.research import shadow_calib as SC
P = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/prim"
J = {"primary": "journal.db"} | {k: f"mcf-data-{k}.db" for k in
     ["testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]}
def bucket(r):
    r = str(r).lower()
    for k in ["daily loss","burst","spread","cost","shortable","borrow","halt","twin","already in","max positions","lot cap","opposite","liquidity","participation","quote","stop distance","no_entry","shock"]:
        if k in r: return k
    return r[:40]
out=[]
for a,f in J.items():
    con = sqlite3.connect(f"file:{P}/{f}?mode=ro", uri=True)
    ls = pd.read_sql("select day,ts,symbol,strategy,side,status,reason,info,broker_order_id from signals where run_id=1 and day>='2026-11-17' and day<='2026-12-21'", con)
    ss = pd.read_sql("select day,ts,symbol,strategy,side,status,reason,info,broker_order_id from signals where run_id=3 and status='shadow_entered' and day<='2026-12-21'", con)
    st = pd.read_sql("select * from trades where run_id=3 and exit_time is not null", con)
    con.close()
    lr = SC._lot_r(st)
    for df in (ls, ss):
        df["xi"] = [SC._info(x) for x in df["info"]]
        df["min"] = [SC._minute(i, t) for i, t in zip(df.xi, df.ts)]
    ss = ss[[i.get("mode","of_live")=="of_live" for i in ss.xi]]
    sub = ls[ls.status.isin(["submitted","dry_run"])]
    key = lambda d: d.day.astype(str)+"|"+d.strategy+"|"+d.symbol+"|"+d.side.astype(str)
    ls["k"]=key(ls); ss["k"]=key(ss)
    lg = {k: g for k, g in ls.groupby("k")}
    for r in ss.itertuples():
        g = lg.get(r.k)
        st_ = "none"; why=""
        if g is not None:
            g2 = g[(g["min"]-r.min).abs()<=1]
            if len(g2):
                if g2.status.isin(["submitted","dry_run"]).any(): st_="matched"
                else: st_ = g2.status.iloc[0]; why = bucket(g2.reason.iloc[0])
        out.append(dict(account=a, day=r.day, setup=r.strategy, live=st_, why=why, r=lr.get(str(r.broker_order_id))))
d = pd.DataFrame(out); d.to_csv(sys.argv[1]+"/s1_extras_rows.csv", index=False)
d["arena"] = d.day >= "2026-12-02"
print(d.groupby(["arena","live","why"]).r.agg(["size","mean","sum"]).sort_values("size",ascending=False).head(30).round(3))
