# WK-02 evidence: input = TSV from `gh api repos/<owner>/<repo>/actions/workflows/watchdog.yml/runs` (id, created_at, run_started_at, event, status, conclusion, actor, triggering_actor). Read-only.
import pandas as pd,sys
d=pd.read_csv(sys.argv[1],sep="\t",header=None,names="id created started event status concl actor trig".split())
d["t"]=pd.to_datetime(d.created).dt.tz_convert("America/New_York")
d["day"]=d.t.dt.strftime("%Y-%m-%d")
print(d.event.value_counts().to_dict(), d.actor.value_counts().to_dict())
half={"2026-12-24":"13:00"}
rows=[]
for day,g in d.groupby("day"):
    if g.t.iloc[0].weekday()>=5: continue
    close=pd.Timestamp(f"{day} {half.get(day,'16:00')}",tz="America/New_York")
    o=pd.Timestamp(f"{day} 09:35",tz="America/New_York"); e=pd.Timestamp(f"{day} 16:06",tz="America/New_York")
    w=g[(g.t>=o)&(g.t<e)].sort_values("t")
    if len(w)<3: print(day,"in-window",len(w)); continue
    wd=w[w.event=="workflow_dispatch"]
    ts=list(w.t); gaps=[(b-a).total_seconds()/60 for a,b in zip(ts,ts[1:])]
    rows.append(dict(day=day,n_window=len(w),n_dispatch=len(wd),n_sched=int((w.event=="schedule").sum()),first=ts[0].strftime("%H:%M"),last=ts[-1].strftime("%H:%M:%S"),
      last_dispatch=wd.t.max().strftime("%H:%M") if len(wd) else "-",max_gap=round(max(gaps),1),uncovered_to_1606=round((e-ts[-1]).total_seconds()/60,1),
      ok_1555=ts[-1]>=pd.Timestamp(f"{day} 15:55",tz="America/New_York"),disp_all_day=int((g.event=="workflow_dispatch").sum())))
r=pd.DataFrame(rows); print(r.to_string()); r.to_csv("sessions.csv",index=False)
