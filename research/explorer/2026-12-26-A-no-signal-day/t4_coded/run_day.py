"""usage: run_day.py DAY...  -> scratch t4/hits-<day>.pkl. Two passes: 'minute' = every minute on time with final recorded bars (this decides
MISSED), 'polls' = the polls Live really made, with each name's latest bar as logged (the trace)."""
import sys, time, pickle
from t4_lib import *
def cuts_for(names):
    c = set()
    for n in names:
        if n.startswith(("BEG", "orb20")): c |= set(range(20, 121))
        if "R10F" in n: c |= {90, 91}
        if "R9D" in n: c |= {120, 121}
        if "R9F" in n: c |= {g + i for g in range(60, 241, 15) for i in (0, 1)}
    return c
def check(b, cut):
    """vectorised universe + ranks == the live functions on real contexts"""
    n = b.counts(cut); k, r20, rk = b.ranks(n); cx = [b.ctx(s, n, {}, None) for s in b.syms if n[b.pos()[s]] > 0]; cfg = dict(b.cfg)
    cx = [c for c in cx if universe_ok(c, cfg)]; orv = [c.rvol().iloc[min(4, len(c.bars) - 1)] for c in cx]; cx, orv = in_play_filter(cx, orv, cfg); rank_contexts(cx)
    return {c.symbol: c.rank_rvol20 for c in cx} == rk
for d in sys.argv[1:]:
    t0 = time.time(); rows = []; ok = []
    for a, names in CODED.items():
        names = [n for n in names if account_cfg(a, d)["strategies"][n].get("enabled")]
        if not names: continue
        b = Book(a, d, names); C = cuts_for(names); end = 205 if d == "2026-12-24" else 390
        if a in ("testing", "explore1"): ok += [check(b, 25), check(b, 60)]
        for cut in sorted(c for c in C if c <= end - 4): rows += [("minute", a, d, 570 + cut, *r) for r in b.step(cut)]
        for p in polls(a, d):
            lm = hm(p["lm"]); cut = lm + 1
            if cut not in C or p["stale"]: continue
            last = {s: int(m[:2]) * 60 + int(m[2:]) - 570 for m, L in p["late"].items() for s in L}
            rows += [("polls", a, d, p["t"], *r) for r in b.step(cut, last)]
    x = pd.DataFrame(rows, columns=["pass", "account", "date", "when", "setup", "symbol", "side", "bar", "kind"]); x.to_pickle(OUT / f"hits-{d}.pkl")
    print(d, "rows", len(x), "rank check", ok, round(time.time() - t0), "s", flush=True)
