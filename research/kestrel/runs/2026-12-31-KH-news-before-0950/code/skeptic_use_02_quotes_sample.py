# Educational only — not financial advice
"""KH-10 skeptic USE, step 2 (registered U6, done post-hoc by the skeptic as PREREG section 9 allows): a small paced
sample of Alpaca SIP historical quotes (NBBO) at 09:51:00 ET on the 24 HOLDOUT sessions.
Groups per session: every A1 swapped-in and swapped-out name; every headline name inside s9's top 50; every flagged
mover; seeded samples (12 each) of unflagged movers, flagged non-movers, and no-headline names in s9's top 50.
Puller / prevailing() = the KH-05 costs skeptic's code, unchanged (GET only, historical quotes endpoint only,
>= 2.0 s between requests, hard cap, keys from the environment, never printed or written). Window 5 s before
09:51:00 (+1 s), fallback 60 s for names without a quote. Source label: "Alpaca SIP quotes sample" - not Live trades.
Usage: python skeptic_use_02_quotes_sample.py [--cap 700] [--probe]"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np
import pandas as pd

from skeptic_use_common import OUT, REPO_ROOT, RUN, SK, load, topk

_p = os.path.join(REPO_ROOT, "research", "kestrel", "runs", "2026-12-30-KH-afternoon-movers", "code", "skeptic_costs_02_quotes_sample.py")
_src = open(_p).read().split("def plan()")[0].replace("from skeptic_costs_common import OUT, SK, load_block", "")
K5 = {"SK": SK, "__name__": "k5_quotes"}
exec(compile(_src, _p, "exec"), K5)
Puller, prevailing = K5["Puller"], K5["prevailing"]
CACHE = K5["CACHE"]
SEED, N_S, CHUNK, M_ENTRY = 20270101, 12, 20, 21


def plan() -> pd.DataFrame:
    u = load("holdout")
    C = json.load(open(f"{RUN}/frozen/coefs.json"))["fits"]["S1"]["coef"]
    t9 = topk(u, u.s9, 50)
    t1 = topk(u, C["s9"] * u.s9 + C["hl_any"] * u.hl_any.astype(float), 50)
    u["sw_in"], u["sw_out"], u["top9"] = t1 & ~t9, t9 & ~t1, t9
    u = u[u.valid_e]
    rng = np.random.default_rng(SEED)
    pick = []
    for s in sorted(u.session.unique()):
        d = u[u.session == s].sort_values("symbol")
        full = d[d.sw_in | d.sw_out | (d.top9 & d.hl_any) | (d.hl_any & d.y)]
        pick.append(full.assign(seeded=""))
        for nm, sub in (("um", d[~d.hl_any & d.y]), ("fn", d[d.hl_any & ~d.y]), ("tn", d[d.top9 & ~d.hl_any])):
            if len(sub):
                pick.append(sub.iloc[np.sort(rng.choice(len(sub), size=min(N_S, len(sub)), replace=False))].assign(seeded=nm))
    p = pd.concat(pick, ignore_index=True)
    # seeded = which seeded sample(s) drew the row (um unflagged movers, fn flagged non-movers, tn top-50 no headline);
    # added after the pull started: labels only, the draws (same seed, same order) and the name list are unchanged
    lab = p.groupby(["session", "symbol"]).seeded.agg(lambda x: ",".join(sorted(set(v for v in x if v))))
    p = p.drop_duplicates(["session", "symbol"]).drop(columns="seeded").merge(lab.reset_index(), on=["session", "symbol"])
    return p[["session", "symbol", "sw_in", "sw_out", "top9", "hl_any", "hl_res", "y", "s9_rank", "seeded"]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cap", type=int, default=700)
    ap.add_argument("--probe", action="store_true")
    a = ap.parse_args()
    os.makedirs(CACHE, exist_ok=True)
    pl = plan()
    pl.to_parquet(f"{SK}/quotes_plan.parquet")
    P = Puller(a.cap)
    res, t0 = [], time.time()
    order = sorted(pl.session.unique())
    if a.probe:
        order = order[:1]
    for i, s in enumerate(order):
        syms = sorted(pl[pl.session == s].symbol.unique())
        try:
            got = []
            for c in range(0, len(syms), CHUNK):
                q = P.window(s, M_ENTRY, syms[c:c + CHUNK], before=5.0, tag=f"a{c // CHUNK:02d}")
                if len(q):
                    got.append(prevailing(q).assign(win="5s", pages=int(q.pages.iloc[0])))
            pv = pd.concat(got, ignore_index=True) if got else pd.DataFrame(columns=["symbol"])
            miss = [x for x in syms if x not in set(pv.symbol)]
            for c in range(0, len(miss), CHUNK):
                q2 = P.window(s, M_ENTRY, miss[c:c + CHUNK], before=60.0, tag=f"b{c // CHUNK:02d}")
                if len(q2):
                    pv = pd.concat([pv, prevailing(q2).assign(win="60s", pages=int(q2.pages.iloc[0]))], ignore_index=True)
            if len(pv):
                res.append(pv.assign(session=s))
        except RuntimeError as err:
            print("stopped:", err, flush=True)
            break
        print(f"session {i + 1}/{len(order)} names {len(syms)} got {len(pv)} requests {P.n} max/min {P.max_min} elapsed {time.time() - t0:.0f}s", flush=True)
    out = pd.concat(res, ignore_index=True) if res else pd.DataFrame()
    if a.probe:
        print(out[["symbol", "bid", "ask", "spread_c", "spread_bp", "age_s", "n_quotes", "after_T", "win", "pages"]].to_string())
        return
    out.to_parquet(f"{SK}/quotes_prevailing.parquet")
    json.dump({"note": "Educational only \u2014 not financial advice", "sessions_planned": len(order), "name_sessions_planned": int(len(pl)),
               "requests_this_run": P.n, "seconds": round(time.time() - t0), "max_requests_in_any_60s": P.max_min, "rows": int(len(out)),
               "seed": SEED, "instant_ET": "09:51:00", "window": "5 s before (+1 s), fallback 60 s", "endpoint": "GET /v2/stocks/quotes (feed sip)"},
              open(f"{OUT}/02_quotes_pull_log.json", "w"), indent=1)
    print("done: requests", P.n, "max/min", P.max_min, "rows", len(out), "planned", len(pl))


if __name__ == "__main__":
    main()
