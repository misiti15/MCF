"""A6 T4 dispatch path. Educational only - not financial advice. Read-only over the cached GitHub pulls.
usage: python3 t4.py <raw dir> <nov_trade_jobs.json.gz> <out dir>"""
import json, sys, math, collections as C, datetime as D, statistics as S, gzip
RAW, NOV, OUT = sys.argv[1:4]
runs = {x['id']: x for x in json.load(open(RAW + '/runs.json'))}
jobs = {x['run_id']: x['jobs'] for x in json.load(open(RAW + '/jobs.json'))}
polls = json.load(open(RAW + '/polls.json'))
def P(s): return D.datetime.fromisoformat(s.replace('Z', '+00:00')).replace(tzinfo=None) - D.timedelta(hours=5) if s else None
def hm(t): return t.strftime('%H:%M:%S') if t else None
def sec(a, b): return round((b - a).total_seconds())
def q(v, p):
    v = sorted(v); return v[max(0, math.ceil(p * len(v)) - 1)] if v else None
def dist(v): return dict(n=len(v), median=S.median(v), p90=q(v, .9), p99=q(v, .99), max=max(v)) if v else dict(n=0)
def cdf(k, n, p): return sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k + 1))
def ub(k, n, a=.05):   # one-sided exact upper bound on a failure rate
    if n == 0 or k >= n: return 1.0
    lo, hi = 0., 1.
    for _ in range(60):
        m = (lo + hi) / 2
        if cdf(k, n, m) > a: lo = m
        else: hi = m
    return round(hi, 4)
SES = [f'2026-12-{d:02d}' for d in range(1, 24) if D.date(2026, 12, d).weekday() < 5]
W0, W1 = D.datetime(2026, 12, 1), D.datetime(2026, 12, 24)
KEY = {'trade': ['Trade'], 'watchdog': ['Watchdog (mode'], 'session-guard': ['Guard ('], 'hunch': ['Shadow loop'], 'eod': ['Build and email'],
       'compass': ['Record the compass'], 'options-watch': ['Run (market'], 'longhold': ['Plan / mark', 'Mark / report'],
       'borrow-record': ['Record (read'], 'store-bars': ['Build and upload'], 'tags1': ['Tag fresh'],
       'primary-candidates': ['Build docs/live'], 'discover': ['Mine']}
def T(h, m): return D.time(h, m)
def useful(wf, j):
    """start of the useful step, or None"""
    st = {s[0]: s for s in j['steps']}
    for n, s in st.items():
        if s[1] != 'skipped' and s[2] and any(n == k or (k != 'Trade' and n.startswith(k)) for k in KEY[wf]):
            t = P(s[2]); wd = t.weekday() < 5
            if wf == 'watchdog' and not (wd and T(9, 35) <= t.time() < T(16, 6)): return None
            if wf == 'session-guard' and not (wd and T(8, 40) <= t.time() < T(15, 30)): return None
            if wf == 'options-watch':
                if st.get('Save state', [0, 'skipped'])[1] == 'skipped': return None
                if not (wd and (T(9, 44) <= t.time() <= T(12, 5) or t.time() >= T(16, 0))): return None
            return t
def trig(x): return {'schedule': 'schedule', 'workflow_run': 'workflow_run'}.get(x['event'], 'bot' if 'bot' in x['actor'] else 'user')
R = []
for i, x in runs.items():
    c = P(x['created_at'])
    if x['name'] not in KEY or not (W0 <= c < W1): continue
    js = jobs.get(i, [])
    ran = [j for j in js if j['steps'] and j['started_at'] and j['completed_at']]
    main = [j for j in ran if j['name'] not in ('eod-start', 'hunch-start')]   # helper jobs are not the work itself
    u = {j['name']: useful(x['name'], j) for j in ran}
    R.append(dict(id=i, wf=x['name'], trig=trig(x), c=c, con=x['conclusion'], js=js, ran=ran, main=main, u=u,
                  first=min((P(j['started_at']) for j in main), default=None), useful=min((t for t in u.values() if t), default=None),
                  useful_last=max((t for t in u.values() if t), default=None)))
