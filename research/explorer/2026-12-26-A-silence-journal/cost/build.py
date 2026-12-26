"""Collects results.json from the run folders in scratch. Educational only - not financial advice."""
import json,sys,os,glob,numpy as np
C=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,C); sys.dont_write_bytecode=True
import hooks,whole
X='/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad/'; K=X+'cost/'
L={(x['account'],x['day']):x for x in json.load(open(C+'/busiest.json'))}
R={'note':'Educational only - not financial advice. Session replay unless a key says Live.','frozen_silence_py_sha256':'4ff12100786c42f4ec006560477d9a86cebf620e57a8c18ef643999d34800a46'}
R['load_table']=list(L.values())
R['hook_time_ms']=[{**hooks.one(K+d),'live_median_work_s':(w:=L[(m['account'],m['day'])]['work_median_s']),'limit_ms':w*10} for d in ('ex_p1','ex_p2','full_gen','lean_gen','full_ex','lean_ex04') for m in [json.load(open(K+d+'/m.json'))]]
R['whole_poll_exact']=[whole.cmp(K+a,K+c,a+' minus '+c) for a,c in (('ex_p1','ex_u1'),('ex_p1','ex_u2'),('ex_p2','ex_u1'),('ex_p2','ex_u2'),('ex_p1','ex_p2'),('ex_u1','ex_u2'))]
sm={s:np.array([[q[2] for q in json.load(open(p))['polls']] for p in sorted(glob.glob(K+f'sm_{s}_*/m.json'))]) for s in ('patched','run')}
a,b=sm['patched'].min(0),sm['run'].min(0); k=b>.5
R['small_300_names_exact']=dict(runs=[len(sm['patched']),len(sm['run'])],cpu_s_patched=sm['patched'].sum(1).round(1).tolist(),cpu_s_unpatched=sm['run'].sum(1).round(1).tolist(),best_per_poll_sum_s=[round(a.sum(),2),round(b.sum(),2)],diff_pct=round(100*(a.sum()/b.sum()-1),1),bucket_polls=int(k.sum()),bucket_median_diff_ms=round(1000*float(np.median((a-b)[k])),1),other_median_diff_ms=round(1000*float(np.median((a-b)[~k])),1))
R['sweeps']=[]; R['sizes_two_jobs']=[]
for d in ('full_gen','lean_gen','full_ex','lean_ex04'):
    m=json.load(open(K+d+'/m.json'))
    for s in m['sweeps']: R['sweeps'].append(dict(account=m['account'],day=m['day'],rig_caches_dropped=bool(m.get('lean')),record_mb=m['record_mb'],init_ms=round(m['init_ms'],1),restart_ms=round(m['restart_ms'],1),**s))
    if d!='lean_gen': R['sizes_two_jobs'].append(dict(account=m['account'],day=m['day'],one_job_bytes=m['size_one_job']['bytes'],closing=m['size_one_job']['closing'],two_job_bytes=m['size_two_jobs']['with_closing'],files=m['size_two_jobs']['files']))
R['sizes_one_job']=[]
for p in sorted(glob.glob(X+'score/out/*/sil')):
    n=p.split('/')[-2]
    if 'half' in n: continue
    f=[os.path.getsize(os.path.join(q,g)) for q,_,G in os.walk(p) for g in G]; z=glob.glob(p+'/*.json.gz')
    if z: R['sizes_one_job'].append(dict(account_day=n,files=len(f),bytes=sum(f),closing=os.path.getsize(z[0]),sweep_one_process_s=json.load(open(os.path.dirname(p)+'/extra.json'))['sweep_s']))
full=[x['bytes'] for x in R['sizes_one_job'] if '12-24' not in x['account_day']]
extra=[x['two_job_bytes']-x['one_job_bytes'] for x in R['sizes_two_jobs']]
day=(np.mean(full)+np.mean(extra))/1e3; top=max(x['two_job_bytes'] for x in R['sizes_two_jobs'])/1e3; cl=np.mean([x['closing'] for x in R['sizes_one_job']])/1e3
R['storage']=dict(full_days=len(full),mean_one_job_kb=round(np.mean(full)/1e3,1),mean_handover_extra_kb=round(np.mean(extra)/1e3,1),mean_account_day_kb=round(day,1),largest_account_day_kb=round(top,1),mean_closing_kb=round(cl,2),nine_accounts_kb_per_session=round(9*day),mb_per_year_252=round(9*252*day/1e3,1),mb_per_year_if_all_largest=round(9*252*top/1e3,1),mb_per_year_closing_only=round(9*252*cl/1e3,1),today_mb_per_session=59,today_mb_per_year=59*252,share_pct=round(9*day/59e3*100,2),source_today='A2 NOTES.md (2026-12-23-A-input-capsule)')
R['data_requests']=dict(extra=0,check='broker, quote and fetch calls equal line by line, patched against unpatched: gen 12-16, explore1 12-04 and 12-14 (whole day, cached) and gen 12-16 to 10:31 (exact); 0 calls in 10 sweeps',extra_git_pushes_per_day=1)
R['code_lines']=dict(runner=[35,1],setups=[7,0],cli=[12,2],trading_files_added_removed=[54,3],new_file=1033,new_file_part_that_runs_while_trading='about 340 of the first 370 lines')
json.dump(R,open(C+'/results.json','w'),indent=1)
print(json.dumps({k:R[k] for k in ('storage','whole_poll_exact','small_300_names_exact','sizes_two_jobs')},indent=0)); [print(h['dir'],h['limit_ms'],h['polls'],h['bucket_polls']) for h in R['hook_time_ms']]; print(len(R['sweeps']))
