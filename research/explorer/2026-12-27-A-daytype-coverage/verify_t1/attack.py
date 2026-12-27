"""Attacks on T1 wording/robustness. Educational only - not financial advice."""
import contextlib, io, json
with contextlib.redirect_stdout(io.StringIO()): from v import *
tg=dict(zip(S.date,S.tag)); res={}
r["ntags"]=[len({tg[d] for d in x}) for x in r.ds]
r["nflat"]=[np.mean([tg[d].endswith("0950 flat") for d in x]) for x in r.ds]
r["nullge50"]=r.nullmed>=.5
def sh(x): return dict(n=len(x),flag_all=round(100*x.flag.mean(),1),flag_test=round(100*x[x.testable].flag.mean(),1),flag_distinct=round(100*x.drop_duplicates("ds").flag.mean(),1),c50=round(100*(x['cov']>=.5).mean(),1),ncov50=int((x['cov']>=.5).sum()),med=round(x['cov'].median(),3))
gen=r.setup.str.startswith("GEN"); res["GEN"]=sh(r[gen]); res["notGEN"]=sh(r[~gen])
res["one_per_family_mean_of_families"]=dict(flag=r.groupby("fam").flag.mean().mean(),c50=(r.assign(c=r['cov']>=.5)).groupby("fam").c.mean().mean())
res["null_expect"]=dict(setups_with_null_median_ge50=int(r.nullge50.sum()),share=r.nullge50.mean(),of_low=[int((r.nullge50&(r['cov']<.5)).sum()),int((r['cov']<.5).sum())])
# average share of setups >=50% over each setup's own starts
res["avg_share_ge50_in_null"]=float(np.mean([(nulls[d][2]>=.5).mean() for d in r.ds]))
r["m"]=r.month
res["by_month"]=r.groupby("m").agg(n=("nd","size"),nd=("nd","median"),cov=("cov","median"),null=("nullmed","median"),ntags=("ntags","median"),flat=("nflat","median")).round(3).to_dict("index")
res["by_flag"]=r.groupby("flag").agg(n=("nd","size"),nd=("nd","median"),cov=("cov","median"),null=("nullmed","median"),ntags=("ntags","median"),flat=("nflat","median")).round(3).to_dict("index")
hi=r[r['cov']>=.5];lo=r[r['cov']<.5]; res["ntags_hi_lo"]=[hi.ntags.median(),lo.ntags.median()]
res["corr_cov_ntags"]=r[["cov","ntags","nd"]].corr("spearman").round(2).to_dict()
# single tag: how many setups lose >=50% if flat-open/0950 flat not repeated
big="flat-open / 0950 flat"; b=r.ds.map(lambda x:sum(tg[d]==big for d in x)); res["bigtag"]=dict(share_setups_2plus=float((b>=2).mean()),pass50_without=int(((r['cov']>=.5)&(b<2)).sum()),low_with=int(((r['cov']<.5)&(b>=2)).sum()))
dec=S[S.date.isin([d for d in live if d>="2026-11-16"])]; res["bigtag_days"]={k:[int(((S.tag==big)&S.date.between(a,z)).sum()),int(S.date.between(a,z).sum())] for k,a,z in (("Oct","2026-10-06","2026-10-30"),("Nov","2026-10-31","2026-11-30"),("Dec","2026-12-01","2026-12-24"))}
# worst case: near-duplicate traded-date sets (Jaccard>=.8 greedy)
u=r.drop_duplicates("ds"); keep=[]
for d in sorted(u.ds,key=len,reverse=True):
    a=set(d)
    if all(len(a&k)/len(a|k)<.7 for k in keep): keep.append(a)
k=u[u.ds.map(lambda d:set(d) in keep)]; res["jaccard70_unique"]=sh(k)
c=pd.read_csv(H+"/../t1_coverage/coverage.csv"); res["csv_cols"]=list(c.columns); res["csv_n"]=len(c)
json.dump(res,open(H+"/attack.json","w"),indent=1,default=lambda x:x.item() if hasattr(x,"item") else str(x))
for a,b in res.items(): print(a,b)
