import sys,json,sqlite3,pandas as pd,yaml
S=sys.argv[1]; pd.set_option('display.width',250,'display.max_columns',30,'display.max_colwidth',110,'display.max_rows',500)
T=pd.read_csv(f"{S}/rb/research/explorer/2026-12-23-A-input-capsule/t5_residual/lots_by_cause.csv")
X=T[(T.arm=="LEAKSIP")&T.cause.str.contains("no signal|timing|other|borrow|burst")]
for (n,a,d),g in X.groupby(["setup","account","date"]):
    print("\n=====",n,a,d,g.status.iloc[0],g.cause.value_counts().to_dict(),list(g.symbol),g.poll_utc.iloc[0])
    j=pd.read_sql("select ts,symbol,status,reason,ref_price,stop,info from signals where run_id=1 and strategy=? order by ts",sqlite3.connect(f"{S}/eng/roots/cap/{d}/journal/{a}.db"),params=(n,))
    j['info']=j['info'].astype(str).str.extract(r'"layers": "([^"]*)"')[0]+j['info'].astype(str).str.extract(r'("bar_time": "[^"]*")')[0]
    try: e=pd.read_csv(f"{S}/eng/runs/test_LEAKSIP/{a}/{d}/{n}.signals.csv.gz")[['ts','symbol','status','reason','ref_price','stop']]
    except pd.errors.EmptyDataError: e=pd.DataFrame(columns=['ts','symbol'])
    if "burst" in g.cause.iloc[0] or len(j)>25:
        k=lambda x:x.assign(m=x.ts.str[11:16],w=x.reason.str.replace(r'[\d.]+','#',regex=True)).groupby(['m','w']).size()
        print("LIVE",k(j).to_dict()); print("ENG",k(e).to_dict()); j=j[j.symbol.isin(g.symbol)]; e=e[e.symbol.isin(g.symbol)]
    print(j.drop(columns='info').to_string()); print(e.to_string()); print("layers:",j['info'].iloc[0] if len(j) else None)
    s=json.load(open(f"{S}/eng/runs/test_LEAKSIP/{a}/{d}/{n}.stats.json")); print({k:s[k] for k in ('prefilter','symbols_run','universe')})
