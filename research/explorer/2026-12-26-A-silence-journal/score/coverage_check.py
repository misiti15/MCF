"""Is "looked" earned? For every lab seat, count name x 5-minute buckets to decide and really decided from the poll times, the late lists and the pack bars alone (nothing of the prototype
is imported) and compare with the seat lines the prototype wrote. Offline recompute. Educational only - not financial advice."""
import sys, json; from pathlib import Path
S = "/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad"; sys.path.insert(0, S + "/run")
import numpy as np, pandas as pd
from mcf.replay import harness, livecal
from mcf.strategies import setups as SS
from mcf.strategies.base import DayContext
from mcf.backtest import engine as EN
DAYS = [("explore1", "2026-12-04"), ("testingf", "2026-12-03"), ("testinge", "2026-12-09"), ("testing", "2026-12-10"), ("testing2", "2026-12-11"), ("gen", "2026-12-16"), ("testingd", "2026-12-18"), ("livelab", "2026-12-24"), ("explore1", "2026-12-14"), ("testingf", "2026-12-23"), ("testinge", "2026-12-24"), ("testing", "2026-12-08")]
hm = lambda x: x // 100 * 60 + x % 100; out = {}
for a, d in DAYS:
    cfg = harness.account_config(a, d, as_live=True); br = harness.data_branch(a); bars, pri, _ = harness.session_inputs(cfg, d, universe="live", branch=br)
    lab = [s for s in SS.build_strategies(cfg) if isinstance(s, SS.LabStrategy)]
    base = pd.Timestamp(f"{d} 00:00", tz="America/New_York").value; done = {p[0] for p in json.load(open(f"{S}/rig/base/{a}_{d}/polls.json"))}
    P = [(int((ts.value - base) // 60_000_000_000), {s: int(h[:2]) * 60 + int(h[2:]) + 1 for s, h in late.items()}) for ts, _, late in livecal.poll_log(br, d) if str(ts)[11:19] in done]
    tot = {s.name: [0, 0, 0] for s in lab}
    for s, b in bars.items():
        p = pri.get(s)
        if p is None or not len(b): continue
        c = DayContext(symbol=s, date=pd.Timestamp(d).date(), bars=b, prev_close=p.prev_close, prev_high=p.prev_high, prev_low=p.prev_low, atr=p.atr, avg_dollar_volume=p.adv, avg_cum_volume=p.avg_cum, avg_move=p.avg_move, prior5=None, sma20=p.sma20, peers=None, index_priors=None)
        if not EN.universe_ok(c, cfg) or not EN.in_play_filter([c], [c.rvol().iloc[min(4, len(b) - 1)]], cfg)[0]: continue
        use = [q for q in lab if p.adv >= q.min_adv and (q.symbols is None or s in q.symbols) and q.trades_symbol(s)]
        if not use: continue
        m = (b.index.as_unit("ns").asi8 - base) // 60_000_000_000; seen = {int(m[k - 1]) for cut, late in P for k in [np.searchsorted(m, min(cut, late.get(s, 9999)))] if k}
        rows = []                                              # (deciding bar, bucket closes it decides): the bucket's 4th minute, else the first later bar
        for i, x in enumerate(m):
            x = int(x); k = x - x % 5; prev = int(m[i - 1]) if i else None; dec = []
            if prev is not None and prev % 5 != 4 and x >= prev - prev % 5 + 4: dec.append(prev - prev % 5 + 5)
            if x % 5 == 4 and k + 5 not in dec: dec.append(k + 5)
            if dec: rows.append((x, dec))
        gap = (float(b["open"].iloc[0]) / p.prev_close - 1) * 100 if p.prev_close else float("nan")
        for q in use:
            pf = q.prefilter or ""
            if pf.startswith("gap_le:") and not gap <= float(pf.split(":")[1]) or pf.startswith("gap_ge:") and not gap >= float(pf.split(":")[1]): continue
            lo, hi = q.window or (950, 1500); w = [x for x, dec in rows if any(hm(lo) <= e <= hm(hi) for e in dec)]
            t = tot[q.name]; t[0] += 1; t[1] += len(w); t[2] += sum(x in seen for x in w)
    f = {x["seat"]: x for x in json.load(open(f"{S}/score/out/{a}_{d}/lines.json"))[1:-1]}; r = {}
    for n, t in tot.items():
        x = f[n]; r[n] = {"mine": t, "file": [x.get("names"), *(x.get("bars") or [None, None])], "n": x["n"]}
    silent = {n: v for n, v in r.items() if v["n"]}
    out[f"{a} {d}"] = {"lab_seats": len(r), "same_looked": sum(v["mine"][2] == v["file"][2] for v in r.values()), "silent_lab": len(silent), "silent_same_looked": sum(v["mine"][2] == v["file"][2] for v in silent.values()), "silent_same_all": sum(v["mine"] == v["file"] for v in silent.values()),
                       "worst_looked_diff_pct": max([round(100 * abs(v["mine"][2] - v["file"][2]) / max(1, v["mine"][2]), 2) for v in r.values()] + [0]), "differ": {n: v for n, v in r.items() if v["mine"] != v["file"]}}
    print(a, d, {k: v for k, v in out[f"{a} {d}"].items() if k != "differ"}, list(out[f"{a} {d}"]["differ"].items())[:3], flush=True)
    json.dump({"note": __doc__, "days": out}, open(Path(__file__).parent / "coverage_check.json", "w"), indent=0)
