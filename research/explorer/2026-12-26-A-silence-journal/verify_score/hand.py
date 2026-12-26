"""Hand checks from raw bars + the Live poll log (offline recompute, own code): (1) poll part of all 68 lost-trigger claims, (2) trigger part of 15 random ones, (3) 10 random LOOKED seats, name by name.
Shared with MCF: the setup modules, feature maths, daily priors. Own: bar reading, poll reading, decided/undecided rule, cause, breadth, index columns. Educational only - not financial advice."""
import sys, os, json, gzip, random, subprocess, re, collections as C
S="/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad"; sys.path.insert(0,S+"/run"); os.chdir(S+"/run")
import numpy as np, pandas as pd, pyarrow.parquet as pq
from mcf.replay import harness, store
from mcf.strategies import setups as SS, lab_context as LC
from mcf.strategies.base import DayContext
from mcf.backtest.engine import universe_ok, in_play_filter
NY="America/New_York"; hm=lambda m:f"{(m+570)//60:02d}:{(m+570)%60:02d}"; mm=lambda s:int(s[:2])*60+int(s[3:5])-570
R=json.load(open(S+"/verify_score/raw.json")); claims=sorted(R["claims"])
random.seed(20261226); pick={tuple(x) for x in random.sample(claims,15)}
L=sorted((s for s in R["seats"] if s["replay_silent"] and s["n"]==11),key=lambda s:(s["account"],s["date"],s["seat"])); seats=random.sample(L,10)
def polls(a,d):
    b=harness.data_branch(a); out=[]
    for f in subprocess.run(["git","ls-tree","-r","--name-only",b,f"polls/{d}"],capture_output=True,text=True).stdout.split():
        for l in gzip.decompress(subprocess.run(["git","show",f"{b}:{f}"],capture_output=True).stdout).decode().splitlines():
            x=json.loads(l); out.append((x["t"],{s:mm(h[:2]+":"+h[2:]) for h,v in (x.get("late") or {}).items() for s in v},x))
    return sorted(out,key=lambda q:q[0])
def newest(P,m,sym,k):
    """minute of the newest bar of sym poll k could see"""
    c=mm(P[k][0]); lt=P[k][1].get(sym); c=c if lt is None else min(c,lt+1); i=np.searchsorted(m,c,"left"); return int(m[i-1]) if i else None
def why(P,m,sym,D,coded=False):
    i=int(np.searchsorted(m,D)); NX=int(m[i+1]) if i+1<len(m) else 9999
    dec=[P[k][0] for k in range(len(P)) if newest(P,m,sym,k)==D]
    cuts=[mm(p[0]) for p in P]
    late=[P[k][0] for k in range(len(P)) if D<cuts[k]<=NX and newest(P,m,sym,k)!=D]
    if dec: c="DECIDED"
    elif NX<cuts[0]: c="before first poll"
    elif late: c="missing or late bar"
    elif D%5!=4 and not coded: c="thin minute"   # a coded setup acts on every minute, so it has no thin bucket
    else: c="no poll"
    pr=[p[0] for p in P if mm(p[0])<=D][-1:]; nx=[p[0] for p in P if mm(p[0])>D][:1]
    return dict(bar=hm(D),prev_bar=hm(int(m[i-1])) if i else None,next_bar=hm(NX) if NX<9999 else None,poll_before=(pr or [None])[0],poll_after=(nx or [None])[0],decided_by=dec,cause=c)
def day(a,d,need_all):
    bars,pri,_=harness.session_inputs(cfg:=harness.account_config(a,d,as_live=True),d,universe="live",branch=harness.data_branch(a))
    P=polls(a,d); return cfg,bars,pri,P