R.sort(key=lambda r: r['c'])
iv = C.defaultdict(list)
for r in R:
    for j in r['ran']: iv[r['wf'], j['name']].append((P(j['started_at']), P(j['completed_at']), r['id']))
GROUPED = {'trade', 'hunch', 'watchdog', 'eod', 'session-guard', 'compass', 'options-watch', 'longhold', 'borrow-record', 'store-bars', 'primary-candidates', 'tags1'}
for r in R:   # queued behind an own-workflow job that was still running when this run was created
    r['q'] = any(a <= r['c'] < b and i != r['id'] for j in r['js'] for a, b, i in iv[r['wf'], j['name']])
out = {}
def agg_n(z): return sum(r['trig'] == 'bot' for r in z)
# ---- 1. path + outcomes
path = {}; outc = {}
for k in sorted({(r['trig'], r['wf']) for r in R}):
    rr = [r for r in R if (r['trig'], r['wf']) == k]; n = '|'.join(k); path[n] = {}
    for lab, f in (('free', False), ('behind_running_job', True)):
        z = [r for r in rr if r['q'] == f and r['first']]
        uu = [r for r in z if r['useful']]
        path[n][lab] = dict(created_to_first_job=dist([sec(r['c'], r['first']) for r in z]),
                            first_job_to_useful=dist([sec(r['first'], r['useful']) for r in uu]),
                            created_to_useful=dist([sec(r['c'], r['useful']) for r in uu]))
    o = C.Counter()
    for r in rr:
        if r['con'] == 'cancelled': o['cancelled_no_work_job_ran' if not r['main'] else 'cancelled_partly_ran'] += 1
        elif r['con'] in ('failure', 'startup_failure', 'skipped'): o[r['con']] += 1
        elif r['con'] is None: o['stuck_never_ran' if not r['ran'] else 'still_running'] += 1
        elif r['useful']: o['success_useful'] += 1
        else: o['success_empty'] += 1
    o['reached_useful_step'] = sum(bool(r['useful']) for r in rr)
    outc[n] = dict(n=len(rr), **o)
out['path_seconds'] = path; out['outcomes'] = outc
# ---- 2. runner minutes
rm = {}
for wf in KEY:
    z = [r for r in R if r['wf'] == wf]; m = C.Counter()
    for r in z:
        t = sum(sec(P(j['started_at']), P(j['completed_at'])) for j in r['ran']) / 60
        m['all'] += t; m['runs'] += 1; m['jobs'] += len(r['ran'])
        if r['ran'] and not r['useful']: m['empty_runs'] += 1; m['empty_min'] += t; m['empty_jobs'] += len(r['ran'])
    rm[wf] = {k: round(v, 1) for k, v in m.items()}
tot = sum(v['all'] for v in rm.values()); emp = sum(v.get('empty_min', 0) for v in rm.values())
out['runner_minutes'] = dict(by_workflow=rm, total=round(tot), empty=round(emp), empty_share=round(emp / tot, 4), empty_runs=sum(v.get('empty_runs', 0) for v in rm.values()), runs=len(R))
# ---- 3. concurrency
ev = []
for r in R:
    for j in r['ran']: ev += [(P(j['started_at']), 1), (P(j['completed_at']), -1)]
ev.sort(); cur = 0; peak = {}; at = {}; ge = C.Counter(); last = None
for t, d in ev:
    if last and cur >= 18:
        for lim in (18, 19, 20, 21):
            if cur >= lim: ge[last.strftime('%F'), lim] += (t - last).total_seconds() / 60
    cur += d; last = t; k = t.strftime('%F')
    if cur > peak.get(k, 0): peak[k] = cur; at[k] = hm(t)
