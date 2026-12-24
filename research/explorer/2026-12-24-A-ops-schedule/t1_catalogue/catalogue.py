"""A6 T1 slot catalogue (read-only; inputs = downloaded GitHub run/job lists, poll log, proof.json).
Educational only - not financial advice. Usage: python3 catalogue.py <raw dir>"""
import collections, csv, json, os, sys
from datetime import datetime, timedelta, date
RAW = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
runs = json.load(open(RAW + '/runs.json')); P = json.load(open(HERE + '/proof.json'))
JB = {x['run_id']: x['jobs'] for x in json.load(open(RAW + '/jobs.json'))}
def et(s): return datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ') - timedelta(hours=5) if s else None
D = lambda d, hm: datetime.strptime(f'{d} {hm}', '%Y-%m-%d %H:%M')
SESS = ['2026-12-%02d' % d for d in (1,2,3,4,7,8,9,10,11,14,15,16,17,18,21,22,23)]
ACC = dict(H='primary', G='testing', A='testing2', B='explore1', C='livelab', D='testingd', E='testinge', F='testingf', GEN='gen', GY='graveyard')
regime = lambda d: 'a' if d <= '2026-12-03' else 'b' if d <= '2026-12-21' else 'c'
def trig(r):
    if r is None: return 'none'
    if r['event'] == 'workflow_dispatch': return 'user_dispatch' if r['trig'] == 'misiti15' else 'bot_dispatch'
    return {'schedule': 'cron'}.get(r['event'], r['event'])
W = collections.defaultdict(list)
for r in runs:
    if '2026-12-01T05' <= r['created_at'] < '2026-12-24T05':
        r['c'] = et(r['created_at']); r['jobs'] = JB.get(r['id'], []); W[r['name']].append(r)
for v in W.values(): v.sort(key=lambda r: r['c'])
def steps(r, key, job=None, ok=('success',)):
    """[(start,end,conclusion,job)] of steps starting with key that ran."""
    return [(et(s[2]), et(s[3]), s[1], j['name']) for j in r['jobs'] if job is None or j['name'] == job
            for s in j['steps'] if s[0].startswith(key) and (s[1] in ok if ok else s[1] != 'skipped') and s[2]]
ran = lambda r: any(j['steps'] for j in r['jobs'] if r['name'] not in ('trade', 'watchdog') or j['name'].startswith(('session', 'watch')))   # helper jobs do not count
rows = []
def add(d, wf, slot, dl, status, r=None, start=None, note='', item='', trigger=None):
    ref = start; delay = round((ref - slot).total_seconds() / 60, 1) if ref else ''
    rows.append(dict(session=d, regime=regime(d), workflow=wf, item=item, slot_et=slot.strftime('%m-%d %H:%M'), deadline_et=dl.strftime('%m-%d %H:%M'),
        status=status, served_by=trigger or trig(r), run_id=r['id'] if r else '', useful_et=ref.strftime('%m-%d %H:%M:%S') if ref else '', delay_min=delay, note=note))
ST = {}   # extra results
# ---- trade start + successor
fp, lp = {}, {}
for a, d, t, *_ in json.load(open(RAW + '/polls.json')):
    fp[a, d] = min(fp.get((a, d), '99'), t); lp[a, d] = max(lp.get((a, d), ''), t)
closing_end = {}
tr = []   # (run, account, trade step start, end)
for r in W['trade']:
    for s in steps(r, 'Trade', ok=None): tr.append((r, s[3][9:-1], s[0], s[1]))
for d in SESS:
    succ = []
    for a, k in ACC.items():
        js = sorted([x for x in tr if x[1] == k and str(x[2].date()) == d], key=lambda x: x[2])
        f = datetime.strptime(f'{d} {fp[a, d]}', '%Y-%m-%d %H:%M:%S'); hm = f.strftime('%H:%M:%S')
        st = 'on_time' if hm <= '09:31:00' or hm[:5] == '09:31' else 'in_time_first_entry' if hm <= '09:50:00' else 'late'
        add(d, 'trade', D(d, '09:30'), D(d, '09:31'), st, js[0][0], f, 'delay = first poll after 09:30', a)
        closing_end[d, a] = max(x[3] for x in js); succ.append((js[0][3], js[1][0]['c'], js[1][0], js[1][2]))
    ok = all(c < e for e, c, *_ in succ); e = min(x[0] for x in succ)
    add(d, 'trade-successor', D(d, e.strftime('%H:%M')), D(d, e.strftime('%H:%M')), 'on_time' if ok else 'late', succ[0][2], succ[0][1], 'successor queued before first job stopped (delay negative = lead)', '10 accounts')
