import sys, os, json
import pandas as pd, numpy as np
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, B); os.chdir(B)
import score_method as SM
out={}
for tool, pred, cov in [("replay","tools/replay_aslive_pred.parquet","tools/replay_aslive_cover.csv"),("shadow","tools/shadow_pred.parquet","tools/shadow_cover.csv")]:
    L=SM.load_live(); names=SM.setups_for("calibration"); L=L[L.setup.isin(names)]
    P=pd.read_parquet(pred); P=P[P.setup.isin(names)].copy(); P["entry_utc"]=SM._utc(P.entry_time); P["date"]=P.entry_utc.dt.tz_convert(SM.NY).dt.strftime("%Y-%m-%d")
    cv=pd.read_csv(cov); L=L[SM._cover_mask(L,cv)].reset_index(drop=True); P=P[SM._cover_mask(P,cv)].reset_index(drop=True)
    pr=SM._match(L,P); a=[x for x,_ in pr]; b=[y for _,y in pr]
    lv=L.loc[a].reset_index(drop=True); pv=P.loc[b].reset_index(drop=True)
    risk=(lv.entry-lv.stop).abs()
    ent=-(pv.entry-lv.entry)*lv.side/risk
    gap=pv.r-lv.r
    # exit price part in R (raw prices): (pv.exit - lv.exit)*side/risk
    ex=(pv.exit-lv.exit)*lv.side/risk
    costd=gap-(ent+ex)   # residual: cost model / share-size / partial-exit effects
    df=pd.DataFrame({"reason":lv.exit_reason.astype(str).str.replace("scaled+","",regex=False),"gap":gap,"entry":ent,"exit":ex,"resid":costd})
    t=df.groupby("reason").agg(n=("gap","size"),gap=("gap","mean"),entry=("entry","mean"),exit=("exit","mean"),resid=("resid","mean"))
    t["gap_contrib_per_trade"]=t.n*t.gap/len(df)
    print(tool, "overall", df[["gap","entry","exit","resid"]].mean().round(4).to_dict()); print(t.round(4).to_string())
    out[tool]={"overall":df[["gap","entry","exit","resid"]].mean().round(4).to_dict(),"by_live_exit_reason":t.round(4).reset_index().to_dict("records")}
json.dump(out,open("tools/matched_gap_by_exit.json","w"),indent=1)
