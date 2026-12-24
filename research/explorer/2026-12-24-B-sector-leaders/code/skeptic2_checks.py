"""B4 skeptic 2: independent statistics checks on the frozen primary and finalists, power by planted effects (FIT copy), T2 BH.
All extra cuts are post hoc diagnostics, not configs. Educational only - not financial advice."""
import json, itertools
import numpy as np, pandas as pd, lib
CS=(630,690,780); H=["2020-03-09","2020-03-12","2020-03-16","2020-03-18"]; out={}; r=lambda x:round(float(x),3)
D=lib.load("ALL"); D=D[D.c.isin(CS)&(D.group=="CORE")].copy(); P={l:lib.pick(D,l) for l in ("leader","laggard")}
def prim(P,entry="e"):
    z={}
    for l,p in P.items():
        q=p.set_index(["date","c"]); z[l]=pd.DataFrame(dict(g=lib.gross(q,"hed","eod",entry),k=q.cost_h,sf=q.cost_h_sf,own=q.cost,ownsf=q.cost_sf,b=q.beta,spyk=q.cost_h-q.cost,r=q.r_unit,sym=q.sym))
    j=z["leader"].join(z["laggard"],lsuffix="_a",rsuffix="_b",how="inner").dropna()
    j["m"]=j.g_a-j.g_b; j["K"]=j.k_a+j.k_b; j["Ksf"]=j.sf_a+j.sf_b
    j["Knet"]=j.own_a+j.own_b+(j.spyk_a/j.b_a)*(j.b_a-j.b_b).abs()      # one net SPY leg only
    j["mR"]=j.g_a/j.r_a-j.g_b/j.r_b
    return j
def ln(x):
    m,se,t=lib.nw_t(x.m); return dict(n=len(x),m=r(m),t=r(t),lo=r(m-1.96*se),hi=r(m+1.96*se),K=r(x.K.mean()),Ksf=r(x.Ksf.mean()),Knet=r(x.Knet.mean()),mR=r(x.mR.mean()),fade_net=r(-m-x.K.mean()),fade_Knet=r(-m-x.Knet.mean()),fade_sf=r(-m-x.Ksf.mean()),m_wo_worst2=r(np.sort(x.m)[2:].mean()),m_wo_best2=r(np.sort(x.m)[:-2].mean()))
j=prim(P); a=j.drop(columns=["sym_a","sym_b"]).groupby("date").mean(); i=a.index
CUT=dict(ALL=i>"",FIT=i<"2022",UNSEEN=i<"2021",VALID=(i>="2022")&(i<"2025"),TEST=i>="2025",VT=i>="2022")
out["primary"]={k:ln(a[w]) for k,w in CUT.items()}
f,v=a.m[i<"2022"],a.m[i>="2022"]; (m1,s1,_),(m2,s2,_)=lib.nw_t(f),lib.nw_t(v); out["FIT_vs_VT_diff"]=dict(d=r(m2-m1),t=r((m2-m1)/np.hypot(s1,s2)))
out["late_VT"]=[r(x) for x in lib.nw_t(prim(P,"late").groupby("date").m.mean().loc["2022":])]
out["per_c_VT"]={c:[r(x) for x in lib.nw_t(j.m.xs(c,level="c").loc["2022":])] for c in CS}
# who drives 2026
y=j.loc["2026":]; out["2026_top_pairs"]={}
for s in "ab":
    g=(y["g_"+s]*(1 if s=="a" else -1)).groupby(y["sym_"+s]).agg(["sum","size"]); g["share"]=g["sum"]/y.m.sum(); out["2026_top_pairs"][s]=g.sort_values("sum").round(2).head(4).to_dict("index")