ses_min = {d: {f'min_at_{l}+': round(ge[d, l], 1) for l in (18, 19, 20, 21)} for d in SES}
# job wait for a runner: created->started of single watchdog jobs not queued behind an own-account job
jw = C.defaultdict(list)
for r in R:
    if r['wf'] != 'watchdog' or r['trig'] != 'bot' or r['c'].strftime('%F') not in SES or r['q']: continue
    for j in r['ran']: jw[r['c'].strftime('%F')].append(sec(P(j['created_at']), P(j['started_at'])))
out['concurrency'] = dict(note='jobs of the 13 MCF workflows with steps; pages / setup-freeze jobs not included (no job data), so a lower bound',
    peak={d: dict(peak=peak.get(d), at=at.get(d), **ses_min[d]) for d in SES}, watchdog_job_runner_wait_s={d: dist(v) for d, v in jw.items()},
    watchdog_job_runner_wait_all=dist([x for v in jw.values() for x in v]))
# ---- 4. caps
cap = {}
for d in SES:
    z = [r for r in R if r['c'].strftime('%F') == d]
    b = {w: sum(r['wf'] == w and r['trig'] == 'bot' for r in z) for w in ('trade', 'watchdog', 'hunch', 'eod')}
    wd = [r for r in z if r['wf'] == 'watchdog' and r['useful']]
    wt = sorted(r['useful'] for r in wd); cr = sorted(r['c'] for r in z if r['wf'] == 'watchdog')
    bc = sorted(r['c'] for r in z if r['wf'] == 'watchdog' and r['trig'] == 'bot')
    short = sum(1 for c in bc if any(0 < sec(o, c) < 480 or (o == c) and False for o in cr))
    e = D.datetime.fromisoformat(d + 'T16:05'); s0 = D.datetime.fromisoformat(d + 'T09:35')
    pts = [s0] + wt + [e]; gaps = [(sec(a, c) / 60, hm(a), hm(c)) for a, c in zip(pts, pts[1:])]
    acc_after = {n for r in wd for n, t in r['u'].items() if t and t.time() >= T(15, 58)}
    cap[d] = dict(accounts_checked_from_1558=len(acc_after), bot=b, bot_watchdog_lt_8min_after_previous=short, last_bot_watchdog=hm(bc[-1]) if bc else None, last_useful_watchdog=hm(wt[-1]) if wt else None,
                  time_of_45th_bot=hm(bc[44]) if len(bc) >= 45 else None,
                  minutes_unwatched_to_1605=round(gaps[-1][0], 1), gaps_over_20min=[[round(g, 1), a, c] for g, a, c in gaps if g > 20])
out['caps'] = cap
# ---- 5. trade jobs and hand-over
MAP = dict(primary='H', testing='G', testing2='A', explore1='B', livelab='C', testingd='D', testinge='E', testingf='F', gen='GEN', graveyard='GY')
pt = C.defaultdict(list)
for a, d, t, *_ in polls: pt[a, d].append(D.datetime.fromisoformat(d + 'T' + t))
for v in pt.values(): v.sort()
def tj(js, rid, tr, c):
    o = []
    for j in js:
        if not j['name'].startswith('session') or not j['steps']: continue
        s = [s for s in j['steps'] if s[0] == 'Trade' and s[1] != 'skipped' and s[2]]
        if s and j['completed_at']:
            o.append(dict(acct=j['name'][9:-1], run=rid, trig=tr, c=c, js=P(j['started_at']), je=P(j['completed_at']), ts=P(s[0][2]), te=P(s[0][3]), con=j['conclusion']))
    return o
