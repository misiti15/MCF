"""Final skeptic checks (offline trigger recompute + Live journal rows). No R, no P/L."""
import sys,json,sqlite3,numpy as np,pandas as pd
S='/tmp/claude-0/-home-user-MCF/174d340f-130c-539a-ae85-9d0d2b0c49f2/scratchpad'; sys.path.insert(0,S)
from pop import d
R={}; K=['date','account','setup']
c=pd.read_parquet(f'{S}/classes.parquet'); h=pd.read_parquet(f'{S}/hits.parquet')
m=pd.read_csv('../t2_trace/missed_days_final.csv')
d=d.merge(c[K+['cls','family','alive_not_proven']],how='left',on=K)
d['missed']=d.set_index(K).index.isin(m.set_index(K).index)
d=d.drop(columns=[x for x in ['family_x'] if x in d]).rename(columns={'family_y':'family'}); sil=d[d.nosig].copy(); sil['c0']=sil.cls.astype(str).str.startswith('0'); print(sil.groupby(sil.cls.fillna('coded')).size())
sil=sil[~sil.c0]
# 1 loaded markers, run 3 'evaluated' rows written from the runner's BUILT list
mk=[]
for a in sorted(d.account.unique()):
    q=sqlite3.connect(f'file:{S}/t4/journal_{a}.db?mode=ro',uri=True)
    x=pd.read_sql("select day date,strategy setup,info from signals where run_id=3 and status='shadow_session' and day>='2026-12-02'",q); x['account']=a; mk.append(x)
mk=pd.concat(mk).reset_index(drop=True); mk['mode']=mk['info'].map(lambda s:json.loads(s).get('mode'))
ol=mk[mk['mode']=='of_live']; print(mk.groupby(['account','mode']).setup.agg(['size','nunique']))
d['marked']=d.set_index(K).index.isin(ol.set_index(K).index)
print('marked',d.groupby(['type','nosig']).marked.agg(['sum','size']))
# 2 bracketing: Live signal rows (run 1) anywhere, same setup same account before & after the silent day
rows=[]
for a in d.account.unique():
    q=sqlite3.connect(f'file:{S}/t4/journal_{a}.db?mode=ro',uri=True)
    x=pd.read_sql("select distinct day date,strategy setup from signals where run_id=1",q);x['account']=a;rows.append(x)
rows=pd.concat(rows); g=rows.groupby(['account','setup']).date.apply(sorted).to_dict(); ga=rows.groupby('setup').date.apply(sorted).to_dict()
def br(r):
    l=g.get((r.account,r.setup),[]); w=ga.get(r.setup,[])
    return pd.Series(dict(before=any(x<r.date for x in l),after=any(x>r.date for x in l),anyw=len(w)>0,marked=(r.date,r.account,r.setup) in OL))
OL=set(ol.set_index(K).index)
b=sil.apply(br,axis=1); sil=pd.concat([sil,b],axis=1)
for n,q in {'all':sil,'lab':sil[sil.type=='lab']}.items():
    R['alive_'+n]=dict(n=len(q),marked=int(q.marked.sum()),bracketed=int((q.before&q.after).sum()),before_only=int((q.before&~q.after).sum()),after_only=int((~q.before&q.after).sum()),neither_here_but_elsewhere=int((~q.before&~q.after&q.anyw).sum()),never_anywhere=int((~q.anyw).sum()),marked_or_bracketed=int((q.marked|(q.before&q.after)).sum()))
nb=sil[~(sil.before&sil.after)&~sil.marked]; print(nb.groupby('setup').size().sort_values().tail(12))
# 3 how leaky is a day with N trigger names: share fully lost (selection-free denominator)
hd=h.groupby(K).symbol.nunique().rename('n').reset_index()
hd=hd.merge(d[K+['nosig']],on=K); hd['b']=pd.cut(hd.n,[0,1,2,3,5,1e9],labels=['1','2','3','4-5','6+'])
R['lost_by_recomputed_names']={k:[int(v.nosig.sum()),len(v),round(v.nosig.mean(),4)] for k,v in hd.groupby('b',observed=True)}
o=hd[hd.n==1]; rng=np.random.default_rng(1)
def boot(df,num,den,by,B=4000):
    z=df.groupby(by).agg(a=(num,'sum'),b=(den,'sum')).to_numpy(float); i=rng.integers(0,len(z),(B,len(z))); s=z[i].sum(1); return [round(100*x,2) for x in np.percentile(s[:,0]/s[:,1],[2.5,97.5])]