def mybreadth(bars,upto=None):
    """breadth tables from raw bars; upto = only bars before that minute"""
    A=C.defaultdict(lambda:[0,0,0]); o9=None
    for s,b in bars.items():
        if not len(b): continue
        m=((b.index.asi8 if b.index.unit=="ns" else b.index.as_unit("ns").asi8)//60_000_000_000); m=m-(pd.Timestamp(f"{b.index[0].date()} 09:30",tz=NY).value//60_000_000_000)
        n=len(m) if upto is None else int(np.searchsorted(m,upto,"left"))
        if not n: continue
        q=m[:n]//5; st=np.flatnonzero(np.r_[True,q[1:]!=q[:-1]]); H=np.maximum.reduceat(b.high.to_numpy(float)[:n],st); Lo=np.minimum.reduceat(b.low.to_numpy(float)[:n],st); V=np.add.reduceat(b.volume.to_numpy(float)[:n],st)
        en=np.r_[st[1:],n]-1; c=b.close.to_numpy(float)[en]; o=b.open.to_numpy(float)[0]; cv=np.cumsum(V)
        with np.errstate(all="ignore"): vw=np.cumsum((H+Lo+c)/3*V)/cv
        for k,x,w in zip(q[st],c,vw):
            z=A[int(k)]
            if np.isfinite(w): z[0]+=x>w; z[1]+=1
            z[2]+=0 if not np.isfinite(o) else 0
            A[("o",int(k))][0]+=x>o; A[("o",int(k))][1]+=1
    return {k:z[0]/z[1] for k,z in A.items() if z[1]}
def table(bars,d,B,upto=None):
    idx=pd.date_range(f"{d} 09:30",periods=78,freq="5min",tz=NY); t=pd.DataFrame(index=idx)
    t["breadth"]=[B.get(k,np.nan) for k in range(78)]; t["breadth_open"]=[B.get(("o",k),np.nan) for k in range(78)]
    for s,c in (("SPY","spy_fo"),("QQQ","qqq_fo")):
        b=bars.get(s); r=b.groupby(b.index.floor("5min")).agg(h=("high","max"),l=("low","min"),c=("close","last"),v=("volume","sum")); t[c]=(r.c/b.open.iloc[0]-1)*100
        if s=="QQQ": vw=((r.h+r.l+r.c)/3*r.v).cumsum()/r.v.cumsum(); t["qqq_vwap"]=(r.c/vw-1)*100
    return t
def ctx(s,b,p,d,bars,pri): return DayContext(symbol=s,date=pd.Timestamp(d).date(),bars=b,prev_close=p.prev_close,prev_high=p.prev_high,prev_low=p.prev_low,atr=p.atr,avg_dollar_volume=p.adv,avg_cum_volume=p.avg_cum,avg_move=p.avg_move,prior5=getattr(p,"tail5",None),sma20=getattr(p,"sma20",float("nan")),peers=bars,index_priors=None)
real_table=LC.context_table
out={"claims":[],"looked":[]}
for a,d in sorted({(c[0],c[1]) for c in claims}|{(s["account"],s["date"]) for s in seats}):
    cfg,bars,pri,P=day(a,d,1); strat={s.name:s for s in SS.build_strategies(cfg)}
    M={}
    def mins(s):
        if s not in M: b=bars[s]; M[s]=(b.index.as_unit("ns").asi8//60_000_000_000)-(pd.Timestamp(f"{d} 09:30",tz=NY).value//60_000_000_000)
        return M[s]
    for c in [c for c in claims if (c[0],c[1])==(a,d)]:
        _,_,n,s,t,cause=c; w=why(P,mins(s),s,mm(t),not hasattr(strat[n],"mod")); r=dict(account=a,date=d,setup=n,symbol=s,claimed=cause,**w,poll_ok=not w["decided_by"],cause_ok=w["cause"]==cause,sampled=tuple(c) in pick)
        if tuple(c) in pick:
            st=strat[n]; D=mm(t); j=int(np.searchsorted(mins(s),D)); SS._LAB_FRAMES.clear(); LC._CACHE.clear()
            cut={k:b.iloc[:int(np.searchsorted(mins(k),D+1,"left"))] for k,b in bars.items()}; cut={k:b for k,b in cut.items() if len(b)}
            tab=table(cut,d,mybreadth(cut)); LC.context_table=lambda peers,cols,tab=tab:tab[[q for q in cols if q in tab]]
            x=ctx(s,cut[s],pri[s],d,cut,pri)
            if hasattr(st,"mod"):
                g=type(st).generate(st,x); r["fires_on_that_bar"]=any(y.bar_index==j for y in g); r["eligible"]=bool(type(st).eligible(st,x)); r["earlier_signals"]=[hm(int(mins(s)[y.bar_index])) for y in g if y.bar_index<j]
                f=next(iter(SS._LAB_FRAMES.values())); b5=int(D-(D%5) if D%5==4 else (mins(s)[j-1]//5)*5); z=f.iloc[-1] if len(f) else None
                src=open(st.mod.__file__).read(); cols=[q for q in dict.fromkeys(re.findall(r"[\"'](\w+)[\"']",src))]
                ff=LC.add_context(f,cut,st.context,None) if st.context else f
                r["values"]={q:round(float(ff[q].iloc[-1]),4) for q in cols if q in ff and np.isreal(ff[q].iloc[-1])}; r["layers"]=getattr(st.mod,"LAYERS",[]); r["window"]=st.window
                b=cut[s] if D%5==4 else cut[s].iloc[:j]; q=b.groupby(b.index.floor("5min")).agg(h=("high","max"),l=("low","min"),c=("close","last"),v=("volume","sum")); vw=((q.h+q.l+q.c)/3*q.v).sum()/q.v.sum()
                k=mins(s)[j]; r["own"]={"fromOpen":round((q.c.iloc[-1]/b.open.iloc[0]-1)*100,4),"vwapDistPct":round((q.c.iloc[-1]/vw-1)*100,4),"gap":round((b.open.iloc[0]/pri[s].prev_close-1)*100,4)}
                r["frame_check"]={q:round(float(f[q].iloc[-1]),4) for q in r["own"] if q in f}
            else:
                g=list(type(st).generate(st,x)); r["coded_signals"]=[[hm(int(mins(s)[y.bar_index])),y.entry_type,y.entry_price] for y in g]
                r["bars_around"]=[[str(t)[11:16],*map(float,v)] for t,v in zip(bars[s].index[max(0,j-4):j+3],bars[s][["open","high","low","close","volume"]].to_numpy()[max(0,j-4):j+3])]
            LC.context_table=real_table
        out["claims"].append(r)
    todo=[s for s in seats if (s["account"],s["date"])==(a,d)]
    if todo:
        tab=table(bars,d,mybreadth(bars)); LC.context_table=lambda peers,cols,tab=tab:tab[[q for q in cols if q in tab]]
        X=[ctx(s,b,pri[s],d,bars,pri) for s,b in bars.items() if s in pri and len(b)]; X=[x for x in X if universe_ok(x,cfg)]
        orv=[x.rvol().iloc[min(4,len(x.bars)-1)] for x in X]; X,orv=in_play_filter(X,orv,cfg)
        cuts=np.array([mm(p[0]) for p in P])
        for s in todo:
            st=strat[s["seat"]]; r=dict(account=a,date=d,seat=s["seat"],a11=s["a11"],file=dict(bars=s["bars"],watched=s["watched"],missed=s["missed"])); hits=[]; tot=looked=0; nn=0; best=C.Counter()
            if not hasattr(st,"mod"):
                p=st.params; q=p.get("signal_symbol") or p.get("symbol"); b=bars[q]; k=b[(b.index<pd.Timestamp(f"{d} 10:06",tz=NY))]; r.update(params={z:str(v) for z,v in p.items()},max_drop_pct=round((1-k.low.min()/b.open.iloc[0])*100,3),drop_by_0955=round((1-b[b.index<pd.Timestamp(f"{d} 09:55",tz=NY)].low.min()/b.open.iloc[0])*100,3),layers=st.__class__.__name__,first_poll=P[0][0]); out["looked"].append(r); continue
            lo,hi=st.window or (950,1500); lo=max(950,lo); hi=min(1500,hi); lo,hi=[z//100*60+z%100-570 for z in (lo,hi)]
            for x in X:
                if x.avg_dollar_volume<st.min_adv or (st.symbols is not None and x.symbol not in st.symbols) or not st.trades_symbol(x.symbol): continue
                pf=st.prefilter or ""
                if pf.startswith(("gap_le:","gap_ge:")):
                    g=(float(x.bars.open.iloc[0])/x.prev_close-1)*100; v=float(pf.split(":")[1])
                    if not (g<=v if pf[4:6]=="le" else g>=v): continue
                nn+=1; m=mins(x.symbol); q=m//5; last=np.r_[q[1:]!=q[:-1],True]; mu=SS.LabStrategy
                # decision bars
                for bk in np.unique(q):
                    if not lo<=bk*5+5<=hi: continue
                    i=np.searchsorted(m,bk*5+4,"left")
                    if i>=len(m): continue
                    D=int(m[i]); 
                    if D>=385: continue
                    NX=int(m[i+1]) if i+1<len(m) else 9999; tot+=1
                    a0,b0=np.searchsorted(cuts,D,"right"),np.searchsorted(cuts,NX,"right")
                    looked+=any(P[z][1].get(x.symbol,9999)>=D for z in range(a0,b0))
                for y in type(st).generate(st,x): hits.append([x.symbol,hm(int(m[y.bar_index]))])
                if len(SS._LAB_FRAMES)>500: SS._LAB_FRAMES.clear()
            r.update(names=nn,bars=[tot,looked],watched=round(looked/tot,3) if tot else None,triggers_full_day=hits[:20],n_triggers=len(hits)); out["looked"].append(r)
        LC.context_table=real_table; SS._LAB_FRAMES.clear()
    print(a,d,"done",flush=True)
    json.dump(out,open("/home/user/mcf-research/research/explorer/2026-12-26-A-silence-journal/verify_score/hand.json","w"),indent=1,default=str)
