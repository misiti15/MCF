import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.edgecolor':'#bbbbbb','axes.labelcolor':'#666666','xtick.color':'#666666','ytick.color':'#666666'})
B,O,AQ,GR,INK,SUB,GRID='#257de0','#f47230','#00b894','#999999','#191919','#666666','#e7e7e7'
names={'a1':'a1 noise-ceiling prior','a2':'a2 recent-window backtest','a3':'a3 replay (overlap, leaky)','a4':'a4 hierarchical Bayes (leaky)',
 'a5':'a5 ML classifier','a6':'a6 robust backtest shape','a7':'a7 execution fidelity','a8':'a8 regime match','a9':'a9 reject rules',
 'E1':'E1 rank-mean ensemble','E2':'E2 a9 reject + a2 pick','E3':'E3 strict agreement'}
T=pd.read_csv('scores_all.csv'); L=pd.read_csv('longest_window.csv').set_index('approach')
order=list(names)
from scipy.stats import binomtest
fig,axs=plt.subplots(1,2,figsize=(13,6.2),sharey=True)
for ax,(title,getter) in zip(axs,[('W30 TEST panel: 9 setups, 1 truly GOOD',None),('Each setup at its longest window (25/30/40): 17 setups, 0 GOOD',1)]):
    for i,k in enumerate(order):
        y=len(order)-1-i
        if getter is None:
            r=T[(T.approach==k)&(T.split=='TEST')&(T.panel=='W30')].iloc[0]; acc,tri,n=r.acc,r.trivial,r.n
        else:
            r=L.loc[k]; acc,tri,n=r.acc,r.trivial,r.n
        ci=binomtest(int(round(acc*n)),int(n)).proportion_ci(method='exact')
        col=GR if k in('a3','a4') else B
        ax.plot([ci.low,ci.high],[y,y],color=col,lw=2,solid_capstyle='round',alpha=.55)
        ax.plot(acc,y,'o',ms=9,color=col,mec='white',mew=2,zorder=3)
        ax.plot(tri,y,'|',ms=16,mew=2.5,color=O,zorder=4)
        ax.text(1.005,y,f'{acc:.0%}',va='center',fontsize=9,color=INK)
    ax.axvline(0.96,color=INK,ls='--',lw=1.2); ax.text(0.955,-0.75,'96% goal',ha='right',fontsize=9,color=INK)
    ax.set_xlim(0.25,1.06); ax.set_title(title,fontsize=10.5,color=INK,loc='left')
    ax.grid(axis='x',color=GRID,lw=.8); ax.set_axisbelow(True)
    for s in ('top','right'): ax.spines[s].set_visible(False)
    ax.set_xlabel('TEST accuracy (GOOD vs not GOOD); bar = exact 95% CI')
axs[0].set_yticks(range(len(order))); axs[0].set_yticklabels([names[k] for k in order[::-1]])
from matplotlib.lines import Line2D
h=[Line2D([],[],marker='o',ls='',color=B,ms=8,label='approach accuracy'),Line2D([],[],marker='|',ls='',color=O,ms=14,mew=2.5,label='"always say BAD" baseline'),
   Line2D([],[],marker='o',ls='',color=GR,ms=8,label='leaky approach (not eligible)')]
fig.legend(handles=h,loc='lower center',ncol=3,frameon=False,fontsize=9.5)
fig.suptitle('No vetting rule beats "always say BAD" at a level the TEST panel can confirm',x=0.01,ha='left',fontsize=13,color=INK,weight='bold')
fig.text(0.01,0.925,'The 9/9 scores on W30 all hinge on one setup (RW5-...-FD) that is GOOD at 30 sessions and NOT GOOD at 40.  Educational only - not financial advice.',fontsize=9,color=SUB)
plt.tight_layout(rect=(0,0.05,1,0.91)); plt.savefig('chart1_test_accuracy.png',dpi=150); plt.close()

C=pd.read_csv('reject_curves.csv')
fig,axs=plt.subplots(1,2,figsize=(13,5.4),sharey=True)
cols={'a2':B,'E1':O,'E3':AQ,'a1':'#6a4ce2'}; ls={'a2':'-','E1':'--','E3':'-.','a1':(0,(1,1.5))}
for ax,(sp,pn,tt) in zip(axs,[('TRAIN_insample','W25','TRAIN W25 (44 setups, 3 GOOD) - in-sample, optimistic'),('TEST','W30','TEST W30 (9 setups, 1 GOOD) - scored once')]):
    base=None
    for k,c in cols.items():
        d=C[(C.approach==k)&(C.split==sp)&(C.panel==pn)]
        ax.step(d['cov'],d.prec,where='post',color=c,lw=2,label=names[k],ls=ls[k]); base=d.base.iloc[0]
    ax.axhline(base,color=GR,lw=1.5,ls=':',label=f'reject at random (base rate {base:.0%})')
    ax.axhline(0.96,color=INK,ls='--',lw=1.2); ax.text(0.02,0.962,'96%',fontsize=9,color=INK,va='bottom')
    ax.set_xlim(0,1); ax.set_ylim(0.6,1.02); ax.set_title(tt,fontsize=10.5,color=INK,loc='left')
    ax.set_xlabel('share of setups rejected (lowest scores first)'); ax.grid(color=GRID,lw=.8); ax.set_axisbelow(True)
    for s in ('top','right'): ax.spines[s].set_visible(False)
axs[0].set_ylabel('reject precision (share of rejects truly not GOOD)')
axs[0].legend(loc='lower left',frameon=False,fontsize=9)
fig.suptitle('Rejecting the lowest scores is >= 96% right on TRAIN (in-sample) - TEST cannot tell it from luck: 8 of 9 were BAD anyway',x=0.01,ha='left',fontsize=12.5,color=INK,weight='bold')
fig.text(0.01,0.905,'Precision of reject calls vs share rejected. Out-of-fold (a9 CV): ~40% rejected at 94-100% precision.  On TEST the four lines overlap at 100%.  Educational only - not financial advice.',fontsize=9,color=SUB)
plt.tight_layout(rect=(0,0,1,0.89)); plt.savefig('chart2_reject_curve.png',dpi=150); plt.close()