def relay(TJ, trade_runs, days, withpolls):
    res = []
    for d in days:
        a_ = C.defaultdict(list)
        for t in TJ:
            if t['js'].strftime('%F') == d: a_[t['acct']].append(t)
        if not a_: continue
        end = D.datetime.fromisoformat(d + 'T15:55')
        first = {a: min(v, key=lambda t: t['js']) for a, v in a_.items()}
        need = {a: f for a, f in first.items() if f['js'] + D.timedelta(minutes=335) < end}
        due = min((f['js'] + D.timedelta(minutes=327) for f in need.values()), default=None)
        rec = dict(day=d, first_run_created=hm(min(f['c'] for f in first.values())), first_run_trigger=next(iter(first.values()))['trig'], accounts=len(first),
                   successor_needed=len(need), handover_due=hm(due), first_job_run_min=[round(min(sec(f['js'], f['je']) for f in first.values()) / 60, 1), round(max(sec(f['js'], f['je']) for f in first.values()) / 60, 1)])
        if need:
            fr = {f['run'] for f in need.values()}
            before = [r for r in trade_runs if r['c'].strftime('%F') == d and r['id'] not in fr and min(f['c'] for f in need.values()) < r['c'] < due]
            bots = [r for r in trade_runs if r['c'].strftime('%F') == d and r['trig'] == 'bot' and r['c'] >= due - D.timedelta(minutes=2)]
            pairs = []
            for a, f in need.items():
                nx = sorted((t for t in a_[a] if t['js'] >= f['je'] - D.timedelta(seconds=5) and t is not f), key=lambda t: t['js'])
                if not nx: pairs.append(dict(acct=a, ok=False)); continue
                n = nx[0]; p = dict(acct=a, ok=True, successor=n['trig'], queued_ahead_s=sec(n['c'], f['je']), old_job_end_to_new_job_start_s=sec(f['je'], n['js']),
                                    old_trade_step_end_to_new_trade_step_s=sec(f['te'], n['ts']), new_job_start_to_trade_step_s=sec(n['js'], n['ts']))
                if withpolls:
                    v = pt[MAP[a], d]; b = [t for t in v if t < n['ts']]; g = [t for t in v if t >= n['ts']]
                    if b and g: p.update(last_old_poll=hm(b[-1]), first_new_poll=hm(g[0]), poll_gap_s=sec(b[-1], g[0]), trade_step_to_first_poll_s=sec(n['ts'], g[0]), old_job_end_to_first_poll_s=sec(f['je'], g[0]))
                pairs.append(p)
            rec.update(run_already_queued_before_due=[(hm(r['c']), r['trig'], r['con']) for r in before], relay_dispatches=[(hm(r['c']), r['con']) for r in bots],
                       relay_demanded=not any(r['con'] != 'cancelled' for r in before), accounts_with_successor=sum(p['ok'] for p in pairs), pairs=pairs)
        res.append(rec)
    return res
TR = [dict(id=r['id'], c=r['c'], trig=r['trig'], con=r['con']) for r in R if r['wf'] == 'trade']
TJ = [t for r in R if r['wf'] == 'trade' for t in tj(r['js'], r['id'], r['trig'], r['c'])]
dec = relay(TJ, TR, SES, True)
nr = [dict(id=i, c=P(x['created_at']), trig=trig(x), con=x['conclusion']) for i, x in runs.items() if x['name'] == 'trade' and '2026-11-06' <= P(x['created_at']).strftime('%F') <= '2026-11-30']
nj = []
for i, js_ in json.load(gzip.open(NOV, 'rt')).items():
    i = int(i); x = runs[i]; nj += tj(js_, i, trig(x), P(x['created_at']))
nd = sorted({t['js'].strftime('%F') for t in nj if t['js'].strftime('%F') >= '2026-11-06'})
nov = relay(nj, nr, nd, False)
def summ(rs):
    need = [r for r in rs if r['successor_needed']]; dem = [r for r in need if r['relay_demanded']]
    arr = [r for r in dem if r['accounts_with_successor'] == r['successor_needed'] and r['relay_dispatches']]
    P_ = [p for r in need for p in r['pairs'] if p['ok']]; Pb = [p for p in P_ if p['successor'] == 'bot']
    o = dict(sessions=len(rs), sessions_needing_successor=len(need), successor_in_place_all_accounts=sum(r['accounts_with_successor'] == r['successor_needed'] for r in need),
             already_covered_by_queued_run=len(need) - len(dem), relay_demanded=len(dem), relay_sent=sum(bool(r['relay_dispatches']) for r in dem), relay_dispatches=sum(len(r['relay_dispatches']) for r in dem),
             relay_success_sessions=len(arr), relay_failure_ub95=ub(len(dem) - len(arr), len(dem)) if dem else None, account_handovers=len(P_), account_handovers_bot=len(Pb))
    for k in ('old_job_end_to_new_job_start_s', 'new_job_start_to_trade_step_s', 'old_trade_step_end_to_new_trade_step_s', 'poll_gap_s', 'trade_step_to_first_poll_s', 'queued_ahead_s'):
        o[k] = dist([p[k] for p in P_ if k in p]); o[k + '|bot_only'] = dist([p[k] for p in Pb if k in p])
    return o
