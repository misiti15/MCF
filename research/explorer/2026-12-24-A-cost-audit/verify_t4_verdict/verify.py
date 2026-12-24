"""Independent verifier of t4_verdict. Raw inputs only. Live (paper) vs SIP tape; run-ons and missed stops = Live + 1-min
counterfactual. Educational only - not financial advice."""
import json, glob, math, re, sys
import numpy as np, pandas as pd, yaml
S="/tmp/claude-0/-home-user-MCF/6e02829b-3d79-5608-9538-4a8abe63f237/scratchpad"
OUT=f"{S}/rb/research/explorer/2026-12-24-A-cost-audit/verify_t4_verdict"
R={}
t=pd.read_pickle(f"{S}/data/live.pkl")
ev={}
for f in glob.glob(f"{S}/data/ev/*.jsonl"):
    for l in open(f):
        o=json.loads(l); ev[(o["acct"],o["id"])]=o
R["ev_missing"]=int(sum((a,i) not in ev for a,i in zip(t.acct,t.id))); R["ev_err"]=sum("err" in o for o in ev.values())
t=t.reset_index(drop=True)
for c in("signal_time","entry_time","exit_time"): t[c]=pd.to_datetime(t[c],utc=True,format="ISO8601").dt.tz_convert("America/New_York")
s=t.side.astype(float); P=t.entry; X=t.exit; Q=t.shares.astype(float)
t["rk"]=(t.entry-t.stop).abs(); t["test"]=~t.acct.str.contains("graveyard")
kind=t.exit_reason.map(lambda w:{"stop":"stop","target":"target","flatten":"market","timestop":"market","spy_exit":"market"}.get(w,"scaled"))
t["kind"]=kind
# ---- LR8 own formula + fee parity (non-multi-part)
t["c_ent"]=1e-4*P
t["c_ex"]=np.select([kind=="stop",kind=="target",kind=="market"],[np.maximum(.02,4e-4*X),np.where(t.target.notna(),np.maximum(0,s*(X-t.target)),0),np.maximum(.01,1e-4*X)],np.nan)
sellpx=np.where(s<0,P,X)
fee=20.6e-6*Q*sellpx+np.minimum(.000195*Q,9.79)+.00005*2*Q
multi=t.meta.str.contains("exit_parts=")
d=(Q*(t.c_ent+t.c_ex)+fee-(t.pnl-t.pnl_adj)).abs()
R["parity_miss_gt1c"]=int((d[~multi]>.01).sum()); R["parity_n"]=int((~multi).sum())
R["excluded_multi"]=t[multi].test.map({True:"testing",False:"graveyard"}).value_counts().to_dict()
R["scaled_not_multi"]=int(((kind=="scaled")&~multi).sum())
# ---- time stops
cfgs={}
acctfile={"mcf-data":"primary","mcf-data-testing":"testing","mcf-data-testing2":"testing2","mcf-data-explore1":"explore1","mcf-data-livelab":"livelab","mcf-data-testingd":"testingd","mcf-data-testinge":"testinge","mcf-data-testingf":"testingf","mcf-data-gen":"gen","mcf-data-graveyard":"graveyard"}
def walk(o,d):
    if isinstance(o,dict):
        if "time_stop_min" in o: d.append(o)
        for k,v in o.items():
            if isinstance(v,dict) and "time_stop_min" in v: d.append(dict(v,_k=k))
            walk(v,d)
    elif isinstance(o,list):
        for v in o: walk(v,d)
TS={}
for a in list(acctfile.values())+["default"]:
    L=[];walk(yaml.safe_load(open(f"{S}/rb/config/"+("default.yaml" if a=="default" else f"account_{a}.yaml"))),L)
    TS[a]={str(x.get("id") or x.get("_k") or x.get("name")):(x["time_stop_min"],x.get("time_stop_min_r")) for x in L}
