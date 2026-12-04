# BDI 1204: L23 forward tally (blocked = shorts with (entry - today open)/ATR14 >= 1.0; daily SIP bars). Inputs in the scratch dir. Educational only.
import numpy as np, pandas as pd
O="/tmp/claude-0/s/804116598332/scratchpad/b1204/"; D="2026-12-04"; TZ="America/New_York"
T=pd.read_parquet(O+f"T_{D}.parquet")
d=pd.read_parquet(O+"daily.parquet").reset_index(); d["ts"]=pd.to_datetime(d.timestamp,utc=True).dt.tz_convert(TZ); d["day"]=d.ts.dt.date.astype(str)
d=d.sort_values(["symbol","ts"]); d["pc"]=d.groupby("symbol").close.shift(1); d["tr"]=np.maximum(d.high,d.pc)-np.minimum(d.low,d.pc)
atr=d[d.day<D].groupby("symbol").tr.apply(lambda s:s.tail(14).mean())
op=d[d.day==D].set_index("symbol").open
S=T[T.side==-1].copy(); S["x"]=(S.entry-S.symbol.map(op))/S.symbol.map(atr); S=S[S.x.notna()]
for lab,X in (("9 non-GY",S[S.acct!="graveyard"]),("Graveyard",S[S.acct=="graveyard"])):
    b=X[X.x>=1.0]; r=X[X.x<1.0]
    print(f"{lab}: shorts {len(X)}, blocked {len(b)} sumR {b.R.sum():+.2f} avg {b.R.mean():+.3f} | rest avg {r.R.mean():+.3f}")
    if len(b):
        g=b.groupby("strategy").R.agg(["count","sum"]).sort_values("sum"); print(g.round(2).to_string()); print(b[["acct","symbol","x","R"]].round(2).to_string())
q=T[T.symbol=="QNT"]; print(q[["acct","strategy","side","et","R","exit_reason"]].to_string())
mp=T[T.symbol=="MP"]; print(mp[["acct","strategy","side","et","R"]].to_string())