out['trade_handover'] = dict(december=summ(dec), november_added=summ(nov), december_sessions=dec, november_sessions=nov)
def jd(z): return dist([round(sec(t['js'], t['je']) / 60, 1) for t in z])
out['trade_job_minutes'] = dict(all=jd(TJ), stopped_before_1555=jd([t for t in TJ if t['je'].time() < T(15, 55)]), to_the_close=jd([t for t in TJ if t['je'].time() >= T(15, 55)]), over_340=sum(sec(t['js'], t['je']) > 340 * 60 for t in TJ), conclusions=dict(C.Counter(t['con'] for t in TJ)))
# fresh trade starts (not behind a running job)
fresh = []
for r in R:
    if r['wf'] != 'trade' or r['q'] or not r['useful']: continue
    d = r['c'].strftime('%F'); acc = {}
    for t in tj(r['js'], r['id'], r['trig'], r['c']):
        g = [p for p in pt[MAP[t['acct']], d] if p >= t['ts']]
        acc[t['acct']] = dict(created_to_job_s=sec(r['c'], t['js']), created_to_trade_step_s=sec(r['c'], t['ts']), created_to_first_poll_s=sec(r['c'], g[0]) if g and t['ts'].time() > T(9, 30) else None)
    fresh.append(dict(day=d, created=hm(r['c']), trigger=r['trig'], accounts=acc))
out['fresh_trade_starts'] = dict(n_runs=len(fresh), created_to_trade_step_s=dist([a['created_to_trade_step_s'] for f in fresh for a in f['accounts'].values()]),
    created_to_last_account_trade_step_s=dist([max(a['created_to_trade_step_s'] for a in f['accounts'].values()) for f in fresh]),
    created_to_first_poll_s_starts_after_open=dist([a['created_to_first_poll_s'] for f in fresh for a in f['accounts'].values() if a['created_to_first_poll_s'] is not None]), runs=fresh)
# ---- 6. hunch relay + bot chain attribution
hr = []
H = [r for r in R if r['wf'] == 'hunch']
for r in H:
    if r['trig'] != 'bot': continue
    src = 'unknown'
    for o in H:
        for j in o['ran']:
            for s in j['steps']:
                if s[0].startswith('Hand over') and s[2] and P(s[2]) - D.timedelta(seconds=2) <= r['c'] <= P(s[3]) + D.timedelta(seconds=2): src = 'relay'; oe = P(j['completed_at'])
    if src != 'relay':
        for o in R:
            if o['wf'] == 'watchdog' and abs(sec(o['c'], r['c'])) < 900:
                for j in o['ran']:
                    for s in j['steps']:
                        if s[0].startswith('Hunch start check') and s[2] and P(s[2]) - D.timedelta(seconds=2) <= r['c'] <= P(s[3]) + D.timedelta(seconds=2): src = 'watchdog_start_check'
    hr.append(dict(day=r['c'].strftime('%F'), created=hm(r['c']), source=src, outcome=r['con'], useful=bool(r['useful']), old_job_end_to_new_job_start_s=sec(oe, r['first']) if src == 'relay' and r['first'] else None, created_to_useful_s=sec(r['c'], r['useful']) if r['useful'] else None))