allTS={}
for a in TS: allTS.update(TS[a])
def tstop(acct,st):
    return TS[acctfile[acct]].get(st) or allTS.get(st)
# ---- bars
bars={}
def getbars(day):
    if day not in bars:
        g=[pd.read_parquet(f) for f in (f"{S}/data/bars/{day}.parquet",f"{S}/data/bars_extra/{day}.parquet")]
        b=pd.concat(g).drop_duplicates(["symbol","t"]); x=pd.to_datetime(b.t,utc=True).dt.tz_convert("America/New_York")
        b["m"]=x.dt.hour*60+x.dt.minute; end=775 if day=="2026-11-27" else 955
        b=b[(b.m>=570)&(b.m<end)]
        bars[day]={k:v[["m","o","h","l","c"]].to_numpy() for k,v in b.groupby("symbol")}
    return bars[day]
# ---- per-lot tape
lat=["0","0.25","1","2"]
rows=[]
def side_q(q,L,buy):
    x=(q or {}).get(L); return (x[2] if buy else x[1], x[4] if buy else x[3], x[0], (x[2]-x[1])/((x[1]+x[2])/2)) if x else (np.nan,)*4
def exitq(o,L,sd): return side_q(o["ex_fill"].get("q"),L,sd<0)
mfl=lambda x:x.hour*60+x.minute
for r in t.itertuples():
    o=ev[(r.acct,r.id)]; sd=r.side; w={}
    if "err" in o or r.kind=="scaled" or multi[r.Index]: w["bad"]="multi" if "err" not in o else "err"; rows.append(w); continue
    for L in lat:
        px,sz,age,wd=side_q(o["ent_sub"].get("q"),L,sd>0); w["e"+L]=sd*(px-r.entry)
        if L=="0.25": w["edisp"]=sz;w["eage"]=age;w["ewd"]=wd
    w["emid"]=np.nan
    if r.kind=="market":
        for L,LL in (("0","0"),("0.25","0"),("1","1"),("2","2")): w["x"+L]=sd*(r.exit-exitq(o,LL,sd)[0])
        _,w["xdisp"],w["xage"],w["xwd"]=exitq(o,"0",sd); w["xodd"]=w["xpap"]=w["x0.25"]
    elif r.kind=="stop":
        beat=sd*(r.exit-r.stop)>.02*r.rk+1e-12
        def case(tr):
            if tr is None or "stop_tight" in r.meta: return "c"
            if tr["lead_s"]>=0: return "a"
            return "c" if beat else "b"
        tr=o.get("trig_round"); od=o.get("trig"); c=case(tr); w["case"]=c; w["lead"]=tr["lead_s"] if tr else np.nan
        tq=(tr.get("q") or (od or {}).get("q")) if tr else None
        src=o["ex_fill"].get("q") if c=="c" else tq
        for L in lat: w["x"+L]=sd*(r.exit-side_q(src,L,sd<0)[0])
        _,w["xdisp"],w["xage"],w["xwd"]=side_q(src,"0.25",sd<0)
        co=case(od); w["xodd"]=sd*(r.exit-side_q(o["ex_fill"].get("q") if co=="c" else od.get("q"),"0.25",sd<0)[0])
        w["xpap"]=sd*(r.exit-exitq(o,"0",sd)[0])
        w["early"]=bool(tr and tr["from_start_s"]<1 and o.get("win_s",0)>89)
    else:
        k=r.target*100
        Lm=(math.floor(k+1e-6) if sd>0 else math.ceil(k-1e-6))/100
        w["Lm"]=Lm; w["xat"]=sd*(r.exit-Lm); bp=o.get("best_print")
        b=getbars(r.date).get(r.symbol)
        xm=mfl(r.exit_time); how=None; add=w["xat"]
        if bp is not None and sd*(bp-Lm)>=.01-1e-9: how="print"
        elif bp is None and b is None: how="miss"
        else:
            how="none"; bb=b[b[:,0]>xm] if b is not None else np.empty((0,5))
            T=tstop(r.acct,r.strategy); tm=None
            if T:
                reached=(r.mfe_r==r.mfe_r and T[1] is not None and r.mfe_r>=T[1])
                if not reached: tm=mfl(r.entry_time)+T[0]
            for m,op,hi,lo,cl in bb:
                if tm is not None and m>=tm:
                    how="nofill";px=op;ch=max(.01,1e-4*px);break
                if (lo if sd>0 else -hi)<=sd*r.stop+1e-9:
                    px=min(r.stop,op) if sd>0 else max(r.stop,op); ch=max(.02,4e-4*px);how="nofill";break
                if sd*((hi if sd>0 else lo)-Lm)>=.01-1e-9: how="bar";break
            else:
                how="nofill"; px=bb[-1,4] if len(bb) else (b[b[:,0]<=xm][-1,4] if b is not None and (b[:,0]<=xm).any() else np.nan); ch=max(.01,1e-4*px)
            if how=="nofill": add=sd*(r.exit-px)+ch; w["cfR"]=sd*(px-r.entry)/r.rk
        w["how"]=how
        if how=="miss": add=np.nan
        for L in lat: w["x"+L]=add
        w["xodd"]=w["xpap"]=add
    # missed stops: target + market lots
    if r.kind!="stop":
        b=getbars(r.date).get(r.symbol); w["msck"]=b is not None
        if b is not None:
            bb=b[(b[:,0]>mfl(r.entry_time))&(b[:,0]<mfl(r.exit_time))]
            if len(bb):
                hit=(bb[:,3]<=r.stop-.01+1e-9) if sd>0 else (bb[:,2]>=r.stop+.01-1e-9)
                if hit.any() and r.exit_time.date()==r.entry_time.date():
                    m,op=bb[hit][0,:2]; px=min(r.stop,op) if sd>0 else max(r.stop,op)
                    w["ms_m"]=m; w["ms"]=sd*(r.exit-px)+max(.02,4e-4*px)
    rows.append(w)
