"""Skeptic re-implementation of A6 T5 from raw GitHub records and polls only (no T3/T4 model files). Reads files, no network.
Educational only - not financial advice. Usage: python3 sim_check.py <raw dir>  -> sim_results.json"""
import json, sys, os, math
from collections import defaultdict
from datetime import datetime as D, timedelta as T
import numpy as np
RAW = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
et = lambda s: D.strptime(s, '%Y-%m-%dT%H:%M:%SZ') - T(hours=5)
S = ['2026-12-%02d' % d for d in (1,2,3,4,7,8,9,10,11,14,15,16,17,18,21,22,23)]
at = lambda d, h: D.fromisoformat(d) + T(hours=h)
R = json.load(open(RAW + '/runs.json')); J = {x['run_id']: x['jobs'] for x in json.load(open(RAW + '/jobs.json'))}
P = json.load(open(RAW + '/polls.json')); out = {}
fp = defaultdict(dict)
for a, d, h, *_ in P: fp[d][a] = min(h, fp[d].get(a, '99'))
def step(j, key):
    for n, c, s, e in j['steps']:
        if key in n and c == 'success' and s: return et(s), et(e)
by = defaultdict(list)
for r in R: by[r['name']].append((et(r['created_at']), r))
for v in by.values(): v.sort(key=lambda x: x[0])
# --- trade start chain
READY = {}; tr = {}
for d in S:
    for t, r in by['trade']:
        if t.date().isoformat() != d or t < at(d, 7.9) or t > at(d, 10.2): continue
        st = [s[0] for j in J.get(r['id'], []) if j['name'].startswith('session') and (s := next(((et(x[2]), 0) for x in j['steps'] if x[0].strip() == 'Trade' or x[0].startswith('Trade') and x[1] != 'skipped' and x[2]), None))]
        if len(st) >= 10:
            last = max(D.fromisoformat(d + 'T' + h) for h in fp[d].values())
            tostep = (max(st) - t).total_seconds()
            late = t > at(d, 9.4)
            READY[d] = (tostep, (last - t).total_seconds() if late else tostep + 87)
            tr[d] = dict(created=str(t)[11:], by=r['event'] + '/' + r['actor'][:6], last_trade_step=str(max(st))[11:], first_poll_last_acct=max(fp[d].values()), ok31=max(fp[d].values()) <= '09:31:00' and max(st) <= at(d, 9.5) and len(fp[d]) == 10, ok50=max(fp[d].values()) <= '09:50:00')
            break
out['trade'] = tr
# --- evening, own reading of steps
def okrun(name, key, lo, hi, d, jobs=1):
    b = []
    for t, r in by[name]:
        if not lo <= t <= hi: continue
        z = [s for j in J.get(r['id'], []) if (s := step(j, key))]
        if len(z) >= jobs: b.append((t, max(x[0] for x in z), max(x[1] for x in z)))
    return b
eve = {}
for d in S:
    e = defaultdict(lambda: None)
    for t, r in by['eod']:
        if at(d, 15.9) <= t <= at(d, 23.9):
            for j in J.get(r['id'], []):
                s = step(j, 'Save the report')
                if s: e[j['name']] = min(e[j['name']] or s[1], s[1])
    eod = len(e) >= 10 and max(e.values()) <= at(d, 16.75)
    comp = any(x[1] >= at(d, 16) and x[2] <= at(d, 19) for x in okrun('compass', 'Nightly', at(d, 15), at(d, 19), d))
    inday = [x for x in okrun('store-bars', 'Build and upload', at(d, .1), at(d, 16), d) if x[1] >= at(d, 9.5)]   # partial pack: build started inside the session
    sb = [x for x in okrun('store-bars', 'Build and upload', at(d, 16), at(d, 19), d) if x[2] <= at(d, 19)]
    prim = d == S[0] or any(x[2] <= at(d, 19) for x in okrun('primary-candidates', 'Build', at(d, 15.9), at(d, 19), d))
    bars = bool(sb) and not inday
    tag = bool(sb) and any(x[2] <= at(d, 19 + 47/60) and x[1] >= min(y[2] for y in sb) for x in okrun('tags1', 'Tag', at(d, 16), at(d, 19.8), d))
    eve[d] = dict(eod=eod, compass=comp, primary=prim, bars=bars, partial_pack=bool(inday), tags=tag and not inday)
okE = {d: all(v for k, v in eve[d].items() if k != 'partial_pack') for d in S}; out['evening_actual'] = eve
def cp(k, n):
    f = lambda k, p: sum(math.comb(n, i) * p**i * (1-p)**(n-i) for i in range(k+1))
    g = np.linspace(0, 1, 20001)
    return [0. if k == 0 else round(float(min(p for p in g if 1 - f(k-1, p) >= .025)), 3), 1. if k == n else round(float(max(p for p in g if f(k, p) >= .025)), 3)]
