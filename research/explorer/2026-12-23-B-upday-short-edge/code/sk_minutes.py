"""SKEPTIC part B: rebuild entry conditions, first-hit bar and R from raw 1-min bars, truncated strictly before the decision. No common.py / agent imports. Educational only - not financial advice."""
import os, numpy as np, pandas as pd
D=os.environ["B1_PANEL"]; OUT=os.path.dirname(os.path.abspath(__file__))+"/../results"; C="/home/user/MCF/data/cache_hist/1Min/"
ld=lambda k: np.load(f"{D}/{k}.npy",mmap_mode="r"); days=pd.read_csv(D+"/days.csv",dtype=str).iloc[:,0].to_numpy(str); syms=pd.read_csv(D+"/syms.csv",dtype=str,keep_default_na=False).iloc[:,0].to_numpy(str)
H=np.load(os.environ["B1_TMP"]+"/sk_hits.npz"); day,tod,sc,sd=ld("day"),ld("a_tod"),ld("sym_codes"),ld("sd"); rng=np.random.default_rng(99)
L=pd.Timestamp("2024-11-01",tz="America/New_York"); U=pd.Timestamp("2025-03-01",tz="America/New_York")
def load(s):
    b=pd.read_parquet(C+s+".parquet",filters=[[("__index_level_0__","<",L)],[("__index_level_0__",">=",U)]]); b.index=b.index.tz_convert("America/New_York").tz_localize(None); return b
spy=load("SPY"); mins=lambda t:t//100*60+t%100; hh=lambda m:m//60*100+m%60
def spyfo(d,t):
    x=spy.loc[d]; x=x[x.index<pd.Timestamp(d)+pd.Timedelta(minutes=t)]; return (x.close.iloc[-1]/x.open.iloc[0]-1)*100
def five(b): 
    return b.groupby(b.index.floor("5min")).agg(open=("open","first"),high=("high","max"),low=("low","min"),close=("close","last"),volume=("volume","sum"))
def conds(name,b,d,t):
    """indicators at bar close t (minutes) using only 1-min bars that start before t"""
    cut=pd.Timestamp(d)+pd.Timedelta(minutes=t); b=b[(b.index<cut)&(b.index>=cut-pd.Timedelta(days=50))]; dd=b.index.normalize(); td=b[dd==pd.Timestamp(d)]; pr=b[dd<pd.Timestamp(d)]
    if not len(td) or td.index[-1]<cut-pd.Timedelta(minutes=5): return None
    g=pr.groupby(pr.index.normalize()); hi,lo,cl=g.high.max(),g.low.min(),g.close.last(); pc=cl.shift(1)
    tr=pd.concat([hi-lo,(hi-pc).abs(),(lo-pc).abs()],axis=1).max(axis=1); atr=tr.iloc[-14:].mean(); adv=(pr.close*pr.volume).groupby(pr.index.normalize()).sum().iloc[-20:].mean()
    f=five(td); m=f.index.hour*60+f.index.minute+5; f.index=m; c=f.close.iloc[-1]; k=f.reindex(range(590,t+1,5)); o=dict(atr=atr,adv=adv,close=c,gap=(td.open.iloc[0]/cl.iloc[-1]-1)*100)
    at=lambda x:k.close.get(x,np.nan); r=k.high-k.low
    orh=td.high[td.index<pd.Timestamp(d)+pd.Timedelta(minutes=590)].max(); last=f.iloc[-1]
    o["or_high_dist_atr"]=(c-orh)/atr; o["range_exp"]=r.iloc[-1]/r.iloc[-7:-1].mean(skipna=False) if len(r)>=7 else np.nan
    o["upper_wick"]=(last.high-max(last.open,c))/(last.high-last.low) if last.high>last.low else np.nan
    o["ret_since950_atr"]=(c-at(590))/atr; o["ret3"]=(c/at(t-15)-1)*100; o["fromOpen_atr"]=(c-td.open.iloc[0])/atr; o["day_vs_prev_range"]=(td.high.max()-td.low.min())/(hi.iloc[-1]-lo.iloc[-1])
    hod=f.high.cummax(); q=f[(f.index>=590)&((hod-f.close)/atr<=1e-9)]; o["bars_since_hod"]=(t-q.index[-1])/5 if len(q) else np.nan
    if name=="S4":
        a=five(b).tail(60); ch=a.close.diff(); G=ch.clip(lower=0).rolling(14).sum(); Ls=(-ch.clip(upper=0)).rolling(14).sum(); rsi=(100*G/(G+Ls)).where(Ls>1e-12,100.)
        o["bear_div"]=float(a.high.iloc[-1]>=a.high.iloc[-20:].max() and rsi.iloc[-1]<rsi.iloc[-20:].max()-5); vr=a.volume/a.volume.rolling(20).mean(); j=(a.index.normalize()==pd.Timestamp(d))&(a.index.hour*60+a.index.minute>=585); o["rvol_day"]=vr[j].mean()
    o["spy_fo"]=spyfo(d,t); return o
ge,le,lt=(lambda x,v:x>=v),(lambda x,v:x<=v),(lambda x,v:x<v)
I={"006":(590,660,[("or_high_dist_atr",ge,.42),("range_exp",ge,1.6)],150e6,.5),"S1":(590,660,[("or_high_dist_atr",ge,.5),("range_exp",ge,1.5),("upper_wick",ge,.5)],95e6,.25),
 "S2":(660,840,[("ret_since950_atr",ge,.5),("bars_since_hod",ge,3),("ret3",lt,0)],95e6,.25),"S3":(840,900,[("fromOpen_atr",ge,1),("day_vs_prev_range",ge,1.25),("ret3",lt,0)],95e6,.25),
 "S4":(630,840,[("bear_div",ge,1),("fromOpen_atr",ge,.5),("rvol_day",le,1)],95e6,.25)}
