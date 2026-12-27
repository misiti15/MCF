"""S5 (amendment 27) rebuilt independently from raw polls; also cross-checks paths.parquet and r_lr8. Educational only - not financial advice."""
import sys, json, gzip, glob, sqlite3, numpy as np, pandas as pd, pickle
from collections import defaultdict
import indep as I
from mcf.config import load_config
from mcf.costs import cost_r_lr8
D=I.D; AC={"primary":"mcf-data",**{a:f"mcf-data-{a}" for a in "testing testing2 explore1 livelab testingd testinge testingf gen".split()}}
x=I.x; x["ent"]=pd.to_datetime(x.entry_time,utc=True,format="ISO8601"); x["ext"]=pd.to_datetime(x.exit_time,utc=True,format="ISO8601")
bad=0
for a,b in AC.items():
    c=sqlite3.connect(f"file:{D}/{b}/journal.db?mode=ro",uri=True); t=pd.read_sql("select * from trades where run_id=1 and date between '2026-12-02' and '2026-12-24'",c); t["r"]=cost_r_lr8(t,load_config())
    z=x[x.account==a].merge(t[["id","r"]],on="id",how="outer"); bad+=int((~np.isclose(z.r,z.r_lr8)).sum())
print("r_lr8 rows differing from a fresh cost_r_lr8:",bad)
TR=defaultdict(list)
for r in x.itertuples(): TR[(r.account,r.date,r.strategy,r.symbol)].append((r.entry,r.stop,r.ent,r.ext,r.r_lr8))
S5={}; raw={}
for a,b in AC.items():
    for d in sorted(set(x.date)):
        pts=I.PT.get((a,d)); 
        if pts is None: continue
        ix={t:i for i,t in enumerate(pts)}; n=len(pts); O=defaultdict(lambda:np.zeros(n))
        for f in sorted(glob.glob(f"{D}/{b}/polls/{d}/*.jsonl.gz")):
            for l in gzip.open(f,"rt"):
                try:p=json.loads(l)
                except Exception: continue
                m=p.get("mtm"); 
                if not m: continue
                t=pd.Timestamp(f"{d} {p['t']}",tz="America/New_York").tz_convert("UTC"); i=ix[t]
                for k,v in (m.get("rs") or {}).items(): raw[(a,d,k,i)]=float(v)
                for sy,k,side,en,last,r,left in m.get("pos") or []:
                    c=TR.get((a,d,k,sy)) 
                    if not c or r is None: continue
                    z=min(c,key=lambda q:(abs(q[0]-en),abs((q[2]-t).total_seconds())))
                    if z[3]<=t: continue
                    O[k][i]+= r-max(.01,1e-4*last)/abs(en-z[1])*left
        ts=pd.DatetimeIndex(pts)
        for k,g in x[(x.account==a)&(x.date==d)].groupby("strategy"):
            C=np.zeros(n)
            for e,r in zip(g.ext,g.r_lr8): C[ts.searchsorted(e):]+=r
            S5[(a,d,k)]=(C,O[k])
p=I.p; w=np.array([raw.get(z,np.nan) for z in zip(p.account,p.date,p.setup,p.i)]); print("paths.closed vs raw rs: max abs diff",np.nanmax(abs(w-p.closed)),"missing",int(np.isnan(w).sum()))
rows=[]
for k,tr in I.XG.items():
    a,d,st=k
    if a=="gen" or d=="2026-12-02": continue
    C,O=S5[k]; V=C+O; chk=I.CHK[(a,d)]; n=len(C); T=I.PT[(a,d)]
    sg=I.SG[k]; f=sg[sg.reason.str.startswith("setup daily loss limit")].drop_duplicates(["symbol","side"])
    def latch(CC,VV,lo=0):
        h=((VV<=-2)&chk)|(CC<=-2); w=np.flatnonzero(h[lo:]); return lo+int(w[0]) if len(w) else None
    e=latch(C,V); adm=[]; CC=C.copy(); VV=V.copy()
    for r in f.sort_values("i").itertuples():
        if e is not None and r.i>=e: break
        c=I.cand(r,False)
        if c[0]=="drop": continue
        adm.append(r.id)
        if c[0]=="ok":
            j=next((j for j in range(r.i+1,n) if T[j]>=c[2]),None)
            if j is not None: CC[j:]+=c[1]; VV[j:]+=c[1]; e=latch(CC,VV,r.i+1)
    si=dict(zip(sg.id,sg.i)); rem=[z for z in tr.sid.astype(int) if e is not None and si[z]>=e]
    rows.append((*k,-1 if e is None else e,len(rem),len(adm)))
q=pd.DataFrame(rows,columns="account date setup e rem add".split()); q.to_pickle(D+"/../vt2_s5.pkl")
r0=pd.read_pickle(D+"/../vt2_r.pkl"); r0=r0[r0.version=="R0"][["account","date","setup","e"]].rename(columns={"e":"e0"}); z=q.merge(r0)
print("S5 latch differs from R0:",int((z.e!=z.e0).sum()),"list changes:",int(((z.rem+z['add'])>0).sum())); print(z[(z.rem+z['add'])>0].to_string())
