"""PROJECTION (not a measurement): reps-gate arrivals per seat under queue order by predicted active rate.
Uses OOT (H-B) GEN setups: predicted by M2 (screen day-rate, frozen at generation); actual Live rate/trades."""
import json, numpy as np, pandas as pd, subprocess, io
d=pd.read_csv("pred_HB.csv",index_col=0); g=d[d.has_screen>0].copy()
g["tps"]=g["T"]/g.S                       # trades per seat-session (Live)
g["N"]=np.maximum(15/g.rate.clip(lower=1e-3), 30/g.tps.clip(lower=1e-3))   # seat-sessions to reps at this pace
g["arr_per_seat_week"]=5/g.N
g["q"]=pd.qcut(g.pred_M2.rank(method="first"),4,labels=False)
rows=[]
for q,x in g.groupby("q"):
    rows.append(dict(quartile=int(q)+1,n=len(x),pred=round(x.pred_M2.mean(),3),actual_rate=round(x.rate.mean(),3),
        median_N=round(x.N.median(),1),mean_arr_per_seat_week=round(x.arr_per_seat_week.mean(),4)))
allm=g.arr_per_seat_week.mean(); top=g[g.q>=2].arr_per_seat_week.mean(); topq=g[g.q==3].arr_per_seat_week.mean()
# bootstrap ratio top-half / all
rng=np.random.default_rng(3); rb=[]
for _ in range(2000):
    s=g.sample(len(g),replace=True,random_state=int(rng.integers(1e9)))
    rb.append(s[s.q>=2].arr_per_seat_week.mean()/s.arr_per_seat_week.mean())
# candidate supply: GEN-POOL-1222 per_day vs placed picks per_day (frequency only)
R="origin/claude/charming-mccarthy-i3rhhr"
pool=pd.read_csv(io.StringIO(subprocess.run(["git","-C","/home/user/MCF","show",f"{R}:research/gen_pool_1222/pool.csv"],capture_output=True,text=True).stdout))
gs=pd.read_csv("gen_screen.csv")
out={"label":"PROJECTION from Live OOT GEN setups (first seated >= 11-15), not a measurement",
 "quartiles_by_pred":rows,"arr_per_seat_week_all":round(allm,4),"top_half":round(top,4),"top_quartile":round(topq,4),
 "ratio_top_half_vs_all":round(top/allm,3),"ratio_ci":[round(float(np.percentile(rb,2.5)),3),round(float(np.percentile(rb,97.5)),3)],
 "pool_per_day_median":round(pool.per_day.median(),3),"pool_per_day_q75":round(pool.per_day.quantile(.75),3),"pool_n":len(pool),
 "picks_per_day_median":round(gs.screen_per_day.median(),3),
 "pool_share_above_picks_q75_per_day":round(float((pool.per_day>gs.screen_per_day.quantile(.75)).mean()),3)}
# arena baseline arithmetic
seats=176; arr=19.3
out["baseline_arr_per_seat_week"]=round(arr/seats,4)
# CPU budget per runner at a 60 s cadence (weak inputs, stated)
out["cpu"]={"live_s_per_setup_per_poll":1.1,"note":"6-point fit, corr 0.43, one snapshot per runner (weak)",
 "setups_per_new_runner_at_60s":int(60/1.1),"shadow_only_s_per_setup_per_scanned_poll":[0.8,1.0],
 "existing_runner_poll_s":[35,68],"headroom_existing":"none at the 60 s cadence (18-54% of gaps > 75 s)"}
n_new=int(60/1.1)
out["policy_i_per_new_runner"]={"random_GEN_fill":round(n_new*allm,2),"top_half_pred_fill":round(n_new*top,2),"top_quartile_fill":round(n_new*topq,2),
 "per_week_vs_baseline_19.3":"see summary"}
json.dump(out,open("projection.json","w"),indent=1); print(json.dumps(out,indent=1))
