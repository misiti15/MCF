"""A6 T5 pattern simulator. Research only, reads files, no network. Educational only - not financial advice.
Usage: python3 simulate.py <raw dir>   -> results.json. Everything except 'Actual' is SIMULATED."""
import bisect, csv, json, os, sys
from datetime import datetime as DT, timedelta as TD
import numpy as np
RAW = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
SEED, N = 20261224, 5000
et = lambda s: DT.strptime(s, '%Y-%m-%dT%H:%M:%SZ') - TD(hours=5)
at = lambda d, h: DT.strptime(d, '%Y-%m-%d') + TD(hours=h)
SESS = ['2026-12-%02d' % d for d in (1,2,3,4,7,8,9,10,11,14,15,16,17,18,21,22,23)]
PREV = dict(zip(SESS, ['2026-11-30'] + SESS[:-1]))
runs = json.load(open(RAW + '/runs.json'))
CRON = {}                                             # facts: every scheduled run that landed, weekends included
for r in runs:
    if r['event'] == 'schedule': CRON.setdefault(r['name'], []).append(et(r['created_at']))
for v in CRON.values(): v.sort()
land = lambda wfs, a, b: [t for w in wfs for t in CRON.get(w, []) if a <= t <= b]
DENSE, ALL = ['session-guard', 'watchdog', 'compass'], list(CRON)
dm = json.load(open(UP + '/t4_dispatch/dispatch_model.json'))
# created -> last account ready to poll, seconds: measured first poll on the 5 late days, else Trade step + 87 s (T2 worst step -> poll)
READY = {}
for x in dm['fresh_trade_starts']:
    p = [v['created_to_first_poll_s'] for v in x['accounts'].values()]; q = max(v['created_to_trade_step_s'] for v in x['accounts'].values())
    READY[x['day']] = (q, max(p) if all(p) else q + 87)
last_ok = lambda d: min(at(d, 9.5) - TD(seconds=READY[d][0]), at(d, 9.5) + TD(seconds=60 - READY[d][1]))   # latest run creation that makes the start bar
WORK = TD(seconds=220)                                # slowest evening build seen (tags1), all four jobs
def cp(k, n, a=.05):                                  # exact two-sided interval by bisection
    from math import comb
    cdf = lambda k, p: sum(comb(n, i) * p**i * (1-p)**(n-i) for i in range(k + 1))
    def sol(f):
        lo, hi = 0., 1.
        for _ in range(60):
            m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) else (lo, m)
        return lo
    return [0. if k == 0 else round(sol(lambda p: 1 - cdf(k-1, p) < a/2), 3), 1. if k == n else round(sol(lambda p: cdf(k, p) > a/2), 3)]
def ub1(k, n, a=.05):                                 # one-sided 95% upper bound of a rate, k of n seen
    from math import comb
    lo, hi = 0., 1.
    for _ in range(60):
        m = (lo + hi) / 2
        if sum(comb(n, i) * m**i * (1-m)**(n-i) for i in range(k + 1)) > a: lo = m
        else: hi = m
    return hi

# ---------- cron patterns (facts of landing; no draw needed)
def trade_alive(d, wait):
    """first moment trading starts from cron alone (P0) or cron + waiting runs (P1)."""
    c = [max(t, at(d, 8)) for t in land(['trade'], at(d, 4.5 if wait else 8), at(d, 15.75))]
    c += [t + TD(seconds=24) for t in land(['session-guard'], at(d, 8 + 40/60), at(d, 15.5))]
    if wait: c += [max(t, at(d, 8)) for t in land(wait, at(d, 4.5), at(d, 15.75))]
    return min(c) if c else None
