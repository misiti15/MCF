"""Independent check of t2_targets (own code, raw inputs). Live (paper) vs SIP tape; run-ons Live + 1-min counterfactual.
Educational only - not financial advice."""
import json, glob, math, sys, os
import numpy as np, pandas as pd, yaml
S='/tmp/claude-0/-home-user-MCF/6e02829b-3d79-5608-9538-4a8abe63f237/scratchpad'
d=pd.read_pickle(f'{S}/data/live.pkl')
ev={}
for f in glob.glob(f'{S}/data/ev/*.jsonl'):
    for l in open(f):
        e=json.loads(l); ev[(e['acct'],e['id'])]=e
for c in ('signal_time','entry_time','exit_time'):
    d[c]=pd.to_datetime(d[c],utc=True,format='ISO8601').dt.tz_convert('America/New_York')
d['multi']=d.meta.str.contains('exit_parts=',na=False)
d['tight']=d.meta.str.contains('stop_tight',na=False)
d['testing']=d.acct!='mcf-data-graveyard'
R=(d.entry-d.stop).abs(); d['rps']=R; s=d.side
E=[ev.get(k,{}) for k in zip(d.acct,d.id)]
def q(e,k,lat):
    x=((e.get(k) or {}).get('q') or {}).get(lat); return x
near=lambda x,sd: x[1] if sd>0 else x[2]
far=lambda x,sd: x[2] if sd>0 else x[1]
# --- time stops from today's config
cfg={}
for f in ['default.yaml']+[os.path.basename(x) for x in glob.glob(f'{S}/rb/config/account_*.yaml')]:
    y=yaml.safe_load(open(f'{S}/rb/config/{f}')) or {}
    for n,b in ((y.get('strategies') or y.get('setups') or {}).items()):
        if isinstance(b,dict): cfg.setdefault(n,{})[f]=b
fn={'mcf-data':'default.yaml','mcf-data-testing':'account_testing.yaml','mcf-data-testing2':'account_testing2.yaml','mcf-data-explore1':'account_explore1.yaml','mcf-data-gen':'account_gen.yaml','mcf-data-livelab':'account_livelab.yaml','mcf-data-graveyard':'account_graveyard.yaml'}
def tstop(acct,n):
    b=cfg.get(n,{}); own=b.get(fn.get(acct,f"account_{acct[9:]}.yaml"),{})
    if own.get('time_stop_min'): return own['time_stop_min'],own.get('time_stop_min_r') or 0
    for x in b.values():
        if x.get('time_stop_min'): return x['time_stop_min'],x.get('time_stop_min_r') or 0
    return None
# --- limit, legs
cent=lambda x,sd: (math.floor(x*100+1e-6) if sd>0 else math.ceil(x*100-1e-6))/100
bars={}
def getb(day):
    if day not in bars:
        b=pd.read_parquet(f'{S}/data/bars/{day}.parquet'); b['m']=pd.to_datetime(b.t,utc=True).dt.tz_convert('America/New_York')
        b['m']=b.m.dt.hour*60+b.m.dt.minute
        bars[day]={k:(g.m.values,g.o.values,g.h.values,g.l.values,g.c.values) for k,g in b.sort_values('m').groupby('symbol')}
    return bars[day]
charge=lambda px,why: max(.02,4e-4*px) if why=='stop' else max(.01,1e-4*px)
def run(r,L,beyond,first,usets=True):
    """from minute `first`: fill if bar goes `beyond` past L before the stop"""
    b=getb(r.date).get(r.symbol)
    if b is None: return ('nobars',np.nan,0,0)
    m,o,h,l,c=b; sd=r.side; end=(12*60+55) if r.date=='2026-11-27' else 955
    ts=tstop(r.acct,r.strategy) if usets else None
    em=r.entry_time.hour*60+r.entry_time.minute
    best=(abs(L-r.entry))/r.rps
    lastc=None
    for i in np.where((m>=first)&(m<end))[0]:
        if ts and m[i]>=em+ts[0] and best<ts[1]: return ('timestop',o[i],m[i],0)
        hs=(l[i]<=r.stop+1e-9) if sd>0 else (h[i]>=r.stop-1e-9)
        hf=(h[i]>=L+beyond-1e-9) if sd>0 else (l[i]<=L-beyond+1e-9)
        if hs: return ('stop',min(o[i],r.stop) if sd>0 else max(o[i],r.stop),m[i],int(hf))
        if hf: return ('fill',L,m[i],0)
        lastc=c[i]
    if lastc is None:
        k=np.where(m<=first)[0]; return ('close_nomin',c[k[-1]],first,0)
    return ('close',lastc,end,0)