def ub(k, n): return round(float(max(p for p in np.linspace(0, 1, 20001) if sum(math.comb(n, i) * p**i * (1-p)**(n-i) for i in range(k+1)) >= .05)), 4)
k = lambda v: dict(k=sum(v), exact95=cp(sum(v), 17), missed=[d[5:] for d, x in zip(S, v) if not x])
out['actual'] = dict(start=k([tr[d]['ok31'] for d in S]), by0950=k([tr[d]['ok50'] for d in S]), evening=k([okE[d] for d in S]))
# --- cron patterns
C = defaultdict(list)
for n, v in by.items():
    for t, r in v:
        if r['event'] == 'schedule': C[n].append(t)
lnd = lambda ns, a, b: [t for n in ns for t in C[n] if a <= t <= b]
LAST = {d: min(at(d, 9.5) - T(seconds=READY[d][0]), at(d, 9 + 31/60) - T(seconds=READY[d][1])) for d in S}
W = T(seconds=220)
def cron(d, w):
    x = [max(t, at(d, 8)) for t in lnd(['trade'] + (w or []), at(d, 4.5 if w else 8), at(d, 15.75))] + [t + T(seconds=24) for t in lnd(['session-guard'], at(d, 8 + 2/3), at(d, 15.5))]
    s = min(x) if x else None; lo = at(d, 10 + 35/60) if w else at(d, 16 + 5/60); w = w or []
    bars = lnd(['store-bars'] + w, lo, at(d, 19) - W)
    if not w and lnd(['store-bars'], at(d, 9.5), at(d, 16)): bars = []
    b0 = max(min(bars), at(d, 16 + 5/60)) if bars else None
    ev = [bool(s) or bool(lnd(['eod'], at(d, 15 + 56/60), at(d, 16.7))), bool(lnd(['compass'] + w, lo if w else at(d, 16), at(d, 19) - W)),
          d == S[0] or bool(lnd(['primary-candidates'] + w, lo, at(d, 19) - W)), bool(bars), bool(bars) and any(max(t, at(d, 16 + 5/60)) >= b0 for t in lnd(['tags1'] + w, lo, at(d, 19 + 47/60) - W))]
    return bool(s and s <= LAST[d]), all(ev)
for nm, w in (('P0', None), ('P1 strict', ['session-guard', 'watchdog', 'compass']), ('P1 generous', list(C))):
    z = [cron(d, w) for d in S]; out[nm] = dict(start=k([a for a, _ in z]), evening=k([b for _, b in z]))
# --- relay record from raw runs: a bot-dispatched trade / hunch run = one hop
hop = defaultdict(lambda: [0, 0])
for n in ('trade', 'hunch'):
    for t, r in by[n]:
        if r['event'] == 'workflow_dispatch' and r['actor'].startswith('github') and t < D(2026, 12, 24):
            m = ('Dec ' if t >= D(2026, 12, 1) else 'Nov ') + n; hop[m][0] += 1; hop[m][1] += r['conclusion'] == 'startup_failure'
            h = t.hour; hop['hour<8 or >=17'][0] += h < 8 or h >= 17; hop['weekend'][0] += t.weekday() > 4
out['bot_run_hops [runs, startup failures]'] = dict(hop)
# --- P2 simulation. Same hop table as the author; switches expose what each assumption is worth
H = [20., 1.5, 7., 12.5, 15.5]; CL = T(minutes=82); PREV = dict(zip(S, ['2026-11-30'] + S[:-1]))
def hops(d):
    a, b = at(PREV[d], 15.92), at(d, 20); x = a.replace(hour=0, minute=0, second=0); o = []
    while x < b:
        o += [t for h in H if a <= (t := x + T(hours=h)) < b]; x += T(days=1)
    return sorted(o)
HP = {d: hops(d) for d in S}; out['hops_per_session_before_0924'] = {d[5:]: sum(t <= LAST[d] for t in HP[d]) for d in S}
def first_free(a, b, bad):
    t = a
    for x, y in sorted(bad):
        if x <= t < y: t = y
    return t if t <= b else None
def p2(d, br, faults, faithful=True, claude=False):
    br = sorted(br + ([] if faithful else [t for t in HP[d] if any(a <= t < b for a, b in faults)]))
    dead = []; end = D.min; tl = None
    def alive_at(tm):   # is a trade session running at tm (clock start, own cron, or the loop itself)?
        s = first_free(at(d, 8 + 5/6), at(d, 15.75), faults + dead + [(t, D.max) for t in br[:0]])
        c = [max(t, at(d, 8)) for t in lnd(['trade'], at(d, 8), at(d, 15.75))]
        s = min([x for x in [s] + c if x] or [D.max]); return s
    for t in br:
        if t < end: continue
        z = lnd(['session-guard'], t + CL, at(d, 23.9)); s0 = max(t + CL, at(d, 9 + 35/60))
        if s0 <= at(d, 15 + 5/6):
            if faithful: z.append(s0)
            else:
                dead.append((t, D.max)); a = alive_at(s0); dead.pop()
                a = max(a + T(minutes=5), s0) if a != D.max else D.max
                if a <= at(d, 15 + 5/6): z.append(a)
        end = min(z) if z else D.max; dead.append((t, end))
    bad = dead + faults
    s = first_free(at(d, 8 + 5/6), LAST[d], bad) is not None or (claude and tr[d]['ok31'])
    q = first_free(at(d, 16 + 5/60), at(d, 19) - 2*W, bad) is not None and first_free(at(d, 16.5), at(d, 19) - W, bad) is not None
    if not faithful and q and first_free(at(d, 8 + 5/6), at(d, 15.75), bad) is None and not lnd(['trade'], at(d, 8), at(d, 15.75)): q = False
    return s, q or (claude and okE[d])