# ---- session guard
gs = [(s[0], r) for r in W['session-guard'] for s in steps(r, 'Guard')]
for d in SESS:
    t = D(d, '08:43')
    while t <= D(d, '15:23'):
        h = [x for x in gs if t <= x[0] <= t + timedelta(minutes=10)]
        add(d, 'session-guard', t, t + timedelta(minutes=10), 'on_time' if h else 'missed', h[0][1] if h else None, h[0][0] if h else None)
        t += timedelta(minutes=10)
# ---- watchdog
wd = collections.defaultdict(list); wdr = {}
for r in W['watchdog']:
    for s in steps(r, 'Watchdog'): wd[str(s[0].date()), s[3][7:-1]].append((s[0], r))
gapinfo = {}
for d in SESS:
    o, c = D(d, '09:35'), D(d, '16:05')
    disp = [r for r in W['watchdog'] if str(r['c'].date()) == d and trig(r) == 'bot_dispatch']
    for a, k in ACC.items():
        v = sorted((x for x in wd[d, k] if o <= x[0] <= c + timedelta(seconds=59)), key=lambda x: x[0]); pts = [o] + [x[0] for x in v] + [max(c, v[-1][0])]
        g = [((q - p).total_seconds() / 60, p, q) for p, q in zip(pts, pts[1:])]; big = [x for x in g if x[0] > 20]
        why = []
        for x in big:
            n = sum(1 for r in disp if r['c'] <= x[1] + timedelta(minutes=2))
            stuck = [r for r in W['watchdog'] if r['conclusion'] is None and str(r['c'].date()) == d]
            w = 'late trade start' if x[1] == o else 'daily cap of 45 bot dispatches used up' if n >= 45 else 'GitHub run stuck in queue blocks new ones' if stuck and stuck[0]['c'] <= x[2] else 'other'
            why.append(f'{x[1]:%H:%M}-{x[2]:%H:%M} {x[0]:.0f} min ({w})')
        cnt = collections.Counter(trig(x[1]) for x in v)
        add(d, 'watchdog', o, c, 'partial' if big else 'on_time', None, None, '; '.join(why), a, trigger=cnt.most_common(1)[0][0])
        gapinfo[d, a] = [(x[0], w.split('(')[-1][:-1]) for x, w in zip(big, why)]
# ---- borrow
for d in SESS:
    c = et(P['borrow'].get(d)); sl, dl = D(d, '09:08'), D(d, '09:30')
    r = next((r for r in W['borrow-record'] for s in steps(r, 'Save to') if c and abs((s[0] - c).total_seconds()) < 90), None)
    add(d, 'borrow-record', sl, dl, 'missed' if not c else 'on_time' if c <= dl else 'late', r, c)
# ---- hunch
for d in SESS:
    v = [(s[0], r) for r in W['hunch'] for s in steps(r, 'Shadow') if str(s[0].date()) == d]
    s, r = min(v, key=lambda x: x[0]); assert d in P['hunch_days']
    add(d, 'hunch', D(d, '09:40'), D(d, '09:50'), 'on_time' if s <= D(d, '09:50') else 'late', r, s)
