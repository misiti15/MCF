import json, numpy as np, pandas as pd
from scipy.stats import spearmanr, norm
T="../../truth/"
sc=pd.read_csv("scores.csv"); v=pd.read_csv(T+"verdicts.csv"); tr=pd.read_csv(T+"trades.csv")
sp=json.load(open(T+"split.json"))
print("picks",len(sc),"runs",sc.run.nunique(),"dup setups",sc.setup.duplicated().sum())
print("DSR_p max",sc.DSR_p.max(),">5e-5",(sc.DSR_p>5e-5).sum())
rs=pd.read_csv("runs_summary.csv"); print("PBO run median",rs.pbo_run.median(),">0.5",(rs.pbo_run>0.5).sum())
print("corr DSR vs T_days spearman",spearmanr(sc.DSR,sc.T_days).statistic, "DSR vs n_panel",spearmanr(sc.DSR,sc.n_panel).statistic,"DSR vs RAW",spearmanr(sc.DSR,sc.RAW).statistic)
# dedupe check
print("trade dup rows",tr.duplicated(["setup","symbol","entry_time"]).sum())
fitS=set(sp["by_setup"]["fit"]); testS=set(sp["by_setup"]["test"])
sc["part"]=np.where(sc.setup.isin(testS),"test",np.where(sc.setup.isin(fitS),"fit",None))
m=sc.merge(v[["setup","verdict","group","part"]].rename(columns={"part":"vpart"}),on="setup",how="left")
print("in truth",m.vpart.notna().sum(),"part agree",(m.part==m.vpart)[m.vpart.notna()].all())
m=m[m.vpart.notna()].copy()
print("leak: groups in both fit and test", len(set(m[m.part=='fit'].group)&set(m[m.part=='test'].group)))
print("all-split groups crossing", len(set(v[v.part=='fit'].group)&set(v[v.part=='test'].group)))
def rec(lo=None,hi=None):
    t=tr[tr.setup.isin(m.setup)]
    if lo: t=t[t.date>=lo]
    if hi: t=t[t.date<hi]
    g=t.groupby("setup").agg(n=("r","size"),avg=("r","mean"),act=("date","nunique"))
    return g[(g.n>=10)&(g.act>=3)]
m["PBO_INV"]=-m.PBO
S=["RAW","RAW_T","DSR","PBO_INV","DEFL","Z"]
rng=np.random.default_rng(1)
for H,fm,tm in [("H1",m.part=="fit",m.part=="test"),("H2",m.date<"2026-11-15",m.date>="2026-11-15")]:
    fit,test=m[fm],m[tm]; thr={s:np.nanpercentile(fit[s].dropna(),100/3) for s in S}
    print(H,"fit",len(fit),"test",len(test),"fit runs",sorted(fit.run.unique())[:3],fit.date.max(),test.date.min())
    for era,(lo,hi) in {"ALL":(None,None),"PRE":(None,"2026-12-02"),"ARENA":("2026-12-02",None)}.items():
        d=test.merge(rec(lo,hi),left_on="setup",right_index=True)
        if len(d)<6: print(" ",era,len(d)); continue
        gr=d.group.values; ug=np.unique(gr)
        for s in ["RAW","DSR","Z"]:
            k=d[s].values>thr[s]; a=d.avg.values
            gap=a[k].mean()-a[~k].mean()
            bs=[];dr=[]
            for _ in range(2000):
                gs=rng.choice(ug,len(ug)); ix=np.concatenate([np.flatnonzero(gr==g) for g in gs])
                kk=k[ix]; aa=a[ix]
                kr=(d.RAW.values>thr["RAW"])[ix]
                if kk.all() or (~kk).all() or kr.all() or (~kr).all(): continue
                g1=aa[kk].mean()-aa[~kk].mean(); bs.append(g1); dr.append(g1-(aa[kr].mean()-aa[~kr].mean()))
            print(f"  {era} {s} n={len(d)} kept {a[k].mean():+.3f}({k.sum()}) cut {a[~k].mean():+.3f}({(~k).sum()}) gap {gap:+.3f} CI {np.percentile(bs,[2.5,97.5]).round(2)} dRAW CI {np.percentile(dr,[2.5,97.5]).round(2)} rho {spearmanr(d[s],a).statistic:+.2f}")
    vt=test[test.verdict.isin(["BAD","UNDECIDED","GOOD"])]
    for s in ["RAW","DSR"]:
        k=vt[s]>thr[s]; g=vt.verdict!="BAD"
        print(f"  {H} {s} verdicted {len(vt)} notBAD {g.sum()} demoted {(g&~k).sum()} BADcut {((~g)&~k).sum()}/{(~g).sum()}")
# pooled
d=m.merge(rec(),left_on="setup",right_index=True); print("pooled n>=10&3act",len(d))
for s in S: print(" pooled",s,round(spearmanr(d[s],d.avg).statistic,3))
vt=m[m.verdict.isin(["BAD","UNDECIDED","GOOD"])]; print("verdicted",vt.verdict.value_counts().to_dict())
d2=m.merge(rec(),left_on="setup",right_index=True)
print("base rate avg<=0 among these:",(d2.avg<=0).mean())
