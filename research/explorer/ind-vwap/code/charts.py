"""I1 charts (skill.png, bands.png) from results/t1_main.csv, t2_paired.csv, t1_lean.csv. usage: charts.py. Educational only - not financial advice."""
import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, os
R="/home/user/ie/research/explorer/ind-vwap/"; os.makedirs(R+"charts",exist_ok=True)
INK,SEC,GRID,B,O,G="#191919","#666666","#e7e7e7","#257de0","#f47230","#b3b3b3"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"text.color":INK,"axes.edgecolor":GRID,"xtick.color":SEC,"ytick.color":INK})
def frame(ax):
    for s in ("top","right","left"): ax.spines[s].set_visible(False)
    ax.tick_params(length=0); ax.set_axisbelow(True)
foot="2-year backtest bars, Hunch's 200 names, 2025-09 to 2026-12-24, 332 test sessions. Educational only - not financial advice."
# 1: skill
t=pd.read_csv(R+"results/t1_main.csv").query("label=='M1'").set_index("variant"); p=pd.read_csv(R+"results/t2_paired.csv").query("label=='M1'").set_index("cmp")
rows=[("Hunch v2-like model (all inputs)",*p.loc["FULL over base rate",["brier_skill","brier_lo","brier_hi"]],G),
("Each stock's own usual up rate",*t.loc["ticker",["brier_skill","lo","hi"]],G),("Last bar's move alone",*t.loc["ret1",["brier_skill","lo","hi"]],G),
("VWAP: fresh cross (best of 15)",*t.loc["v_reclaim",["brier_skill","lo","hi"]],B),("VWAP: std bands",*t.loc["v_sd",["brier_skill","lo","hi"]],B)]
f,ax=plt.subplots(figsize=(9,4.3),dpi=160); f.subplots_adjust(left=.32,right=.95,top=.79,bottom=.2); frame(ax)
for i,(n,s,lo,hi,c) in enumerate(rows):
    y=len(rows)-1-i; ax.barh(y,s,height=.42,color=c); ax.plot([lo,hi],[y,y],color=INK,lw=1.2)
    ax.text(max(hi,s,0)+.006,y,f"{s:+.4f}%" if abs(s)<.01 else f"{s:+.3f}%",va="center",fontsize=11)
ax.set_yticks(range(len(rows)),[r[0] for r in rows][::-1]); ax.set_xlim(-.012,.39); ax.axvline(0,color=SEC,lw=.8); ax.grid(axis="x",color=GRID,lw=.8)
ax.set_xlabel("Improvement over always guessing the average up rate (Brier skill, %)",color=SEC)
f.text(.02,.93,"VWAP alone tells us almost nothing about the next bar",fontsize=14,weight="bold"); f.text(.02,.87,"Blue = VWAP readings, grey = for comparison. Thin black line = 95% range.",color=SEC)
f.text(.02,.025,foot,fontsize=8.5,color=SEC); f.savefig(R+"charts/skill.png",facecolor="white"); plt.close(f)
# 2: lean by zone
l=pd.read_csv(R+"results/t1_lean.csv").query("subset=='all'"); Z=["below -2 sd","-2..-1 sd","-1..0 sd","0..+1 sd","+1..+2 sd","above +2 sd"]
N=["Below\n-2 sd","-2 to -1","-1 to 0","0 to +1","+1 to +2","Above\n+2 sd"]
f,ax=plt.subplots(figsize=(9,4.8),dpi=160); f.subplots_adjust(left=.1,right=.97,top=.74,bottom=.24); frame(ax); ax.grid(axis="y",color=GRID,lw=.8); ax.axhline(0,color=SEC,lw=.8)
for lab,c,dx,n in (("M1",B,-.1,"Whole next bar"),("skip",O,.1,"Next bar after its first minute")):
    d=l[l.label==lab].set_index("zone").loc[Z]; x=[i+dx for i in range(6)]
    ax.vlines(x,d.lean_pts-1.96*d.se,d.lean_pts+1.96*d.se,color=c,lw=2); ax.scatter(x,d.lean_pts,s=48,color=c,edgecolor="white",linewidth=.6,zorder=3,label=n)
    for i in (0,5): ax.text(x[i]+(-.07 if dx<0 else .07),d.lean_pts.iloc[i],f"{d.lean_pts.iloc[i]:+.2f}",ha="right" if dx<0 else "left",va="center")
ax.set_xticks(range(6),N); ax.set_xlim(-.6,5.6); ax.set_ylim(-1.2,1.6); ax.set_ylabel("Points of P(up) vs average",color=SEC); ax.set_xlabel("Where the price sits against VWAP (std bands)",color=SEC)
f.legend(loc="upper left",bbox_to_anchor=(.012,.845),ncol=2,frameon=False,handletextpad=.3)
f.text(.02,.94,"Far from VWAP the next bar leans back, but mostly in its first minute",fontsize=14,weight="bold"); f.text(.02,.875,"How often the next 3-minute bar closes up, against average. Bars = 95% range.",color=SEC)
f.text(.02,.025,foot,fontsize=8.5,color=SEC); f.savefig(R+"charts/bands.png",facecolor="white")
