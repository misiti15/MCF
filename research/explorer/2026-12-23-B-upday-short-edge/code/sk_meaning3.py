"""Skeptic (meaning), part 3: fill delay on ETB stocks; ATR/ETF-matched excess for all 111; gross ATR effect; time-of-day per hour left. POST HOC. Educational only."""
import io,contextlib,sys,json
from pathlib import Path
src=open(Path(__file__).parent/"sk_meaning.py").read().split("# S1 ablation")[0].split("SP={")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src,"x","exec"),dict(globals()) if 0 else globals())
from mcf.research.generator.spec import WINDOWS
stock=(~etf)&etb
Z=pd.read_pickle(SCR/"tmp/p5_trades.pkl");ns=dict(zip(P.sym_names,stock));Z["stk"]=Z.symbol.map(ns).astype(bool)
for (s,e),q in Z.groupby(["setup","exit"]):
    if not("006" in s or "S1" in s): continue
    q=q[q.stk]
    for c in ("r","r_d0","r_d1","r_d2"):
        k=q[c].notna();u=k&(q.daytype=="up");b=k&~q.date.isin(MD)
        print(s,e,"ETB stocks",c,f(stats(q[c][k],q.date[k])),"| up",f(stats(q[c][u],q.date[u])),"| x3",f(stats(q[c][b],q.date[b])),"| FIT/VAL",round(q[c][k&(q.split=="FIT")].mean(),3),round(q[c][k&(q.split=="VALID")].mean(),3))
# matched control: stocks only, minute x fixed log-ATR bin
adv=np.asarray(a["adv20"]);rs=np.flatnonzero((adv>=95e6)&stock[sc]);ab=lambda i:np.clip(np.floor(np.log(np.asarray(a["atr_d_pct"][i],float))/.25).astype(int),-4,12)+4
mk=lambda i:day[i].astype(np.int64)*2400+tod[i]
Cc={}
def ct(g,i):
    if g not in Cc:
        r=P.r(g,rs);o_=np.isfinite(r);k=mk(rs)[o_]*20+ab(rs)[o_];u,inv,n=np.unique(k,return_inverse=True,return_counts=True);Cc[g]=(u,np.bincount(inv,r[o_])/n,n)
        k2=mk(rs)[o_];u2,i2=np.unique(k2,return_inverse=True);Cc[g]+=(u2,np.bincount(i2,r[o_])/np.bincount(i2))
    u,m,n,u2,m2=Cc[g];k=mk(i)*20+ab(i);j=np.searchsorted(u,k).clip(0,len(u)-1);x=np.where((u[j]==k)&(n[j]>=5),m[j],np.nan)
    j2=np.searchsorted(u2,mk(i)).clip(0,len(u2)-1);return x,np.where(u2[j2]==mk(i),m2[j2],np.nan)
pool=pd.read_csv(Path(__file__).parents[3]/"gen_pool_1222/pool.csv");pool=pool[pool.side=="short"]
six=[f"POOL1222-{k}" for k in("006","117","128","144","166","188")];out=[];T=[]
upc={"spy_fo","qqq_fo","breadth","breadth_open"}
for _,p in pool.iterrows():
    s=json.loads(p.spec_json);lo,hi=WINDOWS[s["window"]]
    h=P.first(cond([tuple(c) for c in s["conds"]],lo,hi,s["min_adv"]));h=h[stock[sc[h]]];r=P.r(p.geom,h);q=np.isfinite(r);h,r=h[q],r[q]
    c,c0=ct(p.geom,h);d=day[h];up=P.daytype[d]=="up";va=P.split[h]==1;b=np.isin(P.days[d],["2025-04-07"])
    grp="six" if p.pool_id in six else "ctx" if any(x[0] in upc and x[1]==">" for x in s["conds"]) else "oth"
    w=stats(r,d);uu=stats(r[up],d[up]);ff=lambda m:r[m].mean() if m.any() else np.nan
    m=np.isfinite(c)&up;e=stats((r-c)[m],d[m]);m0=np.isfinite(c0)&up;e0=stats((r-c0)[m0],d[m0])
    out.append(dict(id=p.pool_id,grp=grp,n=len(r),avg=w["avg"],t=w["t"],wo=w["wo_best"],up=uu.get("avg"),upwo=uu.get("wo_best"),upFIT=ff(up&~va),upVAL=ff(up&va),up_x0407=ff(up&~b),upFIT_x0407=ff(up&~va&~b),ex0=e0.get("avg"),ex0_t=e0.get("t"),exA=e.get("avg"),exA_t=e.get("t")))
    T.append(pd.DataFrame(dict(g=grp,x=(r-c)[m],x0=(r-c0)[m],d=d[m])))
o_=pd.DataFrame(out);o_.round(4).to_csv(Path(__file__).parents[1]/"results/sk_meaning_pool_etb.csv",index=False)
T=pd.concat(T)
for g,q in T.groupby("g"):print("up-day excess ETB stocks",g,"stock control",f(stats(q.x0,q.d)),"| +ATR matched",f(stats(q.x,q.d)))
print("mean of setups by grp\n",o_.groupby("grp")[["avg","up","ex0","exA"]].mean().round(3),"\n exA>0:",o_.groupby("grp").exA.apply(lambda x:(x>0).mean()).round(2).to_dict())
print(o_[o_.grp=="six"].round(3).to_string())
rob=o_[(o_.avg>0)&(o_.wo>0)&(o_.upFIT>0)&(o_.upVAL>0)&(o_.upwo>0)];print("robust up-day pos (pool, ETB):\n",rob.round(3).to_string())
print("up>0:",(o_.up>0).sum(),"list",o_[o_.up>0].id.tolist())
