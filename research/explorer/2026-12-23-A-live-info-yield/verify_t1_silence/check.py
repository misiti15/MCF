"""Independent check of T1 (Live, run 1, LR8). Research only. Educational only - not financial advice."""
import json, os
import numpy as np, pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); D=H+"/../data/"
K=["account","setup","date"]
b=pd.read_csv(D+"setup_sessions.csv.gz"); s=pd.read_csv(D+"signals_arena.csv.gz"); t=pd.read_csv(D+"trades.csv.gz")
b=b[(b.account!="graveyard")&(b.date>="2026-12-02")&(b.seat_inferred==0)].copy()
s=s[s.account!="graveyard"].copy(); t=t[(t.account!="graveyard")&(t.date>="2026-12-02")].copy()
o={}
o["integrity"]=dict(dup_seats=int(b.duplicated(K).sum()),setup_in_two_accounts_same_day=int(b.duplicated(["setup","date"]).sum()),
  signals_without_seat=int(s.merge(b[K],how="left",on=K,indicator=True)._merge.eq("left_only").sum()),
  trades_without_seat=int(t.merge(b[K],how="left",on=K,indicator=True)._merge.eq("left_only").sum()),max_date=s.date.max())
# own mapping, from exact reason text only
r=s.reason.fillna("").str.lower()
s["halt"]=(s.status=="skipped")&(r.isin(["halted","daily loss limit","scaled loss limit"])|r.str.contains("shock"))
s["conf"]=(s.status=="skipped")&r.isin(["opposite side held","lot cap","twin held","already in symbol","max concurrent positions","max trades/day"])
s["wide"]=(s.status=="skipped")&(r.str.startswith("missed")|r.eq("position mismatch"))
s["early"]=r.isin(["not shortable/etb","burst brake","position mismatch"])   # tested BEFORE risk.check in runner._enter
s["sub"]=s.status=="submitted"
# hidden fixable: early-rejected row while the account was already halted, or with an opposite lot / 3 lots open
hs=s[s.halt].groupby(["account","date"]).ts.min().rename("h0"); s=s.merge(hs.reset_index(),how="left",on=["account","date"])
s["hid"]=s.early&s.h0.notna()&(s.ts>=s.h0.fillna("9"))
e=s[s.early].reset_index().merge(t[["account","date","symbol","side","entry_time","exit_time"]],on=["account","date","symbol"],suffixes=("","_t"))
e=e[(e.entry_time<=e.ts)&(e.exit_time>e.ts)]
g=e.groupby("index").agg(n=("side_t","size"),opp=("side_t",lambda v:0)); g["opp"]=(e.side_t!=e.side).groupby(e["index"]).any()
s.loc[g.index[(g.n>=3)|g.opp],"hid"]=True
s["fix"]=s.halt|s.conf
g=s.groupby(K).agg(rows=("ts","size"),fix=("fix","any"),conf=("conf","any"),halt=("halt","any"),wide=("wide","any"),hid=("hid","any"),sub=("sub","any")).reset_index()
b=b.merge(g,how="left",on=K); C=["fix","conf","halt","wide","hid","sub"]; b[C]=b[C].fillna(0).astype(bool); b["rows"]=b.rows.fillna(0)
b["sil"]=b.trades==0
def w(d):
    x=d[d.sil]; S,A=len(x),len(d)-len(x); f=int(x.fix.sum()); q=int((x.fix|x.wide|x.hid).sum())
    p=lambda a,k: round(100*a/k,2) if k else None
    return dict(seats=len(d),active=A,silent=S,silent_pct=p(S,len(d)),no_signal=int((x.rows==0).sum()),no_signal_pct=p((x.rows==0).sum(),S),notfix_only=int(((x.rows>0)&~x.fix).sum()),
      notfix_pct=p(((x.rows>0)&~x.fix).sum(),S),fix=f,fix_pct_silent=p(f,S),fix_pct_active=p(f,A),conf=int(x.conf.sum()),halt=int(x.halt.sum()),submitted_not_filled=int(x["sub"].sum()),
      hidden_added=int((x.hid&~x.fix).sum()),stress_fix_missed_hidden=q,stress_pct_silent=p(q,S),stress_pct_active=p(q,A))