w=pd.DataFrame(rows,index=t.index); t=t.join(w)
lr=t.c_ent+t.c_ex
def M(e,x): return (lr-t["e"+e]-x)/t.rk
t["M"]=M("0.25",t["x0.25"]); t["M_l0"]=M("0",t.x0);t["M_l1"]=M("1",t.x1);t["M_l2"]=M("2",t.x2)
t["M_at"]=M("0.25",t.xat.where(t.kind=="target",t["x0.25"])); t["M_odd"]=M("0.25",t.xodd); t["M_pap"]=M("0.25",t.xpap)
t["M_ms"]=M("0.25",t.ms.where(t.ms.notna(),t["x0.25"]))
t["M_bor"]=t.M-np.where(t.side<0,1.2e-4*t.entry/t.rk,0)
t["M_wide"]=t.M.where(~((t.ewd>.05)|(t.xwd>.05)|(t.eage>30)|(t.xage>30)))
# [added] all adverse at once: 2 s latency, borrow, missed stop
t["M_stress"]=((lr-t.e2-t.ms.where(t.ms.notna(),t.x2))/t.rk)-np.where(t.side<0,1.2e-4*t.entry/t.rk,0)
xm=t.exit_time.dt.hour*60+t.exit_time.dt.minute+t.exit_time.dt.second/60
t["xm"]=xm
late=(t.date=="2026-11-27")&(xm>=765)
t["tc"]=np.select([late,xm<630,xm<720,xm<840,xm<945],["T5 after1545","T1 <1030","T2 1030-12","T3 12-14","T4 14-1545"],"T5 after1545")
t["sc"]=np.select([Q<=2,Q<=9,Q<=49],["S1 1-2","S2 3-9","S3 10-49"],"S4 50+")
u=t[t.M.notna()&t.test].copy(); g=t[t.M.notna()&~t.test]
R["dropped_after_multi"]=int((t.M.isna()&~multi).sum())
rng=np.random.default_rng(7); days=np.array(sorted(t.date.unique())); 
W=rng.multinomial(len(days),[1/len(days)]*len(days),size=2000)
def st(df,c="M",wt=None):
    df=df[df[c].notna()]; n=len(df)
    if not n: return None
    v=df[c]*(df[wt] if wt else 1); a=v.groupby(df.date).sum().reindex(days).fillna(0).to_numpy(); b=(df[wt] if wt else pd.Series(1.,df.index)).groupby(df.date).sum().reindex(days).fillna(0).to_numpy()
    m=a.sum()/b.sum(); ok=b>0; bs=(W@a)/np.where(W@b>0,W@b,np.nan); G=ok.sum(); e=a-m*b
    se=math.sqrt((e**2).sum()*G/(G-1))/b.sum() if G>1 else np.nan
    return dict(n=n,days=int(G),m=round(m,4),lo=round(np.nanpercentile(bs,5),4),hi=round(np.nanpercentile(bs,95),4),t=round(m/se,1))