o=o.assign(one=1); R['one_name_lost_ci_session']=boot(o,'nosig','one','date')
# 4 bar variants, plus pessimistic: NOT TESTED all counted as missed
sil['one']=1; sil['nt']=sil.cls.astype(str).str.startswith('5')|sil.cls.astype(str).str.contains('NOT TESTED'); sil['pess']=sil.missed|sil.nt
sil['fam']=sil.family.fillna(sil.setup.str[:3])
V={'all':sil,'lab':sil[sil.type=='lab'],'no IDX':sil[~sil.setup.str.startswith('IDX')],'no 12-24':sil[sil.date<'2026-12-24'],'to 12-22':sil[sil.date<='2026-12-22'],'GEN':sil[sil.setup.str.startswith('GEN')],'not GEN':sil[~sil.setup.str.startswith('GEN')],'lab not GEN':sil[(sil.type=='lab')&~sil.setup.str.startswith('GEN')],
 'refire off n/a':sil}
for n,q in V.items():
    R['bar_'+n]=dict(m=int(q.missed.sum()),n=len(q),pct=round(100*q.missed.mean(),2),ses=boot(q,'missed','one','date'),fam=boot(q,'missed','one','fam'),nt=int(q.nt.sum()),pess=round(100*q.pess.mean(),2),pess_ses=boot(q,'pess','one','date'),pess_fam=boot(q,'pess','one','fam'))
as_=sil.groupby(['date','account']).missed.agg(['sum','size']); R['acct_sessions_max']=as_['sum'].max().item(); R['acct_sessions_ge2']=[list(map(str,i)) for i in as_[as_['sum']>=2].index]
for k in ['date','account']: 
    x=sil.groupby(k).missed.agg(['sum','size']); x['p']=100*x['sum']/x['size']; print(x.sort_values('p').round(2).tail(4))
# 5 transfer: is a silent day drawn from setups with calibration evidence? recall reweighted to silent mix
lv=pd.read_csv('/home/user/rs/research/explorer/2026-12-24-A-seat-use/data/signals_arena.csv.gz'); lv=lv[lv.date>='2026-12-02']
lv=lv.merge(d.loc[d.type=='lab',K],on=K)[K+['symbol']].drop_duplicates()
hs=set(h.set_index(K+['symbol']).index); lv['ok']=[t in hs for t in lv.itertuples(index=False,name=None)]
p=lv.groupby('setup').ok.agg(['mean','size']); sl=sil[(sil.type=='lab')].merge(p,left_on='setup',right_index=True,how='left')
R['transfer']=dict(recall=round(lv.ok.mean(),4),silent_days=len(sl),no_cal_evidence=int(sl['size'].isna().sum()),lt5=int((sl['size'].fillna(0)<5).sum()),recall_reweighted=round(sl['mean'].mean(),4),recall_by_day_eq=round(lv.groupby(K).ok.mean().mean(),4),unfound_by_date=lv[~lv.ok].groupby('date').size().to_dict(),unfound_top=lv[~lv.ok].groupby('symbol').size().sort_values(ascending=False).head(8).to_dict())
# days with 1-3 journaled names: recall
z=lv.groupby(K).ok.agg(['sum','size']); R['transfer']['small_days_1to3']=[int(z[z['size']<=3]['sum'].sum()),int(z[z['size']<=3]['size'].sum())]
# 6 pre-window vs in-window active-day rate for whole population, per session (Live)
json.dump(R,open('results.json','w'),indent=1,default=str); print(json.dumps(R,indent=0,default=str))
print('missed fam', sil[sil.missed].groupby('fam').size())
nv=c[c.alive_not_proven][K]; print(nv.groupby(['account','setup']).size()); print('marked never', nv.apply(tuple,axis=1).isin(OL).sum())
