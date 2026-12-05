"""SMALLCAP_1205 shared library (data access + universe). Educational only - not financial advice.
Alpaca market-data GET only (SIP), plus one read-only GET /v2/assets (active + inactive) for the symbol list.
No orders, no account calls, keys from env and never written. Locked block 2024-11-01..2025-02-28 is never requested:
every fetch asserts its range is outside it, and every loaded table is filtered / asserted."""
from __future__ import annotations
import json, os, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd, requests

TZ = "America/New_York"
LOCK = ("2024-11-01", "2025-02-28")
SCD = Path(os.environ.get("SCD", "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/scd"))
DSEG = [("2020-09-01", "2024-10-31"), ("2025-03-01", "2026-12-04")]   # daily-bar fetch segments (warm-up included)
WIN = {"T3": ("2021-01-04", "2022-12-30"), "T2": ("2023-01-03", "2024-09-13"),
       "P24": ("2024-09-16", "2024-10-31"), "P25": ("2025-03-01", "2026-12-04")}
EXCH = {"NASDAQ", "NYSE", "AMEX"}
ETF_WORDS = (" etf", " etn", " fund", "ishares", "proshares", "direxion", "spdr", "invesco", "vanguard", "wisdomtree",
             " trust", "index", "leveraged", "2x ", "3x ", " ultra", "bull ", "bear ")
JUNK_WORDS = ("warrant", " unit", " right", "preferred", "depositary shares representing", " notes due", "% notes",
              "debenture", "subordinated", "%")

_S = requests.Session()
_S.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=64, max_retries=3))
STATS = {"req": 0, "retry": 0}
_LK = threading.Lock()


def _hdr():
    return {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}


def locked(d):
    d = str(d)[:10]
    return LOCK[0] <= d <= LOCK[1]


def assert_open(a, b=None):
    b = b or a
    assert str(b)[:10] < LOCK[0] or str(a)[:10] > LOCK[1], f"locked block {a}..{b}"


def get(url, params):
    assert url.startswith("https://data.alpaca.markets/"), url   # market data only
    for att in range(10):
        try:
            with _LK:
                STATS["req"] += 1
            r = _S.get(url, headers=_hdr(), params=params, timeout=90)
            if r.status_code == 429 or r.status_code >= 500:
                with _LK:
                    STATS["retry"] += 1
                time.sleep(1.0 + 2 * att); continue
            r.raise_for_status()
            return r.json()
        except requests.RequestException:
            with _LK:
                STATS["retry"] += 1
            time.sleep(1.0 + 2 * att)
    raise RuntimeError(f"GET failed {url} {params.get('start')}")


def pmap(fn, items, workers=16):
    with ThreadPoolExecutor(workers) as ex:
        return list(ex.map(fn, items))


def symbol_table():
    """candidate common stocks (active + inactive) on NASDAQ/NYSE/AMEX, ETFs / junk / bench names removed."""
    bench = set((SCD / "bench_names.txt").read_text().split())
    rows = []
    for st in ("active", "inactive"):
        for a in json.load(open(SCD / f"assets/assets_{st}.json")):
            s, nm = a["symbol"], " " + (a.get("name") or "").lower() + " "
            why = None
            if a["exchange"] not in EXCH: why = "exchange"
            elif "." in s or "/" in s or "-" in s or "_" in s or len(s) > 5 or not s.isalpha(): why = "symbol"
            elif any(w in nm for w in JUNK_WORDS): why = "junk"
            elif any(w in nm for w in ETF_WORDS): why = "etf"
            elif s in bench: why = "bench"
            rows.append((s, st, a["exchange"], (a.get("name") or ""), bool(a.get("easy_to_borrow")), why))
    return pd.DataFrame(rows, columns=["sym", "status", "exch", "name", "etb_now", "drop"])


def daily(syms, a, b, workers=12):
    assert_open(a, b)

    def one(chunk):
        rows = []; tok = None
        while True:
            p = {"symbols": ",".join(chunk), "timeframe": "1Day", "start": a, "end": b, "feed": "sip",
                 "limit": 10000, "adjustment": "split"}
            if tok: p["page_token"] = tok
            j = get("https://data.alpaca.markets/v2/stocks/bars", p)
            for s, bl in (j.get("bars") or {}).items():
                for x in bl:
                    rows.append((x["t"][:10], s, x["o"], x["h"], x["l"], x["c"], x["v"], x.get("vw", np.nan), x.get("n", 0)))
            tok = j.get("next_page_token")
            if not tok: return rows
    chunks = [syms[i:i + 100] for i in range(0, len(syms), 100)]
    R = sum(pmap(one, chunks, workers), [])
    df = pd.DataFrame(R, columns=["date", "sym", "o", "h", "l", "c", "v", "vw", "n"])
    assert not df.date.map(locked).any()
    return df


def bars5(day, syms, workers=8):
    """5-minute bars 04:00-16:00 ET for syms on one day -> DataFrame(sym, m (minutes from 09:30 to bar start), o,h,l,c,v)."""
    assert_open(day)
    s = pd.Timestamp(f"{day} 04:00", tz=TZ).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    e = pd.Timestamp(f"{day} 15:59", tz=TZ).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    o_ns = pd.Timestamp(f"{day} 09:30", tz=TZ).tz_convert("UTC").value

    def one(chunk):
        rows = []; tok = None
        while True:
            p = {"symbols": ",".join(chunk), "timeframe": "5Min", "start": s, "end": e, "feed": "sip",
                 "limit": 10000, "adjustment": "split"}
            if tok: p["page_token"] = tok
            j = get("https://data.alpaca.markets/v2/stocks/bars", p)
            for sym, bl in (j.get("bars") or {}).items():
                for x in bl:
                    rows.append((sym, x["t"], x["o"], x["h"], x["l"], x["c"], x["v"]))
            tok = j.get("next_page_token")
            if not tok: return rows
    R = sum(pmap(one, [syms[i:i + 60] for i in range(0, len(syms), 60)], workers), [])
    if not R:
        return pd.DataFrame(columns=["sym", "m", "o", "h", "l", "c", "v"])
    df = pd.DataFrame(R, columns=["sym", "t", "o", "h", "l", "c", "v"])
    t = pd.to_datetime(df.t, utc=True)            # Alpaca bar timestamps are UTC (bar start); converted via o_ns
    df["m"] = ((t.astype("int64") - o_ns) // 60_000_000_000).astype(np.int16)
    df = df.drop(columns="t")
    for k in "ohlc": df[k] = df[k].astype(np.float32)
    df["v"] = df["v"].astype(np.float64)
    return df
