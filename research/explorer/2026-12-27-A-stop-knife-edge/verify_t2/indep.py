"""A16 verify_t2: independent rebuild of T2 from PREREG + AMENDMENTS and the raw tables (written before reading t2_sim/sim.py).
Educational only - not financial advice. usage: indep.py <data dir> <A9 folder> <out dir>"""
import sys, json, numpy as np, pandas as pd
from collections import defaultdict
D, A9, O = sys.argv[1:4]
NO = ("burst brake","not shortable","split-tape","position mismatch","missed","same setup","shorts disabled","halted","price below minimum","daily loss limit","scaled loss limit","shock-v","before")
p = pd.read_parquet(f"{D}/paths.parquet"); q = pd.read_parquet(f"{D}/polls.parquet"); s = pd.read_parquet(f"{D}/signals.parquet"); x = pd.read_parquet(f"{D}/trades.parquet")
s["t"] = pd.to_datetime(s.ts, utc=True, format="ISO8601").dt.floor("s")
s["reason"] = s.reason.fillna("")
q = q.sort_values(["account","date","t"]); q["i"] = q.groupby(["account","date"]).cumcount()
PI = {(a,d,t):i for a,d,t,i in zip(q.account,q.date,q.t,q.i)}
PT = {k:g.t.tolist() for k,g in q.groupby(["account","date"])}
s["i"] = [PI.get(k,-1) for k in zip(s.account,s.day,s.t)]; assert (s.i>=0).all()
p["i"] = [PI[k] for k in zip(p.account,p.date,p.t)]
s["reach"] = ~s.reason.str.startswith(NO)
CHK = {k:np.bincount(g.i, minlength=len(PT[k]))>0 for k,g in s[s.reach].groupby(["account","day"])}
o = pd.read_csv(f"{A9}/build/opps.csv.gz", low_memory=False, usecols=["opp_id","account","date","setup","symbol","side","gate","signal_id"])
y = pd.read_csv(f"{A9}/t2_yardstick/yard.csv.gz", low_memory=False).drop_duplicates("opp_id").set_index("opp_id")
m = pd.read_csv(f"{A9}/t4_mask/mask.csv.gz", low_memory=False); m = m[m.kind=="blocked"].set_index("opp_id")
OPP = {(r.date,r.setup,r.symbol,r.side):r for r in o[o.account!="graveyard"].itertuples()}
YR = {i:(st,r,e) for i,st,r,e in zip(y.index,y.status,y.r_yard,y.exit_time_y)}
MK = dict(zip(m.index,zip(m.masked_plus_state,m.unknown)))
x["sid"] = x.merge(s[s.status=="submitted"][["account","broker_order_id","id","i"]].rename(columns={"id":"sid"}),on=["account","broker_order_id"],how="left").sid.values
def cand(r, nounk):
    """-> (state, R, feed time) state: drop / ok / unc"""
    op = OPP.get((r.day,r.strategy,r.symbol,r.side))
    if op is None: return ("unc",None,None,"noopp",None)
    if op.gate!="DAILY-STOP" or op.signal_id!=r.id or op.account!=r.account: return ("unc",None,None,"key:"+("taken" if op.gate=="TAKEN" else "other"),None)
    mk = MK.get(op.opp_id)
    if mk is None: return ("unc",None,None,"nomask",None)
    if mk[0]==1: return ("drop",None,None,"masked",0)
    if nounk and mk[1]==1: return ("drop",None,None,"unknown",1)
    yr = YR.get(op.opp_id)
    if yr is None: return ("unc",None,None,"noyard",mk[1])
    if yr[0]=="ok": return ("ok",float(yr[1]),pd.Timestamp(yr[2]).tz_localize("America/New_York").tz_convert("UTC")+pd.Timedelta(seconds=60),"ok",mk[1])
    if yr[0]=="no_bar_120s": return ("unc",None,None,"nobar",mk[1])
    return ("drop",None,None,yr[0],mk[1])
SG = {k:g.sort_values("ts") for k,g in s.groupby(["account","day","strategy"])}
PG = {k:g for k,g in p.groupby(["account","date","setup"])}
XG = {k:g for k,g in x.groupby(["account","date","strategy"])}
# S5 path: booked by exit time + marks only of raw-poll lots whose trade is still open
def s5path(k):
    import gzip, glob
