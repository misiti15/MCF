"""KH-03 costs skeptic, step 3: a SMALL sample of Alpaca SIP historical quotes (NBBO) at the entry and exit instants
of holdout events of the three frozen cells. Educational only - not financial advice.

Why: the bar packs carry no quotes, so "cost" in this run is a model. This measures, on a seeded random sample, the
quoted half-spread at the entry instant (start of minute t+2) and at the exit instant (entry + hold), and where the
study's fill prices (the t+2 open print, the exit bar's close print) sit against the quote a market order would hit.

Rules kept: GET only, one request every >= 3.2 s (<= 19 a minute; the keys are shared with live trading), a hard
request cap, no bars pulled (quotes only, two 11-second windows per sampled event), keys read from the environment
and never printed or written, every response cached in scratch so a re-run pulls nothing twice.
Source label for every number made from this file: "Alpaca SIP quotes sample" - not Live trades.
Usage: python 03_quotes_sample.py [--cap 420] [--probe]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import time
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

from common import FROZEN, S, cell_rows, load

URL = "https://data.alpaca.markets/v2/stocks/quotes"
NY, UTC = ZoneInfo("America/New_York"), dt.timezone.utc
CACHE = f"{S}/skeptic_quotes"
SEED = 20261228
N_SAMPLE = {"cell 7": 70, "P0 (cell 2)": 40, "cell 22": 50}     # events; P0 = events NOT also in the cell-7 sample
PACE = 3.2
BEFORE, AFTER = 10.0, 1.0                                        # seconds around the instant


def instant(session: str, minute: int) -> dt.datetime:
    d = dt.date.fromisoformat(session)
    return (dt.datetime(d.year, d.month, d.day, 9, 30, tzinfo=NY) + dt.timedelta(minutes=int(minute))).astimezone(UTC)


class Puller:
    def __init__(self, cap: int):
        self.h = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
        self.cap, self.n, self.last = cap, 0, 0.0

    def get(self, params: dict) -> dict:
        if self.n >= self.cap:
            raise RuntimeError("request cap reached")
        wait = PACE - (time.time() - self.last)
        if wait > 0:
            time.sleep(wait)
        self.last = time.time()
        self.n += 1
        r = requests.get(URL, headers=self.h, params=params, timeout=60)
        if r.status_code == 429:                                   # back off hard, once
            time.sleep(60)
            self.last = time.time()
            self.n += 1
            r = requests.get(URL, headers=self.h, params=params, timeout=60)
        if r.status_code != 200:
            raise RuntimeError(f"HTTP {r.status_code}")            # never print the response headers / request
        return r.json()

    def window(self, session: str, minute: int, symbols: list[str]) -> pd.DataFrame:
        """All quotes of `symbols` in [T - BEFORE, T + AFTER); cached."""
        f = f"{CACHE}/{session}_{minute:03d}_{'-'.join(sorted(symbols))[:60]}.parquet"
        if os.path.exists(f):
            return pd.read_parquet(f)
        T = instant(session, minute)
        assert T >= dt.datetime(2026, 6, 1, tzinfo=UTC)             # holdout dates only; nothing near the locked block
        p = {"symbols": ",".join(sorted(symbols)), "start": (T - dt.timedelta(seconds=BEFORE)).isoformat().replace("+00:00", "Z"),
             "end": (T + dt.timedelta(seconds=AFTER)).isoformat().replace("+00:00", "Z"), "limit": 10000, "feed": "sip",
             "sort": "asc"}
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
            if not tok or pages >= 6:
                break
        d = pd.DataFrame(rows, columns=["symbol", "ts", "bid", "ask", "bid_sz", "ask_sz"])
        d["ts"] = pd.to_datetime(d.ts, utc=True, format="ISO8601")
        d["T"] = pd.Timestamp(T)
        d["pages"] = pages
        d.to_parquet(f + ".tmp")
        os.replace(f + ".tmp", f)
        return d


def prevailing(q: pd.DataFrame) -> pd.DataFrame:
    """Per symbol: the last two-sided, uncrossed quote at or before T (else the first one after T)."""
    out = []
    q = q[(q.bid > 0) & (q.ask > 0) & (q.ask >= q.bid)]
    for sym, g in q.groupby("symbol"):
        T = g["T"].iloc[0]
        b = g[g.ts <= T]
        x = b.iloc[-1] if len(b) else g.iloc[0]
        mid = (x.bid + x.ask) / 2
        w = g[(g.ts > T - pd.Timedelta(seconds=1)) & (g.ts <= T + pd.Timedelta(seconds=1))]
        out.append({"symbol": sym, "bid": x.bid, "ask": x.ask, "bid_sz": x.bid_sz, "ask_sz": x.ask_sz,
                    "age_s": (T - x.ts).total_seconds(), "n_quotes": len(g),
                    "spread_bp": (x.ask - x.bid) / mid * 1e4, "spread_c": (x.ask - x.bid) * 100,
                    "spread_bp_med_window": float(((w.ask - w.bid) / ((w.ask + w.bid) / 2) * 1e4).median()) if len(w) else np.nan})
    return pd.DataFrame(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cap", type=int, default=420)
    ap.add_argument("--probe", action="store_true")
    a = ap.parse_args()
    os.makedirs(CACHE, exist_ok=True)
    rows, shocks = load("holdout"), load("holdout", "shocks")
    rng = np.random.default_rng(SEED)
    plan, used = [], set()
    for key in ("cell 7", "P0 (cell 2)", "cell 22"):               # fixed order: P0's sample excludes cell-7 minutes
        d, sset, h, minf = FROZEN[key]
        r = cell_rows(rows, shocks, d, sset, h, minf)
        r = r[r.m_e == r.t + 2]
        ev = r.groupby("event_id").agg(session=("session", "first"), t=("t", "first"), tier=("tier", "first")).reset_index()
        ev = ev[~ev.apply(lambda x: (x.session, x.t) in used, axis=1)].sort_values("event_id")
        pick = ev.iloc[np.sort(rng.choice(len(ev), size=min(N_SAMPLE[key], len(ev)), replace=False))]
        for e in pick.itertuples():
            used.add((e.session, e.t))
            syms = sorted(r[r.event_id == e.event_id].symbol) + ["ETHA" if d.startswith("ETHA") else "IBIT"]
            plan.append({"cell": key, "event_id": e.event_id, "session": e.session, "t": int(e.t), "h": h, "tier": e.tier,
                         "symbols": syms})
    if a.probe:
        plan = plan[:1]
    P = Puller(a.cap)
    res, t0 = [], time.time()
    for i, e in enumerate(plan):
        try:
            for leg, minute in (("entry", e["t"] + 2), ("exit", e["t"] + 2 + e["h"])):
                if minute > 389:
                    continue
                q = P.window(e["session"], minute, e["symbols"])
                pv = prevailing(q) if len(q) else pd.DataFrame()
                if len(pv):
                    pv = pv.assign(cell=e["cell"], event_id=e["event_id"], session=e["session"], t=e["t"], h=e["h"],
                                   tier=e["tier"], leg=leg, minute=minute, pages=int(q.pages.iloc[0]))
                    res.append(pv)
        except RuntimeError as err:
            print("stopped:", err, flush=True)
            break
        if i % 10 == 0:
            print(f"event {i + 1}/{len(plan)}  requests {P.n}  elapsed {time.time() - t0:.0f}s", flush=True)
    out = pd.concat(res, ignore_index=True) if res else pd.DataFrame()
    out.to_parquet(f"{S}/skeptic_quotes_prevailing.parquet")
    json.dump({"events_planned": len(plan), "requests_this_run": P.n, "seconds": round(time.time() - t0),
               "max_per_minute": round(60 / PACE, 1), "rows": int(len(out))},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "03_quotes_pull_log.json"), "w"), indent=1)
    print("done: events", len(plan), "requests", P.n, "rows", len(out))
    if a.probe and len(out):
        print(out[["symbol", "leg", "bid", "ask", "spread_c", "spread_bp", "age_s", "n_quotes", "pages"]].to_string())


if __name__ == "__main__":
    main()