# ---- compass
cr = [(s[0], s[1], r) for r in W['compass'] for s in steps(r, 'Record')]; strict15 = 0; outside_marks = 0
for d in SESS:
    M = {m[0]: m for m in P['compass_marks'][d[-2:]]}; t = D(d, '09:45')
    while t <= D(d, '15:45'):
        m = M.get(t.strftime('%H:%M'))
        if not m: add(d, 'compass-mark', t, t + timedelta(minutes=15), 'missed')
        else:
            c = datetime.strptime(m[1], '%Y-%m-%d %H:%M')
            r = next((x[2] for x in cr if x[0].replace(second=0) - timedelta(minutes=1) <= c <= x[1] + timedelta(minutes=1)), None)
            ot = c <= t + timedelta(minutes=15) and not m[2]; strict15 += c <= t + timedelta(minutes=15)
            if r is None: outside_marks += 1
            add(d, 'compass-mark', t, t + timedelta(minutes=15), 'on_time' if ot else 'late', r, c, 'backfilled' if m[2] else '', trigger=None if r else 'outside_workflow')
        t += timedelta(minutes=15)
    c = et(P['compass_cond'].get(d)); r = next((x for x in W['compass'] for s in steps(x, 'Nightly') if s[0] - timedelta(seconds=5) <= c <= s[1] + timedelta(seconds=5)), None)
    first = next(((s[0]) for x in W['compass'] for s in steps(x, 'Nightly') if s[0] >= D(d, '16:00') and s[0].date() == c.date()), None)
    add(d, 'compass-after-close', D(d, '17:30'), D(d, '19:00'), 'on_time' if c <= D(d, '19:00') else 'late', r, c, '' if r else 'saved by a nightly task, not by the workflow; first workflow after-close run ' + (first.strftime('%H:%M') if first else 'none that day'), trigger=None if r else 'outside_workflow')
# ---- options-watch (rule 8: no in-window scan was ever saved)
ow = [(datetime.strptime('2026-' + x[1], '%Y-%m-%d_%H:%M'), x) for x in P['options_watch_in_window_runs'] if x[3] == 'watch']; RID = {r['id']: r for r in runs}
for d in SESS[2:]:
    for hm in ('09:45','10:00','10:15','10:30','10:45','11:00','11:15','11:30','11:45','12:00'):
        t = D(d, hm); dl = min(t + timedelta(minutes=15), D(d, '12:05')); h = [x for x in ow if t <= x[0] < t + timedelta(minutes=15)]
        add(d, 'options-scan', t, dl, 'missed', None, None, f"dry-run scan at {h[0][0]:%H:%M} (run {h[0][1][0]}, nothing saved or mailed; would have alerted: {' '.join(h[0][1][5]) or 'none'})" if h else '')
# ---- longhold
lh = [(s[0], s[1], r, 'run') for r in W['longhold'] for s in steps(r, 'Submit')] + [(s[0], s[1], r, 'snapshot') for r in W['longhold'] for s in steps(r, 'Mark / report')]
lh.sort(key=lambda x: x[0]); snapany = 0
for d in SESS:
    v = [x for x in lh if x[3] == 'run' and D(d, '16:30') <= x[0] < D(d, '23:59') + timedelta(minutes=1)]
    m = d in P['longhold_marks']
    add(d, 'longhold-evening', D(d, '18:20'), D(d, '19:20'), 'missed' if not v or not m else 'on_time' if v[0][0] <= D(d, '19:20') else 'late', v[0][2] if v and m else None, v[0][0] if v and m else None)
    for h in range(9, 15):
        t = D(d, f'{h:02d}:35'); q = lambda kinds: [x for x in lh if x[3] in kinds and t <= x[0] <= t + timedelta(minutes=60)]
        s = q(('snapshot',)); a = q(('snapshot', 'run')); snapany += bool(a)
        add(d, 'longhold-snapshot', t, t + timedelta(minutes=60), 'on_time' if s else 'missed', s[0][2] if s else None, s[0][0] if s else None, 'display only' + ('; status refreshed by a normal run at ' + a[0][0].strftime('%H:%M') if a and not s else ''))
for d, nx in (('2026-12-04','2026-12-07'), ('2026-12-11','2026-12-14'), ('2026-12-18','2026-12-21')):
    ev = [(datetime.fromisoformat(e['ts'][:19]), e) for e in P['longhold_events'] if f'weekly plan {d}' in e['msg'] or (e['kind'] == 'submit' and e['msg'].startswith(d))]
    pl = [x for x in ev if x[1]['kind'] == 'plan'][0]; su = [x for x in ev if x[1]['kind'] == 'submit']
    r = lambda t: next((x[2] for x in lh if abs((x[0] - t).total_seconds()) < 90), None)
    t = su[0][0] if su else pl[0]
    add(d, 'longhold-weekly', D(d, '18:20'), D(nx, '09:28'), 'on_time', r(t), t, f"plan {pl[0]:%H:%M}; " + (f'orders sent {su[0][0]:%H:%M}' if su else 'halted by drawdown rule, no orders due'))
    f = [x for x in lh if x[3] == 'run' and D(nx, '09:31') <= x[0] <= D(nx, '10:45')]
    add(nx, 'longhold-fillcheck', D(nx, '09:45'), D(nx, '10:45'), 'on_time' if f else 'missed', f[0][2] if f else None, f[0][0] if f else None)
