"""Final chart (skeptic's rulings applied: 4 scoreable gates only, softer title). Values from t3_score table (raw, unmasked)."""
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, pathlib
R=[("Signals we took","5,893 signals, 15 days",-.049,-.115,.017,"for reference"),
("Bid-ask gap too wide","518 signals, 15 days",-.170,-.274,-.066,"rule earns its keep (fragile)"),
("Gap too big next to the stop","515 signals, 15 days",-.301,-.406,-.196,"rule earns its keep"),
("Costs too high for the stop","2,328 signals, 15 days",-.076,-.189,.037,"could not tell"),
("Setup hit its daily loss stop","2,154 signals, 13 days",-.064,-.196,.068,"could not tell")]
f,a=plt.subplots(figsize=(10,5),dpi=160); f.subplots_adjust(left=.27,right=.72,top=.80,bottom=.22)
for i,(n,s,m,l,h,v) in enumerate(R):
    c="#666" if i==0 else "#2a78d6"
    a.plot([l,h],[i,i],color=c,lw=3); a.plot(m,i,"o",color=c,ms=10)
    a.text(-.47,i-.08,n,ha="right",fontsize=11); a.text(-.47,i+.24,s,ha="right",fontsize=8.5,color="#666")
    a.text(.17,i-.08,f"{m:+.2f}R",fontsize=11,weight="bold"); a.text(.17,i+.24,v,fontsize=8.5,color="#666")
a.axvline(0,color="k",lw=1.2); a.axvline(-.049,color="#999",ls="--",lw=1); a.set(xlim=(-.45,.15),ylim=(4.6,-.6),yticks=[])
for k in("top","left","right"): a.spines[k].set_visible(False)
a.set_xlabel("Average per signal after costs, in R (1R = amount risked)",color="#666")
f.text(.03,.93,"What the blocked signals would have made, by our estimate",fontsize=14,weight="bold")
f.text(.03,.875,"Signals no later rule was known to stop. Dot = average, line = 95% range across days, dashed = signals we took.",fontsize=9,color="#666")
f.text(.03,.02,"Yardstick estimate, not live trades. Testing accounts, 3-24 Dec 2026 without the 15th. Burst brake and already-holding rules:\ntoo few days to judge, not shown. Educational only, not financial advice.",fontsize=8,color="#666")
f.savefig(pathlib.Path(__file__).parent/"gates_r.png")
