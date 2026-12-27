"""T1/B1: are signals still journaled after the account halt and after the per-setup latch? Live rows. Educational only — not financial advice."""
import pandas as pd,os
P='/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/'; H=os.path.dirname(os.path.abspath(__file__))
s=pd.read_csv(P+'signals_arena.csv.gz',low_memory=False); s=s[(s.date>='2026-12-02')&(s.account!='graveyard')].sort_values('ts')
print(s.groupby(['account','status']).size().unstack(fill_value=0).to_string())
hr=['daily loss limit','halted','scaled loss limit','shock-v failsafe']
rows=[]
for (d,a),g in s.groupby(['date','account']):
    h=g[g.reason.isin(hr)]
    if len(h):
        t=h.ts.min(); af=g[g.ts>=t]
        rows.append(dict(date=d,account=a,first=t[11:],first_reason=h.reason.iloc[0],rows_after=len(af),halted_after=af.reason.isin(hr).sum(),submitted_after=(af.status=='submitted').sum(),other=af[~af.reason.isin(hr)].reason.str.replace(r'[\d.]+','#',regex=True).value_counts().to_dict(),setups_halted=h.setup.nunique(),last=af.ts.max()[11:]))
r=pd.DataFrame(rows); print(r.to_string()); r.to_csv(H+'/after_halt.csv',index=False)
rows=[]
for (d,a,k),g in s.groupby(['date','account','setup']):
    h=g[g.reason.astype(str).str.startswith('setup daily loss limit')]
    if len(h):
        t=h.ts.min(); af=g[g.ts>=t]; rows.append(dict(date=d,account=a,setup=k,after=len(af),latch=af.reason.astype(str).str.startswith('setup daily loss limit').sum(),open=af.reason.eq('setup daily loss limit (open)').sum(),sub=(af.status=='submitted').sum(),gen=k.startswith('GEN-')))
l=pd.DataFrame(rows); l.to_csv(H+'/after_latch.csv',index=False)
print(l.groupby('account')[['after','latch','open','sub']].agg('sum').assign(setup_days=l.groupby('account').size()).to_string())
print('sub after latch',l[l['sub']>0].to_string())
g=s[s.setup.str.startswith('GEN-')&(s.date<='2026-12-22')].copy(); g['grp']=(g.account=='gen').map({True:'gen',False:'Testing A-H'})
g['h']=g.reason.isin(hr); g['l']=g.reason.astype(str).str.startswith('setup daily loss limit')
x=g.groupby(['grp','date','account','setup']).agg(n=('h','size'),h=('h','sum'),l=('l','sum'),sub=('status',lambda q:(q=='submitted').sum())).reset_index()
x['only_h']=x.h==x.n; x['only_l']=x.l==x.n; x['only_hl']=(x.h+x.l)==x.n
print(x.groupby('grp').agg(sigdays=('n','size'),rows=('n','sum'),halted_rows=('h','sum'),latch_rows=('l','sum'),days_only_halted=('only_h','sum'),days_with_halted=('h',lambda q:(q>0).sum()),days_only_latch=('only_l','sum'),nosub=('sub',lambda q:(q==0).sum())).to_string())