W=dict(ARENA=b,ARENA_A=b[b.date<="2026-12-11"],HOLD=b[b.date>="2026-12-14"],D1222=b[b.date=="2026-12-22"])
o["windows"]={k:w(d) for k,d in W.items()}
def ci(d,num,den,by=["date"]):
    a=d.assign(n=num(d),m=den(d)).groupby(by)[["n","m"]].sum().to_numpy(float); i=np.random.default_rng(1223).integers(0,len(a),(10000,len(a)))
    q=a[i].sum(1); return [round(float(v),2) for v in np.nanpercentile(100*q[:,0]/q[:,1],[2.5,97.5])]
o["ci"]={k:dict(silent=ci(d,lambda x:x.sil,lambda x:x.seats if 0 else x.sil|True),fix_silent=ci(d,lambda x:x.sil&x.fix,lambda x:x.sil),fix_active=ci(d,lambda x:x.sil&x.fix,lambda x:~x.sil),
   notfix_silent=ci(d,lambda x:x.sil&(x.rows>0)&~x.fix,lambda x:x.sil),stress_active=ci(d,lambda x:x.sil&(x.fix|x.wide|x.hid),lambda x:~x.sil)) for k,d in W.items() if k!="D1222"}
b["fg"]=np.where(b.family=="GEN","GEN","nonGEN")
o["account"]={a:w(d) for a,d in b.groupby("account")}; o["account_HOLD"]={a:w(d) for a,d in W["HOLD"].groupby("account")}
o["family"]={a:w(d) for a,d in b.groupby("family") if len(d)>=30}; o["GEN_vs_rest"]={a:w(d) for a,d in b.groupby("fg")}
o["ARENA_ex_gen_account"]=w(b[b.account!="gen"]); o["ARENA_ex_1210"]=w(b[b.date!="2026-12-10"]); o["ARENA_ex_1210_1211"]=w(b[~b.date.isin(["2026-12-10","2026-12-11"])])
z=b.groupby("setup").agg(n=("date","size"),a=("active","sum"),r=("rows","sum"))
o["never"]=dict(setups=len(z),nosig=int((z.r==0).sum()),nosig_seats=int(z.n[z.r==0].sum()),sig_never_traded=int(((z.r>0)&(z.a==0)).sum()),seats=int(z.n[(z.r>0)&(z.a==0)].sum()))
# active seats, units; 'raw' = own-lot lot_cap rows counted fixable too
a=s.merge(b.loc[~b.sil,K+["family"]],on=K); t2=t.assign(e=pd.to_datetime(t.entry_time),x=pd.to_datetime(t.exit_time))
c=a[a.conf].reset_index().merge(t2[["account","date","symbol","setup","side","e","x"]],how="left",on=["account","date","symbol"],suffixes=("","_t"))
def own(sec):
    ts=pd.to_datetime(c.ts); T=pd.Timedelta(sec,"s"); k=c[(c.e<=ts+T)&(c.x>ts-T)&(~c.reason.eq("opposite side held")|(c.side_t!=c.side))]
    oth=(k.setup_t!=k.setup).groupby(k["index"]).any(); return set(oth.index[~oth])
def units(d,own_):
    f=d.fix&~d.index.isin(own_); u=d.assign(f=f).groupby(K+["symbol","side"]).agg(sub=("sub","any"),f=("f","any"),h=("halt","any"))
    q=u.f&~u["sub"]; return dict(units=len(u),submitted=int(u["sub"].sum()),fixable=int(q.sum()),pct=round(100*q.mean(),2),halt=int((q&u.h).sum()))
a=a.reset_index(drop=True); o["active_units"]={}
for nm,x in (("tol60",own(60)),("tol0",own(0)),("raw",set())):
    o["active_units"][nm]=dict(ARENA=units(a,x),HOLD=units(a[a.date>="2026-12-14"],x),own_rows=len(x))
