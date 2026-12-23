"""Skeptic (meaning and use): simple rivals. POST HOC. 2-year screen, LR8. Educational only - not financial advice."""
import sys, json, re, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path[:0]=[str(Path(__file__).parent),"/home/user/MCF"]
from common import Panel, stats
from mcf.research.generator.screen import _cmp
SCR=Path("/tmp/claude-0/-home-user-MCF/d5002f0b-ea09-58dc-89da-810b1339a6e7/scratchpad")
P=Panel();a=P.a;day=np.asarray(P.day);tod=np.asarray(a["tod"]);T0=time.time()
U=pd.read_csv("/home/user/MCF/data/universe.csv",dtype={"symbol":str},keep_default_na=False).drop_duplicates("symbol").set_index("symbol")
nm=pd.Series(P.sym_names).map(U["name"]).fillna("")
ETFRX=r"ETF|Trust|Fund|ProShares|Direxion|iShares|SPDR|\b2X|\b3X|Daily|Leverage|T-Rex|GraniteShares|ETN"
etf=nm.str.contains(ETFRX,case=False,regex=True).to_numpy()|(nm=="").to_numpy()&np.isin(P.sym_names,["SPY","QQQ"])
bc=[c for c in U.columns if "borrow" in c.lower() or c.lower()=="etb"][0]
etb=pd.Series(P.sym_names).map(U[bc].astype(str).str.lower()=="true").fillna(False).to_numpy(bool)
print("universe cols",list(U.columns),"syms",len(nm),"etf-name",etf.sum(),"etb",etb.sum(),"name missing",(nm=="").sum(), list(P.sym_names[(nm=="").to_numpy()][:40]))
sc=np.asarray(P.sym_codes)
MD={"2025-04-07","2026-04-02","2026-10-20"}
f=lambda z:"n=0" if not z["n"] else f"n {z['n']} days {z['days']} avg {z['avg']:+.3f} t {z['t'] if z['t'] is None else round(z['t'],2)} wo {z['wo_best'] if z['wo_best'] is None else round(z['wo_best'],3)} share {z['best_share'] if z['best_share'] is None else round(z['best_share'],2)}"
def cond(cs,lo,hi,adv):
    c=np.flatnonzero((tod>=lo)&(tod<=hi))
    for k,op,v in cs:
        c=c[_cmp(a[k][c].astype(np.float32),op,np.float32(np.float16(v)))]
    c=c[np.asarray(a["adv20"][c])>=adv]
    return c
SP={"006":([("spy_fo",">",.5),("or_high_dist_atr",">=",.42),("range_exp",">=",1.6)],950,1100,150e6,"holdtr"),
"117":([("qqq_fo",">",.6),("bear_div","==",1),("ret_since950_atr",">=",.6)],950,1030,95e6,"hold"),
"128":([("spy_fo",">",.25),("buyPressure",">=",.5),("gap","<=",-2.1),("ret3",">=",.35)],1400,1500,150e6,"t1s1"),
"144":([("breadth",">",.6),("ret_since950_atr",">=",.6),("rsiSlope",">=",14),("vwapReclaim","==",1)],950,1030,95e6,"t05s1"),
"166":([("qqq_fo",">",0),("emaDiff_chg3","<=",-.15),("rsi2",">=",100)],1400,1500,150e6,"t1s05"),
"188":([("qqq_fo",">",.6),("sma20_dist_pct",">=",.32),("sma20_slope_pct","<=",-.15),("upper_wick",">=",.59)],950,1100,20e6,"holdtr"),
"S1":([("spy_fo",">",.25),("or_high_dist_atr",">=",.5),("range_exp",">=",1.5),("upper_wick",">=",.5)],950,1100,95e6,"t05s1")}
S1b=SP["S1"]
def ctrl(idx,geom,adv,excl,atrbin,strong=False):
    """same-minute mean over stock universe; atr matched (log-ratio within 25%), optionally also or_high_dist_atr >= .5; self excluded"""
    out=np.full(len(idx),np.nan);key=day[idx].astype(np.int64)*2400+tod[idx]
    byd={}
    for d in np.unique(day[idx]):
        lo,hi=DS[d]  # row list for the day
        rows=ORD[lo:hi]
        rows=rows[(np.asarray(a["adv20"][rows])>=adv)&~excl[sc[rows]]]
        tt=tod[rows];at=np.asarray(a["atr_d_pct"][rows],float);r=P.r(geom,rows)
        oh=np.asarray(a["or_high_dist_atr"][rows],float) if strong else None
        for j in np.flatnonzero(day[idx]==d):
            m=(tt==tod[idx[j]])&np.isfinite(r)&(rows!=idx[j])
            if atrbin: m&=np.abs(np.log(at/float(a["atr_d_pct"][idx[j]])))<=np.log(1.25)
            if strong: m&=oh>=.5
            if m.sum()>=(1 if strong else 5): out[j]=r[m].mean()
    return out
