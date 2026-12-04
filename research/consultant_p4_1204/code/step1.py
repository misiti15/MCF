import sys, numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/witis4")
from mcf.report import c20 as C20
from mcf.report import primary_candidates as PC
S="/tmp/claude-0/s/804116598332/scratchpad/"
t=pd.read_pickle(S+"trades.pkl"); t=t[t.account!="graveyard"]
lots=C20.lots_frame(t); b=PC.per_setup(lots)
# latch approx: within setup-day in entry order, drop lots after cumulative R <= -2 (closed-order approx)
def latch(g):
    c=g.r.cumsum().shift(fill_value=0); return g[c>-2].r.sum()
lr=lots.groupby(["setup","date"]).apply(latch).groupby("setup").sum()
dd=lots.groupby(["setup","date"]).r.sum()
dt=dd.groupby("setup").agg(lambda s: s.mean()/(s.std(ddof=1)/np.sqrt(len(s))) if len(s)>2 and s.std()>0 else np.nan)
b["latchR"]=lr; b["dayt"]=dt; b["shrunk"]=b.n/(b.n+150)*b.avg_r+150/(b.n+150)*-0.10
b["top2"]=dd.groupby("setup").apply(lambda s:s.sum()-s.nlargest(2).sum())
conds={"days>=15":b.days>=15,"n>=60":b.n>=60,"avg>0":b.avg_r>0,"exbest>0":b.exbest_avg_r>0,"share<.5":b.best_share<0.5,
 "r_ex_pile>0":b.r_ex_pile>0,"latchR>0":b.latchR>0,"shrunk>0":b.shrunk>0,"dayt>=1.5":b.dayt>=1.5}
m=pd.Series(True,index=b.index); print("setups",len(b))
for k,v in conds.items(): m&=v; print(f"{k:12s} cumulative pass {int(m.sum())}")
cols=["n","days","total_r","avg_r","exbest_avg_r","best_share","shrunk","dayt","latchR","r_ex_pile","top2"]
pre=b[(b.days>=15)&(b.n>=60)&(b.avg_r>0)].sort_values("shrunk",ascending=False)
print(pre[cols].round(3).to_string())
# count failing exactly one cond
fails=pd.DataFrame(conds).apply(lambda r:[k for k,v in r.items() if not v],axis=1)
one=fails[fails.map(len)<=2]; print(one.to_string())
print(b.loc[["CWT14-failbrk-orl-p10-long-WB5"],cols].round(3).to_string())
ar=lots[lots.date>="2026-12-02"]; ba=ar.groupby("setup").r.agg(["size","sum"]); print("ARENA setups traded",len(ba),"max days",ar.groupby("setup").date.nunique().max())
