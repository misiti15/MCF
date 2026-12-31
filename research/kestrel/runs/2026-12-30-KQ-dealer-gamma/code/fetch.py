"""KQ-05 dealer gamma - step 1: fetch raw data (GET only) into data/raw/.

Educational only - not financial advice.

Fetches, for the study window 2024-03-01..2024-10-31 and 2025-03-03..2026-12-29:
  - the NYSE calendar (two requests, one per window part);
  - SPY daily bars (raw and dividend/split adjusted) - part 1 starts 2024-01-16 so the
    20-session realised vol exists on 2024-03-01; part 2 starts 2025-03-03 (restart);
  - SPY 1-minute SIP bars, raw prices;
  - inactive SPY option contracts expiring on each session (same-day expiry only).

Nothing dated 2024-11-01..2025-02-28 (locked block) is ever requested: every request
range is asserted against it. Keys come from the environment and are never printed.
Resumable: files already in data/raw/ are not fetched again.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

RUN = Path(__file__).resolve().parents[1]
RAW = RUN / "data" / "raw"
ET = ZoneInfo("America/New_York")
LOCK_A, LOCK_B = dt.date(2024, 11, 1), dt.date(2025, 2, 28)
# (calendar start, calendar end, daily-bar start)
PARTS = [
    (dt.date(2024, 3, 1), dt.date(2024, 10, 31), dt.date(2024, 1, 16)),
    (dt.date(2025, 3, 3), dt.date(2026, 12, 29), dt.date(2025, 3, 3)),
]
PAPER = "https://paper-api.alpaca.markets"
DATA = "https://data.alpaca.markets"
MIN_GAP = 0.55  # seconds between requests -> at most ~109 requests per minute

_last = [0.0]
_count = {"calendar": 0, "daily": 0, "minute": 0, "contracts": 0}


def _assert_unlocked(a: dt.date, b: dt.date) -> None:
    assert a <= b, (a, b)
    assert b < LOCK_A or a > LOCK_B, f"range {a}..{b} touches the locked block"


def _no_pull_window() -> None:
    now = dt.datetime.now(ET)
    if now.weekday() < 5 and dt.time(9, 25) <= now.time() <= dt.time(16, 5):
        sys.exit("no data pulls between 09:25 and 16:05 ET")


def get(kind: str, url: str, params: dict) -> dict:
    _no_pull_window()
    hdr = {
        "APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"],
        "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"],
    }
    for attempt in range(6):
        wait = MIN_GAP - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        _count[kind] += 1
        r = requests.get(url, headers=hdr, params=params, timeout=90)
        if r.status_code == 200:
            return r.json()
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(5 * (attempt + 1))
            continue
        sys.exit(f"GET {url.split('/v2/')[-1]} -> HTTP {r.status_code}")
    sys.exit(f"GET {url.split('/v2/')[-1]} failed after retries")


def dump(name: str, obj) -> None:
    tmp = RAW / (name + ".tmp")
    tmp.write_text(json.dumps(obj, separators=(",", ":")))
    tmp.rename(RAW / name)


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)

    # 1. calendar
    cal = []
    for i, (a, b, _) in enumerate(PARTS):
        f = RAW / f"calendar_{i}.json"
        if not f.exists():
            _assert_unlocked(a, b)
            dump(f.name, get("calendar", PAPER + "/v2/calendar", {"start": str(a), "end": str(b)}))
        cal += json.loads(f.read_text())
    sessions = [c["date"] for c in cal]
    for s in sessions:
        d = dt.date.fromisoformat(s)
        assert not (LOCK_A <= d <= LOCK_B)
    print("sessions", len(sessions), sessions[0], sessions[-1])

    # 2. daily bars, raw and adjusted
    for i, (a, b, d0) in enumerate(PARTS):
        for adj in ("raw", "all"):
            f = RAW / f"daily_{adj}_{i}.json"
            if f.exists():
                continue
            _assert_unlocked(d0, b)
            bars, tok = [], None
            while True:
                p = {"timeframe": "1Day", "feed": "sip", "adjustment": adj, "start": str(d0),
                     "end": str(b), "limit": 10000}
                if tok:
                    p["page_token"] = tok
                j = get("daily", DATA + "/v2/stocks/SPY/bars", p)
                bars += j.get("bars") or []
                tok = j.get("next_page_token")
                if not tok:
                    break
            dump(f.name, bars)

    # 3. 1-minute bars, raw prices, whole ET days 04:00-20:00 (filtered to regular hours in build.py)
    for i, (a, b, _) in enumerate(PARTS):
        f = RAW / f"minute_{i}.json"
        if f.exists():
            continue
        _assert_unlocked(a, b)
        start = dt.datetime.combine(a, dt.time(4, 0), ET).isoformat()
        end = dt.datetime.combine(b, dt.time(20, 0), ET).isoformat()
        bars, tok = [], None
        while True:
            p = {"timeframe": "1Min", "feed": "sip", "adjustment": "raw", "start": start, "end": end,
                 "limit": 10000}
            if tok:
                p["page_token"] = tok
            j = get("minute", DATA + "/v2/stocks/SPY/bars", p)
            for x in j.get("bars") or []:
                bars.append([x["t"], x["o"], x["h"], x["l"], x["c"], x["v"]])
            tok = j.get("next_page_token")
            if not tok:
                break
        dump(f.name, bars)
        print("minute part", i, len(bars))

    # 4. option contracts expiring on each session
    (RAW / "contracts").mkdir(exist_ok=True)
    for s in sessions:
        f = RAW / "contracts" / f"{s}.json"
        if f.exists():
            continue
        d = dt.date.fromisoformat(s)
        _assert_unlocked(d, d)
        rows, tok = [], None
        while True:
            p = {"underlying_symbols": "SPY", "status": "inactive", "expiration_date": s, "limit": 10000}
            if tok:
                p["page_token"] = tok
            j = get("contracts", PAPER + "/v2/options/contracts", p)
            for c in j.get("option_contracts") or []:
                # keep only neutral fields; the option's close_price is NOT kept
                rows.append({k: c.get(k) for k in ("symbol", "root_symbol", "underlying_symbol",
                                                   "expiration_date", "type", "style", "strike_price",
                                                   "size", "open_interest", "open_interest_date")})
            tok = j.get("next_page_token")
            if not tok:
                break
        dump("contracts/" + f.name, rows)

    prev = {}
    cf = RAW / "request_counts.json"
    if cf.exists():
        prev = json.loads(cf.read_text())
    tot = {k: prev.get(k, 0) + v for k, v in _count.items()}
    dump(cf.name, tot)
    print("requests this run", _count, "cumulative", tot)


if __name__ == "__main__":
    main()
