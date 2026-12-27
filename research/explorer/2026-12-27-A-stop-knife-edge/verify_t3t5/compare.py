"""A16 verify T3/T5: row-by-row comparison with t3_record and t5_decisions, plus stress checks. Educational only - not financial advice.
usage: compare.py <scratchpad dir> <study folder F> <repo> <out dir>"""
import sys, json, sqlite3, glob, numpy as np, pandas as pd
B,F,M,O=sys.argv[1:5]; SV=sys.argv; sys.argv=["x",B,O]; sys.path.insert(0,O); import own_t3 as A
sys.argv=["x",B,F+"/../2026-12-24-A-seat-use/data/trades.csv.gz",M+"/research/ledger.jsonl",M+"/docs/live/footrace.json",M+"/docs/live/arena_reps.json",O]; import own_t5 as Z
res={}
m=A.run(A.R); t=pd.read_csv(F+"/t3_record/setups.csv").set_index("setup"); m=m.set_index("setup"); assert set(m.index)==set(t.index); t=t.loc[m.index]
P=dict(days="traded_days",n="trades",knife="knife_days",unc_days="knife_days_partly_uncovered",avg="avg_r",wo="avg_r_wo_best",se="se",p5="stop_lo",p95="stop_hi",wo5="wo_best_lo",wo95="wo_best_hi",ratio="ratio",best_share="best_day_share",day_t="day_t")
res["t3_max_abs_diff"]={a:round(float((m[a].astype(float)-t[b].astype(float)).abs().max()),5) for a,b in P.items()}
res["t3_na_mismatch"]=int((m.best_share.isna()!=t.best_day_share.isna()).sum())
res["t3_pass_diff"]=m.index[m.pas!=t.b2_pass].tolist(); res["t3_flip_diff"]=m.index[(m.flip_a!=t.flip_avg)|(m.flip_w!=t.flip_wo_best)].tolist()
d=(m.ratio-t.ratio).abs(); res["t3_ratio_rows_over_0.001"]={k[:40]:[round(m.ratio[k],4),round(t.ratio[k],4),int(m.combos[k])] for k in d.index[d>.001]}
k=m.knife>0; u=m.unc_days>0; fl=m.flip_a|m.flip_w
res["split"]={"fully":[int(m.pas[k&~u].sum()),int((k&~u).sum()),int(fl[k&~u].sum())],"partly":[int(m.pas[u].sum()),int(u.sum()),int(fl[u].sum())]}
ea=t.ratio_earlier_side_only_Live; e=A.run(A.R,vers=["R0","S1-","S2-","S3-"]).set_index("setup"); res["earlier_ratio_max_diff"]=round(float((e.ratio-ea).abs().max()),5); res["earlier_knife_live_days"]=int(e.knife.sum())
# single shift
W={}
for v in A.CORE[1:]:
    q=0
    for s,g in A.R[(A.R.version==v)&A.R.setup.isin(A.QUAL)].groupby("setup"):
        c=g[(g.changed==1)&(g.unc==0)]
        if not len(c): continue
        dt,dn=(c.total-c.live_total).sum(),(c.added-c.removed).sum(); a0,n0=m.avg[s],m.n[s]; q+=abs((a0*n0+dt)/(n0+dn)-a0)/m.se[s]>.25
    W[v]=int(q)
