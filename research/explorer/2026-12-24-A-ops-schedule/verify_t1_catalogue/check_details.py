import json,sys,re
sys.argv=['x',"/tmp/claude-0/-home-user-MCF/97712e3b-2813-5d1c-a216-a305a07e7acf/scratchpad"]
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('/home/user/rsch/research/explorer/2026-12-24-A-ops-schedule/verify_t1_catalogue/verify.py').read())
allr=sorted((r['c'],r['name'],r['conclusion'],r['id']) for r in R.values() if r['event']=='schedule')
print('SCHED 12-02 noon..12-03 11:30');[print(' ',fm(a),b,c) for a,b,c,_ in allr if D(2026,12,2,15)<a<D(2026,12,3,11)]
x=R[49529767247];print(x['name'],x['event'],fm(x['c']))
print('trade 12-15',[(fm(r['c']),r['t']) for r in W['trade'] if r['c'].date()==D(2026,12,15).date()])
print('hunch 12-09',[(fm(r['c']),r['t'],r['id']) for r in W['hunch'] if r['c'].date()==D(2026,12,9).date()])
print('trade 12-17 job starts',[(j['name'],fm(ET(j['started_at']))) for r in W['trade'] if fm(r['c'])=='12-17 09:48:33' for j in r['jobs']][:11])
print('12-02 leads by Trade step end');
q=[r for r in W['trade'] if fm(r['c'])=='12-02 08:41:09'][0]
for j in q['jobs']:
  for s in j['steps']:
    if s[0]=='Trade': print(j['name'],fm(ET(s[3])),fm(ET(j['completed_at'])))
print('GY 12-23');
for r in W['trade']:
  if r['c'].date()==D(2026,12,23).date():
    for j in r['jobs']:
      if 'graveyard' in j['name']:
        print(fm(r['c']),r['t'],[ (s[0],s[1],fm(ET(s[3]))) for s in j['steps'] if s[0]=='Trade' and s[3]])
print('primcand all',[(fm(r['c']),r['t'],r['conclusion']) for r in W['primary-candidates']])
print('OW 12-02',[(fm(r['c']),r['t'],r['id'],[(s[0],s[1]) for s in r['jobs'][0]['steps'][-6:]]) for r in W['options-watch'] if r['c']<D(2026,12,3,16)])
print('discover',[(fm(r['c']),r['t'],r['conclusion']) for r in W['discover']])
print('lh plan',[(fm(x[0]),x[1]) for d in('2026-12-04','2026-12-11','2026-12-18') for x in fnd('longhold',d,'Submit','19:00','23:59')])
import collections
print('trade runs types',collections.Counter((r['conclusion'],r['t'],all(any(s[0]=='Trade' and s[1]=='skipped' for s in j['steps']) for j in r['jobs'] if j['name'].startswith('session') and j['steps'])) for r in W['trade'] if r['c']<D(2026,12,24)))
print('empty others',[(fm(r['c']),r['t'],r['conclusion']) for r in W['trade'] if r['conclusion']=='cancelled'])
json.dump([[r[3],r[0]] for r in ow],open('ow2.json','w'))