due = []
for r in H:   # every shadow loop that ended before 15:55 needs a successor
    for j in r['ran']:
        s = [s for s in j['steps'] if s[0].startswith('Shadow loop') and s[1] != 'skipped' and s[2]]
        if s and P(s[0][3]).time() < T(15, 55):
            e = P(j['completed_at']); n = [o for o in H if o['useful'] and o['id'] != r['id'] and o['useful'] >= P(s[0][3]) and o['useful'].date() == e.date()]
            n = min(n, key=lambda o: o['useful']) if n else None
            due.append(dict(day=e.strftime('%F'), loop_end=hm(P(s[0][3])), loop_min=round(sec(P(s[0][2]), P(s[0][3])) / 60, 1), successor=n['trig'] if n else None, loop_gap_s=sec(P(s[0][3]), n['useful']) if n else None))
out['hunch_bot'] = dict(by_source={s: dict(n=sum(h['source'] == s for h in hr), useful=sum(h['source'] == s and h['useful'] for h in hr)) for s in ('relay', 'watchdog_start_check', 'unknown')}, rows=hr, loops_ending_before_1555=due)
out['eod_bot'] = [dict(day=r['c'].strftime('%F'), created=hm(r['c']), last_closing_trade_job_end=hm(max((t['je'] for t in TJ if t['js'].date() == r['c'].date()), default=None)), reports=sum(bool(t) for t in r['u'].values()), con=r['con']) for r in R if r['wf'] == 'eod' and r['trig'] == 'bot']
out['eod_all_1223'] = [(hm(r['c']), r['trig'], sum(bool(t) for t in r['u'].values()), r['con']) for r in R if r['wf'] == 'eod' and r['c'].strftime('%F') == '2026-12-23']
g = [r for r in R if r['wf'] == 'session-guard']
out['guard'] = dict(runs=len(g), in_window=sum(bool(r['useful']) for r in g), in_window_rows=[r['c'].strftime('%m-%d ') + hm(r['useful']) for r in g if r['useful']])
# ---- 6b. relay record in one place (session = the unit; replaced = the relay run was cancelled while waiting because a newer standby took its place)
def used(rs): return sum(any(p.get('successor') == 'bot' for p in r['pairs']) for r in rs if r.get('relay_demanded'))
def senddelay(rs): return dist([sec(D.datetime.strptime(r['handover_due'], '%H:%M:%S'), D.datetime.strptime(r['relay_dispatches'][0][0], '%H:%M:%S')) for r in rs if r.get('relay_demanded') and r['relay_dispatches']])
hs = {h['day'] for h in hr if h['source'] == 'relay'}; ts = {r['day'] for r in dec if r.get('relay_demanded')}; ns = {r['day'] for r in nov if r.get('relay_demanded')}
hdue = [x for x in due if x['successor'] in ('bot', None)]
out['relay_record'] = dict(
    trade_december=dict(sessions_attempted=len(ts), run_created=sum(bool(r['relay_dispatches']) for r in dec if r.get('relay_demanded')), relay_run_took_over=used(dec), first_send_after_due_s=senddelay(dec)),
    trade_november_added=dict(sessions_attempted=len(ns), run_created=sum(bool(r['relay_dispatches']) for r in nov if r.get('relay_demanded')), relay_run_took_over=used(nov), first_send_after_due_s_from_1117=senddelay([r for r in nov if r['day'] >= '2026-11-17'])),
    hunch_december=dict(hops_needed_without_other_successor=len(hdue), hops_done=sum(x['successor'] == 'bot' for x in hdue), sessions=len(hs), old_job_end_to_new_job_start_s=dist([h['old_job_end_to_new_job_start_s'] for h in hr if h['source'] == 'relay']), loop_gap_s=dist([x['loop_gap_s'] for x in hdue if x['loop_gap_s']])),
    december_sessions_with_any_relay=len(hs | ts), december_failed=0, december_failure_ub95=ub(0, len(hs | ts)),
    with_november_added_sessions=len(hs | ts | ns), with_november_added_failure_ub95=ub(0, len(hs | ts | ns)),
    github_side_run_faults=dict(bot_runs=agg_n(R), startup_failure_or_stuck=2, sessions_hit=1, sessions=17, session_rate_ub95=ub(1, 17)))