t=d[(d.exit_reason=='target')&~d.multi].copy()
rows=[]
for r in t.itertuples():
    e=ev[(r.acct,r.id)]; sd=r.side; L=cent(r.target,sd); xm=r.exit_time.hour*60+r.exit_time.minute; bp=e.get('best_print')
    o=dict(L=L,bp=bp,cut=e.get('cut'),err='err' in e)
    b=getb(r.date).get(r.symbol); em=r.entry_time.hour*60+r.entry_time.minute
    if b:
        m,oo,h,l,c=b
        sl=np.where(m==xm)[0]
        o['xbar_stop']=bool(len(sl) and ((l[sl[0]]<=r.stop) if sd>0 else (h[sl[0]]>=r.stop)))
        k=(m>em)&(m<xm)&((l<=r.stop-.01+1e-9) if sd>0 else (h>=r.stop+.01-1e-9)); o['missed_stop']=int(k.sum())
        o['stopR']=np.nan
        if k.any():
            i=np.where(k)[0][0]; px=min(oo[i],r.stop) if sd>0 else max(oo[i],r.stop); o['stopR']=(sd*(px-r.entry)-charge(px,'stop'))/r.rps
        # paper fill inside the exit minute's bar?
        o['xbar_thru']=bool(len(sl) and ((h[sl[0]]>=L+.01-1e-9) if sd>0 else (l[sl[0]]<=L-.01+1e-9)))
    x=q(e,'ex_fill','0'); o['nbbo_mkt']=bool(x and sd*(near(x,sd)-L)>=-1e-9)
    for nm,by in (('thru',.01),('strict',max(.02,3e-4*L)),('later_bars_only',.01)):
        pf=bp is not None and sd*(bp-L)>=by-1e-9 and nm!='later_bars_only'
        if pf: k,px,mm,amb=('print',L,xm,0)
        else: k,px,mm,amb=run(r,L,by,xm+1)
        o[nm]=k;o[nm+'_px']=px;o[nm+'_m']=mm-xm;o[nm+'_amb']=amb
        o[nm+'_cost']=0. if k in('print','fill') else (sd*(L-px)+charge(px,k))/r.rps
        if nm=='thru' and k!='print':
            k2,p2,*_=run(r,L,by,xm+1,False); o['nots']=k2
            o['nots_cost']=0. if k2=='fill' else (sd*(L-p2)+charge(p2,k2))/r.rps
    rows.append(o)
t=pd.concat([t.reset_index(drop=True),pd.DataFrame(rows)],axis=1)
t['noprint']=t.bp.isna()
# --- full margin on all lots
px=d.exit.values; sd=d.side.values
lr_ent=1e-4*d.entry; why=d.exit_reason
lr_ex=np.select([why=='stop',why=='target'],[np.maximum(.02,4e-4*px),np.maximum(0,sd*(px-d.target))],np.maximum(.01,1e-4*px))
te,tx=[],[]
Ld={(a,b):(l,c) for a,b,l,c in zip(t.acct,t.id,t.L,t.thru_cost*t.rps)}
for r,e in zip(d.itertuples(),E):
    a=q(e,'ent_sub','0.25'); te.append(r.side*(far(a,r.side)-r.entry) if a else np.nan)
    if r.multi: tx.append(np.nan); continue
    if r.exit_reason=='target': tx.append(r.side*(r.exit-Ld[(r.acct,r.id)][0])); continue
    if r.exit_reason=='stop':
        g=e.get('trig_round'); a=None; use=False
        if g and not r.tight:
            use = g['lead_s']>=0 or r.side*(r.exit-r.stop)/r.rps<=.02
        if use: a=((g.get('q') or (e.get('trig') or {}).get('q') or {})).get('0.25')
        else: a=q(e,'ex_fill','0.25')
    else: a=q(e,'ex_fill','0')
    tx.append(r.side*(r.exit-near(a,r.side)) if a else np.nan)