hits={k:P.first(cond(*v[:4])) for k,v in SP.items()}
need=np.unique(np.concatenate([day[h] for h in hits.values()]))
o=np.argsort(day,kind="stable");ds=day[o];ORD=o;DS={d:(np.searchsorted(ds,d),np.searchsorted(ds,d,"right")) for d in need}
spysym=np.flatnonzero(P.sym_names=="SPY");print("SPY in panel",spysym)
nohi=np.zeros(len(P.sym_names),bool)
res={}
for k,(cs,lo,hi,adv,g) in SP.items():
    h=hits[k];r=P.r(g,h);h=h[np.isfinite(r)];r=r[np.isfinite(r)];d=day[h];up=P.daytype[d]=="up";s=sc[h]
    big=np.isin(P.days[d],list(MD));big1=P.days[d]=="2025-04-07"
    print(f"\n== {k} {g}: all {f(stats(r,d))} | up {f(stats(r[up],d[up]))}")
    print(f"   ETF-name share {etf[s].mean():.1%} non-ETB {(~etb[s]).mean():.1%}")
    st=~etf[s]&etb[s]
    print("   ETB stocks only: all",f(stats(r[st],d[st])),"| up",f(stats(r[st&up],d[st&up])))
    print("   non-ETB:",f(stats(r[~etb[s]],d[~etb[s]])),"| ETFs",f(stats(r[etf[s]],d[etf[s]])))
    if len(h)<5000:
        for lab,kw in (("plain exETF",(False,False)),("ATR-matched exETF",(True,False)),("ATR+stretched>=.5 exETF",(True,True))):
            c=ctrl(h,g,adv,etf,*kw);m=np.isfinite(c)&~etf[s];x=r-c
            print(f"   excess vs {lab}: cover {m.mean():.0%} ctrl {c[m].mean():+.3f} all",f(stats(x[m],d[m])),"| up",f(stats(x[m&up],d[m&up])),"| w/o 3 big days",f(stats(x[m&~big],d[m&~big])))
    # simplest rival: short SPY / QQQ at the same first-of-day minute (one trade per day)
    if len(spysym):
        key=d.astype(np.int64)*2400+tod[h];sp=np.flatnonzero(sc==spysym[0]);sk=day[sp].astype(np.int64)*2400+tod[sp];oo=np.argsort(sk);j=np.searchsorted(sk[oo],key).clip(0,len(sk)-1);hit=sk[oo][j]==key
        rr=P.r(g,sp[oo][j]);q=hit&np.isfinite(rr)
        print("   short SPY itself at the same entries:",f(stats(rr[q],d[q])),"| up",f(stats(rr[q&up],d[q&up])),"| corr of day means",round(np.corrcoef(pd.Series(r[q]).groupby(d[q]).mean(),pd.Series(rr[q]).groupby(d[q]).mean())[0,1],2))
print("t",time.time()-T0)
# S1 ablation
print("\nS1 ablation t05s1 (2 spike days out = 2025-04-07, 2026-04-02)")
C=S1b[0]
def show(lab,cs):
    h=P.first(cond(cs,950,1100,95e6));r=P.r("t05s1",h);ok=np.isfinite(r);h,r=h[ok],r[ok];x=r-P.control("t05s1",h);d=day[h];b=np.isin(P.days[d],["2025-04-07","2026-04-02"])
    print(f"  {lab}: R",f(stats(r,d)),"| R w/o 2",f(stats(r[~b],d[~b])),"| excess",f(stats(x,d)),"| excess w/o 2",f(stats(x[~b],d[~b])))
show("full",C);show("stretch only",C[:2]);show("no wick",C[:3]);show("no range",[C[0],C[1],C[3]]);show("no stretch",[C[0],C[2],C[3]])
print("  no tape rule:");show("no tape",C[1:])
