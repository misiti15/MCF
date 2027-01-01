# 1231: copy of research/bdi/1230 (date + inputs only) unless noted.
# 1230: copy of research/bdi/1223 (date + inputs only) unless noted.
# 1230: optional argv[2] = date for the 12-28 / 12-29 back-fill (owner research pause: BDI did not run); inputs min1_<dd>.parquet / earn_<dd>.json / T_<day>.parquet, output mh_top_<dd>.csv. Method unchanged.
# 1223: copy of research/bdi/1222 (date + inputs only) unless noted.
# 1222: copy of research/bdi/1221 (date + inputs only) unless noted.
# 1221: copy of research/bdi/1218 (date + inputs only).
# 1218: copy of research/bdi/1217 (date + inputs only).
# 1217: copy of research/bdi/1216 (date + inputs only).
# BDI 1218 (copy of 1207, date + inputs only) Move Hunt lite-1m (inputs in a scratch dir: T_<day>.parquet, min1/daily parquet, live universe + earnings from mcf-data). Writes mh_top.csv in scratch.
"""Move Hunt lite-1m 2026-12-30 (BDI 0a). 1-min SIP bars, decision = every 5-min close 09:35..15:00, extreme within 90 min
capped 15:55, daily ATR14 (prior 14 sessions), liquid = live universe ADV >= $95M, top 25 per side; caught = trade on the
symbol in the move's direction (any of 10 accounts, run 1) with entry in [decision-30m, extreme]. Educational only."""
import os, json, sqlite3, numpy as np, pandas as pd
import sys; O=sys.argv[1].rstrip("/")+"/"; D=(sys.argv[2] if len(sys.argv)>2 else "2026-12-31"); BF=len(sys.argv)>2; TZ="America/New_York"
T=pd.read_parquet(O+f"T_{D}.parquet")
NAMES={"primary":"H","testing":"G","testing2":"A","explore1":"B","livelab":"C","testingd":"D","testinge":"E","testingf":"F","gen":"Gen","graveyard":"GY"}
u=pd.read_csv(O+"universe.csv"); liq=set(u.loc[(u.adv>=95e6),"symbol"])
EB=set(json.load(open(O+("earn_"+D[-2:]+".json" if BF else "earn.json")))["symbols"])
d=pd.read_parquet(O+"daily.parquet").reset_index(); d["ts"]=pd.to_datetime(d.timestamp,utc=True).dt.tz_convert(TZ); d["day"]=d.ts.dt.date.astype(str)
d=d.sort_values(["symbol","ts"]); d["pc"]=d.groupby("symbol").close.shift(1)
d["tr"]=np.maximum(d.high,d.pc)-np.minimum(d.low,d.pc)
prior=d[d.day<D]; atr=prior.groupby("symbol").tr.apply(lambda s:s.tail(14).mean()); pcl=prior.groupby("symbol").close.last()
m=pd.read_parquet(O+("min1_"+D[-2:]+".parquet" if BF else "min1.parquet")).reset_index(); m["ts"]=pd.to_datetime(m.timestamp,utc=True).dt.tz_convert(TZ)
m=m[(m.ts.dt.hour*100+m.ts.dt.minute>=930)&(m.ts.dt.hour*100+m.ts.dt.minute<1556)]
m["mi"]=(m.ts.dt.hour-9)*60+m.ts.dt.minute-30
rows=[]
for s,g in m.groupby("symbol"):
    if s not in liq or s not in atr or not np.isfinite(atr[s]) or atr[s]<=0: continue
    g=g.set_index("mi").sort_index(); full=g.reindex(range(0,386))
    hi=full.high.to_numpy(); lo=full.low.to_numpy(); cl=full.close.ffill().to_numpy(); op=g.open.iloc[0]
    pv=(full.close*full.volume).fillna(0).cumsum().to_numpy(); vv=full.volume.fillna(0).cumsum().to_numpy()
    for m0 in range(5,331,5):      # decision bar close at minute m0 (09:35..15:00)
        c=cl[m0-1]; w=slice(m0,min(m0+90,386))
        if not np.isfinite(c) or np.isnan(hi[w]).all(): continue
        ih=np.nanargmax(hi[w]); il=np.nanargmin(lo[w])
        rows.append((s,m0,c,(hi[w][ih]-c)/atr[s],m0+ih,(c-lo[w][il])/atr[s],m0+il,(c/op-1)*100,(op/pcl.get(s,np.nan)-1)*100,(c/(pv[m0-1]/max(vv[m0-1],1))-1)*100))
R=pd.DataFrame(rows,columns=["symbol","m0","close","up_atr","up_t","dn_atr","dn_t","fromOpen","gap","vwapDistPct"])
R["blackout"]=R.symbol.isin(EB); R["atr_pct_d"]=R.symbol.map(atr)/R.close*100
R.to_parquet(O+"mh_rows"+(D[-2:] if BF else "")+".parquet")
hm=lambda mi:f"{9+(mi+30)//60:02d}:{(mi+30)%60:02d}"
T["mi"]=(T.et.dt.hour-9)*60+T.et.dt.minute-30
W=pd.read_sql if False else None
out=[]
for side,col,tc,sg in (("long","up_atr","up_t",1),("short","dn_atr","dn_t",-1)):
    best=R.loc[R.groupby("symbol")[col].idxmax()].sort_values(col,ascending=False).head(25)
    for k,(_,r) in enumerate(best.iterrows(),1):
        tt=T[T.symbol==r.symbol]; rt=tt[tt.side==sg]; wt=tt[tt.side==-sg]
        inw=rt[(rt.mi>=r.m0-30)&(rt.mi<=r[tc])]
        wr=wt[(wt.mi>=r.m0-30)&(wt.mi<=r[tc])]
        if len(inw): why="caught"
        elif r.blackout: why="blackout"
        elif len(rt): why="traded outside the move"
        elif len(wt): why="wrong side only"
        else: why="no setup signalled"
        out.append(dict(date=D,side=side,rank=k,symbol=r.symbol,decision=hm(int(r.m0)),extreme=hm(int(r[tc])),move_atr=round(r[col],2),
            move_pct=round(r[col]*r.atr_pct_d,2),blackout=int(r.blackout),caught_by="|".join(sorted({NAMES[a] for a in inw.acct})),
            n_right=len(inw),r_captured=round(inw.R.sum(),2),n_wrong=len(wr),r_wrong=round(wr.R.sum(),2),miss_reason=why,
            any_trade_today=int(len(tt)>0),gap=round(r.gap,2),fromOpen=round(r.fromOpen,2),vwapDistPct=round(r.vwapDistPct,2),
            atr_pct_d=round(r.atr_pct_d,2),set="lite-1m",
            setups="; ".join(f"{a}:{s_[:40]} {x:+.2f}" for (a,s_),x in inw.groupby(["acct","strategy"]).R.sum().items())))
M=pd.DataFrame(out); M.to_csv(__import__("os").path.dirname(os.path.abspath(__file__))+("/mh_top_"+D[-2:]+".csv" if BF else "/mh_top.csv"),index=False)
for sset,X in (("all",M),("tradable",M[M.blackout==0])):
    c=X[X.miss_reason=="caught"]; print(f"{sset}: {len(c)}/{len(X)} = {len(c)/len(X):.0%}, R {c.r_captured.sum():+.2f}; wrong-side lots {X.n_wrong.sum()} R {X.r_wrong.sum():+.2f}")
print(M.miss_reason.value_counts().to_string())
print(M[["side","rank","symbol","decision","extreme","move_atr","blackout","caught_by","r_captured","n_wrong","r_wrong","miss_reason","fromOpen","gap","setups"]].to_string())