def cron_session(d, wait):
    s = trade_alive(d, wait)
    ok31 = bool(s and s <= last_ok(d)); ok50 = bool(s and s + TD(seconds=READY[d][1]) <= at(d, 9 + 50/60))
    eod = bool(s) or bool(land(['eod'], at(d, 15 + 56/60), at(d, 16.7)))      # closing run chains eod (17 of 17 measured)
    lo = at(d, 10 + 35/60) if wait else at(d, 16 + 5/60)                      # a waiting run lives < 6 h
    x = wait or []
    comp = bool(land(['compass'] + x, lo if wait else at(d, 16), at(d, 19) - WORK))
    prim = d == '2026-12-01' or bool(land(['primary-candidates'] + x, lo, at(d, 19) - WORK))   # demanded from 12-02 (AMENDMENTS 4)
    bars = land(['store-bars'] + x, lo, at(d, 19) - WORK)
    poisoned = not wait and bool(land(['store-bars'], at(d, 0.1), at(d, 16)))   # today's code stores a partial pack mid-session, for good
    b = bool(bars) and not poisoned
    tg = land(['tags1'] + x, lo, at(d, 19 + 47/60) - WORK)
    t = b and any(max(z, at(d, 16+5/60)) >= max(min(bars), at(d, 16+5/60)) for z in tg)
    return dict(start=ok31, start50=ok50, eve=all([eod, comp, prim, b, t]), trade_from=str(s)[11:19] if s else None, parts=dict(eod=eod, compass=comp, primary=prim, bars=b, tags=t))

# ---------- P2 relay clock, P3 parked run, P4 outside scheduler
HOPS = [20., 25.5, 31., 36.5, 39.5]                   # ET 20:00 01:30 07:00 12:30 15:30, max 5.5 h apart, none near a due time
CLUSTER = TD(minutes=82)                              # after a startup failure the next run of the same queue was stuck too (11-11, 12-07: <= 74 / 82 min)
def hop_times(d):
    a, b = at(PREV[d], 15.92), at(d, 20)
    day = DT.strptime(PREV[d], '%Y-%m-%d') - TD(days=1); out = []
    while day <= b:
        out += [t for h in HOPS if a <= (t := day + TD(hours=h)) < b]; day += TD(days=1)
    return sorted(out)
def clock_dead(d, breaks):
    """[(from, to)] the single clock is dead. Restart: a guard-line cron landing (dense line, facts) or the trade jobs' own loop 09:35-15:50."""
    out = []; end = DT.min
    for t in breaks:
        if t < end: continue
        z = [x for x in land(['session-guard'], t + CLUSTER, at(d, 23.9))]
        s0 = max(t + CLUSTER, at(d, 9 + 35/60))
        if s0 <= at(d, 15 + 50/60): z.append(s0)
        end = min(z) if z else DT.max; out.append((t, end))
    return out
def window_ok(a, b, bad):                             # is there any moment in [a, b] outside every bad interval?
    t = a
    for x, y in sorted(bad):
        if x <= t < y: t = y
    return t <= b
def dispatch_session(d, breaks, fault, pattern='P2'):
    bad = list(fault) + (clock_dead(d, breaks) if pattern == 'P2' else [])
    if pattern in ('P3', 'P4') and breaks:            # morning start lost: guard line or next caller only
        z = land(['session-guard'], at(d, 8 + 40/60), at(d, 15.5)); bad.append((at(d, 8), min(z) if z else at(d, 9.6)))
    s = window_ok(at(d, 8 + 50/60), last_ok(d), bad)
    s50 = window_ok(at(d, 8 + 50/60), at(d, 9 + 50/60) - TD(seconds=READY[d][1]), bad)
    bars = window_ok(at(d, 16 + 5/60), at(d, 19) - 2 * WORK, bad)
    e = bars and window_ok(at(d, 16.5), at(d, 19) - WORK, bad)
    return s, s50, e
# GitHub run-fault episodes really seen in our 17 sessions (T4 + check): 12-07 14:11 -> 15:33 at most, 12-18 14:58 -> 15:12
FACT = {'2026-12-07': [(at('2026-12-07', 14.18), at('2026-12-07', 15.56))], '2026-12-18': [(at('2026-12-18', 14.96), at('2026-12-18', 15.2))]}
def mc(pattern, hop_p=0., day_p=0., ep_p=2/17, ep_long=.5, seed=SEED):
    rg = np.random.default_rng(seed); S = np.zeros((N, 3), bool)
    for i in range(N):
        d = SESS[rg.integers(17)]; hops = hop_times(d); br = []
        if pattern == 'P2':
            br = [h for h in hops if rg.random() < hop_p]
            if day_p:                                  # stress: one break per calendar day of clock with this chance
                for day in sorted({h.date() for h in hops}):
                    if rg.random() < day_p: hh = [h for h in hops if h.date() == day]; br.append(hh[rg.integers(len(hh))])
            br.sort()
        elif rg.random() < day_p: br = [1]
        f = []
        if rg.random() < ep_p:                          # fault episode at a random time 08:30-20:00
            a = at(d, 8.5) + TD(hours=11.5 * rg.random()) - TD(minutes=82 * rg.random() * (rg.random() < .1)); f = [(a, a + TD(minutes=82 if rg.random() < ep_long else 14))]
        S[i] = dispatch_session(d, br, f, pattern)
    return [round(100 * float(x), 1) for x in S.mean(0)]

