import csv,json,re,glob,sys
S,O=sys.argv[1:]
rd=lambda b:[l.rstrip('\n').split('\t') for l in open(f'{S}/commits_{b}.tsv')]
B={'H':'mcf-data','G':'mcf-data-testing','A':'mcf-data-testing2','B':'mcf-data-explore1','C':'mcf-data-livelab','D':'mcf-data-testingd','E':'mcf-data-testinge','F':'mcf-data-testingf','GEN':'mcf-data-gen','GY':'mcf-data-graveyard'}
p={'eod_report_commits':{a:sorted(r[1] for r in rd(b) if r[2]=='EOD report') for a,b in B.items()}}
p['borrow']={r[2][-10:]:r[1] for r in rd('mcf-data-borrow')}
p['compass_cond']={re.search(r'2026-\d\d-\d\d',r[2])[0]:r[1] for r in rd('mcf-data-compass') if 'cond stats' in r[2]}
p['compass_marks']={f[-6:-4]:[[x['T'],x['computed_at'],int(x['backfilled'])] for x in csv.DictReader(open(f))] for f in sorted(glob.glob(S+'/compass/*.csv'))}
p['bar_packs']={l.split('\t')[0][5:15]:l.split('\t')[1] for l in open(S+'/assets12.tsv') if l.startswith('1min')}
p['bar_pack_mb']={'2026-12-02':6.2,'2026-12-15':3.3,'other sessions':'14.4-16.0'}
p['tags']={d[:10]:l.split('\t')[0] for l in open(S+'/tagfiles.tsv') for d in l.strip().split('\t')[1].split()}
p['discover']=sorted(r[1] for r in rd('mcf-data') if r[2].startswith('discovery'))
p['primary_candidates']=sorted(r[1] for r in rd('claude_intraday-trading-system-witis4') if r[2].startswith('primary candidates') and ('nightly' in r[2]))
p['hunch_days']=sorted({re.search(r'2026-\d\d-\d\d',r[2])[0] for r in rd('mcf-data-hunch') if re.search(r'2026-\d\d-\d\d',r[2])})
p['options_watch_commits']=rd('mcf-data-options-watch')
p['longhold_marks']=[l.split(',')[0] for l in open(S+'/lh_marks.csv') if l.startswith('2026-12')]
p['longhold_events']=[{k:e[k] for k in('ts','kind','msg')} for e in map(json.loads,open(S+'/lh_events.jsonl')) if e['ts']>='2026-12' and e['kind']!='unfilled']
p['longhold_unfilled_orders']={d:sum(1 for l in open(S+'/lh_events.jsonl') if '"unfilled"' in l and d in l) for d in('20261204','20261218')}
ow=[]
for l in open(S+'/ow_ids.txt'):
  r,t,e=l.split();x=open(f'{S}/ow_{r}.log',errors='replace').read()
  c=re.findall(r'command=([a-z]+) +([-a-z]+)',x)[-1];f=re.findall(r'"fired": \[([^\]]*)\]',x)
  ow.append([int(r),t,e,c[0],c[1],re.findall(r'[A-Z]+',f[-1]) if f else None])
p['options_watch_in_window_runs']=ow
json.dump(p,open(O+'/proof.json','w'),indent=0)
