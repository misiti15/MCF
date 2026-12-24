"""T3 main: python3 cron_lag.py -> results.json, cron_model.json"""
from common import *
import random,statistics as st
S,R=load(); left=match(S,R); random.seed(20261224)
OK=[r for r in R if r["est"]]
slots=[(s,w,c) for (w,c),v in S.items() for s in v]
for r in R: r["lag"]=(r["t"]-r["est"])/H if r["est"] else None; r["nl"]=(r["t"]-r["near"])/H
# in-order bound: k-th run of a workflow belonging to one session -> k-th slot of that workflow that session
byd=collections.defaultdict(list); sd=collections.defaultdict(list)
for s,w,c in slots: sd[w,day(s)].append(s)
for k in sd: sd[k].sort()
for r in OK: byd[r["wf"],day(r["est"])].append(r)
for k,v in byd.items():
    for i,r in enumerate(sorted(v,key=lambda r:r["t"])):
        r["ord"]=min(sd[k][min(i,len(sd[k])-1)],r["est"]); r["ol"]=(r["t"]-r["ord"])/H
def q(x):
    x=sorted(x); n=len(x)
    return dict(n=n,median=round(st.median(x),2),p10=round(x[int(.1*(n-1))],2),p90=round(x[int(.9*(n-1))],2),max=round(x[-1],2)) if n else dict(n=0)
def ci(rows,key,B=1000):     # whole-session bootstrap of the median
    g=collections.defaultdict(list)
    for r in rows: g[day(r["est"])].append(r[key])
    G=list(g.values())
    if len(G)<4: return None
    m=sorted(st.median([x for _ in G for x in random.choice(G)]) for _ in range(B)); return [round(m[25],2),round(m[974],2)]
def three(rows):
    return dict(best=q([r["lag"] for r in rows]),best_median_ci95=ci(rows,"lag"),shortest=q([r["nl"] for r in rows]),in_order=q([r["ol"] for r in rows]),sessions=len({day(r["est"]) for r in rows}))
wk=lambda d:dt.date.fromisoformat(d).weekday()<5
PER={"nov_02_04":("2026-11-02","2026-11-04"),"nov_05_30":("2026-11-05","2026-11-30"),"dec_01_23":("2026-12-01","2026-12-23"),"dec_01_15":("2026-12-01","2026-12-15"),"dec_16_23":("2026-12-16","2026-12-23"),"all_11-02_12-23":("2026-11-02","2026-12-23")}
inp=lambda d,p:PER[p][0]<=d<=PER[p][1]
res={"runs_scheduled":len(R),"slots":len(slots),"unmatched":[(r["wf"],e(r["t"]).isoformat()) for r in R if not r["est"]],"pending_left":sum(v is not None for w in left.values() for v in w.values())}
near={w:sorted({r["t"] for r in R if r["wf"]==w}) for w in {r["wf"] for r in R}}
def served(s,w,m):
    i=bisect.bisect_left(near[w],s); return i<len(near[w]) and near[w][i]<=s+m*60
res["period"]={}
for p in PER:
    sl=[x for x in slots if inp(day(x[0]),p)]; rr=[r for r in OK if inp(day(r["est"]),p)]
    ls=collections.Counter((w,c,day(s)) for s,w,c in sl); lr=collections.Counter((r["wf"],r["line"],day(r["est"])) for r in rr)
    res["period"][p]=dict(slots=len(sl),runs=len(rr),delivered_share=round(len(rr)/len(sl),4),
      line_sessions=len(ls),line_sessions_with_a_run=sum(lr[k]>0 for k in ls),
      share_slots_any_run_within_min={m:round(sum(served(s,w,m) for s,w,c in sl)/len(sl),4) for m in(10,30,60)},
      share_slots_own_run_within_60min=round(sum(r["lag"]<=1 for r in rr)/len(sl),4),lag_h=three(rr))