o=np.sort(a.m.loc["2026":]); out["2026"]=dict(wo_worst1=r(o[1:].mean()),wo_worst2=r(o[2:].mean()),wo_worst5=r(o[5:].mean()),median=r(np.median(o)),n=len(o))
# finalists: drift split (exact: outright = hedged + beta x SPY)
fin={}
for l,s in (("leader",-1),("laggard",-1)):
    p=P[l]; p=p[(p.c==780)&(p.z.abs()>=2)].set_index("date"); G=s*lib.gross(p,"out","60"); h=s*lib.gross(p,"hed","60"); ok=G.notna(); p,G,h=p[ok],G[ok],h[ok]; ix=G.index; e={}
    for k,w in dict(FIT=ix<"2022",FIT_no2020=(ix<"2022")&(ix.str[:4]!="2020"),VT=ix>="2022",ALL=ix>"").items():
        q=lib.summary(h[w]); b=lib.summary((G-h)[w]); n=lib.summary((G-p.cost)[w]); e[k]=dict(n=q["n"],outright_gross=r(G[w].mean()),hedged=r(q["mean"]),hedged_t=r(q["t"]),hedged_wo2=r(q["wo2"]),spy_part=r(b["mean"]),spy_part_t=r(b["t"]),net=r(n["mean"]),net_t=r(n["t"]),net_median=r((G-p.cost)[w].median()),cost_h=r(p.cost_h[w].mean()),cost_h_sf=r(p.cost_h_sf[w].mean()))
    n=(G-p.cost).loc[:"2021-12-31"]; o=n.sort_values(ascending=False); e["FIT_top5_days"]=o.head(5).round(1).to_dict(); e["days_removed_to_reach_zero"]=int((o[::1].sum()-o.cumsum()>0).sum()+1)
    fin[l]=e; fin.setdefault("_s",{})[l]=(G-p.cost)
S=fin.pop("_s"); jj=pd.concat(S,axis=1).dropna(); fin["overlap"]=dict(shared_days=len(jj),corr=r(jj.corr().iloc[0,1])); out["finalists"]=fin
# planted effect on a copy of FIT: +X bp to the leader's own return from entry on (all exits)
F=D[D.date<"2022"].copy(); pl=[]; idx=P["leader"].index.intersection(F.index)
def grid(d,only="leader"):
    Q=lib.pick(d,only); R=[]
    for c,form,st,ho,dr in itertools.product(CS,("out","hed"),(0,1),("60","eod"),("follow","fade")):
        p=Q[(Q.c==c)&((Q.z.abs()>=2)|(st==0))]; n=(lib.side(only,dr)*lib.gross(p,form,ho)-(p.cost_h if form=="hed" else p.cost)).dropna(); q=lib.summary(n); yy=p.loc[n.index].date.str[:4].value_counts()
        R.append((form,f"{c}|{form}|{'strong' if st else 'every'}|{ho}|{dr}",q["mean"],q["t"],min(yy.get(k,0) for k in ("2017","2018","2019","2020","2021"))))
    G=pd.DataFrame(R,columns="form cfg net t mn".split()); b=G.loc[G.groupby("form").t.idxmax()]; b["ok"]=(b.net>0)&(b.mn>=40); return b.round(2).to_dict("records")
for X in (0,5,10,15):
    d=F.copy(); 
    for k in ("60","eod"): d.loc[idx,f"f_e_{k}"]+=X/1e4
    q=prim({l:lib.pick(d,l) for l in P}).groupby("date")[["m","K"]].mean(); m,se,t=lib.nw_t(q.m); pl.append(dict(planted=X,primary_m=r(m),primary_t=r(t),lo=r(m-1.96*se),hi=r(m+1.96*se),K=r(q.K.mean()),leader_best=grid(d)))
