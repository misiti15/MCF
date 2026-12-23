"""Skeptic cross-track checks. Live run 1 unless PROJECTION. Research only. Educational only - not financial advice."""
import re, json, os, numpy as np, pandas as pd
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b=pd.read_csv(f"{B}/data/setup_sessions.csv.gz"); b=b[(b.account!="graveyard")&(b.seat_inferred==0)]
s=pd.read_csv(f"{B}/data/signals_arena.csv.gz",low_memory=False); s=s[s.account!="graveyard"]
t=pd.read_csv(f"{B}/data/trades.csv.gz"); t=t[t.account!="graveyard"]
sm=pd.concat([t[["setup","side"]],s[["setup","side"]]]).drop_duplicates().groupby("setup").side.agg(lambda x:"both" if x.nunique()>1 else "long" if x.iloc[0]>0 else "short").to_dict()
side=lambda x:(re.findall(r"(?:^|[-_])(long|short)(?=[-_]|$)",x) or [sm.get(x,"unknown")])[-1]
win=lambda x:(re.findall(r"-(OPEN|AM|LAM|MID|LUNCH|PM|LATE)(?=-)",x) or ["NA"])[0]
b["fam"]=[f"GEN {win(x)} {side(x)}" if f=="GEN" else f for x,f in zip(b.setup,b.family)]
O={}; ar=b[b.date>="2026-12-02"]; A=ar[ar.date<="2026-12-11"]; H=ar[ar.date>="2026-12-14"]
# 1 T1 vs T3 vs accel
s["fx"]=s.bucket.isin(["lot_cap","opposite_side","halted","halt","shock","already_in_symbol","twin","slots","buying_power"])|(s.reason=="daily loss limit")
s["hl"]=s.fx&~s.bucket.isin(["lot_cap","opposite_side"]); s["sub"]=s.bucket=="submitted"
k=["account","setup","date"]; ar=ar.merge(s.groupby(k)[["fx","hl"]].any().reset_index(),on=k,how="left").fillna({"fx":False,"hl":False})
ar["w"]=np.where(ar.date<="2026-12-11","A","H"); si=ar[(ar.active==0)&ar.fx.astype(bool)]
O["silent_fixable"]={w:int((si.w==w).sum()) for w in "AH"}; O["silent_fixable_nonGENacct"]=int((si.account!="gen").sum())
u=s[s.date>="2026-12-14"].groupby(k+["symbol","side"])[["fx","sub"]].any().reset_index(); u["blk"]=u.fx&~u["sub"]
u=u.merge(H[k+["active"]],on=k); O["hold_units"]={int(a):[len(g),int(g.blk.sum())] for a,g in u.groupby("active")}
x=ar[ar.date<="2026-12-21"]; O["accel_window_silent_seated_active_per_session"]=[1-x.active.mean(),len(x)/14,x.active.sum()/14]
O["per_session"]={d:[len(g),int(g.active.sum())] for d,g in ar.groupby("date")}
g=ar[ar.account=="gen"]; O["gen_silent_halt"]=int(((g.active==0)&g.hl.astype(bool)).sum())
# 2 T4 x T5: effective active days of 40 added seats (PROJECTION); family rho from T5 results
r5=json.load(open(f"{B}/t5_newinfo/results.json")); tab=r5["eligible_family_table"]; O["t5_row"]=(tab[0] if isinstance(tab,list) else dict(list(tab.items())[:1]))
rows=tab if isinstance(tab,list) else [dict(v,family=q) for q,v in tab.items()]
key=[c for c in rows[0] if "rho" in c.lower()]; O["rho_keys"]=key
def rho(f):
    for r in rows:
        if r.get("family",r.get("fam"))==f: return max(0,r[key[0]])
    return .252
ns=7; m=H.groupby("fam").active.sum()/ns; mix=H.fam.value_counts(normalize=True)*40; rt=H.groupby("fam").active.mean()
def eff(m,common=None):
    z=m.copy(); r=pd.Series({f:rho(f) if common is None else common for f in m.index}); return (z/(1+(z-1).clip(lower=0)*r)).sum()
top=["RW3","RW5","L3"]; hr=H[H.fam.isin(top)]; add=pd.Series(0.,index=m.index); add[top]=hr.fam.value_counts(normalize=True)[top]*40*rt[top]
gen3=["GEN PM short","GEN LUNCH long","GEN MID long"]; ag=pd.Series(0.,index=m.index); gh=H[H.fam.isin(gen3)]; ag[gen3]=gh.fam.value_counts(normalize=True)[gen3]*40*rt[gen3]
for nm,c in (("own_rho",None),("pooled_0.252",.252)):
    e0=eff(m,c); O["PROJECTION_eff_"+nm]=dict(now=e0,same_mix=eff(m+mix*rt,c),best3=eff(m+add,c),gen3=eff(m+ag,c),raw_now=m.sum(),raw_mix=(m+mix*rt).sum(),raw_best3=(m+add).sum())
# 3 does a family rate predict setups that were NOT in it? prior family rate -> new setup's first <=15 testing sessions
b=b.sort_values("date"); first=b.groupby("setup").date.min(); out=[]
for q,d in first.items():
    if d<="2026-10-13": continue
    p=b[b.date<d]; pf=p[p.fam==b[b.setup==q].fam.iloc[0]]; y=b[b.setup==q].head(15)
    if len(pf)>=10 and len(y)>=5: out.append((q,d,y.fam.iloc[0],pf.active.mean(),p.active.mean(),y.active.mean(),len(y)))
n=pd.DataFrame(out,columns="setup first fam prior glob y n".split()); rng=np.random.default_rng(1223)
def sc(z): 
    return dict(n=len(z),families=z.fam.nunique(),spearman=z.prior.corr(z.y,method="spearman"),mae_fam=(z.y-z.prior).abs().mean(),mae_glob=(z.y-z.glob).abs().mean())
def ci(z):
    g=[q for _,q in z.groupby("fam")]; v=[]
    for _ in range(1000):
        q=pd.concat([g[i] for i in rng.integers(0,len(g),len(g))]); v.append((q.prior.corr(q.y,method="spearman"),(q.y-q.prior).abs().mean()-(q.y-q.glob).abs().mean()))
    return np.nanpercentile(np.array(v),[2.5,97.5],axis=0).T.tolist()
O["new_setup_family_prediction"]={nm:dict(sc(z),ci_famcluster_rho_maediff=ci(z)) for nm,z in (("all",n),("GEN",n[n.fam.str.startswith("GEN")]),("nonGEN",n[~n.fam.str.startswith("GEN")]),("first_seated_from_1202",n[n["first"]>="2026-12-02"]))}
O["new_top3"]=n[n.fam.isin(top)][["setup","first","y"]].values.tolist()
O["arena_gen_vs_other_family"]={str(kx):[len(g),float(g.active.mean())] for kx,g in ar.groupby(ar.family=="GEN")}
json.dump(O,open(f"{B}/skeptic/results.json","w"),indent=1,default=str); print(json.dumps(O,indent=1,default=str))