# ---- eod
eb = [(s[0], s[1], s[3][8:-1], r) for r in W['eod'] for s in steps(r, 'Build and email')]
for d in SESS:
    for a, k in ACC.items():
        c = [et(x) for x in P['eod_report_commits'][a] if str(et(x).date()) == d]
        b = sorted([x for x in eb if x[2] == k and str(x[0].date()) == d], key=lambda x: x[0]); c0 = min(c) if c else None
        r = next((x[3] for x in b if c0 and x[0] <= c0 <= x[1] + timedelta(minutes=2)), None)
        n = ''
        if c0 and closing_end[d, a] > c0: n = f'last trade job of the day ended {closing_end[d, a]:%H:%M:%S}, after the report'
        add(d, 'eod', D(d, '16:25'), D(d, '16:45'), 'missed' if not c0 else 'on_time' if c0 <= D(d, '16:45') else 'late', r, c0, n, a)
# ---- evening singles
NXT = dict(zip(SESS, SESS[1:] + ['2026-12-24']))
for d in SESS:
    c = et(P['bar_packs'][d]); r = next((r for r in W['store-bars'] for s in steps(r, 'Build and upload') if s[0] <= c <= s[1] + timedelta(seconds=5)), None)
    st = 'missed' if c < D(d, '16:00') else 'on_time' if c <= D(d, '19:00') else 'late' if str(c.date()) == d else 'caught_up_after_midnight'
    add(d, 'store-bars', D(d, '16:40'), D(d, '19:00'), st, r, c, f'PARTIAL pack: built {c:%H:%M} ET during the session, never rebuilt (later runs skip a stored day)' if st == 'missed' else '')
    c = et(P['tags'][d]); r = next((r for r in W['tags1'] for s in steps(r, 'Save tags') if s[0] - timedelta(seconds=5) <= c <= s[1] + timedelta(seconds=5)), None)
    st = 'missed' if c < D(d, '16:00') else 'on_time' if c <= D(d, '19:47') else 'late' if str(c.date()) == d else 'caught_up_after_midnight'
    add(d, 'tags1', D(d, '18:47'), D(d, '19:47'), st, r, c, 'PARTIAL tags: made from the partial bar pack, never redone' if st == 'missed' else 'waited for store-bars' if st == 'caught_up_after_midnight' else '')
    if d >= '2026-12-02':
        v = [(s[1], r) for r in W['primary-candidates'] for s in steps(r, 'Save') if max(closing_end[d, a] for a in ACC) <= r['c'] < D(NXT[d], '09:30')]
        s, r = v[0]; add(d, 'primary-candidates', D(d, '16:55'), D(d, '19:00'), 'on_time' if s <= D(d, '19:00') else 'late', r, s)
for d in ('2026-12-05', '2026-12-12', '2026-12-19'):
    v = [(s[1], r) for r in W['discover'] for s in steps(r, 'Publish') if str(s[1].date()) == d]
    s, r = v[0]; add(d, 'discover', D(d, '09:17'), D(d, '23:59'), 'on_time', r, s)
# ==== run ledger: useful / empty / dry / replaced
served = {x['run_id'] for x in rows if x['run_id']}; led = collections.defaultdict(collections.Counter)
def between(t, a, b): return a <= t.strftime('%H:%M') < b
TWIN = {'trade': [('07:35','08:00')], 'session-guard': [('07:03','08:40'), ('15:30','16:03')], 'watchdog': [('08:05','09:35'), ('16:06','17:05')], 'borrow-record': [('08:08','08:45')],
        'hunch': [('08:40','09:00')], 'compass': [('08:45','09:45')], 'options-watch': [('08:45','09:44'), ('15:20','16:00')], 'eod': [('15:25','15:56')]}