res = {'label': 'Actual = measured (Live, GitHub records). All other rows = SIMULATED from the T3 landing times and T4 dispatch record.', 'n_sessions': 17, 'seed': SEED, 'draws': N}
A = {k: [] for k in ('start', 'start50', 'eve')}
sl = [r for r in csv.DictReader(open(UP + '/t1_catalogue/slots.csv'))]
polls = json.load(open(RAW + '/polls.json')); fp = {}
for a, d, h, *_ in polls: fp[(d, a)] = min(fp.get((d, a), '99'), h)
for d in SESS:
    f = [v for (x, a), v in fp.items() if x == d]; A['start'].append(len(f) == 10 and max(f) <= '09:31:00'); A['start50'].append(max(f) <= '09:50:00')
    A['eve'].append(all(r['status'] == 'on_time' for r in sl if r['session'] == d and r['workflow'] in ('eod', 'compass-after-close', 'store-bars', 'tags1', 'primary-candidates')))
def row(k): return {m: dict(k=int(sum(v)), n=17, exact95=cp(int(sum(v)), 17), missed=[d[5:] for d, o in zip(SESS, v) if not o]) for m, v in k.items()}
P = {'Actual (measured)': row(A)}; detail = {}
for name, w in (('P0 cron only', None), ('P1 strict: + guard, watchdog, compass landings, runs wait', DENSE), ('P1 generous [added]: any cron landing of any workflow, runs wait', ALL)):
    o = [cron_session(d, w) for d in SESS]; detail[name] = dict(zip(SESS, o)); P[name] = row({m: [x[m] for x in o] for m in A})
for p in ('P2', 'P3', 'P4'):
    o = [dispatch_session(d, [], FACT.get(d, []), p) for d in SESS]
    P[p + ' replay with the December record (no relay failure happened)'] = row({m: [x[i] for x in o] for i, m in enumerate(A)})
res['replay_17'] = P; res['cron_detail'] = detail
# required run under both slot bounds: MOVED cron lines, one single-time line per hour round the clock, landing = slot + lag of that bound [added detail]
cm = json.load(open(UP + '/t3_cron_lag/cron_model.json'))['sessions']; res['P1_hourly_lines_by_bound'] = {}
for b in ('best', 'shortest', 'in_order'):
    pts = sorted({(DT.fromisoformat(e['slot_' + b]).timestamp(), e['lag_%s_min' % b]) for s in cm.values() for e in s['events'] if e.get('lag_%s_min' % b) is not None})
    X, Y = np.array([p[0] for p in pts]), np.array([p[1] for p in pts]); out = []
    for d in SESS:
        g = [at(d, 9) - TD(hours=h) for h in range(0, 40)]
        L = [x + TD(minutes=float(np.interp(x.timestamp(), X, Y))) for x in g if x.weekday() < 5]
        out.append(any(at(d, 4.5) <= t <= last_ok(d) for t in L))
    res['P1_hourly_lines_by_bound'][b] = dict(start_k=int(sum(out)), n=17, exact95=cp(int(sum(out)), 17), missed=[d[5:] for d, o in zip(SESS, out) if not o])
