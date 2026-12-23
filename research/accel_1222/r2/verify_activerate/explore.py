"""POST-HOC exploratory checks (added after the pre-registered scoring; labelled as such). Live run 1."""
import json, numpy as np, pandas as pd
from scipy.stats import spearmanr
rng=np.random.default_rng(7)
def boot(df, f, B=2000):
    g=df.group.values; ug=np.unique(g); idx={u:np.where(g==u)[0] for u in ug}; o=[]
    for _ in range(B):
        ii=np.concatenate([idx[u] for u in rng.choice(ug,len(ug))])
        try: o.append(f(df.iloc[ii]))
        except Exception: pass
    o=np.array(o,float); o=o[np.isfinite(o)]; return [round(float(np.percentile(o,2.5)),3), round(float(np.percentile(o,97.5)),3)]
out={}
for h in ["HA","HB"]:
    d=pd.read_csv(f"pred_{h}.csv",index_col=0); gq=d[d.has_screen>0]
    sp=lambda x: spearmanr(x.screen_day_rate,x.rate).statistic
    r={"n_gen":len(gq),"screen_raw_spearman":round(sp(gq),3),"ci":boot(gq,sp),
       "M2_gen_bias":round(float((gq.pred_M2-gq.rate).mean()),3),"M2_gen_mae":round(float((gq.pred_M2-gq.rate).abs().mean()),3),
       "B1_gen_mae":round(float((gq.pred_B1-gq.rate).abs().mean()),3),
       "M2_minus_B1_gen_mae_ci":boot(gq,lambda x:(x.pred_M2-x.rate).abs().mean()-(x.pred_B1-x.rate).abs().mean()),
       "M2_gen_slope":round(float(np.polyfit(gq.pred_M2,gq.rate,1)[0]),3),"M2_gen_slope_ci":boot(gq,lambda x:np.polyfit(x.pred_M2,x.rate,1)[0])}
    ng=d[d.has_screen==0]
    r["nongen_n"]=len(ng); r["nongen_B1_spearman"]=round(spearmanr(ng.pred_B1,ng.rate).statistic,3); r["nongen_M1_spearman"]=round(spearmanr(ng.pred_M1,ng.rate).statistic,3)
    r["nongen_M1_ci"]=boot(ng,lambda x:spearmanr(x.pred_M1,x.rate).statistic)
    # tpad within GEN: screen trades per signal day
    t=gq[gq.A>=3]; r["gen_tpad_screen_spearman"]=round(spearmanr(t.screen_tpd,t.tpad).statistic,3); r["gen_tpad_ci"]=boot(t,lambda x:spearmanr(x.screen_tpd,x.tpad).statistic)
    q=pd.qcut(gq.pred_M2.rank(method="first"),4,labels=False)
    r["gen_M2_quartiles_pred_actual_n"]=[[round(gq.pred_M2[q==b].mean(),3),round(gq.rate[q==b].mean(),3),int((q==b).sum())] for b in range(4)]
    out[h]=r
# era shift: same setups seated both before and from 12-02
import sys; sys.path.insert(0,"/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth"); import truth
ss,_=truth.load(); sd=ss.groupby(["setup","date"]).agg(seated=("seated","max"),active=("active","max")).reset_index(); sd=sd[sd.seated==1]
sd["era"]=np.where(sd.date>="2026-12-02","arena","pre")
e=sd.groupby(["setup","era"]).active.agg(["mean","size"]).unstack(); e=e[(e[("size","pre")]>=5)&(e[("size","arena")]>=5)]
out["era_same_setups"]={"n":len(e),"pre_rate_mean":round(e[("mean","pre")].mean(),3),"arena_rate_mean":round(e[("mean","arena")].mean(),3),
   "rank_corr_pre_vs_arena":round(spearmanr(e[("mean","pre")],e[("mean","arena")]).statistic,3)}
json.dump(out,open("explore.json","w"),indent=1); print(json.dumps(out,indent=1))