marks_by = {x['run_id'] for x in rows if x['workflow'].startswith('compass')}
for wf in ('trade','session-guard','watchdog','borrow-record','hunch','compass','options-watch','longhold','eod','store-bars','primary-candidates','tags1','discover'):
    for r in W[wf]:
        t = r['c']; c = led[wf]; c['runs'] += 1; c['runs_' + trig(r)] += 1
        if not ran(r):
            c['skipped_no_runner' if r['conclusion'] == 'skipped' else 'replaced_or_never_started'] += 1; continue
        done = ''
        if wf == 'trade': u = bool(steps(r, 'Trade', ok=None))
        elif wf == 'session-guard': u = any(between(s[0], '08:40', '15:30') for s in steps(r, 'Guard'))
        elif wf == 'watchdog': u = any('09:35' <= s[0].strftime('%H:%M') <= '16:05' for s in steps(r, 'Watchdog'))
        elif wf == 'borrow-record':
            u = bool(steps(r, 'Save to')); chk = steps(r, 'Already'); done = 'done' if not u and chk else ''
        elif wf == 'hunch': u = bool(steps(r, 'Shadow', ok=None))
        elif wf == 'compass':
            u = r['id'] in marks_by; done = 'done' if not u and steps(r, 'Record') else ''
        elif wf == 'options-watch':
            s = steps(r, 'Run ('); dry = any(x[1] == 'skipped' for j in r['jobs'] for x in j['steps'] if x[0] == 'Save state')
            if dry: c['dry_run'] += 1; c['dry_run_in_window'] += any(between(x[0], '09:44', '12:06') for x in s); continue
            u = False
        elif wf == 'longhold':
            u = r['id'] in served
            if not u: c['extra_no_demanded_slot'] += 1; continue
        elif wf == 'eod':
            u = bool(steps(r, 'Build and email')); done = 'done' if not u and t.strftime('%H:%M') >= '15:56' and t.hour < 18 and str(t.date()) in SESS else ''
        elif wf in ('store-bars', 'tags1'):
            u = r['id'] in served or r['id'] in {x['run_id'] for x in rows}; done = '' if u else 'done'
        else: u = True
        if u: c['useful'] += 1
        elif done: c['empty_by_design_already_done'] += 1
        elif trig(r) == 'workflow_run': c['empty_by_design_chained_start'] += 1
        elif t.weekday() < 5 and any(between(t, a, b) for a, b in TWIN.get(wf, [])): c['empty_by_design_twin_window'] += 1
        else: c['empty_came_too_late_or_early'] += 1
# ==== duplicates
dup = {}
x = collections.Counter((str(b[0].date()), b[2]) for b in eb); dup['eod'] = {'account_days_with_2_reports': sum(v > 1 for v in x.values()), 'sessions': sorted({k[0] for k, v in x.items() if v > 1})}
n = []; 
for d in SESS[1:]:
    v = [r for r in W['primary-candidates'] if max(closing_end[d, a] for a in ACC) <= r['c'] < D(NXT[d], '09:30')]; n.append(len(v) - 1)
dup['primary-candidates'] = {'extra_builds_after_close': sum(n), 'sessions': sum(k > 0 for k in n)}
dup['discover'] = {'extra_full_runs': len(W['discover']) - 3}
x = [len([y for y in lh if y[3] == 'run' and D(d, '16:30') <= y[0] <= D(d, '23:59')]) for d in SESS]; dup['longhold-evening'] = {'extra_evening_runs': sum(max(0, k - 1) for k in x), 'sessions': sum(k > 1 for k in x)}
x = {d: 0 for d in SESS}
for (d, k), v in wd.items():
    v = sorted(y[0] for y in v)
    if d in x and k == 'primary': x[d] = sum((q - p).total_seconds() < 300 for p, q in zip(v, v[1:]))
dup['watchdog'] = {'checks_less_than_5_min_after_previous_primary': sum(x.values()), 'by_session': {d: k for d, k in x.items() if k}}
pairs = {}
for wf, v in W.items():
    y = [r for r in v if trig(r) in ('bot_dispatch', 'user_dispatch')]
    z = [(b['c'] - a['c']).total_seconds() / 60 for a, b in zip(y, y[1:])]
    if wf in led: pairs[wf] = {'within_10_min': sum(k < 10 for k in z), 'within_2_min_added': sum(k < 2 for k in z)}
