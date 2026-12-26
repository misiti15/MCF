"""A12 / B6: the 14 frozen faults (AMENDMENTS section G, run mode of item 26). Session replay, exact mode, explore1 2026-12-07.
usage: [slot] python -W ignore faults.py FIRST,NEXT,...     names: unpatched 11u | clean clean2 1..11 12a 12b 13 14a 14b
The first run warms the live code's OWN frame cache (setups._LAB_FRAMES, key = name, day, number of bars, last bar); every next run is a
fork of that process, so equal bars are not computed twice. Nothing else is shared; every poll, mask and look runs for real (exact mode).
Nothing in a checkout is changed: every fault is injected from outside. Educational only - not financial advice."""
import gzip, json, os, shutil, sys, time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
HERE = Path(__file__).resolve().parent; RIG = "/home/user/mcf-research/research/explorer/2026-12-26-A-silence-journal/rig"
SP = Path("/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad")
W = SP / "skeptic/f"
RUNS = sys.argv[1].split(",")
RUN = RUNS[0]
if os.environ.get("PYTHONHASHSEED") != "0":                    # see rig/README: the order of risk.state.lots
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable, "-W", "ignore", *sys.argv])
os.environ["MCF_REPLAY_VERBOSE"] = "1"                         # every print of the runner goes to the log
sys.path.insert(0, RIG)
import rig

UNPATCHED = RUN in ("unpatched", "11u")
rig.use(str(SP / ("run" if UNPATCHED else "patched")))
import pandas as pd

A, DAY, NY = "explore1", "2026-12-07", "America/New_York"
AIM = json.loads((HERE / "aim.json").read_text())
NAMES = (HERE / "names.txt").read_text().split()
T = lambda s: pd.Timestamp(f"{DAY} {s}", tz=NY)
BASE = W / "out"
if os.environ.get("SMOKE"):                                     # a few names, only to see that the injection itself works
    NAMES, BASE = os.environ["SMOKE"].split(","), W / "smoke"


class Killed(BaseException):
    """kill -9: nothing in the job gets a chance to run after it."""


def wrap_fetch(r, f):
    g = r.fetch

    def fetch(now):
        out = f(now, g(now))
        r.bars = out                                            # the runner itself holds only what it was sent
        return out
    r.fetch = fetch


def f3(r, **k):                                                 # QQQ never arrives
    wrap_fetch(r, lambda now, o: {s: b for s, b in o.items() if s != "QQQ"})


def f4(r, **k):                                                 # stale data
    a, b, c = (T(x) for x in AIM["4"]["from_to_cut"])
    wrap_fetch(r, lambda now, o: {s: x[x.index < c] for s, x in o.items() if (x.index < c).any()} if a <= now <= b else o)


def f5(r, **k):                                                 # kill switch, entries only, by the file the runner reads
    g = r._kill_check

    def check(now):
        p = Path(os.environ["MCF_HALT_FILE"])
        if now >= T(AIM["5"]["at"]) and not p.exists():
            p.write_text(json.dumps({"accounts": {A: {"mode": "entries", "at": f"{DAY} 11:00", "by": "test"}}}))
        return g(now)
    r._kill_check = check


def f6(r, **k):                                                 # two bars of 50 names never arrive
    H = {s: [T(x) for x in v["bars"]] for v in AIM["6"]["groups"] for s in v["names"]}
    memo = {}

    def cut(now, o):
        out = dict(o)
        for s, x in H.items():
            b = o.get(s)
            if b is None:
                continue
            m = memo.get(s)
            if m is None or m[0] is not b:
                m = memo[s] = (b, b[~b.index.isin(x)])
            out[s] = m[1]
        return out
    wrap_fetch(r, cut)


