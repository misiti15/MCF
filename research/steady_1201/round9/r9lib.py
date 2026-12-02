"""STEADY_1201 ROUND 9 shared library: an "in play" universe picked each day from the full Alpaca universe.

Data (Alpaca market-data GET only, SIP feed; one read-only GET /v2/assets for the symbol list; no orders, no secrets
written):
  * symbol list: active + inactive us_equity assets on NASDAQ / NYSE / ARCA / BATS / AMEX (inactive = delisted names,
    kept so T2 is less survivor-biased; OTC dropped; symbols with '.', '/', or warrant / unit / right / preferred names
    dropped).
  * daily bars (split-adjusted) for every symbol: liquidity filter, gap, ATR20, ADV20, prior-day range, sector map.
  * opening 1-minute bars 04:00-10:00 ET for every liquid name of the day: premarket volume, first-15-minute volume.
  * full-session 1-minute bars for the day's in-play pool + SPY / QQQ / IWM / 11 SPDR sectors: indicators, R unit.
  * NBBO quotes at the decision / exit grid (grid time + 2 s, newest quote with timestamp <= that time) for the pool:
    every entry and exit is filled at the real quote (long buys the ask, sells the bid), so gross = mid-to-mid move
    minus the real half-spreads.
Costs: on top of the real spread, the LIVE-L non-spread components (round-6 r6lib.nonspread: 1 bp cushion,
max(1 bp, $0.01) exit, SEC/TAF/CAT, LIVE-L b x w slippage, 1.2 bp borrow on shorts). Secondary 'LR8 + spread' = the
same without the b x w term. R unit w = max(10 bps, 2 x sigma30 x sqrt(H)) (round-6 convention), sigma30 = std of the
last 30 one-minute log returns at the decision, H = planned hold in minutes (to 15:55 for 'close').
Locked block 2024-11-01..2025-02-28 never requested (asserted in every fetch). Educational only - not financial advice."""
import json
import math
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import orjson
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "round6"))
import r6lib as R6  # noqa: E402  (nonspread, bterm, dstats, strict, solid, deflated_sharpe; unchanged)

TZ = "America/New_York"
LOCK = ("2024-11-01", "2025-02-28")
DATA = Path(os.environ.get("R9DATA", "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/r9data"))
SPLITS = {"FIT": [("2024-10-01", "2024-10-31"), ("2025-03-01", "2025-09-30")],
          "CHECK": [("2025-10-01", "2026-11-27")], "T2": [("2023-01-03", "2024-09-30")]}
# daily-bar fetch segments (lookback included; never the locked block)
DSEG = {"FIT": [("2024-06-01", "2024-10-31"), ("2025-03-01", "2025-09-30")],
        "CHECK": [("2025-07-01", "2026-11-27")], "T2": [("2022-09-01", "2024-09-30")]}
HALF = {"2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2025-07-03", "2025-11-28",
        "2025-12-24", "2026-11-27"}
NOGAP = {"2025-03-03"}   # prior session is in the locked block: no gap / prior-day features -> dropped
SEC = 1_000_000_000
MINUTE = 60 * SEC
LAT = 2 * SEC
GRID = list(range(15, 376, 15)) + [385]        # minutes after 09:30: 09:45, 10:00, ..., 15:45, 15:55
ETFS = ["SPY", "QQQ", "IWM", "XLB", "XLC", "XLE", "XLF", "XLI", "XLK", "XLP", "XLRE", "XLU", "XLV", "XLY"]
SECTORS = ETFS[3:]
EXCH = {"NASDAQ", "NYSE", "ARCA", "BATS", "AMEX"}

_H = None
_S = requests.Session()
_S.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=128, max_retries=3))
STATS = {"req": 0, "retry": 0}
_LK = threading.Lock()


def hdr():
    global _H
    if _H is None:
        _H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
    return _H


def assert_open(a, b=None):
    b = b or a
    assert str(b)[:10] < LOCK[0] or str(a)[:10] > LOCK[1], f"locked block {a}..{b}"


def get(url, params):
    for att in range(10):
        try:
            with _LK:
                STATS["req"] += 1
            r = _S.get(url, headers=hdr(), params=params, timeout=60)
            if r.status_code == 429 or r.status_code >= 500:
                with _LK:
                    STATS["retry"] += 1
                time.sleep(1.0 + 2 * att); continue
            r.raise_for_status()
            return orjson.loads(r.content)
        except requests.RequestException:
            with _LK:
                STATS["retry"] += 1
            time.sleep(1.0 + 2 * att)
    raise RuntimeError(f"GET failed {url} {params}")


def iso(ns):
    return pd.Timestamp(int(ns), tz="UTC").strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def open_ns(day):
    return pd.Timestamp(f"{day} 09:30", tz=TZ).tz_convert("UTC").value


def pmap(fn, items, workers=48):
    with ThreadPoolExecutor(workers) as ex:
        return list(ex.map(fn, items))


# ---------------------------------------------------------------------------------------------------- universe
def symbols():
    out = []
    for f in ("assets_active.json", "assets_inactive.json"):
        for a in json.load(open(DATA / f)):
            s, nm = a["symbol"], (a.get("name") or "").lower()
            if a["exchange"] not in EXCH or "." in s or "/" in s or "-" in s or len(s) > 5:
                continue
            if any(w in nm for w in ("warrant", " unit", " right", "preferred", "depositary shares representing",
                                      " notes due", "% notes", "debenture")):
                continue
            out.append(s)
    return sorted(set(out) | set(ETFS))


