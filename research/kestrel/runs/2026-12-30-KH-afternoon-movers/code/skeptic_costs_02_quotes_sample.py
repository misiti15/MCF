# Educational only — not financial advice
"""KH-05 costs skeptic, step 2: a SMALL seeded sample of Alpaca SIP historical quotes (NBBO) at the entry instant
(12:01:00 ET) and the time-exit instant (15:55:00 ET = the close of the 15:54 bar) for names in the frozen 12:00
ranker's top 50 and for other eligible names of the same session. The bar packs carry no quotes; the run's
"at the quote" line is KH-04's 11:21 half-spread table extrapolated. This measures it at 12:01 and at the exit.

Puller / prevailing() are copied unchanged from KH-04's skeptic_costs_03_quotes_sample.py.
Rules kept: GET only, historical quotes endpoint only; paced (>= 2.0 s between requests with the market closed =
<= 30 a minute; 3.2 s if the market window were open); hard request cap; two 16-second windows per sampled session;
no bars pulled; keys read from the environment, never printed or written; responses cached in scratch.
Dates: DEV-score / HOLDOUT sessions only (>= 2025-09-09): nothing near the locked block.
Source label: "Alpaca SIP quotes sample" - not Live trades.
The sample is drawn with a fixed seed from FEATURE columns only (session, symbol, frozen rank, m_e) before any quote
is seen. POST-HOC by construction: nothing here can pass anything.
Usage: python skeptic_costs_02_quotes_sample.py [--cap 700] [--probe]"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from skeptic_costs_common import OUT, SK, load_block

URL = "https://data.alpaca.markets/v2/stocks/quotes"
NY, UTC = ZoneInfo("America/New_York"), dt.timezone.utc
CACHE = f"{SK}/quotes"
SEED = 20261231
N_TOP, N_CTRL = 16, 8                # per session: 16 of the ranker's top 50 + 8 other eligible names
N_DEV_SESS = 40                      # all 141 holdout sessions + 40 seeded DEV-score sessions
BEFORE, AFTER = 15.0, 1.0
M_ENTRY, M_EXIT = 151, 385           # 12:01:00 and 15:55:00


def pace() -> float:
    n = dt.datetime.now(NY)
    hm = n.hour * 60 + n.minute
    return 3.2 if (n.weekday() < 5 and 9 * 60 + 25 <= hm <= 16 * 60 + 5) else 2.0


class Puller:
    def __init__(self, cap: int):
        self.h = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
        self.cap, self.n, self.last, self.max_min, self.stamps = cap, 0, 0.0, 0, []

    def get(self, params: dict) -> dict:
        if self.n >= self.cap:
            raise RuntimeError("request cap reached")
        wait = pace() - (time.time() - self.last)
        if wait > 0:
            time.sleep(wait)
        self.last = time.time()
        self.n += 1
        self.stamps.append(self.last)
        self.max_min = max(self.max_min, sum(1 for t in self.stamps if t > self.last - 60))
        req = urllib.request.Request(URL + "?" + urllib.parse.urlencode(params), headers=self.h, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:            # never print headers / the request
            if e.code == 429:
                time.sleep(60)
                self.last = time.time()
                self.n += 1
                with urllib.request.urlopen(req, timeout=60) as r:
                    return json.loads(r.read())
            raise RuntimeError(f"HTTP {e.code}") from None

    def window(self, session: str, minute: int, symbols: list[str], before: float = BEFORE, tag: str = "a") -> pd.DataFrame:
        f = f"{CACHE}/{session}_{minute:03d}_{tag}.parquet"
        if os.path.exists(f):
            return pd.read_parquet(f)
        d = dt.date.fromisoformat(session)
        assert d >= dt.date(2025, 9, 9)
        T = (dt.datetime(d.year, d.month, d.day, 9, 30, tzinfo=NY) + dt.timedelta(minutes=minute)).astimezone(UTC)
        iso = lambda x: x.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
        p = {"symbols": ",".join(sorted(symbols)), "start": iso(T - dt.timedelta(seconds=before)),
             "end": iso(T + dt.timedelta(seconds=AFTER)), "limit": 10000, "feed": "sip", "sort": "asc"}
        rows, tok, pages = [], None, 0
        while True:
            if tok:
                p["page_token"] = tok
            j = self.get(p)
            pages += 1
            for sym, qs in (j.get("quotes") or {}).items():
                for q in qs:
                    rows.append((sym, q["t"], q["bp"], q["ap"], q["bs"], q["as"]))
            tok = j.get("next_page_token")
            if not tok or pages >= 5:
                break
        q = pd.DataFrame(rows, columns=["symbol", "ts", "bid", "ask", "bid_sz", "ask_sz"])
        q["ts"] = pd.to_datetime(q.ts, utc=True, format="ISO8601")
        q["T"] = pd.Timestamp(T)
        q["pages"] = pages
        q.to_parquet(f + ".tmp")
        os.replace(f + ".tmp", f)
        return q


def prevailing(q: pd.DataFrame) -> pd.DataFrame:
    """Per symbol: the last two-sided, uncrossed quote at or before T (else the first one after T, flagged)."""
    out = []
    q = q[(q.bid > 0) & (q.ask > 0) & (q.ask >= q.bid)]
    for sym, g in q.groupby("symbol"):
        T = g["T"].iloc[0]
        b = g[g.ts <= T]
        x = b.iloc[-1] if len(b) else g.iloc[0]
        mid = (x.bid + x.ask) / 2
        sp = (g.ask - g.bid) / ((g.ask + g.bid) / 2) * 1e4
        out.append({"symbol": sym, "bid": x.bid, "ask": x.ask, "bid_sz": x.bid_sz, "ask_sz": x.ask_sz, "mid": mid,
                    "age_s": (T - x.ts).total_seconds(), "n_quotes": len(g), "after_T": not len(b),
                    "spread_bp": (x.ask - x.bid) / mid * 1e4, "spread_c": (x.ask - x.bid) * 100,
                    "spread_bp_med_win": float(sp.median())})
    return pd.DataFrame(out)


def plan() -> pd.DataFrame:
    keep = ["session", "symbol", "split", "tier", "rk_R1200", "top", "m_e"]
    u = pd.concat([load_block(b)[keep] for b in ("dev", "holdout")], ignore_index=True)
    u = u[u.m_e >= 0]
    rng = np.random.default_rng(SEED)
    dev_days = sorted(u[u.split == "dev"].session.unique())
    days = sorted(rng.choice(dev_days, size=N_DEV_SESS, replace=False)) + sorted(u[u.split == "holdout"].session.unique())
    pick = []
    for s in days:
        d = u[u.session == s].sort_values("symbol")
        for name, sub, k in (("top", d[d.top], N_TOP), ("ctrl", d[~d.top], N_CTRL)):
            ix = np.sort(rng.choice(len(sub), size=min(k, len(sub)), replace=False))
            pick.append(sub.iloc[ix].assign(grp=name))
    return pd.concat(pick, ignore_index=True)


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
    order = sorted(pl.session.unique(), key=lambda s: (s < "2026-06-01", s))   # holdout first, DEV after
    if a.probe:
        order = order[:1]
    for i, s in enumerate(order):
        syms = sorted(pl[pl.session == s].symbol.unique())
        try:
            for leg, minute in (("entry", M_ENTRY), ("exit", M_EXIT)):
                q = P.window(s, minute, syms)
                pv = prevailing(q) if len(q) else pd.DataFrame(columns=["symbol"])
                miss = [x for x in syms if x not in set(pv.symbol)]
                if miss:                                           # slow names: a 3-minute look-back, one more request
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
                   "events_planned": int(len(pl)), "requests_this_run": P.n, "seconds": round(time.time() - t0),
                   "max_requests_in_any_60s": P.max_min, "rows": int(len(out)), "seed": SEED,
                   "instants_ET": ["12:01:00", "15:55:00"], "endpoint": "GET /v2/stocks/quotes (feed sip)"},
                  open(f"{OUT}/02_quotes_pull_log.json", "w"), indent=1)
    print("done: sessions", len(order), "requests", P.n, "max/min", P.max_min, "rows", len(out))
    if a.probe and len(out):
        print(out[["symbol", "leg", "bid", "ask", "spread_c", "spread_bp", "age_s", "n_quotes", "after_T"]].to_string())


if __name__ == "__main__":
    main()
