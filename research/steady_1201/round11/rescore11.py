"""ROUND 11 (cost audit) step 7: re-score the frozen R9D / R9F / R10B / R10F trade tables (round9/10 out/trades_*.csv.gz,
already scored once; no signal, selection or exit is changed) under alternative NON-SPREAD cost models. The spread is
still paid at the real NBBO (entry quote at g + 2 s, exit quote at 15:55:02), exactly as in rounds 9-10.
  LIVE-L   as scored:  fixed (1 bp cushion + max(1 bp, $0.01) exit + SEC/TAF/CAT + 1.2 bp borrow on shorts) + b x w
  P11-pt   fixed + measured paper excess over the touch (entry 10:00-13:30 market + 15:55 market exit, point estimates)
  P11-hi   fixed + upper 95 % CI of that excess + an independent square-root impact allowance per side (mean over
           in-play-like fills, ADV >= $10M, at a $25k order: Y=1 x daily ATR % x sqrt(Q / ADV$)), both sides
  flat+X   fixed + X bps per round trip (sensitivity grid)
The random-entry p95 cannot be re-run (its quote cache was deleted after round 10); it is shifted by the config's own
mean cost change per trade (same names, same exit, similar w) and marked approximate. PROPOSAL ONLY: no model here
replaces LIVE-L until a ledger entry and owner approval exist. Usage: python rescore11.py DATADIR PARAMS_JSON.
Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "round6"))
import r6lib as R6  # noqa: E402

D = Path(sys.argv[1]); P = json.load(open(sys.argv[2]))
DAYS = json.load(open(D / "days.json"))
ROWS = [("round9", "R9D"), ("round9", "R9F"), ("round10", "R10B"), ("round10", "R10F")]


def solid(s):
    b = {"R>0": s.get("r", -1) > 0, "t>=2": (s.get("t") or -9) >= 2.0, "green days>=55%": (s.get("green_days") or 0) >= 0.55,
         "green weeks>=60%": (s.get("green_weeks") or 0) >= 0.60, "Sharpe>=1.5": (s.get("sharpe") or -9) >= 1.5}
    return b, all(b.values())


out = {}
for sp in ("CHECK", "T2"):
    for rnd, name in ROWS:
        T = pd.read_csv(HERE.parent / rnd / "out" / f"trades_{sp}.csv.gz")
        T = T[T.cfg == name].reset_index(drop=True)
        res = json.load(open(HERE.parent / rnd / "out" / f"results_{sp}.json"))["configs"][name]
        bw = R6.bterm(T.px.to_numpy()) * T.w.to_numpy()
        fixed = T.cost.to_numpy() - bw
        for model, extra in (("LIVE-L", bw), ("P11-pt", np.full(len(T), P["pt_rt_bps"])),
                             ("P11-hi", np.full(len(T), P["hi_rt_bps"])),
                             *[(f"flat+{x}", np.full(len(T), float(x))) for x in (0, 5, 10, 20, 40)]):
            c = fixed + extra
            U = T.assign(cost=c, net=T.net + T.cost - c)
            U["R"] = U.net / U.w
            s = R6.dstats(U, DAYS[sp], "R")
            dc = float(((T.cost - c) / T.w).mean())
            p95 = res["rand_entry_p95"] + dc
            bstr, ok = R6.strict(s, p95)
            bs, oks = solid(s)
            out[f"{name}|{sp}|{model}"] = dict(n=s["n"], r=s["r"], t=s["t"], green_days=s["green_days"], green_weeks=s["green_weeks"],
                                               pos_months=s["pos_months"], sharpe=s["sharpe"], best_share=s["best_share"],
                                               r_wo_best=s["r_wo_best"], up=s["up"], down=s["down"], flat=s["flat"],
                                               cost_R=float((c / T.w).mean()), cost_bps=float(c.mean()), d_cost_R=dc,
                                               rand_p95_approx=p95, strict=bstr, strict_pass=ok, solid=bs, solid_pass=oks)
json.dump(out, open(HERE / "out" / "rescore11.json", "w"), indent=1, default=float)
for k, v in out.items():
    print(k, f"n {v['n']} R {v['r']:+.4f} t {v['t']:+.2f} gd {v['green_days']:.3f} gw {v['green_weeks']:.3f} pm {v['pos_months']:.3f} "
          f"sh {v['sharpe']:+.2f} cost {v['cost_R']:.4f}R ({v['cost_bps']:.1f} bps) strict {v['strict_pass']} "
          f"({sum(v['strict'].values())}/7) solid {v['solid_pass']} ({sum(v['solid'].values())}/5)")