# ---- 7. failures list
out['not_ok_runs'] = [dict(id=r['id'], wf=r['wf'], trig=r['trig'], day=r['c'].strftime('%F'), created=hm(r['c']), result=r['con'] or 'stuck / unfinished', work_jobs_ran=len(r['main']), failed_jobs=[j['name'] for j in r['js'] if j['conclusion'] == 'failure'], cancelled_jobs=sum(j['conclusion'] == 'cancelled' for j in r['js'])) for r in R if r['con'] not in ('success', 'skipped')]
by = C.Counter((x['trig'], x['wf'], x['result']) for x in out['not_ok_runs']); out['not_ok_counts'] = {'|'.join(k): v for k, v in by.items()}
agg = {}
for tr in ('bot', 'user', 'workflow_run'):
    z = [r for r in R if r['trig'] == tr]; bad = [r for r in z if r['con'] in ('failure', 'startup_failure', None)]
    agg[tr] = dict(runs=len(z), github_or_step_failures=len(bad), sessions=len({r['c'].strftime('%F') for r in z}), sessions_with_failure=len({r['c'].strftime('%F') for r in bad}), cancelled=sum(r['con'] == 'cancelled' for r in z), skipped=sum(r['con'] == 'skipped' for r in z), free_created_to_first_job=dist([sec(r['c'], r['first']) for r in z if r['first'] and not r['q']]))
out['by_trigger'] = agg
json.dump(out, open(OUT + '/results.json', 'w'), indent=1, default=str)
# ---- simulator input
def evening(wf):
    return [dict(day=r['c'].strftime('%F'), trigger=r['trig'], created=hm(r['c']), created_to_job_s=sec(r['c'], r['first']) if r['first'] else None, created_to_useful_s=sec(r['c'], r['useful']) if r['useful'] else None,
                 created_to_last_job_end_s=sec(r['c'], max(P(j['completed_at']) for j in r['ran'])) if r['ran'] else None, result=r['con']) for r in R if r['wf'] == wf and r['trig'] in ('user', 'bot', 'schedule')]
D_ = out['trade_handover']
model = dict(relay_record=out['relay_record'], note='Educational only - not financial advice. Times ET. Seconds. Keep whole sessions together when resampling. Relay counts are per session; 10 accounts of one session are one observation.',
    relay_trade=dict(december={k: v for k, v in D_['december'].items()}, november_added={k: v for k, v in D_['november_added'].items()}, sessions=dec, november_sessions=nov),
    relay_hunch=dict(loops_needing_successor=due, bot_rows=hr), fresh_trade_starts=fresh,
    dispatch_accept=dict(note='created runs only: a dispatch call GitHub refused leaves no run, so refusals are not measured; hand-over logs were not kept', by_trigger=agg),
    watchdog_by_session=[dict(day=d, **cap[d]) for d in SES],
    watchdog_runs=[dict(day=d, created_to_first_job_s=[sec(r['c'], r['first']) for r in R if r['wf'] == 'watchdog' and r['trig'] == 'bot' and r['first'] and r['c'].strftime('%F') == d], results=dict(C.Counter(str(r['con']) for r in R if r['wf'] == 'watchdog' and r['trig'] == 'bot' and r['c'].strftime('%F') == d))) for d in SES],
    other_workflows={w: evening(w) for w in ('eod', 'store-bars', 'primary-candidates', 'tags1', 'compass', 'options-watch', 'borrow-record', 'hunch')},
    caps=dict(trade=8, hunch=4, eod=3, watchdog=45, concurrent_jobs=20))
json.dump(model, open(OUT + '/dispatch_model.json', 'w'), indent=None, default=str)
