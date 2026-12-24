"""T2: the universe.csv each session committed: when built, when committed, did a late build see today's partial daily bar?
Educational only - not financial advice."""
import io,json,subprocess,sys,pandas as pd,pyarrow.parquet as pq
S=sys.argv[1]; gh=lambda *a: subprocess.run(['gh','api',*a],capture_output=True,text=True).stdout
c=json.loads(gh('repos/misiti15/MCF/commits?sha=mcf-data&path=universe.csv&per_page=30&since=2026-11-17T05:00:00Z')); R=[]; U={}
for x in c:
    t=gh('-H','Accept: application/vnd.github.raw',f"repos/misiti15/MCF/contents/universe.csv?ref={x['sha']}"); u=pd.read_csv(io.StringIO(t),keep_default_na=False,na_values=['']); b=pd.Timestamp(u.built_at.iloc[0]).tz_convert('America/New_York'); d=str(b.date()); U[d]=u
    k=pd.Timestamp(x['commit']['committer']['date']).tz_convert('America/New_York')
    p=pq.read_table(f'{S}/packs_all/1day-{d}.parquet').to_pandas(); p['day']=pd.to_datetime(p.ts,utc=True).dt.tz_convert('America/New_York').dt.date.astype(str)
    pr=p[p.day<d].sort_values('day').groupby('symbol').close.last(); m=u.set_index('symbol').price; j=pd.concat([m,pr],axis=1,keys=['u','p']).dropna()
    R.append(dict(day=d,sha=x['sha'][:9],built=b.strftime('%H:%M'),committed=k.strftime('%m-%d %H:%M'),n=len(u),price_is_prior_close_pct=round(100*((j.u/j.p-1).abs()<1e-4).mean(),1)))
D=pd.DataFrame(R).sort_values('day'); ds=sorted(U)
D=D.set_index('day'); f=lambda u:set(u[(u.shortable.astype(str)=='True')&(u.easy_to_borrow.astype(str)=='True')].symbol)
for a,b in zip(ds,ds[1:]):
    A,B=set(U[a].symbol),set(U[b].symbol); D.loc[b,'names_new_vs_prev']=len(B-A); D.loc[b,'names_gone_vs_prev']=len(A-B); D.loc[b,'etb_flag_changed_vs_prev']=len((f(U[a])^f(U[b]))&A&B)
D.to_csv('universe_by_session.csv'); print(D.to_string())
