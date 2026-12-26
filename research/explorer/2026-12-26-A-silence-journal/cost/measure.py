"""B5: one replay of one account-day with a real clock (perf_counter) round every silence-journal hook. Session replay.
measure.py SIDE(patched|run) ACCOUNT DAY MODE(exact|cached) UNTIL(HH:MM or -) OUTDIR
Writes OUTDIR/m.json. The checkouts are only read. Educational only - not financial advice."""
import sys, os, gc, json, time, types, shutil, subprocess, threading
S = '/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad'
sys.path.insert(0, '/home/user/mcf-research/research/explorer/2026-12-26-A-silence-journal/rig')
sys.dont_write_bytecode = True
import rig
side, a, d, mode, until, out = sys.argv[1:7]
assert os.environ.get('PYTHONHASHSEED') == '0'
until = None if until == '-' else until
rig.use(f'{S}/{side}')
import pandas as pd
shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
pc, pt = time.perf_counter, time.process_time
real_gc = gc.collect                       # the rig sweeps inside its timed poll; here the sweep is moved outside it
rig.gc = types.SimpleNamespace(collect=lambda: None, freeze=gc.freeze, disable=gc.disable, enable=gc.enable, unfreeze=gc.unfreeze)
PG = os.sysconf('SC_PAGE_SIZE')
rss = lambda: int(open('/proc/self/statm').read().split()[1]) * PG / 1e6
M = dict(side=side, account=a, day=d, mode=mode, until=until, polls=[], hooks=[], fetches=0)
T, idx = {}, [-1]
patched = side == 'patched'

def deep(o, seen, skip):
    if id(o) in seen or any(o is x for x in skip):
        return 0
    seen.add(id(o)); n = sys.getsizeof(o)
    if hasattr(o, 'nbytes') and hasattr(o, 'dtype'):
        return max(n, o.nbytes)
    if isinstance(o, dict):
        return n + sum(deep(k, seen, skip) + deep(v, seen, skip) for k, v in o.items())
    if isinstance(o, (list, tuple, set, frozenset)):
        return n + sum(deep(x, seen, skip) for x in o)
    return n

two = {}                                   # a second journal that lives through a job hand-over at 14:25 (size of a two-job day)
def hook(r, clock, **k):
    two['c'] = k.get('cached') if patched and mode == 'cached' else None
    f = r.fetch
    def fetch(now):
        M['fetches'] += 1; return f(now)
    r.fetch = fetch
    if patched:
        from mcf.execution.silence import Silence
        t = pc(); Silence(r, r.cfg, r.strategies); M['init_ms'] = (pc() - t) * 1000
        r.silence.dir = out + '/sil'
        sil0 = r._sil
        if mode == 'cached':
            two['s'] = Silence(r, r.cfg, r.strategies); two['s'].dir = out + '/sil2'
        def sil(w, *x, **y):
            t = pc(); z = sil0(w, *x, **y); q = T.setdefault((idx[0], w), [0.0, 0]); q[0] += pc() - t; q[1] += 1
            if 's' in two:
                getattr(two['s'], w)(*x, **y)
            return z
        r._sil = sil
    step = r.step
    def timed(now):
        if 's' in two and 'done' not in two and now >= pd.Timestamp(f'{d} 14:25', tz='America/New_York'):
            two['s'].flush(now, 'handover'); two['done'] = 1
            t = pc(); n = Silence(r, r.cfg, r.strategies); n.dir = out + '/sil2'; n.restore(now.date())
            M['restart_ms'] = (pc() - t) * 1000; two['s'] = n
        idx[0] += 1; t, c = pc(), pt()
        try:
            return step(now)
        finally:
            M['polls'].append([str(now)[11:19], round(pc() - t, 4), round(pt() - c, 4), round(rss(), 1)])
            if len(M['polls']) % 15 == 0:
                real_gc()
    r.step = timed

names = given = None
if os.environ.get('NAMES'):                # small set of names, for repeated runs with the best time per poll
    given = rig.inputs(a, d); names = rig.names_for_faults(a, d, (), int(os.environ['NAMES']), sorted(given[2]))