trd = [f"{a['c']:%m-%d %H:%M:%S}->{b['c']:%H:%M:%S}" for a, b in zip(W['trade'], W['trade'][1:]) if 'dispatch' in trig(a) and 'dispatch' in trig(b) and (b['c'] - a['c']).total_seconds() < 600]
# ==== summaries
def summ(R):
    n = len(R); c = collections.Counter(x['status'] for x in R); ok = [x for x in R if x['status'] == 'on_time']; t = collections.Counter(x['served_by'] for x in ok)
    dl = sorted(x['delay_min'] for x in R if x['delay_min'] != '')
    return dict(slots=n, **{k: c.get(k, 0) for k in ('on_time','in_time_first_entry','late','partial','caught_up_after_midnight','missed')}, on_time_pct=round(100 * len(ok) / n, 1),
        on_time_by={k: v for k, v in t.items()}, on_time_by_cron_alone_pct=round(100 * t['cron'] / n, 1), median_delay_min=dl[len(dl) // 2] if dl else None, max_delay_min=dl[-1] if dl else None)
wfs = list(dict.fromkeys(x['workflow'] for x in rows)); by = {w: summ([x for x in rows if x['workflow'] == w]) for w in wfs}
byreg = {w: {g: {k: v for k, v in summ(R).items() if k in ('slots','on_time','in_time_first_entry','late','partial','missed')} for g in 'abc' if (R := [x for x in rows if x['workflow'] == w and x['regime'] == g])} for w in wfs}
def sess(w): # session-level: all items on time
    R = collections.defaultdict(list)
    for x in rows:
        if x['workflow'] == w: R[x['session']].append(x['status'])
    return sum(all(s == 'on_time' for s in v) for v in R.values()), len(R)
gaps = collections.defaultdict(float); gd = {}
for (d, a), v in gapinfo.items():
    for m, w in v: gaps[w] += m / 10
    gd[d] = round(sum(m for m, w in v) + gd.get(d, 0), 1)
# simple daily single jobs = one job per session, comparable
SINGLE = ['trade','borrow-record','hunch','compass-after-close','longhold-evening','eod','store-bars','primary-candidates','tags1']
cs = collections.Counter(); tot = 0
for w in SINGLE:
    for d in SESS:
        R = [x for x in rows if x['workflow'] == w and x['session'] == d]
        if not R: continue
        tot += 1; good = all(x['status'] == 'on_time' for x in R); src = {x['served_by'] for x in R}
        cs['on_time' if good else 'not_on_time'] += 1
        if good: cs['by_' + '+'.join(sorted(src))] += 1
evening = {}
for d in SESS:
    need = {w: all(x['status'] == 'on_time' for x in rows if x['workflow'] == w and x['session'] == d) for w in ('eod','compass-after-close','store-bars','primary-candidates','tags1')}
    if d == SESS[0]: need.pop('primary-candidates')
    evening[d] = [k for k, v in need.items() if not v]
startbar = [d for d in SESS if all(x['status'] == 'on_time' for x in rows if x['workflow'] == 'trade' and x['session'] == d)]
startbar_step = [d for d in startbar if all(min(x[2] for x in tr if x[1] == k and str(x[2].date()) == d) <= D(d, '09:30') for k in ACC.values())]
wf_after = sum(any(D(d, '16:00') <= s[0] <= D(d, '19:00') for x in W['compass'] for s in steps(x, 'Nightly')) for d in SESS)
eod_early = sorted({x['session'] for x in rows if x['workflow'] == 'eod' and x['note']})
dry = [x for x in P['options_watch_in_window_runs'] if x[3] == 'watch' and x[1][:5] >= '12-03']
res = dict(note='Educational only - not financial advice. Live (GitHub Actions + live poll log), 17 sessions 2026-12-01..12-23. R / trades not used.',
    by_workflow=by, by_regime=byreg, sessions_all_on_time={w: sess(w) for w in wfs}, single_daily_jobs=dict(jobs=tot, **cs),
    start_bar_0931=dict(k=len(startbar_step), n=17, first_poll_only=len(startbar), failed=[d for d in SESS if d not in startbar]), start_bar_0950=dict(k=sum(all(x['status'] != 'late' for x in rows if x['workflow'] == 'trade' and x['session'] == d) for d in SESS), n=17),
    evening_bar=dict(k=sum(not v for v in evening.values()), n=17, not_met={d: v for d, v in evening.items() if v}),
    watchdog_gap_min_per_account_by_cause={k: round(v, 1) for k, v in gaps.items()}, watchdog_uncovered_min_mean_per_account_by_session={d: round(v / 10, 1) for d, v in gd.items()},
    run_ledger={k: dict(v) for k, v in led.items()}, duplicates=dup, dispatch_pairs=pairs, trade_dispatch_pairs_within_10min=trd,
    options_watch=dict(slots=150, real_saved_scans=0, dry_scans_in_window=len(dry), dry_scans_that_would_have_alerted=sum(bool(x[5]) for x in dry), sessions_with_would_be_alert=len({x[1][:5] for x in dry if x[5]}), eod_demanded=0),
    compass_sensitivity=dict(marks_within_15min_ignoring_backfill_flag=strict15, marks_outside_workflow=outside_marks, after_close_by_workflow_alone_by_1900=wf_after), eod_report_before_last_trade_job_ended=eod_early, longhold_snapshot_any_status_refresh=dict(k=snapany, n=102),
    longhold_unfilled_orders_added=P['longhold_unfilled_orders'])
json.dump(res, open(HERE + '/results.json', 'w'), indent=1)
with open(HERE + '/slots.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(json.dumps(res, indent=None)); print(len(rows))
# ==== incident list per session, exact intervals, cron successes that were a stray (earlier) line
from math import comb
def cp(k, n):
    def cdf(p, a, b): return sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(a, b))
    def sol(f):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) else (lo, m)
        return round(100 * lo, 1)
    return [0.0 if k == 0 else sol(lambda p: cdf(p, k, n + 1) < .025), 100.0 if k == n else sol(lambda p: cdf(p, 0, k + 1) > .025)]
res['start_bar_0931']['ci95_pct'] = cp(res['start_bar_0931']['k'], 17); res['start_bar_0950']['ci95_pct'] = cp(res['start_bar_0950']['k'], 17); res['evening_bar']['ci95_pct'] = cp(res['evening_bar']['k'], 17)
res['cron_on_time_single_jobs'] = dict(n=cs['by_cron'], landed_before_planned_time=sum(1 for x in rows if x['workflow'] in ('longhold-evening', 'store-bars', 'primary-candidates', 'tags1') and x['status'] == 'on_time' and x['served_by'] == 'cron' and x['delay_min'] < 0))
inc = []
for d in SESS + ['2026-12-05', '2026-12-12', '2026-12-19']:
    R = [x for x in rows if x['session'] == d]; g = lambda w: [x for x in R if x['workflow'] == w]; o = []
    t = [x for x in g('trade') if x['status'] != 'on_time']
    if t: o.append(f"trading started late: first polls {min(x['useful_et'] for x in t)[6:]}-{max(x['useful_et'] for x in t)[6:]}, {t[0]['status']}, started by {t[0]['served_by']}")
    for w in ('borrow-record', 'hunch', 'longhold-evening', 'store-bars', 'tags1'):
        for x in g(w):
            if x['status'] != 'on_time': o.append(f"{w} {x['status']}" + (f" ({x['useful_et']})" if x['useful_et'] else ''))
    m = g('compass-mark')
    if m:
        c = collections.Counter(x['status'] for x in m); o.append(f"compass marks: {c['on_time']} on time, {c['late']} late, {c['missed']} missing of 25")
        o.append(f"session-guard: {sum(x['status'] == 'on_time' for x in g('session-guard'))} of 41 checks")
    w = [x for x in g('watchdog') if x['status'] == 'partial']
    if w: o.append(f"watchdog blind {gd[d] / 10:.0f} min per account: {w[0]['note']}")
    if g('options-scan'): o.append(f"options watch: 0 of 10 real scans, {sum('dry-run' in x['note'] for x in g('options-scan'))} dry-run scans")
    if d == '2026-12-02': o.append('9 trade dispatches 14:08:23-14:12:26 at the hand-over, 8 cancelled')
    inc += [dict(session=d, incident=i) for i in o]
with open(HERE + '/incidents.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['session', 'incident']); w.writeheader(); w.writerows(inc)
json.dump(res, open(HERE + '/results.json', 'w'), indent=1)
