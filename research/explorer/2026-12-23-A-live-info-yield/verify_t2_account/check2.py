"""Follow-ups to check.py: GEN-only spread, identifiability of the account share, halts, injected-effect power. Live. Educational only."""
import re,json
src=open(__file__.replace("check2","check")).read().split('r,sdv=gaps(a)')[0]; exec(src)
src2=open(__file__.replace("check2","check")).read(); exec("def perm("+src2.split("def perm(")[1].split('out["perm_side"]')[0])
o={}
G=a[a.gen==1]; r,_=gaps(G); o["GEN_only_gaps"]={k:[int((G.account==k).sum()),int(G[G.account==k].setup.nunique()),R(v)] for k,v in r.items()}
o["GEN_only_no_Generator"]=perm(G[G.account!="gen"],["side"],1000); o["GEN_only_1000"]=perm(G,["side"],1000); o["nonGEN_only"]=perm(a[a.gen==0],["side"],500)
for n in (5,20,30,50): o[f"minn{n}"]=perm(a,["side"],400,minn=n)
# identifiability: how many account contrasts are free once setup dummies are in?
na=a.groupby("setup").account.unique(); o["ARENA_links"]=[(k,list(v)) for k,v in na.items() if len(v)>1]
# power of the drop-one share: add a TRUE +-15pt account effect to outcomes, see the unique share
eff=dict(zip(sorted(a.account.unique()),[.15,-.15,.15,-.15,.15,-.15,.15,-.15,0]))
def X(d): return [pd.get_dummies(d[c],drop_first=True).values.astype(float) for c in ("setup","date","account")]
xs=X(a); f=np.column_stack([np.ones(len(a))]+xs); g=f[:,:-xs[2].shape[1]]
def u(y): 
    q=lambda m:(lambda e:e@e)(y-m@np.linalg.lstsq(m,y,rcond=None)[0]); return (q(g)-q(f))/((y-y.mean())**2).sum()
p0=a.groupby("setup").active.transform("mean").values*0+a.active.mean()
o["unique_share_sim"]={}
for nm,e in (("no_effect",0),("true_15pt_effect",1)):
    v=[u((rng.random(len(a))<np.clip(p0+e*a.account.map(eff).values,0,1)).astype(float)) for _ in range(20)]; o["unique_share_sim"][nm]=[R(np.mean(v)),R(np.percentile(v,95))]
o["true_15pt_effect_as_share_alone"]=R(np.var(a.account.map(eff).values)/(p0[0]*(1-p0[0])))
# permutation power against a same-size injected effect is in the SD: 0.15 alternation
# halts
h=s[(s.account=="gen")&(s.bucket.isin(["halted","halt"])|(s.reason=="daily loss limit"))]
o["gen_halts"]={d:dict(first=x.ts.min()[11:16],setups=x.setup.nunique(),reasons=list(x.reason.unique())[:3],bucket=list(x.bucket.unique()),later_non_halt_rows=int(((s.account=="gen")&(s.date==d)&(s.ts>x.ts.min())&~s.index.isin(x.index)).sum()),rows_after=len(x)) for d,x in h.groupby("date")}
hk=set(zip(h.setup,h.date)); z=a.assign(h=[(k,d) in hk and c=="gen" for k,d,c in zip(a.setup,a.date,a.account)])
o["gen_gap_dropping_halt_blocked_seats"]=R(gaps(z[~z.h])[0]["gen"]); o["gen_gap_if_halt_silent_active"]=R(gaps(z.assign(active=np.where(z.h,1,z.active)))[0]["gen"])
q=z[(z.gen==1)&~z.h].assign(sig=lambda d:d.signals>0); o["conv_no_halt"]={str(k):[R(x.sig.mean()),R(x.active.sum()/x.sig.sum())] for k,x in q.groupby(q.account=="gen")}
q=a[(a.gen==1)&(a.signals>0)&(a.active==0)]; bc=[c for c in a if c.startswith("sig_")]; o["blocked_signal_days"]={str(k):[len(x),{c:int((x[c]>0).sum()) for c in bc if (x[c]>0).any()}] for k,x in q.groupby(q.account=="gen")}
o["GEN_by_window"]={k:[[int(len(x)),R(x.active.mean())] for _,x in w.groupby(w.account=="gen")] for k,w in G.groupby("fam")}
json.dump(o,open(H+"/results2.json","w"),indent=1,default=str); print(json.dumps(o,default=str))