u["rusd"]=u.rk*u.shares; t["rusd"]=t.rk*t.shares
R["pooled"]=st(u);R["graveyard"]=st(g)
R["lr8_charge"]=round(((u.c_ent+u.c_ex)/u.rk).mean(),4);R["tape_cost"]=round(((u["e0.25"]+u["x0.25"])/u.rk).mean(),4)
R["dollar_w"]=st(u,"M","rusd");R["median"]=round(u.M.median(),4)
# equal acct
A=u.groupby(["date","acct"]).M.agg(["sum","count"]).unstack().fillna(0).reindex(days); sm=A["sum"].to_numpy();ct=A["count"].to_numpy()
R["equal_acct"]=[round((sm.sum(0)/ct.sum(0)).mean(),4)]+[round(x,4) for x in np.percentile(((W@sm)/(W@ct)).mean(1),[5,95])]
def cells(df,c="M"):
    o={a:st(df[df.acct==a],c) for a in sorted(df.acct.unique())}
    o.update({k:st(df[df.sc==k],c) for k in sorted(df.sc.unique())});o.update({k:st(df[df.tc==k],c) for k in sorted(df.tc.unique())}); return o
R["cells"]=cells(u); pre=u.date<"2026-12-02"
R["pre"]=st(u[pre]);R["post"]=st(u[~pre]);R["cells_pre"]=cells(u[pre]);R["cells_post"]=cells(u[~pre])
dm=u.groupby("date").M.mean();R["days_pos"]=[int((dm>0).sum()),dm.idxmin(),round(dm.min(),4)]
tot=u.groupby("date").M.sum();R["bestday"]=[tot.idxmax(),round(tot.max()/tot.sum(),3)]
n=u.groupby("date").M.size();lo=(tot.sum()-tot)/(n.sum()-n);R["lodo"]=[round(lo.min(),4),round(lo.max(),4)]
# legs
u["Ment"]=(u.c_ent-u["e0.25"])/u.rk;u["Mex"]=(u.c_ex-u["x0.25"])/u.rk
R["legs"]={"entry":st(u,"Ment"),**{k:st(u[u.kind==k],"Mex") for k in("stop","market","target")}}
R["legs_post"]={"entry":st(u[~pre],"Ment"),**{k:st(u[(~pre)&(u.kind==k)],"Mex") for k in("stop","market","target")}}
R["legs_tape_only"]={"entry":round((u["e0.25"]/u.rk).mean(),4),**{k:round((u["x0.25"]/u.rk)[u.kind==k].mean(),4) for k in("stop","market","target")}}
R["stop_cases"]={c:st(u[u.case==c],"Mex") for c in "abc"}
R["total_M_by_exit"]={k:st(u[u.kind==k]) for k in("stop","market","target")}
z=lambda x:round(float((x.abs()<1e-6).mean()),3)
R["exact"]={"entry":z(u["e0.25"]),"entry_at_fill_or_sub0":z(u["e0"]),**{k:z(u["x0.25"][u.kind==k]) for k in("market","stop")}}
R["fill_minus_signal_s"]=(u.entry_time-u.signal_time).dt.total_seconds().describe().round(3).to_dict()
R["stop_lead_s"]=u[u.kind=="stop"].lead.describe().round(2).to_dict();R["stop_early_window"]=[int((u.early==True).sum()),int((u.kind=="stop").sum())]
# breakeven bp
nn=1e-4*(u.entry/u.rk+np.where(u.kind!="target",u.exit/u.rk,0));u["nn"]=nn
a=u.groupby("date").M.sum().reindex(days).to_numpy();b=u.groupby("date").nn.sum().reindex(days).to_numpy()
R["breakeven_bp"]=[round(a.sum()/b.sum(),2)]+[round(x,2) for x in np.percentile((W@a)/(W@b),[5,95])]
# same, after giving 11-27.. dollar weighted
R["breakeven_bp_dollar"]=round((u.M*u.rusd).sum()/(u.nn*u.rusd).sum(),2)
R["breakeven_bp_l1"]=round(u.M_l1.sum()/u.nn.sum(),2)
R["breakeven_stop_exit_bp"]=None
V={}
for c in("M_at","M_l0","M_l1","M_l2","M_odd","M_pap","M_wide","M_bor","M_ms","M_stress"):
    q=t[t.test];cc=cells(q[q[c].notna()],c);V[c]=dict(p=st(q,c),minlo=min((v["m"],v["lo"],k) for k,v in cc.items()))