d['Ment']=(lr_ent-np.array(te))/d.rps; d['Mex']=(lr_ex-np.array(tx))/d.rps; d['M']=d.Ment+d.Mex
d['thru_cost']=[Ld.get((a,i),(0,0))[1]/x if w=='target' else 0 for a,i,w,x in zip(d.acct,d.id,d.exit_reason,d.rps)]
np_ids=set(zip(t.acct[t.noprint],t.id[t.noprint])); d['noprint']=[k in np_ids for k in zip(d.acct,d.id)]
u=d[d.testing&~d.multi&~d.noprint&d.M.notna()].copy(); u['Mthru']=u.M-u.thru_cost
rng=np.random.default_rng(7)
def bs(df,col,n=2000):
    g=df.groupby('date')[col].agg(['sum','count']); i=rng.integers(0,len(g),(n,len(g))); v=g.values
    z=v[i,0].sum(1)/v[i,1].sum(1); return [round(float(x),5) for x in (df[col].mean(),*np.quantile(z,[.05,.95]))]
T=t[t.testing&~t.noprint].copy(); A=t[t.testing].copy(); out={}
out['n']=dict(testing_targets_all=int(((d.exit_reason=='target')&d.testing).sum()),multi=int(((d.exit_reason=='target')&d.testing&d.multi).sum()),noprint=int(A.noprint.sum()),scored=len(T),lots_usable=len(u),sessions=int(T.date.nunique()),missing_M=int((d.testing&~d.multi&~d.noprint&d.M.isna()).sum()),cut=int((T.cut==True).sum()))
T['touch']=T.thru!='print'; m=T[T.touch]
out['touch']=dict(n=int(T.touch.sum()),share=bs(T.assign(z=T.touch*1.),'z'),kinds=m.thru.value_counts().to_dict(),within2=int(((m.thru=='fill')&(m.thru_m<=2)).sum()),maxmin=int(m[m.thru=='fill'].thru_m.max()),amb=int(m.thru_amb.sum()),exitbar_touches_stop=int(T.xbar_stop.fillna(False).sum()),later_fill_noTS=m.nots.value_counts().to_dict())
nf=m[m.thru!='fill']
out['never']=[dict(acct=r.acct,sym=r.symbol,date=r.date,setup=r.strategy,side=r.side,kind=r.thru,paperR=round(r.side*(r.exit-r.entry)/r.rps,3),runR=round(r.side*(r.thru_px-r.entry)/r.rps,3),cost=round(r.thru_cost,3),xt=str(r.exit_time)[11:19],risk_ps=round(r.rps,3),sh=r.shares) for r in nf.itertuples()]
N=len(u)
for nm,df in (('thru',T),('strict',T),('later_bars_only',T),('upper_thru',A),('upper_strict',A)):
    c=nm.replace('upper_','')+'_cost'; K=nm.replace('upper_','')
    z=u.merge(df[['acct','id',c]].rename(columns={c:'zz'}),on=['acct','id'],how='left').zz.fillna(0) if 'upper' not in nm else None
    ent=dict(per_target=bs(df,c),not_filled=int((~df[K].isin(['print','fill'])).sum()),amb=int(df[K+'_amb'].sum()),kinds=df[K].value_counts().to_dict())
    ent['per_lot']=bs(u.assign(zz=z.values),'zz') if z is not None else round(df[c].sum()/(N+int(A.noprint.sum())),5)
    out[nm]=ent