o["active_units"]["by_account"]={k:units(d,own(60)) for k,d in a.groupby("account")}
o["active_units"]["by_family"]={k:units(d,own(60)) for k,d in a.groupby("family") if len(d)>=50}
o["active_seats_touched_tol60"]=int(a[a.fix&~a.index.isin(own(60))].groupby(K).ngroups)
# per-account outages: first journal row per account-date and longest gap inside 09:50-15:00
f=s.groupby(["account","date"]).ts.agg(["min","max","size"]).reset_index(); f["m"]=f["min"].str[11:16]
o["late_first_row"]=f[f.m>"10:10"][["account","date","m","size"]].values.tolist()
o["accountdates_without_any_signal"]=int(b.groupby(["account","date"]).ngroups-len(f))
j=b[b.sil&(b.fix|b.hid|b.wide)]; o["fix_detail"]=b[b.sil&b.fix].groupby(["account","date"]).size().reset_index().values.tolist()
o["fix_halt_and_conf"]=int((b.sil&b.halt&b.conf).sum())
o["halt_start"]=hs.reset_index().values.tolist()
json.dump(o,open(H+"/results.json","w"),indent=1,default=float)
for k,v in o.items(): print(k,json.dumps(v,default=float))
# ---- second pass
x={}
m=s[r.reindex(s.index).str.startswith("missed")]; x["missed"]=dict(rows=len(m),before_0956=int((m.ts.str[11:16]<"09:56").sum()),silent_rows=int(m.merge(b.loc[b.sil,K],on=K).shape[0]),by_setup=m.setup.value_counts().head(6).to_dict(),by_acct_date=m.groupby(["account","date"]).size().reset_index().values.tolist())
def ci2(d,num,den,by):   # two-stage: resample dates and setups together
    p=d.assign(n=num(d).astype(int),m=den(d).astype(int)); rg=np.random.default_rng(1223)
    N=p.pivot_table(index="setup",columns="date",values="n",aggfunc="sum",fill_value=0).to_numpy(float); M=p.pivot_table(index="setup",columns="date",values="m",aggfunc="sum",fill_value=0).to_numpy(float)
    q=[]
    for _ in range(4000):
        i=np.bincount(rg.integers(0,N.shape[0],N.shape[0]),minlength=N.shape[0]); j=np.bincount(rg.integers(0,N.shape[1],N.shape[1]),minlength=N.shape[1])
        q.append(100*(i@N@j)/(i@M@j))
    return [round(float(v),2) for v in np.percentile(q,[2.5,97.5])]
x["ci_dates_x_setups_fix_active"]={k:ci2(W2,lambda z:z.sil&z.fix,lambda z:~z.sil,0) for k,W2 in dict(ARENA=b,HOLD=b[b.date>="2026-12-14"]).items()}
G=b[b.family=="GEN"]; x["GEN_setups_gen_vs_other_accounts"]={k:w(d) for k,d in G.groupby(G.account.eq("gen").map({True:"in gen",False:"elsewhere"}))}
f=s[s.family.eq("GEN")] if "family" in s else s[s.setup.str.startswith("GEN-26")&s.setup.str.contains("-OPEN")]
x["GEN_OPEN_first_row_median_by_account"]=f.groupby(["account","date"]).ts.min().str[11:16].groupby("account").agg(lambda v:sorted(v)[len(v)//2]).to_dict()
x["hidden_detail"]=b[b.sil&b.hid&~b.fix][K].values.tolist()
q=b[b.sil&b.halt].merge(s[s["halt"]].groupby(K).ts.min().reset_index(),on=K).merge(hs.reset_index(),on=["account","date"]); x["halt_seats"]=q[K+["ts","h0"]].values.tolist()
# halted seats: seats counted 'no signal' in halted account-dates (are signals journaled after a halt?)
hd=b.merge(hs.reset_index(),on=["account","date"]); x["halted_account_dates"]={f"{a} {d}":w(z) for (a,d),z in hd.groupby(["account","date"])}
o["second_pass"]=x; json.dump(o,open(H+"/results.json","w"),indent=1,default=float)
print("SECOND"); [print(k,json.dumps(v,default=float)) for k,v in x.items()]