def run(nounk, s5=None):
    rows=[]; lots=[]; lab=[]
    for k,tr in XG.items():
        a,d,st=k; n=len(PT[(a,d)]); C=np.zeros(n); Op=np.zeros(n)
        g=PG.get(k)
        if g is not None: C[g.i.values]=g.closed.values; Op[g.i.values]=g.open.values
        V = C+Op if (a!="gen" and d>"2026-12-02") else C.copy()
        chk=CHK.get((a,d),np.zeros(n,bool)); T=PT[(a,d)]
        sg=SG[k]; ref=sg[sg.reason.str.startswith("setup daily loss limit")]
        first=ref.drop_duplicates(["symbol","side"])          # one decision per key per day
        cs=[(r.i,r.id,cand(r,nounk),r) for r in first.itertuples()]
        live=set(tr.sid.astype(int)); si=dict(zip(sg.id,sg.i)); R=dict(zip(tr.sid.astype(int),tr.r_lr8)); tot=float(tr.r_lr8.sum())
        def latch(CC,VV,dd,lo=0):
            h=((VV+dd<=-2)&chk)|(CC+dd<=-2); w=np.flatnonzero(h[lo:]); return lo+int(w[0]) if len(w) else None
        e0=latch(C,V,0.)
        # labels for fidelity
        for r in sg.itertuples():
            stopref=r.reason.startswith("setup daily loss limit")
            if r.status=="submitted" or stopref: lab.append((*k,r.id,r.i,stopref,e0 is not None and r.i>=e0,V.min()))
        def later(dd,fixed=None):
            CC=C.copy(); VV=V.copy(); adm=[]; pend=sorted(cs,key=lambda z:z[0]); feeds=[]
            e=latch(CC,VV,dd) if fixed is None else fixed
            for i,sid,c,r in pend:
                if e is not None and i>=e: break
                if c[0]=="drop": continue
                adm.append((sid,c))
                if c[0]=="ok" and fixed is None:
                    f=next((j for j in range(i+1,n) if T[j]>=c[2]),None)
                    if f is not None:
                        CC[f:]+=c[1]; VV[f:]+=c[1]; e=latch(CC,VV,dd,i+1)
            return e,adm
        vers={"R0":(0,None),"S2-":(-.1,None),"S2+":(.1,None),"S3-":(-.25,None),"S3+":(.25,None),"S4-":(-.5,None),"S4+":(.5,None),
              "S1-":(0,None if e0 is None else max(e0-1,0)),"S1+":(0,None if e0 is None else min(e0+1,n))}
        for v,(dd,fx) in vers.items():
            if fx is None: e,adm=later(dd)
            else: e,adm=later(dd,fx)
            rem=[z for z in live if e is not None and si[z]>=e]
            unc=any(c[0]=="unc" for _,c in adm)
            t=None if unc else tot-sum(R[z] for z in rem)+sum(c[1] for _,c in adm)
            rows.append((*k,v,-1 if e is None else e,len(rem),len(adm),sum(c[0]=="unc" for _,c in adm),int(bool(rem or adm)),t,tot,V.min(),len(ref)>0))
            lots+=[(*k,v,z,"removed",R[z],"Live",None) for z in rem]+[(*k,v,z,"added",c[1],c[3],c[4]) for z,c in adm]
    return pd.DataFrame(rows,columns="account date setup version e removed added unc changed total live_total vmin stopday".split()),pd.DataFrame(lots,columns="account date setup version sid what r why unk".split()),pd.DataFrame(lab,columns="account date setup sid i live rep vmin".split())