wk = [d for d in cm if d >= '2026-11-05' and d != '2026-11-26']
res['any_cron_landing_0430_0924_since_1105 [added]'] = dict(k=sum(bool(land(ALL, at(d, 4.5), at(d, 9.4))) for d in wk), n=len(wk))
U = dict(relay_day=ub1(0, 16), relay_trade_only=ub1(0, 10), relay_all_records=ub1(1, 32), run_fault_session=ub1(2, 17), hop_all=ub1(1, 79), user_session=ub1(0, 17))
res['upper_bounds_95_one_sided'] = {k: round(v, 3) for k, v in U.items()}
g = lambda v: dict(start_pct=v[0], start50_pct=v[1], evening_pct=v[2], bars_met=bool(v[0] >= 99 and v[2] >= 98))
sim = {'P2 measured, December relay record (0 failures)': mc('P2'),
       'P2 measured, all records (1 failed hop of 79)': mc('P2', hop_p=1/79),
       'P2 stress (relay 17.1% a day, faults 32.6% a session, all long)': mc('P2', day_p=U['relay_day'], ep_p=U['run_fault_session'], ep_long=1),
       'P2 stress, trade relay only (25.9%)': mc('P2', day_p=U['relay_trade_only'], ep_p=U['run_fault_session'], ep_long=1),
       '[added] P2 with successor queued 3 h early and re-sent until seen: relay break ASSUMED away, measured faults': mc('P2'),
       '[added] same, stress faults only (32.6% a session, all long)': mc('P2', ep_p=U['run_fault_session'], ep_long=1),
       'P3 timer ASSUMED exact, December record': mc('P3'), 'P3 timer ASSUMED exact, parking fails 1 of 32 sessions': mc('P3', day_p=1/32),
       'P3 stress': mc('P3', day_p=U['relay_day'], ep_p=U['run_fault_session'], ep_long=1),
       'P4 caller ASSUMED punctual, 0 of 244 user dispatches failed': mc('P4'), 'P4 stress': mc('P4', day_p=U['user_session'], ep_p=U['run_fault_session'], ep_long=1)}
res['simulated_5000'] = {k: g(v) for k, v in sim.items()}
rg = np.random.default_rng(SEED)
for nm in list(P)[:4]:                                  # resample whole sessions; stress = failure rate at its one-sided 95% upper bound
    o = {}
    for m in A:
        miss = [17 - P[nm][m]['k'], 17]; v = np.array([d[5:] not in P[nm][m]['missed'] for d in SESS])
        o[m + '_pct'] = round(100 * float(v[rg.integers(17, size=N)].mean()), 1); o['stress_' + m + '_pct'] = round(100 * (1 - (ub1(*miss) if miss[0] < 17 else 1.)), 1)
    res['simulated_5000'][nm] = o
r1 = {'hop_every': '3-5.5 h, 5 a day', 'clock_minutes_per_day': 1440, 'measured_job_minutes_per_session': round(82691/17), 'clock_week_vs_measured_week_pct': round(100*7*1440/(5*82691/17), 1),
      'P1_ten_waiting_trade_jobs_minutes_if_landing_0430': 10*300, 'slots': {'clock': 1, 'P1_waiting': 10, 'P3': 0, 'P4': 0}}
res['cost'] = r1
# smallest change: store-bars never stores a session before 16:05 ET. Counterfactual on the 17 sessions with the runs that really happened
sb = sorted(et(r['created_at']) for r in runs if r['name'] == 'store-bars' and r['status'] == 'completed'); tg = sorted(et(r['created_at']) for r in runs if r['name'] == 'tags1')
fix = []
for d in SESS:
    b = [t for t in sb if at(d, 16 + 5/60) <= t <= at(d, 19) - WORK]; t = [x for x in tg if b and b[0] + WORK <= x <= at(d, 19 + 47/60) - WORK]
    rest = all(r['status'] == 'on_time' for r in sl if r['session'] == d and r['workflow'] in ('eod', 'compass-after-close', 'primary-candidates')); fix.append(bool(b and t and rest))
res['one_line_fix_evening'] = dict(k=int(sum(fix)), n=17, exact95=cp(int(sum(fix)), 17), missed=[d[5:] for d, o in zip(SESS, fix) if not o], partial_packs_before=2, partial_packs_after=0)
json.dump(res, open(HERE + '/results.json', 'w'), indent=1, default=str)
for k in ('replay_17', 'P1_hourly_lines_by_bound', 'any_cron_landing_0430_0924_since_1105 [added]', 'upper_bounds_95_one_sided', 'simulated_5000', 'cost', 'one_line_fix_evening'): print(k); print(json.dumps(res[k], indent=0) if k != 'replay_17' else '\n'.join(f'{a}: ' + str({m: (v[m]["k"], v[m]["exact95"], v[m]["missed"]) for m in v}) for a, v in res[k].items()))
for n, v in detail.items(): print(n); [print(' ', d, x['start'], x['start50'], x['eve'], x['trade_from'], [k for k, o in x['parts'].items() if not o]) for d, x in v.items()]