res["single_shift"]=W
# S5 from T2's table (S5 not independently covered here)
D=pd.read_csv(F+"/t2_sim/days.csv.gz"); D=D.assign(unc=1-D.covered,added=D.n_added,removed=D.n_removed,total=D.total_r,live_total=D.live_total_r); res["with_S5_T2table"]=A.summ(A.run(D,vers=A.CORE+["S5"]))
J={k:v for k,v in A.summ(A.run(D)).items() if k!="flip_names"}; res["main_on_T2_table"]=J
# impossible day removed (at e-1 the setup held nothing and V = 0)
bad=(A.R.setup=="NM-AR-AM-gapdown-capitulation-long")&(A.R.date=="2026-12-10")&(A.R.version=="S1-"); RB=A.R[~bad]; RNB=A.RN[~bad.values] if len(A.RN)==len(A.R) else None
res["wo_impossible"]={"core":A.summ(A.run(RB)),"earlier_only":A.summ(A.run(RB,vers=["R0","S1-","S2-","S3-"])),"no_1224":A.summ(A.run(RB,drop=("2026-12-24",))),"no_unknown":A.summ(A.run(RNB)),"earlier_only_without_S1-":A.summ(A.run(A.R,vers=["R0","S2-","S3-"]))}
p=pd.read_parquet(B+"/data/paths.parquet"); q=p[(p.account=="testing2")&(p.date=="2026-12-10")&(p.setup=="NM-AR-AM-gapdown-capitulation-long")].sort_values("t"); res["NM_AR_first_polls"]=q.head(3)[["t","closed","open","nlots"]].astype(str).values.tolist()
s=pd.read_parquet(B+"/data/signals.parquet"); q=s[(s.account=="testing2")&(s.day=="2026-12-10")&(s.strategy=="NM-AR-AM-gapdown-capitulation-long")&(s.status=="submitted")]; res["NM_AR_entry_ts"]=[q.ts.min(),q.ts.max(),len(q),int(q.ts.str[:19].nunique())]
po=pd.read_parquet(B+"/data/polls.parquet"); q=po[(po.account=="testing2")&(po.date=="2026-12-10")].sort_values("t").t.astype(str).tolist(); i=[j for j,z in enumerate(q) if z[:19]==str(pd.Timestamp(res["NM_AR_entry_ts"][0]).tz_convert("UTC").floor("s"))[:19]]; res["NM_AR_polls_around"]=q[max(i[0]-1,0):i[0]+3] if i else None
l=pd.read_pickle(B+"/vt2_l.pkl"); q=l[(l.setup=="NM-HL-T75-pm-long")&(l.date=="2026-12-10")]; res["NM_HL_lots"]=q[["version","what","r","why","unk"]].astype(str).values.tolist()
# T5 rows
o=json.load(open(O+"/own_t5.json"))["moves"]; T=json.load(open(F+"/t5_decisions/results.json")); td={(e["setup"],e["cutoff"],e["rule"]):e for e in T["decisions"]}; NM={"EXIT":"FOOTRACE-EXIT","RETIRE":"RETIRE-R3","FLOOR":"GYH-FLOOR"}
mx=0; dif=[]; sh=[]
for r in o:
    e=td[(r["setup"],r["cut"],NM[r["rule"]])]
    if e["knife_days"]!=r["knife"]: dif.append(("knife",r["setup"],r["cut"]))
    for a,b in (("base","live"),("lo","low"),("hi","high")):
        if a in r:
            for k1 in ("n","days","total","avg","wo","t","last10","last5"):
                x=abs(r[a][k1]-e[b][k1]); mx=max(mx,x)
                if x>1e-3: dif.append((r["setup"][:30],r["cut"],b,k1,r[a][k1],e[b][k1]))
    if r["knife"]: sh.append(abs(r["mix_other"]-e["draw_share_other_answer"]))
res["t5_rows"]=dict(n=len(o),max_abs=mx,diff=dif,max_draw_share_gap=max(sh))
# scan of 12-24 and past dates: own pools
ss=pd.read_csv(F+"/../2026-12-24-A-seat-use/data/setup_sessions.csv.gz",low_memory=False); reps=json.load(open(M+"/docs/live/arena_reps.json"))["setups"]
now=ss[(ss.date=="2026-12-24")&(ss.account!="graveyard")&(ss.seat_inferred==0)]; ex=ss[(ss.date>"2026-12-18")&(ss.date<="2026-12-24")&(ss.account!="graveyard")].groupby("setup").agg(d=("date","nunique"),s=("signals","sum"))
st={}
for rule in ("EXIT","RETIRE","FLOOR"):
    pool=set(now.setup)-(set(now[now.account=="primary"].setup) if rule=="RETIRE" else set())
    if rule=="RETIRE":
        ld=sorted(ss.date.unique())[-4:]; pool|=set(ss[ss.date.isin(ld)&(ss.account=="graveyard")].setup)-set(now[now.account=="primary"].setup)
    c=[]
    for x in pool:
        if x not in Z.DAY: continue
        ad=(reps.get(x,{}).get("active_days") or 0)+(ex.d.get(x,0)); sg=(reps.get(x,{}).get("signals") or 0)+(ex.s.get(x,0))
        if rule!="RETIRE" and ad<15: continue
        if rule=="EXIT" and (sg/ad<.5 or x in __import__("mcf.report.footrace",fromlist=["x"]).ADMITTED_1120): continue
        c.append(Z.judge(x,"2026-12-24",rule)|{"s":x})
    st[rule]=dict(checked=len(c),knife=sum(z["knife"]>0 for z in c),met=[z["s"][:42] for z in c if z["met"]],can_change=[z["s"][:42] for z in c if z.get("mix_other",0)>0 or z.get("met_lo",z["met"])!=z["met"] or z.get("met_hi",z["met"])!=z["met"]])
res["t5_status_1224"]=st
for a,c,r in (("CWT14-failbrk-orl-p10-long-WB5","2026-12-18","EXIT"),("CWT14-failbrk-pdl-p10-lowvol-long-WB3","2026-12-08","FLOOR"),("RW3-gapdn-rsi5pop-flowsell-short-FD-WB4","2026-12-18","FLOOR")):
    j=Z.judge(a,c,r); res.setdefault("reverse",[]).append([a,c,j["met"],j["met_lo"],round(j["mix_other"],3),{k:[round(j[w][k],3) for w in ("base","lo","hi")] for k in ("avg","wo","t","shr")}])
json.dump(res,open(O+"/results.json","w"),indent=1,default=str)
for a,b in res.items(): print(a,":",b)