CORE=["R0","S1-","S1+","S2-","S2+","S3-","S3+"]; K=["account","date","setup"]
def summ(r,l):
    c=r[r.version.isin(CORE)]; out={}
    kd=c.groupby(K).changed.max(); out["knife"]=int(kd.sum()); out["n"]=len(kd)
    out["per_version"]=r.groupby("version").changed.sum().to_dict()
    out["shift"]={z:int(r[r.version.str.startswith(z)].groupby(K).changed.max().sum()) for z in ["S1","S2","S3","S4"]}
    mi=c[c.version.isin(["S1-","S2-","S3-"])].groupby(K).changed.max(); pl=c[c.version.isin(["S1+","S2+","S3+"])].groupby(K).changed.max()
    out["early_any"]=int(mi.sum()); out["late_any"]=int(pl.sum()); out["both"]=int((mi&pl).sum())
    out["gen"]=int(kd.xs("gen").sum()); out["gen_n"]=len(kd.xs("gen")); out["AH"]=out["knife"]-out["gen"]
    idx=kd.reset_index(); out["wo_1202_1215"]=[int(z) for z in idx[~idx.date.isin(["2026-12-02","2026-12-15"])].changed.agg(["sum","size"])]; out["wo_1224"]=[int(z) for z in idx[idx.date!="2026-12-24"].changed.agg(["sum","size"])]
    b=r[r.version=="R0"].set_index(K); out["V<=-2"]=[int(kd[b.vmin<=-2].sum()),int((b.vmin<=-2).sum())]; out["stopdays"]=[int(kd[b.stopday].sum()),int(b.stopday.sum())]; out["R0_latches"]=int((b.e>=0).sum())
    cov=c.dropna(subset="total").groupby(K).total.agg(lambda z:z.max()-z.min()); w=cov.reindex(kd[kd==1].index)
    full=c.groupby(K).unc.sum()==0
    E=c[c.version.isin(["R0","S1-","S2-","S3-"])].groupby(K).total.agg(lambda z:z.max()-z.min())
    q=lambda z:[len(z),round(float(z.median()),3),round(float(z.quantile(.9)),3),round(float(z.max()),3)]
    out["T2_all"]=q(w); out["over1R"]=int((w>1).sum()); out["zero_width"]=int((w.abs()<1e-9).sum()); out["T2_full"]=q(w[full.reindex(w.index)]); out["T2_early"]=q(E.reindex(mi[mi==1].index)); out["T2_gen"]=q(w[w.index.get_level_values(0)=="gen"]); out["T2_AH"]=q(w[w.index.get_level_values(0)!="gen"])
    af=c[c.version.isin(["R0","S1+","S2+","S3+"])].groupby(K).agg(a=("added","sum"),u=("unc","sum")); af=af[af.a>0]; out["affected"]=[len(af),int((af.u==0).sum())]
    ys=~af.index.get_level_values(1).isin(["2026-12-02","2026-12-15"]); out["affected_yard"]=[int(ys.sum()),int((af.u[ys]==0).sum())]
    la=l[(l.what=="added")&l.version.isin(CORE)].drop_duplicates(["account","sid"]); out["released_distinct"]=[len(la),int(la.r.notna().sum()),la.why.value_counts().to_dict(),int((la.unk==1).sum())]
    out["removed_distinct"]=len(l[(l.what=="removed")&l.version.isin(CORE)].drop_duplicates(["account","sid"]))
    out["added_per_v"]=r.groupby("version")[["added","unc","removed"]].sum().to_dict()
    out["top"]=w.sort_values(ascending=False).head(4).reset_index().values.tolist(); return out
if __name__=="__main__":
    r,l,lab=run(False); r2,l2,_=run(True)
    res={"wide":summ(r,l),"nounknown":summ(r2,l2)}
    lab["ok"]=lab.live==lab.rep; sd=set(map(tuple,lab[lab.live][K].drop_duplicates().values)); kk=list(zip(lab.account,lab.date,lab.setup))
    lab["sd"]=[z in sd for z in kk]; near=lab.sd|((lab.vmin<=-1.5)&(lab.vmin>-2.5)); res["fid"]={"all":[int(lab.ok.sum()),len(lab)],"near":[int(lab[near].ok.sum()),int(near.sum()),int(lab[near][K].drop_duplicates().shape[0])],"miss":lab[~lab.ok].values.tolist().__repr__()}
    f1=lab[lab.live].groupby(K).i.min(); f2=lab[lab.rep].groupby(K).i.min().reindex(f1.index); res["fid"]["first"]=[int((f1==f2).sum()),len(f1)]
    z=lab.merge(f1.rename("f").reset_index(),on=K); z=z[(z.i-z.f).abs()<=5]; res["fid"]["within5"]=[int(z.ok.sum()),len(z)]
    e=r[(r.version=="R0")&(r.e>=0)]; gb=[(PT[(a,d)][i]-PT[(a,d)][i-1]).total_seconds() for a,d,i in zip(e.account,e.date,e.e) if i>0]; ga=[(PT[(a,d)][i+1]-PT[(a,d)][i]).total_seconds() for a,d,i in zip(e.account,e.date,e.e) if i+1<len(PT[(a,d)])]
    res["S1size"]={"before":[float(np.median(gb)),float(np.quantile(gb,.9)),max(gb)],"after":[float(np.median(ga)),float(np.quantile(ga,.9)),max(ga)]}
    json.dump(res,open(f"{O}/results.json","w"),indent=1,default=str); r.to_pickle("/tmp/claude-0/-home-user-MCF/489e6e9e-3102-50b2-8dee-df5f315b49a9/scratchpad/vt2_r.pkl"); r2.to_pickle("/tmp/claude-0/-home-user-MCF/489e6e9e-3102-50b2-8dee-df5f315b49a9/scratchpad/vt2_r2.pkl"); l.to_pickle("/tmp/claude-0/-home-user-MCF/489e6e9e-3102-50b2-8dee-df5f315b49a9/scratchpad/vt2_l.pkl")
    print(json.dumps(res,default=str,indent=None).replace('"wide"','\n"wide"').replace('"nounknown"','\n"nounknown"').replace('"fid"','\n"fid"'))
