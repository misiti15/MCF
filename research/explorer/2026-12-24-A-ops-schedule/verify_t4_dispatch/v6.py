from base import *
for r in runs:
    if r['name']=='hunch' and '2026-11-05'<=r['d']<'2026-12-01' and '09:00'<r['c'].strftime('%H:%M')<'16:10': print(r['id'],r['d'],r['c'].strftime('%H:%M:%S'),trig(r),r['conclusion'],r['updated_at'][11:19])
a=json.load(open('../t4_dispatch/results.json'))
print({d:v['bot_watchdog_lt_8min_after_previous'] for d,v in a['caps'].items()})
print('nov bot not ok',[(r['name'],r['c'],r['conclusion']) for r in runs if r['d']<'2026-12-01' and trig(r) in('bot','user') and r['conclusion'] not in('success',)])
print('nov bot n',collections.Counter(r['name'] for r in runs if r['d']<'2026-12-01' and trig(r)=='bot'))
print('nov trade not ok',[(r['c'],trig(r),r['conclusion']) for r in runs if r['d']<'2026-12-01' and r['name']=='trade' and r['conclusion']!='success'])