out['thru_no_timestop_per_target']=round(T.nots_cost.fillna(0).mean(),5)
out['noprint_kinds']=A[A.noprint].thru.value_counts().to_dict()
ut=u[u.exit_reason=='target'].copy(); ut['Mexthru']=ut.Mex-ut.thru_cost
out['target_leg']=dict(simple=bs(ut,'Mex'),thru=bs(ut,'Mexthru'),by_acct_simple=ut.groupby('acct').Mex.mean().round(5).to_dict(),by_acct_thru={k:bs(g,'Mexthru') for k,g in ut.groupby('acct')})
out['target_leg']['median']=float(ut.Mex.median()); out['target_leg']['improve_vs_L_ps']=float((ut.side*(ut.exit-ut.target)).lt(-1e-9).mean())
out['target_lot']=dict(simple=bs(ut,'M'),thru=bs(ut,'Mthru'),by_acct_thru={k:bs(g,'Mthru') for k,g in ut.groupby('acct')},median=float(ut.M.median()),days_neg=int((ut.groupby('date').Mthru.mean()<0).sum()))
out['all_lots']=dict(simple=bs(u,'M'),thru=bs(u,'Mthru'),by_exit=u.groupby('exit_reason').Mthru.agg(['mean','size']).round(4).to_dict('index'),by_acct=u.groupby('acct').Mthru.mean().round(4).to_dict(),median=float(u.Mthru.median()),entry_leg=float(u.Ment.mean()))
out['cost_by_acct']={k:[round(g.thru_cost.mean(),5),int((g.thru_cost!=0).sum()),len(g)] for k,g in T.groupby('acct')}
T['pc']=pd.cut(T.entry,[0,10,25,50,100,1e9],right=False).astype(str); T['sc']=pd.cut(T.shares,[0,2,9,49,1e9]).astype(str)
out['touch_price']=T.groupby('pc').touch.agg(['mean','size']).round(4).to_dict('index'); out['touch_size']=T.groupby('sc').touch.agg(['mean','size']).round(4).to_dict('index')
T['per']=np.where(T.date<'2026-12-02','pre','from1202'); out['period']={k:[round(g.thru_cost.mean(),5),int((g.thru_cost!=0).sum())] for k,g in T.groupby('per')}
tot=T.thru_cost.sum(); dd=T.groupby('date').thru_cost.sum()
out['oneday']=dict(top=dd.idxmax(),share=round(dd.max()/tot,3),wo=round(T[T.date!=dd.idxmax()].thru_cost.mean(),5),top3lots=round(T.thru_cost.nlargest(3).sum()/tot,3))
G=t[(~t.testing)&~t.noprint]; out['graveyard']=dict(n=len(G),touch=round((G.thru!='print').mean(),4),never=int((~G.thru.isin(['print','fill'])).sum()),cost=bs(G,'thru_cost'))
out['missed_stop']=dict(all=int((A.missed_stop>0).sum()),R=A.stopR.dropna().round(2).tolist(),dR=((A.side*(A.exit-A.entry)/A.rps)-A.stopR).dropna().round(2).tolist())
out['checks']=dict(nbbo_marketable_at_fill=round(float(T.nbbo_mkt.mean()),4),touch_nbbo_marketable=round(float(m.nbbo_mkt.mean()),4),filled_by_print_but_bar_not_thru=int((~T.touch&~T.xbar_thru).sum()),bar_thru_but_print_not=int((T.touch&T.xbar_thru).sum()),never_xbar_thru=int(nf.xbar_thru.sum()))

# --- [added] follow-ups
for K in ('strict','later_bars_only'): 
    ut['Mk']=ut.M-ut.merge(t[['acct','id',K+'_cost']],on=['acct','id'],how='left')[K+'_cost'].values
    out['target_lot'][K]=bs(ut,'Mk')
# round-lot evidence: exit-minute bar (excludes odd lots) or a later bar must go 1c past L
c=[]
for r in T.itertuples():
    c.append(0. if r.xbar_thru else r.later_bars_only_cost)
T['bar_cost']=c; out['round_lot_bar_evidence']=dict(per_target=bs(T,'bar_cost'),per_lot=round(sum(c)/N,5),not_filled=int(((~T.xbar_thru)&~T.later_bars_only.isin(['fill'])).sum()))
out['exit_worse_than_L']=int((T.side*(T.exit-T.L)<-1e-6).sum()); out['exit_between_L_and_target']=int(((T.side*(T.exit-T.L)>=-1e-6)&(T.side*(T.exit-T.target)<-1e-9)).sum())
out['cost_zero_sessions']=int((dd==0).sum())
out['configs']=9
def cl(o):
    return {str(k):cl(v) for k,v in o.items()} if isinstance(o,dict) else [cl(x) for x in o] if isinstance(o,(list,tuple)) else o.item() if hasattr(o,'item') else o
json.dump(cl(out),open(os.path.dirname(os.path.abspath(__file__))+'/results.json','w'),indent=1)
print(json.dumps(cl(out)))
