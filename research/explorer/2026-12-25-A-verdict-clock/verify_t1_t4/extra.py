"""Extra checks (exploratory). Educational only - not financial advice. Run after run.py (appends to results.json)."""
import io,contextlib,json
with contextlib.redirect_stdout(io.StringIO()): exec(open(__file__.replace("extra.py","run.py")).read().replace("Path(__file__)","Path('"+__file__+"')"))
E={}
rl=S[(S.seat_inferred==0)]; tst=rl[(rl.account!="graveyard")&(rl.date>="2026-12-02")]; fin=set(q.index)
# leave rate by clock state: setups seated in testing any day 12-02..12-24
g=T.groupby("setup"); rows=[]
for s in sorted(tst.setup.unique()):
    d=np.sort(rl[rl.setup==s].date.unique()); n=T[T.setup==s].groupby("date").size().cumsum(); x=max(d[14],n.index[n>=30][0]) if len(d)>=15 and len(n) and n.iloc[-1]>=30 else None
    # clock state on the last day it sat in testing
    e=tst[tst.setup==s].date.max(); st0="never full while in testing" if x is None or x>e else "full before 12-02" if x<"2026-12-02" else "crossed since 12-02"
    rows.append((s,st0,s in fin))
E["leave_by_clock_state"]=pd.crosstab(*[pd.DataFrame(rows,columns=["s","state","still"])[c] for c in ("state","still")]).to_dict("index")
gg=pd.concat([T[(T.setup==s)&(T.date<=x)] for s,x in zip(X.setup,X.x)]); E["top5_setup_share_of_crosser_trades"]=float(gg.groupby("setup").size().nlargest(5).sum()/len(gg)); E["crosser_trades_before_1202"]=float((gg.date<"2026-12-02").mean())
z=S[S.setup.isin(X.setup)&(S.account=="graveyard")]; E["crossers_with_GY_days"]=int(z[z.date<="2026-12-24"].merge(X[["setup","x"]],on="setup").query("date<=x").setup.nunique())
h=pd.read_csv(H.parent/"t2_forecast/holdout.csv"); p="F3k5_p"; E["holdout_p50_said_yes"]=[int((h[p]>=.5).sum()),int(h.crossed[h[p]>=.5].sum()),int(h.crossed.sum()),float(h[p].sum())]
so=st[st["class"]=="SOON"]; E["soon_by_leg"]=so.missing_leg.value_counts().to_dict()
E["same_all4"]=int((st[["class","class_without_1224","class_arena_days_only","class_own_average_extra"]].nunique(axis=1)==1).sum())
f=pd.DataFrame(R["leavers"].items()); a=[v[2] for v in R["leavers"].values()]; E["routes"]=[sum("FOOTRACE-EXIT" in m for m in a),sum("Graveyard floor" in m for m in a)]
lag=[sum(r[0]<d<r[-1 if len(r)==4 else 4] for d in cal) for r in R["leavers"].values()]; E["lag_median_max"]=[float(np.median(lag)),max(lag)]
E["exit_at_cross_exempt_or_rare"]=[s for s in xx.index[em] if s in adm or S[(S.setup==s)&(S.date<=xx.x[s])].signals.sum()/rl[(rl.setup==s)&(rl.date<=xx.x[s])].date.nunique()<.5]
ar=json.load(open(H.parents[3]/"docs/live/arena_reps.json")); u=next(v for v in ar.values() if isinstance(v,dict) and len(v)>50); dd=rl.groupby("setup").date.nunique(); sg=S.groupby("setup").signals.sum(); E["arena_reps_mismatch"]=[len(u),sum(int(dd.get(k,0))!=v["active_days"] for k,v in u.items()),sum(int(sg.get(k,0))!=v.get("signals",0) for k,v in u.items())]
fr=json.load(open(H.parents[3]/"docs/live/footrace.json")); E["footrace_exit"]=[x["setup"] for x in fr["exit_review"]] if isinstance(fr["exit_review"],list) else str(fr["exit_review"])[:600]
R["extra"]=E; R["configs_tried"]=2; json.dump(R,open(H/"results.json","w"),indent=1,default=lambda v:v.item() if hasattr(v,"item") else str(v)); print(json.dumps(E,indent=0,default=lambda v:v.item() if hasattr(v,"item") else str(v)))