def f7(r, **k):
    """The runner's REAL fetch, fed by a fake data client that holds the pack bars as this poll could see them."""
    from types import SimpleNamespace as NS
    from mcf.execution.runner import PaperRunner
    g, real, box = r.fetch, r.dc, {}
    r.live = {**r.live, "fetch_batch": AIM["7"]["batch"]}
    first = [s for s in AIM["7"]["first"] if s in r.watchlist]
    r.watchlist = [*first, *[s for s in r.watchlist if s not in first]]
    bad = set(AIM["7"]["polls"])
    stat = r._f7 = {"calls": 0, "raised": [], "other_batch_differences": 0, "fail_names": None}

    class Client:
        def __getattr__(self, n):
            return getattr(real, n)

        def get_stock_bars(self, req):
            if "now" not in box:
                return real.get_stock_bars(req)
            stat["calls"] += 1
            syms = list(req.symbol_or_symbols)
            if AIM["7"]["must_hold"] in syms:
                stat["fail_names"] = syms
                if f"{box['now']:%H:%M:%S}" in bad:
                    stat["raised"].append(f"{box['now']:%H:%M:%S}")
                    raise ConnectionError("read timed out")
            a = pd.Timestamp(req.start).tz_localize("UTC").tz_convert(NY)
            fr = {s: x for s in syms if (b := box["o"].get(s)) is not None and len(x := b[b.index >= a])}
            return NS(df=pd.concat(fr, names=["symbol", "timestamp"]) if fr else pd.DataFrame())

    def fetch(now):
        keep = (dict(r.bars), r.last_fetch, r.health.get("polls", 0))
        o = g(now)
        sec = r.health["last_poll_s"]
        r.bars, r.last_fetch, r.health["polls"] = dict(keep[0]), keep[1], keep[2]
        box.update(now=now, o=o)
        out = PaperRunner.fetch(r, now)
        box.pop("now")
        r.health["last_poll_s"] = sec
        for s, b in o.items():                                  # control: every other batch must equal the replay's bars
            if s not in (stat["fail_names"] or ()):
                stat["other_batch_differences"] += int(not (s in out and out[s].index.equals(b.index)))
        return out
    r.dc = Client()
    r.fetch = fetch


def f8(r, clock, **k):                                          # the job starts late
    clock.now = T(AIM["8"]["first_poll"])


def f11(r, **k):
    s = next(x for x in r.strategies if x.name == AIM["11"]["seat"])
    mod = s.mod

    class M:
        def __getattr__(self, q):
            return getattr(mod, q)

        def mask(self, f):
            if f["tod"].iloc[-1] > 1100:
                raise ValueError("cannot convert float NaN to integer")
            return mod.mask(f)
    s.mod = M()


def f13(r, **k):
    g = r.journal.record_signal

    def rec(run_id, day, ts, symbol, strategy, *a, **q):
        return None if strategy == AIM["13"]["seat"] else g(run_id, day, ts, symbol, strategy, *a, **q)
    r.journal.record_signal = rec


def f14a(r, **k):                                               # every entry point of the recorder raises
    def boom(*a, **q):
        raise RuntimeError("recorder down")
    for n in ("restore", "poll", "looked", "asked", "old_bar", "not_crossed", "passed_on", "batch_failed", "error", "flush"):
        assert hasattr(r.silence, n), n
        setattr(r.silence, n, boom)


def f14b(r, **k):                                               # root ignores chmod, so a place where nobody can write
    r.silence.dir = "/proc/a12_silence"


def edit(**kv):
    def e(cfg):
        cfg["strategies"][AIM[RUN]["seat"]].update(kv)
    return e


CFG = {"1": lambda: edit(module=str(HERE / "mods/bad_import.py")), "2": lambda: edit(**{"class": "index_dip_bounce_v2"}),
       "9": lambda: edit(min_adv=1e13), "10": lambda: edit(module=str(HERE / "mods/nan_stop.py"))}
HOOK = {"3": f3, "4": f4, "5": f5, "6": f6, "7": f7, "8": f8, "11": f11, "11u": f11, "13": f13, "14a": f14a, "14b": f14b}


def restart(r, kw, run0):
    """A second job: a new PaperRunner on the same journal FILE and the same broker."""
    from mcf.execution import runner as R
    from mcf.strategies.setups import build_strategies
    if RUN == "12a":
        run0(until=T("13:05"))
    else:
        step = r.step

        def st(now):
            if now >= T("13:05"):
                raise Killed()
            return step(now)
        r.step = st
        try:
            run0()
        except Killed:
            pass
        saved = sorted((SIL / DAY).glob("*.json.xz"))
        late = [p for p in saved if True]
        print("A12 killed; saves dropped:", [p.name for p in late], "last kept:", [p.name for p in saved if p not in late][-1:])
        for p in late:
            p.unlink()
    cfg = r.cfg
    r2 = R.PaperRunner(cfg, build_strategies(cfg), r.priors, broker=r.broker, data_client=r.dc)
    assert r2.run_id == r.run_id and r2.journal is not r.journal
    r2._sleep, r2._utcnow, r2.silence.dir = r._sleep, r._utcnow, r.silence.dir
    if hasattr(r, "index_priors_client"):
        r2.index_priors_client = r.index_priors_client
    g = r.fetch

    def fetch(now):
        r._now = now                                            # the replay looks recorded quotes up by the first runner's clock
        o = g(now)
        r2.bars, r2.last_fetch = dict(o), r.last_fetch
        r2.health.update(polls=r2.health["polls"] + 1, last_poll_s=r.health["last_poll_s"], symbols_last_bar=r.health["symbols_last_bar"],
                         last_bar=r.health["last_bar"])
        return o
    r2.fetch = fetch
    r2.run()
    return r2


