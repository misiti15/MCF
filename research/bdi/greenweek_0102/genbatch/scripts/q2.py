import pandas as pd,numpy as np,math
d=pd.read_pickle('gen_ah.pkl')
a=d[d.grp.isin(['1205','OCT'])].groupby(['date','side','grp']).R.agg(['sum','count']).reset_index()
a['m']=a['sum']/a['count']
p=a.pivot_table(index=['date','side'],columns='grp',values='m').dropna()
p['diff']=p['1205']-p['OCT']
for s,x in p.groupby(level='side'):
    t=x['diff'].mean()/(x['diff'].std(ddof=1)/math.sqrt(len(x)))
    print('side',s,'days',len(x),'mean diff',round(x['diff'].mean(),3),'median',round(x['diff'].median(),3),'t',round(t,2),'1205>OCT days',(x['diff']>0).sum())
    xs=x['diff'].sort_values(); print('  w/o best diff day', round(xs.iloc[:-1].mean(),3),' w/o top2', round(xs.iloc[:-2].mean(),3))
x=p['diff']; print('all', len(x), round(x.mean(),3), round(x.mean()/(x.std(ddof=1)/math.sqrt(len(x))),2))
# lot-weighted counterfactual: 1205 lots re-priced at OCT same day-side mean
m=a.pivot_table(index=['date','side'],columns='grp',values='m')
c=a[a.grp=='1205'].set_index(['date','side'])['count']
cf=(c*m['OCT'].reindex(c.index)).dropna()
print('1205 lots',c.sum(),'with OCT same day-side',c.reindex(cf.index).sum(),'actual R on those', round((c.reindex(cf.index)*m['1205'].reindex(cf.index)).sum(),1),'counterfactual at OCT rate',round(cf.sum(),1))
# common window OCT
print('OCT on 12-07..', round(d[(d.grp=='OCT')&(d.date>='2026-12-07')].R.sum(),1))
# same side & window within day
d['win']=d.strategy.str.extract(r'-(OPEN|AM|LAM|MID|LUNCH|PM|LATE)-')[0]
b=d[d.grp.isin(['1205','OCT'])].groupby(['date','side','win','grp']).R.agg(['sum','count']).reset_index(); b['m']=b['sum']/b['count']
q=b.pivot_table(index=['date','side','win'],columns='grp',values='m').dropna(); q['diff']=q['1205']-q['OCT']
g=q.groupby(level=0)['diff'].mean()
print('side x window x day cells',len(q),'days',len(g),'mean diff (day-avg)',round(g.mean(),3),'t',round(g.mean()/(g.std(ddof=1)/math.sqrt(len(g))),2))
