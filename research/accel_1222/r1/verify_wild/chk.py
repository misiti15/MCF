exec(open("m.py").read().split("out = []")[0])
rng=np.random.default_rng(7)
def ci(D,col="raw"):
    a=[];r=[]
    for _ in range(2000):
        b=D.iloc[rng.integers(0,len(D),len(D))]; a.append(auc(-b[col],b.fwd_bad)); r.append(spearman(b[col],b.fwd))
    return np.nanpercentile(r,[2.5,97.5]).round(2), np.nanpercentile(a,[2.5,97.5]).round(2)
print("OOT, ALL setups, raw early (pre-12-02 first k active) vs 12-02..12-21 forward (>=5 active)")
for k in [3,5,8,10]:
    D=build(tr,sd,k,5,"2026-12-02")
    print(k,len(D),"badrate %.2f rho %.3f auc %.3f"%(D.fwd_bad.mean(),spearman(D.raw,D.fwd),auc(-D.raw,D.fwd_bad)),ci(D))
    # last-k before cutoff instead of first-k
print("OOT, ALL setups, LAST k active pre-12-02 (most recent read)")
for k in [3,5,8,10]:
    rows=[]
    for s,g in sd.groupby("setup"):
        g=g.sort_values("date"); pre=g[g.date<"2026-12-02"]; fw=g[g.date>="2026-12-02"]
        if len(pre)<k or len(fw)<5: continue
        e=pre.iloc[-k:]
        rows.append(dict(raw=e["sum"].sum()/e["size"].sum(),fwd=fw["sum"].sum()/fw["size"].sum(),
          fwd_bad=(fw["sum"].sum()<=0) and (wo_best(fw["sum"].values,fw["size"].values)<=0)))
    D=pd.DataFrame(rows); print(k,len(D),"rho %.3f auc %.3f"%(spearman(D.raw,D.fwd),auc(-D.raw,D.fwd_bad)),ci(D))
print("Sequential all-setups design split by early-window era")
for k in [3,5,8]:
    D=build(tr,sd,k,8,None)
    first=sd.sort_values("date").groupby("setup").date.apply(lambda x:x.iloc[k-1])
    D["edate"]=D.setup.map(first); 
    for lab,m in [("early ends <11-15",D.edate<"2026-11-15"),(">=11-15",D.edate>="2026-11-15")]:
        X=D[m]; print(k,lab,len(X),"rho %.3f auc %.3f"%(spearman(X.raw,X.fwd),auc(-X.raw,X.fwd_bad)))
# naive coin flip on all setups
for k in [3,8]:
    D=build(tr,sd,k,8,None); print("naive all k",k, int(D[D.fwd_bad].naive_bad.sum()),"/",int(D.fwd_bad.sum()), int(D[~D.fwd_bad].naive_bad.sum()),"/",int((~D.fwd_bad).sum()))
# leakage: by-setup prior uses fit setups' trades after test setup's early window?
D=build(tr,sd,3,8,None); first=sd.sort_values("date").groupby("setup").date.apply(lambda x:x.iloc[2])
T=D[D.setup.isin(TEST)]; print("test early-window end dates median",T.setup.map(first).median(), "share of fit trades after that date", (tr[tr.setup.isin(FIT)].date>T.setup.map(first).median()).mean().round(2))
