import pandas as pd, numpy as np, json
F="/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/swarm/F_signal/"
cells={"rng_atr_D10":lambda d:d.rng_atr>=1.4990589528264686,"mom30_a_D1":lambda d:d.mom30_a<=-0.31,
       "rvol_D10":lambda d:d.rvol>=2.2,"rng_atr_D1":lambda d:d.rng_atr<0.47,"atrp_D10":lambda d:d.atrp>=0.10}
out={}
for W in ("T3","T2","X","LIVE"):
    d=pd.read_parquet(F+f"sig_{W}.parquet")
    d=d[d.risk>0]
    d["h"]=(d.first1R==1).astype(float); d["l"]=(d.first1R==-1).astype(float)
    bh=d.groupby("setup").h.transform("mean"); bl=d.groupby("setup").l.transform("mean")
    rcol="rl" if W=="LIVE" and d.rl.notna().any() else "r8"
    br=d.groupby("setup")[rcol].transform("mean")
    for c,fn in cells.items():
        m=fn(d).fillna(False)
        e=d[m]
        res=e.groupby("date")[rcol].sum(); bestshare=res.max()/res.sum() if res.sum()>0 else None
        tot=e[rcol].sum(); wob=(tot-res.max())/(len(e)-(e.date==res.idxmax()).sum())
        out[f"{c}|{W}"]=dict(n=int(m.sum()),hit=round(e.h.mean(),3),base=round(bh[m].mean(),3),lose=round(e.l.mean(),3),lbase=round(bl[m].mean(),3),
            dirshare=round(e.h.sum()/(e.h.sum()+e.l.sum()),3),dirbase=round((bh[m]/(bh[m]+bl[m])).mean(),3),
            R=round(e[rcol].mean(),3),Rsetup=round(br[m].mean(),3),R_wo_best=round(wob,3))
        print(c,W,out[f"{c}|{W}"])
json.dump(out,open("../out/fcheck.json","w"),indent=0)
