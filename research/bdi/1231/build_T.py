# 1231: copy of research/bdi/1230 (date + inputs only) unless noted.
# 1230: copy of research/bdi/1223 (date + inputs only) unless noted.
# 1223: copy of research/bdi/1222 (date + inputs only) unless noted.
# 1222: copy of research/bdi/1221 (date + inputs only) unless noted.
# 1221: copy of research/bdi/1218 (date + inputs only).
# 1218: copy of research/bdi/1217 (date + inputs only).
# 1217: copy of research/bdi/1216 (date + inputs only).
# 1217: copy of research/bdi/1215 (date + inputs only).
"""BDI 1218 input: run-1 trades of all 10 journals -> <scratch>/T_<day>.parquet (R = pnl_adj / $ risk). Usage: python build_T.py <scratch> <day>. Educational only."""
import sqlite3, sys, pandas as pd
S=sys.argv[1]; D=sys.argv[2]; TZ="America/New_York"
K={"p":"primary","od":"testing","ta":"testing2","tb":"explore1","tc":"livelab","td":"testingd","te":"testinge","tf":"testingf","gen":"gen","gy":"graveyard"}
fr=[]
for a,k in K.items():
    x=pd.read_sql("select * from trades where date=? and run_id=1",sqlite3.connect(f"{S}/{a}/journal.db"),params=(D,)); x["acct"]=k; x["dir"]=a; fr.append(x)
T=pd.concat(fr,ignore_index=True)
print(T.columns.tolist())
T["side"]=T.side.map(lambda s: 1 if str(s).lower() in ("long","buy","1") else -1) if T.side.dtype==object else T.side
T["et"]=pd.to_datetime(T.entry_time,utc=True,format="mixed").dt.tz_convert(TZ); T["xt"]=pd.to_datetime(T.exit_time,utc=True,format="mixed").dt.tz_convert(TZ)
T["R"]=T.pnl_adj/((T.entry-T.stop).abs()*T.shares)
T.to_parquet(f"{S}/T_{D}.parquet")
print(T.groupby("acct").R.agg(["count","sum"]).round(2)); print(T.side.value_counts()); print(T.groupby("side").R.sum())