R["variants"]=V
R["wide_dropped"]=int(t[t.test&t.M.notna()].M_wide.isna().sum())
# targets
T=u[u.kind=="target"]
R["tgt_how"]=T.how.value_counts().to_dict();R["tgt_exit_worse_than_L"]=int((T.xat<-1e-6).sum())
rd=T.side*(T.target-T.Lm)
R["tgt_decomp"]=dict(n=len(T),mean=round(T.Mex.mean(),5),atlimit_only=round(((T.c_ex-T.xat)/T.rk).mean(),5),nofill_part=round((T.Mex-(T.c_ex-T.xat)/T.rk).mean(),5),nofill_sumR=round((T.Mex-(T.c_ex-T.xat)/T.rk).sum(),2),share_neg=round((T.Mex<-1e-9).mean(),3))
R["tgt_nofill_rows"]=T[T.how=="nofill"][["acct","id","symbol","strategy","date","Mex","cfR"]].round(3).to_dict("records")
# display
R["disp"]={f"{k}x":round((u.shares*k>u.edisp).mean(),4) for k in(1,10,50)};R["disp50+"]=round((u.shares>u.edisp)[u.sc=="S4 50+"].mean(),4)
xx=u[u.kind!="target"];R["disp_exit"]={f"{k}x":round((xx.shares*k>xx.xdisp).mean(),4) for k in(1,10,50)}
# missed stops
ms=t[t.test&t.M.notna()&t.ms.notna()];dR=(-(ms.ms-ms["x0.25"])/ms.rk+0)
R["ms"]=dict(n=len(ms),dM=round(dR.sum(),2),dR_vs_paper_lr8=round((-(ms.ms-ms.c_ex)/ms.rk).sum(),2),in_flatten=int((ms.ms_m>=np.where(ms.date=="2026-11-27",775,955)-0).sum()),mins=sorted(ms.ms_m.astype(int).tolist()),kinds=ms.exit_reason.value_counts().to_dict(),unchecked=int((t.test&t.M.notna()&(t.msck==False)).sum()))
# setups
u["rl"]=u.pnl_adj/u.rusd;u["rt"]=u.rl+u.M
R["avgR"]=dict(lr8=st(u,"rl"),tape=st(u,"rt"))
fl=[];cnt=0
for k,x in u.groupby("strategy"):
    if len(x)<30: continue
    cnt+=1;a,b=x.rl.mean(),x.rt.mean()
    if (a>0)!=(b>0):
        q=x.groupby("date").rt.sum();bd=q.idxmax();fl.append(dict(s=k,n=len(x),lr8=round(a,4),tape=round(b,4),best=round(q.max()/q.sum(),2),wo=round(x[x.date!=bd].rt.mean(),4),t=st(x,"rt")["t"]))
