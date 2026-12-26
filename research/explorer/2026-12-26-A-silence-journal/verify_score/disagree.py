"""Hand checks of the disagreements with A11: 14 half-day seats, 3 POD1022 seats, CLSK. Offline recompute, own code; CLSK uses one read-only request for 1-minute bars (3 names, one day). Educational only - not financial advice."""
import sys,types,json,os,re; src=open(__file__.replace("disagree","hand")).read(); exec(src[:src.index("real_table=")])
import requests
o={}
# half day: first possible decision against the 12:55 flatten
for a in ("livelab","testinge"):
    c=harness.account_config(a,"2026-12-24",as_live=True)["strategies"]; P=polls(a,"2026-12-24")
    for s in R["seats"]:
        if s["account"]==a and s["date"]=="2026-12-24" and s["n"]==8: o[f"{a} {s['seat']}"]=dict(window=c[s["seat"]].get("window"),last_live_poll=P[-1][0],never_open=c[s["seat"]]["window"][0]>=1255,file=s["why"])
a,d="gen","2026-12-16"; cfg,bars,pri,P=day(a,d,1); tab=table(bars,d,mybreadth(bars)); LC.context_table=lambda peers,cols:tab[[q for q in cols if q in tab]]
z=tab.iloc[4:66]; o["gen breadth"]=dict(min=round(z.breadth.min(),3),at=str(z.breadth.idxmin())[11:16],max=round(z.breadth.max(),3),max_at=str(z.breadth.idxmax())[11:16])
r9=[(tab.breadth.iloc[max(4,i-9):i].min()<=.30 and tab.breadth.iloc[i]>=.70) for i in range(5,54)]; r6=[(tab.breadth.iloc[max(4,i-6):i].min()<=.30 and tab.breadth.iloc[i]>=.60) for i in range(5,54)]; o["gen thrust bars"]=dict(pod01=sum(r9),pod02=sum(r6))
for st in SS.build_strategies(cfg):
    if "POD1022" not in st.name: continue
    h=[];n=0;err=0
    for s,b in bars.items():
        if s not in pri or not len(b): continue
        x=ctx(s,b,pri[s],d,bars,pri)
        if not universe_ok(x,cfg) or x.avg_dollar_volume<st.min_adv or (st.symbols and s not in st.symbols): continue
        n+=1; h+=[[s,str(b.index[y.bar_index])[11:16]] for y in type(st).generate(st,x)]
        if len(SS._LAB_FRAMES)>300: SS._LAB_FRAMES.clear()
    o[st.name]=dict(names=n,triggers_in_full_day=h)
# CLSK
a,d="testingf","2026-12-03"; N=["CLSK","LFST","PDBC"]; cfg,bars,pri,P=day(a,d,1); st=next(s for s in SS.build_strategies(cfg) if s.name=="NM-AMS-N1-quiet-morning-short"); LC.context_table=real_table if "real_table" in globals() else LC.context_table
j=requests.get("https://data.alpaca.markets/v2/stocks/bars",params={"symbols":",".join(N),"timeframe":"5Min","start":"2026-12-02T14:30:00Z","end":"2026-12-02T20:59:59Z","feed":"sip","adjustment":"raw","limit":5000},headers={"APCA-API-KEY-ID":os.environ["ALPACA_API_KEY"],"APCA-API-SECRET-KEY":os.environ["ALPACA_SECRET_KEY"]},timeout=30).json()
import dataclasses
for s in N:
    f=pd.DataFrame(j["bars"][s]); f.index=pd.DatetimeIndex(f.t).tz_convert(NY); f=f[["o","h","l","c","v"]].astype(float); f.columns=["open","high","low","close","volume"]
    t=pri[s].tail5; b=bars[s]; b=b[b.index<pd.Timestamp(f"{d} 10:00",tz=NY)]; q={"warm_up_ends_in_pack":str(t.index[-1]),"full_ends":str(f.index[-1]),"same_bars_where_both":bool(np.allclose(t.close.to_numpy(),f.close.reindex(t.index).to_numpy()))}
    for k,p in (("cut",t),("full",f.tail(len(t)))):
        SS._LAB_FRAMES.clear(); SS._LAB_D5[:]=[None,None]; x=dataclasses.replace(ctx(s,b,pri[s],d,bars,pri),prior5=p,_cache={}); q[f"fires at 10:00, {k}"]=any(y.bar_index==len(b)-1 for y in type(st).generate(st,x))
    o[s]=q
json.dump(o,open(os.path.dirname(os.path.abspath(__file__))+"/disagree.json","w"),indent=1,default=str); print(json.dumps(o,indent=1,default=str))
