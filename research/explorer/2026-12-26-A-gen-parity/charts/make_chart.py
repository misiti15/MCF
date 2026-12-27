"""A13 chart. Educational only - not financial advice."""
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from pathlib import Path
L=["A trigger came\n(Offline recompute)","The system wrote it down\n(Live)","It became a trade\n(Live)"]
g=[153/440,153/440,109/440]; o=[390/934,385/934,326/934]
f,a=plt.subplots(figsize=(8,4.3),dpi=200); f.set_facecolor("#fcfcfb"); a.set_facecolor("#fcfcfb")
for i in range(3):
    for x,v,c in((i-.19,g[i],"#2a78d6"),(i+.19,o[i],"#eb6834")):
        a.bar(x,v*100,.36,color=c); a.text(x,v*100+.8,f"{v*100:.1f}%",ha="center",color="#0b0b0b",fontsize=10)
from matplotlib.patches import Patch
a.legend(handles=[Patch(color="#2a78d6",label="Generator account (34 setups, 440 setup-days)"),Patch(color="#eb6834",label="Testing A-H (92 setups, 934 setup-days)")],frameon=False,loc="upper right",fontsize=9)
a.set_xticks(range(3),L,color="#52514e"); a.set_ylim(0,56); a.set_ylabel("Share of setup-days (%)",color="#52514e"); a.tick_params(length=0,labelcolor="#52514e")
a.grid(axis="y",color="#e6e5e1",lw=.6); a.set_axisbelow(True); [a.spines[s].set_visible(False) for s in("top","right","left")]
a.set_title("The gap is there before the account does anything",loc="left",color="#0b0b0b",fontsize=12,weight="bold")
f.text(.01,.01,"Generator-made setups, 12-02..12-22, 15 sessions. Educational only — not financial advice.",fontsize=7.5,color="#52514e")
f.tight_layout(rect=(0,.03,1,1)); f.savefig(Path(__file__).parent/"1_where_the_gap_is.png")
