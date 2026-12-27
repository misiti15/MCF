"""A16 critic: unshifted replica of the stop versus Live labels. No shift applied. Educational only - not financial advice."""
import pandas as pd,numpy as np,re
S="/tmp/claude-0/-home-user-MCF/489e6e9e-3102-50b2-8dee-df5f315b49a9/scratchpad";D=S+"/data/";A=S+"/wt/research/explorer/2026-12-25-A-signal-funnel/"
s=pd.read_parquet(D+"signals.parquet");x=pd.read_parquet(D+"trades.parquet");p=pd.read_parquet(D+"paths.parquet");q=pd.read_parquet(D+"polls.parquet")
s["r"]=s.reason.fillna("").str.replace(r"[\d.:]+","#",regex=True)
print(s.groupby(["status","r"]).size().to_string())
s["t"]=pd.to_datetime(s.ts,utc=True,format="ISO8601").dt.floor("s")
j=s.merge(q[["account","t","file"]],on=["account","t"],how="left");print("signals matched exactly to a poll",j.file.notna().mean(), "+-2s?")
u=j[j.file.isna()];print(u.groupby("r").size().sort_values().tail(8).to_string());print(u.day.value_counts().head(5).to_string())
qs=q.sort_values("t");m=pd.merge_asof(u.sort_values("t")[["account","t","r"]].assign(ts=lambda d:d.t),qs[["account","t"]].assign(tp=qs.t),on="t",by="account",direction="nearest");print((m.ts-m.tp).dt.total_seconds().describe())
# reach
NO=r"^(burst brake|not shortable|split-tape|position mismatch|missed|same setup|shorts disabled|halted|price below minimum|daily loss limit|scaled loss limit|shock-v|before )"
s["reach"]=~s.r.str.contains(NO)&(s.status!="shadow");s["stop"]=s.r.str.startswith("setup daily loss")
p=p.merge(q[["account","t","file"]],on=["account","t"],how="left")
p["incl"]=(p.account!="gen")&(p.date>"2026-12-02");p["v"]=p.closed+np.where(p.incl,p.open,0)
print("duplicates in p",p.duplicated(["account","t","setup"]).sum())
# final closed vs trades
last=p.sort_values("t").groupby(["account","date","setup"]).closed.last()
tt=x.groupby(["account","date","strategy"]).r_lr8.sum();tt.index.names=last.index.names
dd=(last-tt).dropna();print("closed last vs r_lr8 sum diff (last poll excludes flatten)",dd.abs().describe(percentiles=[.5,.75,.9]).to_string())
# running low vs path closed
x=x.sort_values("exit_time");x["cum"]=x.groupby(["account","date","strategy"]).r_lr8.cumsum();lo=x.groupby(["account","date","strategy"]).cum.min();lo.index.names=last.index.names
pl=p.groupby(["account","date","setup"]).closed.min().clip(upper=0);z=pd.concat([lo.rename("lo"),pl.rename("pl")],axis=1);print("running closed low<=-2:",(z.lo<=-2).sum(),"path closed<=-2",(z.pl<=-2).sum(),"lo<=-2 & path not",((z.lo<=-2)&(z.pl>-2)).sum(),"reverse",((z.lo>-2)&(z.pl<=-2)).sum())
# R0 replica
for d in (s,p,q): d["t"]=d.t.dt.tz_convert(None)

s["key"]=list(zip(s.account,s.day,s.strategy))
P={k:g.sort_values("t") for k,g in p.groupby(["account","date","setup"])}
chk={k:np.unique(g.t.values) for k,g in s[s.reach].groupby(["account","day"])}
polls={k:np.sort(g.t.values) for k,g in q.groupby(["account","date"])}
res=[]
for k,g in s[s.reach].groupby(["account","day","strategy"]):
    z=P.get(k)
    
    eo=ec=None
    if z is not None:
        a=z[(z.v<=-2)&z.t.isin(chk[k[:2]])]
        if len(a): eo=a.t.values[0]
        a=z[z.closed<=-2]
        if len(a): ec=a.t.values[0]
    c=[e for e in(eo,ec) if e is not None];e=min(c) if c else None
    ref=(g.t.values>=e) if e is not None else np.zeros(len(g),bool)
    own=(z.set_index("t").v.reindex(g.t).values<=-2) if z is not None else np.zeros(len(g),bool)
    res.append(pd.DataFrame(dict(a=k[0],d=k[1],k=k[2],t=g.t.values,stop=g.stop.values,sub=(g.status=="submitted").values,r0=ref,mn=z.v.min() if z is not None else 0,own=own)))
r=pd.concat(res);r["ts"]=r["stop"]
C=r[(r["sub"]|r.ts)]
sd=C.groupby(["a","d","k"]).ts.transform("any")|((C.mn<=-1.5)&(C.mn>-2.5));E=C[sd]
print("labels n",len(E),"agree",(E.ts==E.r0).mean(),"taken but r0 refused",(E["sub"]&E.r0).sum(),"stop but r0 not",(E.ts&~E.r0).sum())
E2=E[E.mn<=-1.5]
g=E.groupby(["a","d","k"]);w=pd.DataFrame({"st":g.ts.any(),"mis":g.apply(lambda h:(h.ts!=h.r0).any()),"first_ok":g.apply(lambda h:(h.t[h.ts].min()==h.t[h.r0].min()) if h.ts.any() else True)})
print("days",len(w),"stop days",w.st.sum(),"days with any mismatch",w.mis.sum(),"stop days first refusal exact",w[w.st].first_ok.sum())
M=E[E["sub"]&E.r0];print(M.groupby(["a","d","k"]).size().to_string())
print("mismatch refused-not-r0");print(E[E.ts&~E.r0].groupby(["a","d","k","mn"]).size().to_string())

print("first refusal earlier/later (s)");b=E[E.ts].groupby(["a","d","k"]).t.min();a=E[E.r0].groupby(["a","d","k"]).t.min();z=((a-b).dt.total_seconds()).dropna();print(z[z!=0].describe(),(z!=0).sum())
# label accuracy near the edge: labels within 10 min of first refusal
E=E.merge(b.rename("fr").reset_index(),on=["a","d","k"],how="left");n=E[(E.t-E.fr).abs().dt.total_seconds()<=600];print("edge labels",len(n),(n.ts==n.r0).mean())
nm=w[~w.st];print("near-miss non-stop days",len(nm),"mismatch",nm.mis.sum())
h=p[p.v<=-2].groupby(["account","date","setup"]).size();print("days v<=-2",len(h))
print("taken/refused only among non-latched:",)
print("ALL days: taken after replica latch",(C["sub"]&C.r0).sum(),"labels",len(C),"agree",(C.ts==C.r0).sum())