R["flips"]=dict(setups=cnt,flips=fl)
# LR8b
tr=u.date<="2026-12-07"; bsd=np.array([x<="2026-12-07" for x in days]); nd=bsd.sum()
W2=rng.multinomial(nd,[1/nd]*nd,size=2000)
def fit(df,charge,cost):
    dd=days[bsd];d=df[df.date.isin(dd)];cnt=d.groupby("date").size().reindex(dd).fillna(0).to_numpy()
    q1=(charge[d.index]/d.rk).groupby(d.date).sum().reindex(dd).fillna(0).to_numpy();q2=(cost[d.index]/d.rk).groupby(d.date).sum().reindex(dd).fillna(0).to_numpy()
    f=lambda k:np.percentile((W2@(k*q1-q2))/(W2@cnt),20)
    if f(0)>=0:return 0.
    lo,hi=0,50.
    for _ in range(50):
        m=(lo+hi)/2
        if f(m)>=0:hi=m
        else:lo=m
    return hi
ks=u[u.kind=="stop"];km=u[u.kind=="market"];kt=u[u.kind=="target"]
F=dict(entry_bp=fit(u,u.c_ent,u["e0.25"]),stop=fit(ks,ks.c_ex,ks["x0.25"]),market=fit(km,km.c_ex,km["x0.25"]),target_bp=fit(kt,1e-4*kt.exit,kt["x0.25"]-kt.c_ex))
nl=F["entry_bp"]*u.c_ent+np.select([u.kind=="stop",u.kind=="market"],[F["stop"]*u.c_ex,F["market"]*u.c_ex],u.c_ex+F["target_bp"]*1e-4*u.exit)
u["Mb"]=(nl-u["e0.25"]-u["x0.25"])/u.rk
te=u[~tr];gt=g[g.date>"2026-12-07"].copy()
glb=F["entry_bp"]*gt.c_ent+np.select([gt.kind=="stop",gt.kind=="market"],[F["stop"]*gt.c_ex,F["market"]*gt.c_ex],gt.c_ex+F["target_bp"]*1e-4*gt.exit)
gt["Mb"]=(glb-gt["e0.25"]-gt["x0.25"])/gt.rk
ab=lambda c:round(np.mean([abs(v["m"]) for v in cells(te,c).values()]+[abs(gt[c].mean())]),4)
R["lr8b"]=dict(fit={k:round(v,4) for k,v in F.items()},test=st(te,"Mb"),test_lr8=st(te),absb=ab("Mb"),abs8=ab("M"),cells=cells(te,"Mb"))
# excluded multi-part lots: rough, final part priced vs quote at booked exit is not defined -> bound only
nm=int((multi&t.test).sum());R["excluded_mean_M_needed_to_zero_pool"]=round(-u.M.sum()/max(nm,1),2)
R["excluded_lots_R"]=dict(n=nm,avg_lr8=round((t.pnl_adj/t.rusd)[multi&t.test].mean(),3))
t.drop(columns=["success"]).to_pickle(f"{S}/tmp_verify_t4/lots.pkl")
json.dump(R,open(f"{OUT}/results.json","w"),indent=1,default=str)
for k,v in R.items(): print(k,":",json.dumps(v,default=str))
