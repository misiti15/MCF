# Session-replay profile of the live poll (mcf/replay/harness.py, exact=True = live code path, no replay fast path).
# Usage: prof.py <day> <N|asis:<account>> <until HH:MM> <out.json> [--cprofile file] [--variant old|new]
# Educational only - not financial advice. Market data only from local recorded packs; no network trading calls.
import os, sys, json, time, hashlib, resource
WT = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r3/pollcost/wt"
os.environ["MCF_REPLAY_PACKS"] = "0"
os.environ["MCF_REPLAY_STORE"] = WT + "/data/replay"
args = sys.argv[1:]
variant = "old"
if "--variant" in args:
    i = args.index("--variant"); variant = args[i + 1]; del args[i:i + 2]
cprof = None
if "--cprofile" in args:
    i = args.index("--cprofile"); cprof = args[i + 1]; del args[i:i + 2]
day, mode, until, out = args[:4]
sys.path.insert(0, WT)
if variant == "new":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import speedup  # noqa: installs the exact-identity patches
    speedup.install()
import warnings; warnings.filterwarnings('ignore')
import pandas as pd
from mcf.replay import harness as H, store

ACCTS = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]


def pool_cfg(day, n):
    """Base: gen's live config for the day; strategies = first n of a sha256-ordered pool of every enabled setup seated
    that day in any account (blocks and exits taken from the account that ran it)."""
    base = H.account_config("gen", day, as_live=True)
    pool = {}
    for a in ACCTS:
        fz = store.frozen_setups(day, H.data_branch(a))
        if not fz:
            continue
        for k, v in (fz.get("strategies") or {}).items():
            if (v or {}).get("enabled") and k not in pool and (not v.get("module") or (store.ROOT / v["module"]).exists()):
                pool[k] = (v, (fz.get("exits") or {}).get(k))
    order = sorted(pool, key=lambda s: hashlib.sha256(f"pollcost|{s}".encode()).hexdigest())
    pick = order[:n]
    base["strategies"] = {k: {**pool[k][0], "enabled": True} for k in pick}
    ex = dict(base.get("exits") or {})
    for k in pick:
        if pool[k][1] is not None:
            ex[k] = pool[k][1]
    base["exits"] = ex
    base.setdefault("live", {})["setup_order"] = pick
    return base, pick, len(pool)


if mode.startswith("asis:"):
    acct = mode[5:]
    cfg = H.account_config(acct, day, as_live=True)
    pick = [k for k, v in cfg["strategies"].items() if (v or {}).get("enabled")]
    pool_n = None
else:
    acct = "pool"
    cfg, pick, pool_n = pool_cfg(day, int(mode))
bars, priors, notes = H.session_inputs(cfg, day, universe="live", branch=H.data_branch("gen" if acct == "pool" else acct))
polls = []


TM = {}


def timed(mod, name, label):
    f0 = getattr(mod, name)

    def w(*a, **k):
        c0 = time.process_time()
        try:
            return f0(*a, **k)
        finally:
            TM[label] = TM.get(label, 0.0) + time.process_time() - c0
            TM[label + "_n"] = TM.get(label + "_n", 0) + 1
    setattr(mod, name, w)


import mcf.research.heat as _heat, mcf.research.setup_lab as _sl, mcf.strategies.lab_context as _lc
timed(_heat, "heat_frame", "heat")
timed(_sl, "extra_features", "extra")
timed(_lc, "add_context", "addctx")


def hook(r, client, quotes, feed, clock, day):
    for st in r.strategies:
        if hasattr(st, "mod") and hasattr(st.mod, "mask"):
            timed(st.mod, "mask", "mask")
        el0, gen0 = st.eligible, st.generate

        def el(ctx, _f=el0):
            c0 = time.process_time()
            try:
                return _f(ctx)
            finally:
                TM["elig"] = TM.get("elig", 0.0) + time.process_time() - c0

        def gen(ctx, _f=gen0):
            c0 = time.process_time()
            try:
                return _f(ctx)
            finally:
                TM["gen"] = TM.get("gen", 0.0) + time.process_time() - c0
                TM["gen_n"] = TM.get("gen_n", 0) + 1
        st.eligible, st.generate = el, gen
    step0 = r.step
    ctx0 = r._contexts

    def ctxs(*a, **k):
        t0, c0 = time.perf_counter(), time.process_time()
        x = ctx0(*a, **k)
        r._pc_ctx = (time.perf_counter() - t0, time.process_time() - c0, len(x))
        return x
    r._contexts = ctxs

    def step(now):
        r._pc_ctx = (0, 0, 0)
        TM.clear()
        ch0 = resource.getrusage(resource.RUSAGE_CHILDREN)
        t0, c0 = time.perf_counter(), time.process_time()
        step0(now)
        lm = (pd.Timestamp(now).floor("1min") - pd.Timedelta("1min"))
        polls.append({"t": f"{pd.Timestamp(now):%H:%M:%S}", "dec": int(lm.minute % 5 == 4),
                      "wall": time.perf_counter() - t0, "cpu": time.process_time() - c0,
                      "cpu_children": (lambda c1: c1.ru_utime + c1.ru_stime - ch0.ru_utime - ch0.ru_stime)(resource.getrusage(resource.RUSAGE_CHILDREN)),
                      "ctx_wall": r._pc_ctx[0], "ctx_cpu": r._pc_ctx[1], "n_ctx": r._pc_ctx[2], **{k: round(v, 4) for k, v in TM.items()}})
    r.step = step


uts = pd.Timestamp(f"{day} {until}", tz="America/New_York")
t0 = time.time()
if cprof:
    import cProfile
    pr = cProfile.Profile(); pr.enable()
res = H.run_session(cfg, day, bars, priors, exact=True, check=0, until=uts, hook=hook, log=lambda m: None)
if cprof:
    pr.disable(); pr.dump_stats(cprof)
sig = res["signals"]
cols = [c for c in ["strategy", "symbol", "side", "entry_type", "entry_price", "stop", "target", "status", "reason", "bar_index", "ts"] if c in sig.columns]
srt = sig[cols].astype(str).sort_values(cols).to_csv(index=False)
tr = res["trades"]
tsrt = tr.astype(str).sort_values(list(tr.columns)).to_csv(index=False) if len(tr) else ""
info_bt = [str((m or {}).get("bar_time")) if isinstance(m, dict) else "" for m in sig.get("info", [None] * len(sig))] if "info" in sig else []
json.dump({"day": day, "mode": mode, "variant": variant, "until": until, "setups": pick, "pool_n": pool_n,
           "notes": {k: str(v) for k, v in notes.items()}, "n_bars_symbols": len(bars), "n_priors": len(priors),
           "polls": polls, "signals_n": len(sig), "trades_n": len(tr),
           "sig_sha": hashlib.sha256(srt.encode()).hexdigest(), "trades_sha": hashlib.sha256(tsrt.encode()).hexdigest(),
           "sig_cols": cols, "wall_s": round(time.time() - t0, 1),
           "maxrss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024}, open(out, "w"))
open(out + ".sig.csv", "w").write(srt)
open(out + ".trades.csv", "w").write(tsrt)
print(out, len(polls), "polls", len(sig), "signals", round(time.time() - t0, 1), "s")