res = rig.run_day(a, d, mode, names=names, until=until, hook=hook, out=out, given=given)
r = res['runner']
by = {}
for (i, w), (s, n) in sorted(T.items()):
    M['hooks'].append([i, w, round(s * 1000, 4), n])
M['calls'] = {}
for x in res['calls']:
    M['calls'][x[1]] = M['calls'].get(x[1], 0) + 1
M['rig'] = {k: res['rig'][k] for k in ('session_s', 'polls', 'max_mb', 'warm', 'names')}
M['lab'] = sum(hasattr(s, 'decision_bucket') for s in r.strategies); M['seats'] = len(r.strategies); M['names'] = len(r.priors)
if patched:
    s = r.silence
    M['record_mb'] = round(deep(vars(s), set(), (r, r.priors, r.strategies)) / 1e6, 2)
    M['save_error'], M['broken'] = s.save_error, s.broken
    M['lost_count_checked'] = False
    if until is None:
        real_gc(); time.sleep(1)
        def sweep(w, cores, tag):
            """finish() with the real code only. PSS of parent and helpers is sampled from outside every 0.3 s."""
            os.sched_setaffinity(0, cores)
            n0 = len(res['calls']); f0 = M['fetches']
            smp = subprocess.Popen([sys.executable, '-I', S + '/cost/pss.py', str(os.getpid()), f'{out}/pss_{tag}.txt'])
            time.sleep(1.5); c0 = os.times(); l0 = os.getloadavg()[0]; t = pc()
            p = s.finish(workers=w, budget_s=7200.0)
            el = pc() - t; c1 = os.times(); time.sleep(.5); smp.kill(); smp.wait()
            v = [float(x) for x in open(f'{out}/pss_{tag}.txt').read().split()]
            M.setdefault('sweeps', []).append(dict(tag=tag, workers=w, cores=len(cores), wall_s=round(el, 1), cpu_parent_s=round(c1.user + c1.system - c0.user - c0.system, 1),
                cpu_helpers_s=round(c1.children_user + c1.children_system - c0.children_user - c0.children_system, 1), load_before=l0,
                pss_before_mb=v[0], pss_peak_mb=max(v), added_mb=round(max(v) - v[0], 1), calls=len(res['calls']) - n0, fetches=M['fetches'] - f0,
                unknown=sum(x.get('n') == 12 for x in s.lines), error=s.lines[0].get('error')))
            print(M['sweeps'][-1], flush=True)
            os.sched_setaffinity(0, range(os.cpu_count()))
        c = sorted(os.sched_getaffinity(0))
        if os.environ.get('LEAN'):              # drop the rig's own caches first, so the parent holds what a Live runner holds
            import ctypes
            q = two['c']; f = q.fs; vars(f).clear(); vars(q).clear(); real_gc(); ctypes.CDLL('libc.so.6').malloc_trim(0); time.sleep(1)
            M['lean'] = True
            sweep(2, c[:2], '2core_lean'); sweep(0, c[:2], 'no_helper_lean'); sweep(2, c[:2], '2core_lean_again')
        else:
            sweep(2, c[:2], '2core'); sweep(None, c, '4core')
        real = [os.path.getsize(os.path.join(p, f)) for p, _, fs in os.walk(out + '/sil') for f in fs]
        M['size_one_job'] = dict(files=len(real), bytes=sum(real), closing=os.path.getsize(f'{out}/sil/{d}.json.gz'))
        two['s'].flush(pd.Timestamp(f'{d} 16:00', tz='America/New_York'), 'closed')
        n2 = [os.path.getsize(os.path.join(p, f)) for p, _, fs in os.walk(out + '/sil2') for f in fs]
        M['size_two_jobs'] = dict(files=len(n2), notes_bytes=sum(n2), with_closing=sum(n2) + M['size_one_job']['closing'])
json.dump(M, open(out + '/m.json', 'w'), default=str)
print(json.dumps({k: v for k, v in M.items() if k not in ('polls', 'hooks')}, default=str), flush=True)
os._exit(0)