class Frames(dict):
    """The live frame cache without its 4,000-entry sweep-out."""

    def __len__(self):
        return 0

    def clear(self):
        pass


def start(run):
    """Point this process at one run: folders, log, halt file, empty module caches."""
    global RUN, OUT, SIL
    RUN, OUT = run, BASE / run
    SIL = OUT / "silence"
    os.environ["MCF_HALT_FILE"] = str(W / f"halt_{run}.json")   # absent = no flag; also keeps the kill check off the network
    Path(os.environ["MCF_HALT_FILE"]).unlink(missing_ok=True)
    (BASE / "log").mkdir(parents=True, exist_ok=True)
    fd = os.open(BASE / "log" / f"{run}.log", os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
    os.dup2(fd, 1); os.dup2(fd, 2)
    from mcf.strategies import lab_context as LC, setups as S
    if not isinstance(S._LAB_FRAMES, Frames):
        S._LAB_FRAMES = Frames()
    S._LAB_D5[:], S._LAB_BKT[:] = [None, None], [None, []]
    LC._CACHE.clear()
    S.LOAD_FAILURES.clear()


def extra(x, info):
    import signal, threading
    from mcf.execution import silence as Q
    c = Q._Close(x.silence, 0, False, 240.0); from mcf.strategies import lab_context as LC, setups as S
    c.prepare(S, LC); na = {}
    for n, d in c.lab.items():
        un = d["inw"] & ~d["ev"]; na[n] = [int(d["inw"].sum()), int((un & (c.C == Q.CI["not asked"])).sum())]
    info["not_asked"] = na; info["patterns"] = len(x.silence.pats); info["todo"] = len({*c.need, *c.hint})
    flag = str(OUT / "killed_once"); g = Q._Close.name; done = []      # the prototype's own sweep, one helper killed like the kernel does when memory runs out
    def name(self, i):
        if mp_child() and not os.path.exists(flag):
            open(flag, "w").close(); os.kill(os.getpid(), signal.SIGKILL)
        return g(self, i)
    top = os.getpid(); mp_child = lambda: os.getpid() != top
    Q._Close.name = name; c2 = Q._Close(x.silence, 2, False, 20.0)
    class Late(BaseException): pass
    def ring(*_): raise Late()
    signal.signal(signal.SIGALRM, ring); signal.alarm(120)
    try: done.append(len(c2.run()))
    except Late as e:
        import traceback; info["stuck_in"] = traceback.format_exc()[-700:]
    signal.alarm(0)
    info["sweep_with_killed_helper"] = {"budget_s": 20, "waited_s": 120, "finished": bool(done), "helper_was_killed": os.path.exists(flag)}
    Q._Close.name = g


def main():
    start(RUNS[0])
    one()
    for k in RUNS[1:]:
        if (BASE / k / "info.json").exists():
            continue
        pid = os.fork()
        if not pid:
            try:
                start(k)
                one()
            finally:
                sys.stdout.flush()
                os._exit(0)
        os.waitpid(pid, 0)
    os._exit(0)


def one():
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    info = {"run": RUN, "job_error": None, "file": None}

    def hook(r, **k):
        if RUN.startswith("12"):
            from mcf.journal import Journal
            r.cfg["data"]["journal_path"] = str(OUT / "journal.db")
            r.journal = Journal(OUT / "journal.db")
            r.run_id = r.journal.get_or_create_run(*AIM["run_kind"])
        if not UNPATCHED:
            r.silence.dir = str(SIL)
        if RUN in HOOK:
            HOOK[RUN](r=r, **k)
        run0 = r.run

        def run(**kw):
            x = r
            try:
                x = restart(r, kw, run0) if RUN.startswith("12") else (run0(**kw), r)[1]
            except Exception as e:                              # what cli.py would let end the job
                if not RUN.startswith("11"):
                    raise
                info["job_error"] = f"{type(e).__name__}: {e}"
                print("A12 job ended:", info["job_error"])
            if not UNPATCHED:
                info["file"] = x._sil("finish", workers=0)
                extra(x, info)
                info["sweep_s"] = x.silence.sweep_s
        r.run = run
    t = time.time()
    ce = CFG[RUN]() if RUN in CFG else None
    res = rig.run_day(A, DAY, "exact", names=NAMES, hook=hook, out=str(OUT), cfg_edit=ce, siglog=True)
    r = res["runner"]
    if RUN == "7":
        info["f7"] = r._f7
    info.update(seconds=round(time.time() - t, 1), polls=[p[0] for p in res["polls_s"]], signals=len(res["signals"]), trades=len(res["trades"]))
    (OUT / "info.json").write_text(json.dumps(info, default=str))
    print("A12 done", {k: v for k, v in info.items() if k != "polls"}, flush=True)


main()