def sessions(split):
    j = get("https://data.alpaca.markets/v2/stocks/SPY/bars", {"timeframe": "1Day", "start": "2023-01-01",
                                                              "end": "2026-11-28", "feed": "sip", "limit": 10000})
    d = sorted({b["t"][:10] for b in j["bars"]})
    out = []
    for a, b in SPLITS[split]:
        out += [x for x in d if a <= x <= b and x not in HALF and x not in NOGAP and not (LOCK[0] <= x <= LOCK[1])]
    return out


# ------------------------------------------------------------------------------------------------------- daily
def daily(syms, a, b):
    assert_open(a, b)

    def one(chunk):
        rows = []; tok = None
        while True:
            p = {"symbols": ",".join(chunk), "timeframe": "1Day", "start": a, "end": b, "feed": "sip",
                 "limit": 10000, "adjustment": "split"}
            if tok:
                p["page_token"] = tok
            j = get("https://data.alpaca.markets/v2/stocks/bars", p)
            for s, bl in (j.get("bars") or {}).items():
                for x in bl:
                    rows.append((x["t"][:10], s, x["o"], x["h"], x["l"], x["c"], x["v"], x.get("vw", np.nan)))
            tok = j.get("next_page_token")
            if not tok:
                return rows
    chunks = [syms[i:i + 100] for i in range(0, len(syms), 100)]
    R = sum(pmap(one, chunks, 24), [])
    df = pd.DataFrame(R, columns=["date", "sym", "o", "h", "l", "c", "v", "vw"])
    assert not ((df.date >= LOCK[0]) & (df.date <= LOCK[1])).any()
    return df


# ------------------------------------------------------------------------------------------------ minute bars
def minute_bars(day, syms, start="09:30", end="16:00"):
    """-> dict sym -> DataFrame(m (minutes from 09:30, may be negative for premarket), o h l c v)."""
    assert_open(day)
    s = iso(pd.Timestamp(f"{day} {start}", tz=TZ).tz_convert("UTC").value)
    e = iso(pd.Timestamp(f"{day} {end}", tz=TZ).tz_convert("UTC").value - 1)
    o = open_ns(day)

    def one(chunk):
        res = {}; tok = None
        while True:
            p = {"symbols": ",".join(chunk), "timeframe": "1Min", "start": s, "end": e, "feed": "sip",
                 "limit": 10000, "adjustment": "split"}
            if tok:
                p["page_token"] = tok
            j = get("https://data.alpaca.markets/v2/stocks/bars", p)
            for sym, bl in (j.get("bars") or {}).items():
                res.setdefault(sym, []).extend(bl)
            tok = j.get("next_page_token")
            if not tok:
                return res
    out = {}
    for r in pmap(one, [syms[i:i + 100] for i in range(0, len(syms), 100)], 16):
        for sym, bl in r.items():
            t = np.array([b["t"][:19] for b in bl], dtype="datetime64[s]").astype("datetime64[ns]").astype(np.int64)
            out[sym] = pd.DataFrame({"m": (t - o) // MINUTE, "o": [b["o"] for b in bl], "h": [b["h"] for b in bl],
                                     "l": [b["l"] for b in bl], "c": [b["c"] for b in bl],
                                     "v": [b["v"] for b in bl]})
    return out


def to_matrix(bars, syms):
    """regular-session (390) matrices o h l c v for syms (NaN where no bar)."""
    M = {k: np.full((len(syms), 390), np.nan, np.float32) for k in "ohlcv"}
    for r, s in enumerate(syms):
        d = bars.get(s)
        if d is None or not len(d):
            continue
        d = d[(d.m >= 0) & (d.m < 390)]
        m = d.m.to_numpy().astype(int)
        for k in "ohlcv":
            M[k][r, m] = d[k].to_numpy()
    return M


# ------------------------------------------------------------------------------------------------------ quotes
def quote_at(sym, t_ns):
    """prevailing NBBO at t (newest valid quote with timestamp <= t). -> (bid, ask)."""
    for back in (20, 300):
        j = get(f"https://data.alpaca.markets/v2/stocks/{sym}/quotes",
                {"start": iso(t_ns - back * SEC), "end": iso(t_ns), "limit": 30, "feed": "sip", "sort": "desc"})
        for q in j.get("quotes") or []:
            if q["bp"] > 0 and q["ap"] > 0 and q["ap"] > q["bp"] and (q["ap"] - q["bp"]) / q["bp"] < 0.05:
                tq = np.datetime64(q["t"][:26].rstrip("Z"), "ns").astype(np.int64)
                assert tq <= t_ns
                return (q["bp"], q["ap"])
    return (np.nan, np.nan)


def grid_quotes(day, sym):
    assert_open(day)
    o = open_ns(day)
    return [quote_at(sym, o + g * MINUTE + LAT) for g in GRID]


# --------------------------------------------------------------------------------------------------- costs / R
def cost_bps(px, w, side):
    """LIVE-L non-spread cost (bps of price); spread is paid at the real quotes."""
    return R6.nonspread(px, w, side)


def lr8_bps(px, w, side):
    return R6.nonspread(px, w, side) - R6.bterm(px) * w
