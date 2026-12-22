import pandas as pd, numpy as np, pickle
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
R0='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ifvg/robust/'
G=pd.read_pickle(R0+'out/grid.pkl')
cols=['tf','rr','stop','be','entry','anchor','count','tcut','n','avgR','avgR_wo_best','day_t','win','pf','R_per_hr','hold_min','shorts','med_risk','flip_avgR','avgR_2020_22','avgR_2023_26','yrs_pos']
b=G[(G.tf==15)&(G.rr==1)&(G.stop=='swing')&(G.be==0)&(G.entry=='mkt')&(G.anchor=='18:00')&(G['count']==1)&(G.tcut==0)]
print(b[cols].T)
print(b.per_year.values[0])
print(G.avgR.describe()); print(G.day_t.describe())
c2=['tf','rr','stop','be','entry','anchor','count','tcut','n','avgR','avgR_wo_best','avgR_wo_top2','day_t','best_share','win','pf','maxdd','R_per_hr','shorts','flip_avgR','avgR_2020_22','avgR_2023_26','yrs_pos']
g=G[G.n>=300].sort_values('day_t',ascending=False)
print(g[c2].head(25).round(3).to_string())
for f in ['tf','rr','stop','be','entry','anchor','count','tcut']:
    print(G.groupby(f)[['avgR','day_t','R_per_hr']].median().round(3))