out["planted_leader_FIT"]=pl
# per-pick exits: power of PASS bar per cell on VT: SE of the hedged every-day rule
p=P["leader"]; z=(lib.gross(p,"hed","eod")-p.cost_h); 
out["SE_VT_leader_everyday_per_c"]={c:r(lib.summary(pd.Series(z[(p.c==c)&(p.date>="2022")]))["se"]) for c in CS}
# T2 BH
t=pd.read_csv(lib.RES+"/t2_fit.csv"); pc=[c for c in t if c in("p","p_value","pval")][0]; ps=np.sort(t[pc]); out["T2"]=dict(n=len(t),min_p=r(ps[0]),min_q=r(min(ps*len(ps)/np.arange(1,len(ps)+1))),n05=int((ps<.05).sum()))
g=pd.read_csv(lib.RES+"/t1_grid_fit.csv"); out["grid"]=dict(n=len(g),pos=int((g.full_bp>0).sum()),posR=int((g.full_R>0).sum()),pos_list=g[g.full_bp>0][["config","full_bp","full_t","full_R"]].to_dict("records"),lowcost_pos=g[g.sf_bp>0].cell.value_counts().to_dict())
t3=pd.read_csv(lib.RES+"/t3_fit.csv"); out["t3_n"]=len(t3)
json.dump(out,open(lib.RES+"/skeptic2_checks.json","w"),indent=1); print(json.dumps(out,indent=None,separators=(",",":")))
# ---- part 2: where the 2022+ reversal sits, twin of the leader fade by year / entry, T2 spot rebuild
ex={}; ex["gap_by_month_2026"]=a.m.loc["2026":].groupby(a.m.loc["2026":].index.str[:7]).mean().round(1).to_dict()
v=a.m.loc["2022":]; q=v.groupby(v.index.str[:7]).sum().sort_values(); ex["VT_months"]=dict(n=len(q),neg=int((q<0).sum()),worst3=q.head(3).round(0).to_dict()); w=v[~v.index.str[:7].isin(q.index[:3])]; ex["VT_wo_worst3_months"]=[r(x) for x in lib.nw_t(w)]
ex["VT_wo_2026"]=[r(x) for x in lib.nw_t(v[v.index<"2026"])]
jv=j.loc["2022":]; ex["VT_wo_sym"]={s:[r(x) for x in lib.nw_t(jv[(jv.sym_a!=s)&(jv.sym_b!=s)].groupby("date").m.mean())][::2] for s in ("XLK","XLE","XLC")}
c13=jv.xs(780,level="c"); ex["c13_VT"]=dict(gross=r(c13.m.mean()),K=r(c13.K.mean()),Knet=r(c13.Knet.mean()),Ksf=r(c13.Ksf.mean()),R=r(c13.mR.mean()))
p=P["leader"]; p=p[(p.c==780)&(p.z.abs()>=2)].set_index("date"); ex["leader_fade_twin_entries"]={e:{k:[r(x) for x in (lambda s:(s["mean"],s["t"]))(lib.summary(-lib.gross(p,"hed","60",e)[w]))] for k,w in dict(ALL=p.index>"",VT=p.index>="2022").items()} for e in ("e","imm","late")}
g=-lib.gross(p,"hed","60"); ex["leader_fade_twin_by_year"]=g.groupby(g.index.str[:4]).mean().round(1).to_dict()
T=lib.load("FIT"); s=T[(T.sym=="XLP")&(T["cover"]>=.95)&T.z30.notna()&T.c.isin([630,660,690,720,750,780,810,840,870])].dropna(subset=["m30","m_e_60"]); X=np.column_stack([s.z30,s.m30]+[(s.c==c).astype(float) for c in sorted(s.c.unique())]); yy=s.m_e_60.to_numpy()*1e4; B=np.linalg.solve(X.T@X,X.T@yy); u=X*(yy-X@B)[:,None]; U=pd.DataFrame(u).groupby(s.date.values).sum().to_numpy(); I=np.linalg.inv(X.T@X); V=I@(U.T@U)@I
ex["T2_XLP60"]=dict(rows=len(s),coef=r(B[0]),t=r(B[0]/np.sqrt(V[0,0])))
out["part2"]=ex; json.dump(out,open(lib.RES+"/skeptic2_checks.json","w"),indent=1); print("PART2",json.dumps(ex,separators=(",",":")))
