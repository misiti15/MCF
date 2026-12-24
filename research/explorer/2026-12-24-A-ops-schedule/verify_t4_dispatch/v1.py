from base import *
print('dup run ids',len(runs)-len({r['id'] for r in runs}), 'attempts>1',[ (r['name'],r['created_at'],r['run_attempt']) for r in W if r['run_attempt']>1])
print('=== trade runs')
for r in W:
    if r['name']!='trade': continue
    js=J.get(r['id'],[]); s=[j for j in js if j['name'].startswith('session')]
    st=[t(j['started_at']) for j in s if j['steps']]; en=[t(j['completed_at']) for j in s if j['steps']]
    tr=[t(x[2]) for j in s for x in j['steps'] if x[0]=='Trade' and x[1]!='skipped' and x[2]]
    print(r['d'],r['c'].strftime('%H:%M:%S'),trig(r),r['conclusion'],len(s),'ran',len(st),st and min(st).strftime('%H:%M:%S'),st and max(st).strftime('%H:%M:%S'),'end',en and min(en).strftime('%H:%M:%S'),en and max(en).strftime('%H:%M:%S'),'trade',len(tr))
