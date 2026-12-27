"""A11 T2 tracer, written independently of T1's first look. Which poll (if any) would have evaluated a lab trigger bar? Educational only - not financial advice.
Rule = setups.lab_decision_buckets: a 5-minute bucket is decided only while the name's LATEST 1-minute bar is its first bar at or after the bucket's 4th minute (D).
The name's latest bar at a poll = its minute in the poll's `late` list, else the poll's `lm` (runner.poll_record)."""
import os, sys, json, gzip, glob, functools, warnings; warnings.filterwarnings("ignore"); os.environ["MCF_REPLAY_PACKS"] = "0"
from pathlib import Path; import numpy as np, pandas as pd
S = Path(os.environ.get("A11_S", "/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad")); HERE = Path(__file__).resolve().parent; T = S / "t2"; sys.path[:0] = ["/home/user/MCF", str(HERE)]
SIG = "/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/signals_arena.csv.gz"; K = ["date", "account", "setup"]
hm = lambda s: int(s[:2]) * 60 + int(s[-2:]); sec = lambda s: int(s[:2]) * 3600 + int(s[3:5]) * 60 + int(s[6:8]); fmt = lambda m: f"{m // 60:02d}:{m % 60:02d}"; clk = lambda s: f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}"
@functools.lru_cache(9)
def polls(a, d):
    r = []
    for f in glob.glob(str(S / f"polls/{a}/polls/{d}/*.gz")):
        for l in gzip.open(f, "rt"):
            j = json.loads(l); r.append((sec(j["t"]), hm(j["lm"]), {s: hm(k) for k, v in j["late"].items() for s in v}, {s: int(k) for k, v in j["miss"].items() for s in v}, bool(j["stale"]), j["ms"], j["exp"]))
    return sorted(r, key=lambda x: x[0])
@functools.lru_cache(2)
def minutes(d):
    from mcf.replay import store
    p = S / f"packs_all/full-{d}.parquet"; p = p if p.exists() else S / f"packs_all/1min-{d}.parquet"; x = store.read_pack(p); t = x.ts.dt.tz_convert("America/New_York"); x = x.assign(m=(t.dt.hour * 60 + t.dt.minute).to_numpy(), symbol=x.symbol.astype(object)).sort_values(["symbol", "m"])
    x = x[(x.m >= 570) & (x.m < 960)]; c = x.symbol.to_numpy(); cut = np.flatnonzero(np.r_[True, c[1:] != c[:-1]]); end = np.r_[cut[1:], len(c)]; m = x.m.to_numpy(); px = x.close.to_numpy(float)
    return {c[i]: (m[i:j], px[i:j]) for i, j in zip(cut, end)}
def trace(a, d, sym, cm):
    """cm = bucket close in minutes. Returns dict(ok, cause, D, poll clock, next poll...)."""
    P = polls(a, d); M = minutes(d).get(sym, (np.array([], int), None))[0]; e = M[M >= cm - 1]; o = dict(own_last_minute=bool((M == cm - 1).any()), D=None, poll=None)
    at4 = [p for p in P if p[1] == cm - 1]; o["poll_on_4th"] = bool(at4)
    if not len(e): return dict(o, ok=False, cause="M1 no later bar for this name")
    D = int(e[0]); o["D"] = D; o["poll_on_D"] = any(p[1] == D for p in P); nx = next((p for p in P if p[1] >= D), None); o["next_poll"] = clk(nx[0]) if nx else None; pv = [p for p in P if p[1] < D]; o["prev_poll"] = clk(pv[-1][0]) if pv else None
    for p in P:
        if p[2].get(sym, p[1]) == D:
            if p[4]: return dict(o, ok=False, cause="M4 poll flagged stale (runner.py _step)", poll=p[0])
            return dict(o, ok=True, cause="evaluated", poll=p[0], short=p[3].get(sym, 0), exp=p[6])
    if not P or D < P[0][1]: c = "M2a before the first poll"
    elif not o["poll_on_D"]: c = "M2b thin name: no trade in the bucket's last minute, no poll on the minute of its next bar" if D != cm - 1 else "M2c no poll on the bucket's last minute"
    else: c = "M1 bar late at the poll"
    return dict(o, ok=False, cause=c)
