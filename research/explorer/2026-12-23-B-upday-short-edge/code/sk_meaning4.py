"""Skeptic (meaning), part 4: gross ATR effect; time-of-day per hour left. POST HOC. Educational only."""
import io,contextlib,sys,json
from pathlib import Path
src=open(Path(__file__).parent/"sk_meaning.py").read().split("# S1 ablation")[0].split("SP={")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src,"x","exec"),dict(globals()) if 0 else globals())
from mcf.research.generator.spec import WINDOWS
stock=(~etf)&etb
adv=np.asarray(a["adv20"])
# gross ATR effect: price from cache daily first bar
import pyarrow.parquet as pq
B=np.flatnonzero((np.asarray(a["spy_fo"])>.25)&(adv>=95e6)&stock[sc]&(tod%100%30==0)&(tod>=1000))
names=np.unique(sc[B])[::5];px={}
TZ="America/New_York";LO=pd.Timestamp("2024-11-01",tz=TZ);HI=pd.Timestamp("2025-03-01",tz=TZ);import datetime as dtm
for y in names:
    fn=f"/home/user/MCF/data/cache_hist/1Min/{P.sym_names[y]}.parquet"
    try: ic=pq.read_schema(fn).pandas_metadata["index_columns"][0]
    except Exception: continue
    x=pd.read_parquet(fn,columns=["close"],filters=[[(ic,"<",LO)],[(ic,">=",HI)]])
    x=x[(x.index.hour==10)&(x.index.minute==0)]
    for d_,c_ in zip(x.index.strftime("%Y-%m-%d"),x.close):px[(y,d_)]=c_
print("names with price",len({k[0] for k in px}))
B=B[np.isin(sc[B],names)];pr=np.array([px.get((y,d_),np.nan) for y,d_ in zip(sc[B],P.days[day[B]])])
r=P.r("t1s1",B);R1=pr*.0025*np.asarray(a["atr_d_pct"][B],float);bp=.25*np.asarray(a["atr_d_pct"][B],float)*100
mult=np.where(tod[B]<1030,1.4,1.);st=r<=-1;tg=r>.0
ec=(.01+pr*1e-4)*mult
# target exits free; decide target when r+entry cost close to 1
gt=r+ec/R1+1.4/bp;istgt=np.abs(gt-1)<.02
gross=gt+np.where(istgt,0,(.01+pr*1e-4+np.where(st,.02,0))/R1)+np.where(st,3/bp,0)
at=np.asarray(a["atr_d_pct"][B],float);fit=P.split[B]==0;up=P.daytype[day[B]]=="up";q1,q2=np.nanquantile(at[fit],[1/3,2/3])
print("gross check: stops median",np.nanmedian(gross[st]),"p5/p95",np.nanpercentile(gross[st],[5,95]))
for lab,v in(("net",r),("gross",gross)):
  for w,m in(("FIT",fit),("VAL",~fit)):
    df=pd.DataFrame(dict(d=day[B],v=v,k=np.where(at<=q1,"lo",np.where(at>q2,"hi","mid"))))[up&m&np.isfinite(v)];g=df.groupby(["d","k"]).v.mean().unstack();x=(g.hi-g.lo).dropna()
    print("ATR top-bottom t1s1 up days",lab,w,round(x.mean(),3),"t",round(x.mean()/x.std()*len(x)**.5,2),"| levels lo/hi",g.lo.mean().round(3),g.hi.mean().round(3))