def table(kf,p,first=True):
    g=collections.defaultdict(list); n=collections.Counter()
    seen=set()
    for s,w,c in slots:
        if inp(day(s),p): n[kf(s)]+=1
    for r in OK:
        if inp(day(r["est"]),p): g[kf(r["est"])].append(r)
    return {str(k):dict(slots=n[k],runs=len(g[k]),share=round(len(g[k])/n[k],3),best_med=q([r["lag"] for r in g[k]]).get("median"),ci=ci(g[k],"lag"),shortest_med=q([r["nl"] for r in g[k]]).get("median"),in_order_med=q([r["ol"] for r in g[k]]).get("median")) for k in sorted(n)}
for p in("nov_02_04","nov_05_30","dec_01_23"):
    res["period"][p]["weekday"]=table(lambda s:e(s).strftime("%u %a"),p)
    res["period"][p]["hour_et"]=table(lambda s:e(s).hour,p)
    res["period"][p]["minute_mark"]=table(lambda s:"quarter" if e(s).minute%15==0 else ("other_5s" if e(s).minute%5==0 else "odd"),p)
# minute mark adjusted for session and clock time: residual from the line drawn through the OTHER workflows' lags
pts=sorted({(r["est"],r["lag"],r["wf"]) for r in OK})
def lag_at(t,skip=None):
    P=[(a,b) for a,b,w in pts if w!=skip]; i=bisect.bisect_left(P,(t,))
    if i==0: return P[0][1]
    if i>=len(P): return P[-1][1]
    (a,x),(b,y)=P[i-1],P[i]
    return x if t-a<=b-t and b-a>6*H else (y if b-a>6*H else x+(y-x)*(t-a)/(b-a) if b>a else y)
for r in OK: r["res"]=r["lag"]-lag_at(r["est"],r["wf"])
late=[r for r in OK if day(r["est"])>="2026-11-05" and wk(day(r["est"]))]
res["other_workflows_predict_lag"]=dict(n=len(late),median_abs_err_h=round(st.median(abs(r["res"]) for r in late),3),p90_abs_err_h=q([abs(r["res"]) for r in late])["p90"],
  minute_mark_resid_median_h={k:round(st.median(r["res"] for r in late if f(e(r["est"]).minute)),3) for k,f in dict(quarter=lambda m:m%15==0,other_5s=lambda m:m%5==0 and m%15,odd=lambda m:m%5).items()})
# between-session share of variance, pairwise correlation of workflows' session medians
fl={}
for r in sorted(late,key=lambda r:r["t"]): fl.setdefault((r["wf"],r["line"],day(r["est"])),r["lag"])
g=collections.defaultdict(list); 
for k,v in fl.items(): g[k[2]].append(v)
al=[x for v in g.values() for x in v]; M=st.mean(al)
res["between_session_variance_share"]=round(sum(len(v)*(st.mean(v)-M)**2 for v in g.values())/sum((x-M)**2 for x in al),3)
wm=collections.defaultdict(dict)
for k in fl: wm[k[0]].setdefault(k[2],[]).append(fl[k])
def rank(x): o=sorted(range(len(x)),key=x.__getitem__); z=[0]*len(x); [z.__setitem__(i,j) for j,i in enumerate(o)]; return z
cor={}
for a in sorted(wm):
    for b in sorted(wm):
        d=sorted(set(wm[a])&set(wm[b]))
        if a<b and len(d)>=10: cor[a+"|"+b]=round(st.correlation(rank([st.median(wm[a][x]) for x in d]),rank([st.median(wm[b][x]) for x in d])),3)
res["pairwise_rank_corr"]=dict(pairs=len(cor),min=min(cor.values()),median=st.median(cor.values()),worst=min(cor,key=cor.get))
o=sorted(late,key=lambda r:r["est"]); same=tot=0
for i in range(len(o)):
    for j in range(i+1,min(i+40,len(o))):
        if 600<o[j]["est"]-o[i]["est"]<12*H: tot+=1; same+=o[j]["t"]>=o[i]["t"]
