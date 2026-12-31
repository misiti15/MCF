# Educational only — not financial advice
"""KH-06 costs skeptic, step 2: a SMALL seeded sample of Alpaca SIP historical quotes (NBBO) at the short's entry
instant (09:51:00 ET) and its time-exit instant (11:21:00 ET = close of the 11:20 bar), for C1 events (shortable
names in the frozen RDN950 top 50), the list's not-shortable names and other shortable names of the same session.
The run's "at the quote" line is KH-04's 11:21 half-spread table applied at 09:51; this measures it.
Puller / prevailing() are imported unchanged from the KH-05 costs skeptic (GET only, historical quotes endpoint
only, >= 2.0 s between requests with the market closed, hard cap, keys from the environment, never printed).
Dates: DEV-score / HOLDOUT sessions only (>= 2025-09-09): nothing near the locked block.
Source label: "Alpaca SIP quotes sample" - not Live trades. Sample drawn with a fixed seed from FEATURE columns
only (session, symbol, frozen rank, shortable flag, entry minute) before any quote is seen. POST-HOC by construction.
Usage: python skeptic_costs_02_quotes_sample.py [--cap 800] [--probe]"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import time

import numpy as np
import pandas as pd

from skeptic_costs_common import OUT, REPO_ROOT, SK, load_block

_p = os.path.join(REPO_ROOT, "research", "kestrel", "runs", "2026-12-30-KH-afternoon-movers", "code", "skeptic_costs_02_quotes_sample.py")
_src = open(_p).read().split("def plan()")[0].replace("from skeptic_costs_common import OUT, SK, load_block", "")
K5 = {"SK": SK, "__name__": "k5_quotes"}
exec(compile(_src, _p, "exec"), K5)                      # Puller, prevailing, pace: the KH-05 skeptic's code, unchanged
Puller, prevailing = K5["Puller"], K5["prevailing"]
CACHE = f"{SK}/quotes"
assert K5["CACHE"] == CACHE
SEED = 20261231
N_EV, N_NS, N_CTRL = 16, 6, 8
N_DEV_SESS = 40
M_ENTRY, M_EXIT = 21, 111            # 09:51:00 and 11:21:00


def plan() -> pd.DataFrame:
    keep = ["session", "symbol", "split", "tier", "rk_RDN950", "top", "ev", "shortable950", "ts_valid", "m_e"]
    u = pd.concat([load_block(b)[keep] for b in ("dev", "holdout")], ignore_index=True)
    u = u[(u.m_e == 21) & u.ts_valid]
    rng = np.random.default_rng(SEED)
    dev_days = sorted(u[u.split == "dev"].session.unique())
    days = sorted(rng.choice(dev_days, size=N_DEV_SESS, replace=False)) + sorted(u[u.split == "holdout"].session.unique())
    pick = []
    for s in days:
        d = u[u.session == s].sort_values("symbol")
        for name, sub, k in (("ev", d[d.ev], N_EV), ("top_ns", d[d.top & ~d.shortable950], N_NS), ("ctrl", d[~d.top & d.shortable950], N_CTRL)):
            if len(sub):
                ix = np.sort(rng.choice(len(sub), size=min(k, len(sub)), replace=False))
                pick.append(sub.iloc[ix].assign(grp=name))
    return pd.concat(pick, ignore_index=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cap", type=int, default=800)
    ap.add_argument("--probe", action="store_true")
    a = ap.parse_args()
    os.makedirs(CACHE, exist_ok=True)
    pl = plan()
    pl.to_parquet(f"{SK}/quotes_plan.parquet")
    P = Puller(a.cap)
    res, t0 = [], time.time()
    order = sorted(pl.session.unique(), key=lambda s: (s < "2026-06-01", s))
    if a.probe:
        order = order[:1]
    for i, s in enumerate(order):
        syms = sorted(pl[pl.session == s].symbol.unique())
        try:
            for leg, minute in (("entry", M_ENTRY), ("exit", M_EXIT)):
                q = P.window(s, minute, syms)
                pv = prevailing(q) if len(q) else pd.DataFrame(columns=["symbol"])
                miss = [x for x in syms if x not in set(pv.symbol)]
                if miss:
                    q2 = P.window(s, minute, miss, before=180.0, tag="b")
                    if len(q2):
                        pv = pd.concat([pv, prevailing(q2)], ignore_index=True)
                if len(pv):
                    res.append(pv.assign(session=s, leg=leg, minute=minute))
        except RuntimeError as err:
            print("stopped:", err, flush=True)
            break
        if i % 10 == 0:
            print(f"session {i + 1}/{len(order)} requests {P.n} max/min {P.max_min} elapsed {time.time() - t0:.0f}s", flush=True)
    out = pd.concat(res, ignore_index=True) if res else pd.DataFrame()
    if not a.probe:
        out.to_parquet(f"{SK}/quotes_prevailing.parquet")
        json.dump({"note": "Educational only \u2014 not financial advice", "sessions_planned": len(order),
                   "events_planned": int(len(pl)), "by_group": pl.grp.value_counts().to_dict(), "requests_this_run": P.n,
                   "seconds": round(time.time() - t0), "max_requests_in_any_60s": P.max_min, "rows": int(len(out)), "seed": SEED,
                   "instants_ET": ["09:51:00", "11:21:00"], "endpoint": "GET /v2/stocks/quotes (feed sip)"},
                  open(f"{OUT}/02_quotes_pull_log.json", "w"), indent=1)
    print("done: sessions", len(order), "requests", P.n, "max/min", P.max_min, "rows", len(out), "planned", len(pl))
    if a.probe and len(out):
        print(out[["symbol", "leg", "bid", "ask", "spread_c", "spread_bp", "age_s", "n_quotes", "after_T"]].to_string())


if __name__ == "__main__":
    main()
