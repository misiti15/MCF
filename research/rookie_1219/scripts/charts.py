import pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
W='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/rookie1219'; O=W+'/out'
d=pd.read_pickle(W+'/work/state.pkl'); A=d['A']
plt.rcParams.update({'font.size':10,'axes.edgecolor':'#bbbbbb','axes.labelcolor':'#191919','xtick.color':'#666666','ytick.color':'#666666'})
CAP=29; B=A[A.age<=CAP]
q=B.groupby('age').agg(p10=('avgR',lambda x:x.quantile(.1)),p50=('avgR','median'),p90=('avgR',lambda x:x.quantile(.9)),
    t10=('totR',lambda x:x.quantile(.1)),t50=('totR','median'),t90=('totR',lambda x:x.quantile(.9)),n=('setup','size'))
S={'GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiffge0p29-LAM-SPYltm0p25-t1s05-short':('GEN-261023-06 (owner pick)','#257de0'),
   'GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short':('GEN-261020-10 (#1 rookie)','#f47230'),
   'MF2-open-rsimidhi-flowsell-FD':('MF2-open-rsimidhi (faded star, retired)','#00b894')}
fig,ax=plt.subplots(1,2,figsize=(13,5.2))
for k,(lo,md,hi,col,lab) in enumerate([('p10','p50','p90','avgR','Cumulative avg R per trade'),('t10','t50','t90','totR','Cumulative total R')]):
    a=ax[k]; a.fill_between(q.index,q[lo],q[hi],color='#d9d9d9',lw=0,label='all setups ever, 10-90% band'); a.plot(q.index,q[md],color='#888888',lw=1.5,ls='--',label='median')
    a.axhline(0,color='#bbbbbb',lw=.8)
    for s,(nm,c) in S.items():
        g=A[(A.setup==s)&(A.age<=CAP)]; a.plot(g.age,g[col],color=c,lw=2,label=nm)
        a.plot(g.age.iloc[-1],g[col].iloc[-1],'o',color=c,ms=6,mec='white',mew=1.5)
    a.set_xlabel('Age = active days (sessions with >= 1 closed trade)'); a.set_title(lab,loc='left',fontsize=11,color='#191919')
    a.grid(axis='y',color='#eeeeee'); a.spines[['top','right']].set_visible(False)
    if col=='avgR': a.set_ylim(-1.0,1.3)
ax[0].legend(frameon=False,fontsize=8.5,loc='upper right')
fig.suptitle('Rookie cards: setups vs every setup ever at the same age (Live, LR8 after costs, 10-06..12-18)',x=0.01,ha='left',fontsize=12,color='#191919')
fig.text(0.01,0.005,'Educational only - not financial advice. Pool: 294 setups, all accounts, identical signals once; band thins with age (pool 294 at age 1, 61 at 25, 30 at 29).',fontsize=8,color='#666666')
fig.tight_layout(rect=(0,0.03,1,0.95)); fig.savefig(O+'/rookie_bands.png',dpi=130); plt.close()
# chart 2: early vs next window, X=10
P=pd.read_csv(O+'/reg_points_X10.csv'); PR=pd.read_csv(O+'/card_predicts_next_window.csv'); R=pd.read_csv(O+'/regression_to_mean.csv').set_index('age_X')
fig,ax=plt.subplots(1,2,figsize=(13,5.2),gridspec_kw={'width_ratios':[1.2,1]})
a=ax[0]; x=P.early.clip(-1.5,1.5); a.scatter(x,P.later.clip(-1.5,1.5),s=40,color='#257de0',alpha=.6,edgecolor='white',lw=1)
b=R.loc[10,'slope']; xs=np.linspace(-1.5,1.5,10); a.plot(xs,R.loc[10,'later_mean']+b*(xs-R.loc[10,'early_mean']),color='#f47230',lw=2,label=f"fit: slope {b:+.2f} (95% CI {R.loc[10,'ci_lo']:+.2f} to {R.loc[10,'ci_hi']:+.2f})")
a.plot(xs,xs,color='#bbbbbb',ls=':',lw=1,label='slope 1 = early record carries over fully')
a.axhline(0,color='#bbbbbb',lw=.8); a.axvline(0,color='#bbbbbb',lw=.8)
a.set_xlabel('Avg R per trade, first 10 active days'); a.set_ylabel('Avg R per trade, next 10 active days')
a.set_title(f'Early record vs what came next ({len(P)} setups, age 10)',loc='left',fontsize=11); a.legend(frameon=False,fontsize=8.5,loc='upper left'); a.spines[['top','right']].set_visible(False)
a=ax[1]; order=['top 10%','75-90%','50-75%','bottom half']; cols=['#257de0','#7fb0ea','#b9d3f3','#d9d9d9']
w=0.2
for i,X in enumerate((5,10,15,20)):
    g=PR[PR.age_X==X].set_index('bucket').loc[order]
    for j,bk in enumerate(order):
        r=g.loc[bk]; xx=i+(j-1.5)*w
        a.bar(xx,r.later_avgR,w*0.9,color=cols[j],label=bk if i==0 else None)
        a.plot([xx,xx],[r.ci_lo,r.ci_hi],color='#666666',lw=1)
a.set_xticks(range(4)); a.set_xticklabels([f'age {X}' for X in (5,10,15,20)]); a.axhline(0,color='#bbbbbb',lw=.8)
a.set_ylabel('Avg R per trade over the next X active days'); a.set_title('Next-window result by rookie-card percentile',loc='left',fontsize=11)
a.legend(frameon=False,fontsize=8.5,title='card percentile at age',title_fontsize=8.5,loc='upper center',bbox_to_anchor=(0.5,-0.1),ncol=4); a.spines[['top','right']].set_visible(False)
fig.suptitle('Does a great rookie card carry forward? So far: no measurable carry-over',x=0.01,ha='left',fontsize=12)
fig.text(0.01,0.005,'Educational only - not financial advice. Live, LR8 after costs, all accounts, 10-06..12-18. Whiskers = bootstrap 95% CI. Points clipped to +-1.5R for display.',fontsize=8,color='#666666')
fig.tight_layout(rect=(0,0.03,1,0.95)); fig.savefig(O+'/early_vs_next.png',dpi=130); plt.close()
