import json,statistics as st,os
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__)); D=H+"/.."
plt.rcParams.update({"font.size":11,"axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#cccccc","text.color":"#191919","axes.labelcolor":"#666666","xtick.color":"#666666","ytick.color":"#666666"})
c=json.load(open(D+"/t3_cron_lag/cron_model.json"))["sessions"]
x=[];y=[]
for d,s in sorted(c.items()):
    v=[p[1]/60 for p in s["lag_curve"]]
    if v: x.append(d[5:]); y.append(st.median(v))
f,a=plt.subplots(figsize=(9.5,4)); a.bar(range(len(x)),y,color="#257de0",width=.7)
a.set_xticks(range(0,len(x),4),x[::4]); a.set_ylabel("hours late (median)"); a.grid(axis="y",color="#efefef"); a.set_axisbelow(True); a.tick_params(length=0)
f.suptitle("GitHub's schedule has run hours late since 5 November",x=.02,ha="left",weight="bold")
a.set_title("Median delay of the jobs due each weekday, all workflows (matched to the likeliest due time)",loc="left",fontsize=10,color="#666666")
f.tight_layout(); f.savefig(H+"/cron_delay.png",dpi=160)
S=[("12-01","08:41"),("12-02","08:41"),("12-03","09:59"),("12-04","09:43"),("12-07","08:48"),("12-08","08:48"),("12-09","08:47"),("12-10","08:51"),("12-11","08:51"),("12-14","08:51"),("12-15","09:21"),("12-16","09:21"),("12-17","09:48"),("12-18","09:49"),("12-21","09:30"),("12-22","08:51"),("12-23","08:51")]
m=lambda t:int(t[:2])*60+int(t[3:])
f,a=plt.subplots(figsize=(9.5,4.2))
for ok,col,l,mk in((True,"#257de0","all accounts polling by 09:31","o"),(False,"#f47230","late start","D")):
    p=[(i,m(t)) for i,(d,t) in enumerate(S) if (m(t)<=564)==ok]; a.scatter(*zip(*p),color=col,s=75,label=l,marker=mk,zorder=3)
    if not ok:
        for i,v in p: a.annotate(f"{v//60:02d}:{v%60:02d}",(i,v),xytext=(-8,-3) if i==12 else (8,-3),ha="right" if i==12 else "left",textcoords="offset points",fontsize=10)
a.axhline(563,color="#666666",lw=1,ls="--"); a.text(-.4,565,"09:23: latest creation time that still makes 09:30",fontsize=9.5,color="#666666")
a.set_xticks(range(17),[d for d,_ in S],rotation=45); a.set_yticks([520,540,560,580,600],["08:40","09:00","09:20","09:40","10:00"]); a.set_ylim(515,608); a.set_xlim(-.6,17.3)
a.grid(axis="y",color="#efefef"); a.set_axisbelow(True); a.tick_params(length=0); a.legend(frameon=False,loc="upper center",ncol=2,bbox_to_anchor=(.5,-.2))
f.suptitle("Trading started late on 5 of 17 days, each time because the run was created late",x=.02,ha="left",weight="bold")
a.set_title("Time (ET) the day's first working trade run was created on GitHub",loc="left",fontsize=10,color="#666666")
f.tight_layout(); f.savefig(H+"/trade_start.png",dpi=160)
print(list(zip(x,[round(v,1) for v in y])))