res["landed_in_slot_order_share"]=round(same/tot,4)
# frequency: slots a day on a line vs what landed; plus forward prediction of the one-waiting-fire rule
fr=collections.defaultdict(lambda:[0,0,0,0])
for (w,c),v in S.items():
    d=collections.defaultdict(list); [d[day(s)].append(s) for s in v]
    # forward: lags taken from OTHER workflows only
    t=0; pred=collections.Counter()
    for s in v:
        if s>t: t=s+lag_at(s,w)*H; pred[day(s)]+=1
    act=collections.Counter(day(r["est"]) for r in OK if r["wf"]==w and r["line"]==c)
    for x,ss in d.items():
        if x>="2026-12-01" and wk(x):
            f=fr[len(ss)]; f[0]+=1; f[1]+=len(ss); f[2]+=act[x]; f[3]+=pred[x]
res["dec_by_line_frequency"]={k:dict(line_sessions=v[0],slots=v[1],runs=v[2],runs_per_line_session=round(v[2]/v[0],2),share=round(v[2]/v[1],3),runs_predicted_one_waiting_fire=v[3]) for k,v in sorted(fr.items())}
res["single_line_workflows"]={w:dict(slots=len(S[k]),runs=len([r for r in OK if r["wf"]==w]),dec=three([r for r in OK if r["wf"]==w and "2026-12-01"<=day(r["est"])<="2026-12-23"])) for w in("store-bars","primary-candidates","tags1","discover") for k in S if k[0]==w}
res["by_workflow_dec"]={w:dict(slots=sum(1 for s,a,c in slots if a==w and day(s)>="2026-12-01"),runs=len(x),lag=three(x)) for w in sorted(near) for x in [[r for r in OK if r["wf"]==w and day(r["est"])>="2026-12-01"]]}
# when it broke
a=sorted(OK,key=lambda r:r["est"]); 
res["break"]=dict(last_good=[(r["wf"],e(r["est"]).isoformat(),e(r["t"]).isoformat(),round(r["lag"],2)) for r in a if r["lag"]<2 and day(r["est"])<"2026-11-06"][-6:],first_bad=[(r["wf"],e(r["est"]).isoformat(),e(r["t"]).isoformat(),round(r["lag"],2)) for r in a if r["lag"]>=2][:6],later_lags_under_2h=sum(r["lag"]<2 for r in a if day(r["est"])>="2026-11-06"and wk(day(r["est"]))))
g=collections.defaultdict(list)
for k,v in fl.items(): g[k[2]].append(v)
allg=collections.defaultdict(list)
for r in OK: allg[day(r["est"])].append(r["lag"])
res["per_session_median_lag_h"]={d:[round(st.median(v),2),len(v)] for d,v in sorted(allg.items())}
# silent stretches
T=sorted(r["t"] for r in R); su=sorted(s for s,_,_ in slots); G=[]
for x,y in zip(T,T[1:]):
    du=su[bisect.bisect_right(su,x):bisect.bisect_left(su,y)]
    if du: G.append(dict(from_et=e(x).isoformat()[:16],to_et=e(y).isoformat()[:16],hours=round((y-x)/H,1),first_due=e(du[0]).isoformat()[:16],hours_with_work_due=round((y-du[0])/H,1),slots_due=len(du)))
res["longest_silences"]=sorted(G,key=lambda g:-g["hours_with_work_due"])[:12]
# landings in the pre-open window
jobs={j["run_id"]:j["jobs"] for j in json.load(open(RAW+"jobs.json"))}
days=sorted({day(s) for s in su if wk(day(s))})
def mins(t): x=e(t); return round(x.hour*60+x.minute+x.second/60,1)
pre={}
for d in days:
    L=[r for r in R if day(r["t"])==d]
    pre[d]=dict(any_0800_0930=sum(480<=mins(r["t"])<570 for r in L),trade_0800_0930=sum(480<=mins(r["t"])<570 for r in L if r["wf"]=="trade"),guard_0840_0930=sum(520<=mins(r["t"])<570 for r in L if r["wf"]=="session-guard"),
      first_trade_after_0800=min([mins(r["t"]) for r in L if r["wf"]=="trade" and 480<=mins(r["t"])<955],default=None),first_guard_after_0840=min([mins(r["t"]) for r in L if r["wf"]=="session-guard" and 520<=mins(r["t"])<=930],default=None),landed=len(L))
