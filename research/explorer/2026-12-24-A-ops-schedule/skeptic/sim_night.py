"""Skeptic: bot dispatches outside 08:00-17:00 ET or at weekends, and platform-wide evidence. Usage: python3 sim_night.py <raw dir>"""
import json, sys
from collections import Counter
from datetime import datetime as D, timedelta as T
et = lambda s: D.strptime(s, '%Y-%m-%dT%H:%M:%SZ') - T(hours=5)
R = sorted(json.load(open(sys.argv[1] + '/runs.json')), key=lambda r: r['created_at'])
off = lambda t: t.hour < 8 or t.hour >= 17 or t.weekday() > 4
b = [(et(r['created_at']), r) for r in R if r['event'] == 'workflow_dispatch' and r['actor'].startswith('github')]
print('bot runs', len(b), 'off-hours', Counter((r['name'], r['conclusion']) for t, r in b if off(t)))
for t, r in b:
    if r['name'] == 'store-bars': print(' ', t, t.strftime('%a'), r['conclusion'], 'start', et(r['run_started_at']).time(), 'end', et(r['updated_at']))
u = [(et(r['created_at']), r) for r in R if r['event'] == 'workflow_dispatch' and not r['actor'].startswith('github')]
print('user off-hours', Counter((r['name'], r['conclusion']) for t, r in u if off(t)))
c = Counter(r['conclusion'] for r in R if r['name'] not in ('setup-freeze',)); print('all runs, conclusion', c)
