import sys,glob,json,pandas as pd,sqlite3
S=sys.argv[1]; pd.set_option('display.width',250,'display.max_columns',40)
def fr(d,s,a,b,c):
    F=pd.read_parquet(glob.glob(f"{S}/eng/cache/cap/{d}_*/{d}.parquet")[0],filters=[("symbol","==",s)]); print(d,s); print(F[F.tod.between(a,b)][["tod","close"]+c].to_string())
fr("2026-12-23","RRC",1220,1235,["rsi5","heat","buyPressure","gap","volume","rsi"])
fr("2026-12-23","CDNA",1125,1140,["vwapReclaim","vwapDistPct","gap","fromOpen","atr_d"])
F=pd.read_parquet(glob.glob(f"{S}/eng/cache/cap/2026-12-02_*/2026-12-02.parquet")[0],filters=[("symbol","==","DRAM")]); print([c for c in F if 'macd' in c.lower() or 'flow' in c.lower()])
fr("2026-12-02","DRAM",1245,1305,["macdPct","flow3","flow9prev","sma20_dist_pct"])
fr("2026-12-02","SKHY",1130,1135,["gap"])
for d,a,n in (("2026-12-23","primary","RW5-heat30-flowsell-rsi5pop-gapdn-short-FD"),("2026-12-23","gen","GEN-261204-02-VWAPxUp-FromPCATRlem0p96-LAM-BRopgt0p5-holdtr-long"),("2026-12-02","testingd","GEN-261027-10-FlowShiftlem1p2-MACDhge0p079-SMA20dge0p59-LUNCH-BRopgt0p65-holdtr-long")):
    c=json.load(open(f"{S}/eng/roots/cap/{d}/setups/{a}.json"))["strategies"][n]; print(c)
for d in ("2026-12-02","2026-12-15"): print(d,open(f"{S}/eng/roots/cap/{d}/borrow/info.json").read()); import subprocess; print(subprocess.run(["grep","-E","^(SKHY|JMKE|VOOG),|^symbol",f"{S}/eng/roots/cap/{d}/borrow/snapshot.csv"],capture_output=True,text=True).stdout)
# 14:55 PYPL / burst / XYL facts
def j(d,a,q): 
    c=sqlite3.connect(f"{S}/eng/roots/cap/{d}/journal/{a}.db"); print(pd.read_sql(q,c).to_string())
j("2026-12-02","primary","select ts,symbol,status,reason from signals where run_id=1 and strategy='CWT05-flush-m05-v5-long'"); j("2026-12-02","primary","select symbol,entry_time,entry,stop,target,exit_time,exit,exit_reason,r_multiple from trades where run_id=1 and strategy='CWT05-flush-m05-v5-long'")
for a,d,n in (("primary","2026-12-02","CWT05-flush-m05-v5-long"),): print(pd.read_csv(f"{S}/eng/runs/test_LEAKSIP/{a}/{d}/{n}.trades.csv.gz")[["symbol","entry_time","entry","stop","target","exit_time","exit","exit_reason","r_multiple"]].to_string())
j("2026-12-15","gen","select symbol,signal_time,entry_time,entry,exit_time,exit_reason from trades where run_id=1 and symbol='XYL'")
j("2026-12-02","testing","select ts,symbol,strategy,status,reason from signals where run_id=1 and symbol='SOXX'"); 
j("2026-12-15","testing2","select ts,status,reason,count(*) n from signals where run_id=1 and strategy='GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short' and (status='submitted' or reason='burst brake') group by ts,status,reason")
E=pd.read_csv(glob.glob(f"{S}/eng/runs/test_LEAKSIP/testing2/2026-12-15/GEN-261020-10*signals*")[0]); print(E[(E.status=='submitted')|(E.reason=='burst brake')].groupby(['ts','reason']).size())
