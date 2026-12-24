"""Chart from the TEST numbers in t4_replay/test_scores.json (re-scored in verify_t4_t5). Educational only - not financial advice."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
A=[("Old engine: no delay (K0)",91.91,11.18),("Plain 54-second delay (K1)",93.58,9.14),("Chosen: delay from archived\nquotes (K2)",94.19,8.96),("Ceiling: live's own quotes\n(LEAK, not a result)",98.64,4.08)]
ink,mut="#0b0b0b","#52514e"; col=["#86b6ef","#86b6ef","#2a78d6","#c3c2b7"]
f,ax=plt.subplots(1,2,figsize=(10.5,4.1),sharey=True,facecolor="#fcfcfb")
for a,i,t,bar,off in ((ax[0],1,"Live trades the replay also took (%)",95,"needs 95% or more"),(ax[1],2,"Extra trades live never took (%)",2,"needs 2% or less")):
    a.set_facecolor("#fcfcfb")
    v=[x[i] for x in A]; a.barh(range(4),v,color=col,height=.5)
    for y,x in enumerate(v): a.text(x-(10 if i==1 else -.2),y,f"{x:.1f}",va="center",ha="right" if i==1 else "left",color="white" if i==1 and y==2 else ink,fontsize=10)
    a.axvline(bar,color=ink,lw=1.2,ls="--"); a.text(bar+(-1.5 if i==1 else .15),-.62,off,ha="right" if i==1 else "left",color=ink,fontsize=9)
    a.set_title(t,loc="left",fontsize=11,color=ink,pad=16); a.set_xlim(0,112 if i==1 else 13)
    a.set_yticks(range(4),[x[0] for x in A],color=ink,fontsize=9.5); a.tick_params(length=0,labelcolor=mut)
    a.tick_params(axis="y",labelcolor=ink)
    for s in a.spines.values(): s.set_visible(False)
ax[0].set_ylim(3.6,-.8)
f.suptitle("Replay gets closer to live, but no version passes both bars",x=.01,ha="left",fontsize=13,color=ink)
f.text(.01,.01,"FASTSIG replay vs Live (paper), 5 sessions (12-02, 12-15, 12-21, 12-22, 12-23), 1,619 live trades. Educational only — not financial advice.",fontsize=8,color=mut)
f.tight_layout(rect=(0,.04,1,.97)); f.savefig(Path(__file__).parent/"match_vs_live.png",dpi=180)