res["preopen"]={p:{k:sum(pre[d][k]>0 for d in days if inp(d,p)) for k in("any_0800_0930","trade_0800_0930","guard_0840_0930")}|{"trade_landing_0800_1555":sum(pre[d]["first_trade_after_0800"] is not None for d in days if inp(d,p)),"guard_landing_0840_1530":sum(pre[d]["first_guard_after_0840"] is not None for d in days if inp(d,p)),"sessions":sum(inp(d,p) for d in days)} for p in PER}
res["preopen_per_session"]=pre
tr=[r for r in R if r["wf"]=="trade" and "2026-12-01"<=day(r["t"])<="2026-12-23"]
res["dec_trade_cron_runs"]=dict(runs=len(tr),job_records=sum(r["id"] in jobs for r in tr),trade_step_ran=[(e(r["t"]).isoformat()[:16],sum(any(s[0]=="Trade" and s[1] not in("skipped",None) for s in j["steps"]) for j in jobs.get(r["id"],[])),r["concl"]) for r in tr if any(s[0]=="Trade" and s[1] not in("skipped",None) for j in jobs.get(r["id"],[]) for s in j["steps"])],conclusions=dict(collections.Counter(r["concl"] for r in tr)))
json.dump(res,open("results.json","w"),indent=1)
# simulator record
mdl={"what":"Whole-session record of GitHub cron delivery. Resample whole sessions, never single lags. events = every scheduled run that LANDED that ET day (cancelled ones included); lag_curve = [slot minute ET, lag min] for the slots DUE that session, all workflows.",
 "rule":"A line holds one waiting fire. landing = slot + lag; every later slot of the SAME line up to the landing is swallowed; the line's next fire is its first slot after the landing. Lag is shared by all workflows.",
 "slot_bounds":"slot_best = one-waiting-fire match; slot_shortest = nearest earlier slot (shortest lag); slot_in_order = k-th run to k-th slot of that session (longest lag). Landing times are observed facts and are the same under all three.",
 "caveat":"minutes are ET from midnight of the session day; slots of earlier days have the date given. Landed is not useful work.","sessions":{}}
for d in days:
    ev=[dict(land_min=mins(r["t"]),wf=r["wf"],line=r["line"],run_id=r["id"],concl=r["concl"],**({} if not r["est"] else dict(slot_best=e(r["est"]).isoformat()[:16],slot_shortest=e(r["near"]).isoformat()[:16],slot_in_order=e(r["ord"]).isoformat()[:16],lag_best_min=round(r["lag"]*60,1),lag_shortest_min=round(r["nl"]*60,1),lag_in_order_min=round(r["ol"]*60,1)))) for r in R if day(r["t"])==d]
    mdl["sessions"][d]=dict(weekday=e(ts(*map(int,d.split("-")),17)).strftime("%a"),scored=d>="2026-12-01",market_holiday=d=="2026-11-26",half_day=d=="2026-11-27",events=ev,lag_curve=sorted([mins(r["est"]),round(r["lag"]*60,1)] for r in OK if day(r["est"])==d),line_landings_for_session={f"{w} | {c}":[round((r["t"]-ts(*map(int,d.split("-")),5))/60,1) for r in OK if r["wf"]==w and r["line"]==c and day(r["est"])==d] for (w,c),v in S.items() if any(day(s)==d for s in v)})
json.dump(mdl,open("cron_model.json","w"),separators=(",",":"))