FACT = {'2026-12-07': [(at('2026-12-07', 14.18), at('2026-12-07', 15.56))], '2026-12-18': [(at('2026-12-18', 14.96), at('2026-12-18', 15.2))]}
z = [p2(d, [], FACT.get(d, [])) for d in S]; out['P2 replay as published'] = dict(start=k([a for a, _ in z]), evening=k([b for _, b in z]))
z = [p2(d, [], FACT.get(d, []), faithful=False) for d in S]; out['P2 replay, a run fault also hits a clock hop inside it'] = dict(start=k([a for a, _ in z]), evening=k([b for _, b in z]))
# one hop failure placed on every possible hop: deterministic, no draws
o = defaultdict(lambda: [0, 0, 0])
for d in S:
    for t in HP[d]:
        a, b = p2(d, [t], []); c = o[t.strftime('%H:%M')]; c[0] += 1; c[1] += not a; c[2] += not b
out['one failed hop, by hop time [cases, start lost, evening lost]'] = dict(o)
def mc(ph=0., pday=0., ep=2/17, lng=.5, faithful=True, claude=False, beta=None, N=5000, seed=7):
    g = np.random.default_rng(seed); r = np.zeros((N, 2)); full = not faithful
    for i in range(N):
        d = S[g.integers(17)]; q = g.beta(*beta) if beta else ph
        br = [t for t in HP[d] if g.random() < q]
        if pday:
            for day in sorted({t.date() for t in HP[d]}):
                if g.random() < pday: hh = [t for t in HP[d] if t.date() == day]; br.append(hh[g.integers(len(hh))])
        f = []; L = 82 if g.random() < lng else 14
        lo = 8.5 - (L/60 if full else 0)      # published version starts faults at 08:30 only: one already running then is mostly left out
        if g.random() < ep * ((20 - lo) / 11.5): a = at(d, lo + (20 - lo) * g.random()); f = [(a, a + T(minutes=L))]
        r[i] = p2(d, br, f, faithful, claude)
    return [round(100*float(x), 1) for x in r.mean(0)]
U = dict(rel_day=ub(0, 16), fault=ub(2, 17), hop_all=ub(1, 79), hop_dec=ub(0, 37), sess17=ub(0, 17), sess37=ub(0, 37)); out['upper95'] = U
out['mc start / evening %'] = {
 'published model: December record': mc(), 'published model: 1/79 per hop': mc(1/79), 'published model: stress': mc(0, U['rel_day'], U['fault'], 1),
 'corrected [added]: December record': mc(faithful=False), 'corrected [added]: 1/79': mc(1/79, faithful=False), 'corrected [added]: stress': mc(0, U['rel_day'], U['fault'], 1, faithful=False),
 'early re-sent successor, relay risk assumed zero, stress faults, published': mc(0, 0, U['fault'], 1), 'same, corrected edge': mc(0, 0, U['fault'], 1, faithful=False),
 'published model: 1/101 per hop, night store-bars chain added [added]': mc(1/101), 'corrected [added]: 1/101': mc(1/101, faithful=False),
 'hop rate drawn from its uncertainty, all records Beta(1.5,78.5)': mc(beta=(1.5, 78.5)), 'hop rate drawn, December only Beta(0.5,37.5)': mc(beta=(.5, 37.5)),
 '1/79 with the rescue that really happened kept as backup [added]': mc(1/79, claude=True), 'stress with that backup [added]': mc(0, U['rel_day'], U['fault'], 1, claude=True)}
g = np.random.default_rng(1); h = [sum(t <= LAST[d] for t in HP[d]) for d in S]
def pgood(a, b): p = g.beta(a, b, 200000); return round(float(np.mean(np.mean([(1-p)**n for n in h], 0) >= .99)), 4)
out['chance the true start rate is >= 99% (hop risk only, no recovery)'] = {'all records': pgood(1.5, 78.5), 'December only': pgood(.5, 37.5), 'all + night chain 1 of 101': pgood(1.5, 100.5)}
q = np.linspace(0, .05, 50001); m = np.mean([(1-q)**n for n in h], 0); pm = float(q[m >= .99].max())
out['largest per-hop failure rate that still gives 99% starts'] = round(pm, 5); out['clean hops needed to show it (95%)'] = math.ceil(math.log(.05)/math.log(1-pm))
out['clean sessions for 99 / 98%'] = [math.ceil(math.log(.05)/math.log(x)) for x in (.99, .98)]
json.dump(out, open(HERE + '/sim_results.json', 'w'), indent=1, default=str)
for a, b in out.items():
    print(a); print('  ', json.dumps(b, default=str) if a not in ('trade', 'evening_actual', 'mc start / evening %') else '\n   '.join(f'{x}: {y}' for x, y in b.items()))