EX={"006":"holdtr","S1":None,"S2":"t05s1","S3":"t1s1","S4":"t05s1"}
def sat(name,o):
    if o is None: return False
    _,_,cs,fl,su=I[name]; return bool(o["spy_fo"]>su and o["adv"]>=fl and all(f(o[c],v) for c,f,v in cs))
def outcome(b,d,t,o,geom):
    """short at bar close; 5-min path to the 15:55 bar; stop first; prod costs + LR8 top-up written from the RULE text"""
    x=five(b.loc[d]); x=x[(x.index.hour*60+x.index.minute>=t)&(x.index.hour*60+x.index.minute+5<=955)]
    if not len(x): return np.nan
    e=o["close"]; u=.25*o["atr"]; stop=e+u; tg={"t05s1":.5,"t1s1":1.}.get(geom); best=e; kind="time"; px=x.close.iloc[-1]
    for h,l in zip(x.high,x.low):
        if h>=stop: kind,px="stop",stop; break
        if tg and l<=e-tg*u: kind,px="target",e-tg*u; break
        best=min(best,l)
        if geom=="holdtr" and e-best>=u: stop=min(stop,best+u)
    w=1.4 if t<630 else 1.; tier=3. if abs(o["gap"])>=20 or e<5 else 1.
    cost=tier*((.01+e/1e4)*w+(0 if kind=="target" else .01+px/1e4+(.02 if kind=="stop" else 0))); r=(e-px-cost)/u; return r-(1.4e-4*e+(3e-4*e if r<=-1 else 0))/u
rows=[]
pick=[]
for n in I:
    i=H[n]; ok=(days[day[i]]<"2024-11-01")|(days[day[i]]>="2025-04-01"); i=i[ok]; k=min(len(i),{"006":200,"S1":999}.get(n,70)); pick+=[(syms[sc[j]],n,int(j)) for j in np.sort(rng.choice(i,k,replace=False))]
P=pd.DataFrame(pick,columns=["s","n","j"])
for s,g in P.groupby("s"):
    b=load(s)
    for n,j in zip(g.n,g.j):
        d=str(days[day[j]]); t=mins(int(tod[j])); o=conds(n,b,d,t); fh=next((q for q in range(I[n][0],t+1,5) if sat(n,conds(n,b,d,q))),None)
        for ge_ in ([EX[n]] if EX[n] else ["t05s1","t1s1","holdtr"]):
            pr=float(ld("a_r_short_"+ge_)[j]); one=.25*float(ld("a_atr_d_pct")[j])/100; pr-=1.4e-4/one+(3e-4/one if pr<=-1 else 0)
            row=dict(setup=n,exit=ge_,symbol=s,date=d,tod=hh(t),ok_here=sat(n,o),first_rebuilt=hh(fh) if fh else 0,r_panel=pr,r_mine=outcome(b,d,t,o,ge_),atr_err=.25*0+o["atr"]/o["close"]*100-float(ld("a_atr_d_pct")[j]))
            for c,_,_ in I[n][2]: row["e_"+c]=o[c]-float(ld("a_"+c)[j])
            row["e_spy_fo"]=o["spy_fo"]-float(ld("a_spy_fo")[j]); rows.append(row)
T=pd.DataFrame(rows); T.round(5).to_csv(OUT+"/sk_minutes.csv",index=False)
T["diff"]=T.r_mine-T.r_panel; T["first_same"]=T.first_rebuilt==T.tod
print(T.groupby(["setup","exit"]).agg(n=("diff","size"),cond_ok=("ok_here","mean"),first_same=("first_same","mean"),panel=("r_panel","mean"),mine=("r_mine","mean"),maxdiff=("diff",lambda x:x.abs().max()),gt02=("diff",lambda x:(x.abs()>.02).sum()),nan=("diff",lambda x:x.isna().sum())).to_string())
print(T.filter(like="e_").abs().max().to_string()); print(T.atr_err.abs().max())
print(T[(~T.first_same)|(T["diff"].abs()>.02)|~T.ok_here].drop(columns=[c for c in T if c.startswith("e_") and T[c].isna().all()]).to_string())
# reverse check: random symbol-days on up-tape dates; does the rebuilt scan find hits the panel lacks?
x=[];
for n in ("006","S1"):
    hd=np.unique(day[H[n]]); Hs=set(np.asarray(sd[H[n]]).tolist())
    m=np.flatnonzero(np.isin(day,hd)&(np.asarray(tod)==1030)&(np.asarray(ld("a_adv20"))>=I[n][3])); m=m[(days[day[m]]<"2024-11-01")|(days[day[m]]>="2025-04-01")]
    big=m[np.isin(days[day[m]],["2025-04-07","2026-04-02"])]
    for j in np.r_[rng.choice(big,60,replace=False),rng.choice(m,60,replace=False)]:
        b=load(syms[sc[j]]); d=str(days[day[j]]); mine=any(sat(n,conds(n,b,d,q)) for q in range(590,661,5)); x.append((n,mine,int(sd[j]) in Hs,syms[sc[j]],d))
x=pd.DataFrame(x,columns=["setup","mine","panel","s","d"]); print(x.groupby(["setup","mine","panel"]).size()); print(x[x.mine!=x.panel])
