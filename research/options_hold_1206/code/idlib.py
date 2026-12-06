"""Intraday options study (options_1201/intraday) - shared library.

Educational only - not financial advice.  Research only: read-only GET on data.alpaca.markets (stock bars, stock
NBBO quotes, option bars).  No trading endpoints, no orders.  Keys come from ALPACA_API_KEY / ALPACA_SECRET_KEY
in the environment and are never written anywhere.  The locked block 2024-11-01..2025-02-28 is never requested
(assert_open is called in every fetch path).
"""
from __future__ import annotations

import datetime as dt
import math
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "options_1201" / "data"))
import optdata as od  # noqa: E402

DATA = Path(os.environ.get("OIDATA", "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/oidata"))
DATA.mkdir(parents=True, exist_ok=True)
TZ = "America/New_York"
LOCK = (pd.Timestamp("2024-11-01"), pd.Timestamp("2025-02-28"))
SPLITS = {"FIT": [("2024-10-01", "2024-10-31"), ("2025-03-04", "2025-09-30")],   # 2025-03-03: prior day locked
          "CHECK": [("2025-10-01", "2026-11-27")],
          "T2": [("2024-01-18", "2024-09-30")]}
# daily look-back segments for ATR/RV/RVOL (never inside the lock)
DSEG = {"FIT": [("2024-08-01", "2024-10-31"), ("2025-03-03", "2025-09-30")],
        "CHECK": [("2025-08-01", "2026-11-27")],
        "T2": [("2023-11-15", "2024-09-30")]}
NAMES = ["SPY", "QQQ", "IWM", "NVDA", "TSLA", "AAPL", "AMZN", "META", "MSFT", "GOOGL", "AMD"]
ETFS = {"SPY", "QQQ", "IWM"}
SECTOR = {"SPY": "SPY", "QQQ": "SPY", "IWM": "SPY", "AAPL": "XLK", "MSFT": "XLK", "NVDA": "XLK", "AMD": "XLK",
          "AMZN": "XLY", "TSLA": "XLY", "META": "XLC", "GOOGL": "XLC"}
USYMS = NAMES + ["XLK", "XLY", "XLC"]
FOMC = {"2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12", "2024-07-31", "2024-09-18", "2025-03-19", "2025-05-07",
        "2025-06-18", "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10", "2026-01-28", "2026-03-18", "2026-04-29",
        "2026-06-17", "2026-07-29", "2026-09-16", "2026-10-28"}
CPI = {"2024-01-11", "2024-02-13", "2024-03-12", "2024-04-10", "2024-05-15", "2024-06-12", "2024-07-11", "2024-08-14",
       "2024-09-11", "2024-10-10", "2025-03-12", "2025-04-10", "2025-05-13", "2025-06-11", "2025-07-15", "2025-08-12",
       "2025-09-11", "2025-10-24", "2025-12-18", "2026-01-13", "2026-02-13", "2026-03-11", "2026-04-10", "2026-05-12",
       "2026-06-10", "2026-07-14", "2026-08-12", "2026-09-11"}   # 2026-10/11 CPI dates not on file: unknown = no event
SEC = 1_000_000_000
MINUTE = 60 * SEC
STATS = {"req": 0, "retry": 0}
_LK = threading.Lock()
_S = requests.Session()


def hdr():
    return {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}


def assert_open(a, b=None):
    a = pd.Timestamp(str(a)[:10]); b = pd.Timestamp(str(b or a)[:10])
    if not (b < LOCK[0] or a > LOCK[1]):
        raise ValueError(f"{a.date()}..{b.date()} overlaps the locked block")


def get(url, params):
    assert url.startswith("https://data.alpaca.markets/")
    for att in range(60):
        try:
            with _LK:
                STATS["req"] += 1
            r = _S.get(url, headers=hdr(), params=params, timeout=60)
            if r.status_code == 429 or r.status_code >= 500:
                with _LK:
                    STATS["retry"] += 1
                time.sleep(min(30, 1.0 + 2 * att)); continue
            r.raise_for_status()
            return r.json()
        except requests.RequestException:
            with _LK:
                STATS["retry"] += 1
            time.sleep(min(30, 1.0 + 2 * att))
    raise RuntimeError(f"GET failed {url}")


def pmap(fn, items, workers=16):
    with ThreadPoolExecutor(workers) as ex:
        return list(ex.map(fn, items))


def iso(ts):
    return pd.Timestamp(ts).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")


def et(day, hm):
    return pd.Timestamp(f"{day} {hm}", tz=TZ)


def in_split(day, split):
    return any(a <= str(day) <= b for a, b in SPLITS[split])


# ------------------------------------------------------------------------------------------------- stock data
def stock_bars(syms, start, end, timeframe="1Min", adjustment="split"):
    """SIP bars [start, end] (ET dates) -> long DataFrame(sym, t(ET), o,h,l,c,v,vw,n)."""
    assert_open(start, end)
    s = iso(et(start, "00:00")); e = iso(et(end, "23:59"))
    rows, tok = [], None
    while True:
        p = dict(symbols=",".join(syms), timeframe=timeframe, start=s, end=e, feed="sip", adjustment=adjustment,
                 limit=10000)
        if tok:
            p["page_token"] = tok
        j = get("https://data.alpaca.markets/v2/stocks/bars", p)
        for sym, bl in (j.get("bars") or {}).items():
            rows += [(sym, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"], b.get("vw", np.nan), b.get("n", 0)) for b in bl]
        tok = j.get("next_page_token")
        if not tok:
            break
    D = pd.DataFrame(rows, columns=["sym", "t", "o", "h", "l", "c", "v", "vw", "n"])
    if len(D):
        D["t"] = pd.to_datetime(D.t, utc=True).dt.tz_convert(TZ)
    return D


def quote_at(sym, t):
    """prevailing NBBO (bid, ask) at ET timestamp t (newest valid quote <= t)."""
    assert_open(str(t)[:10])
    for back in (20, 300):
        j = get(f"https://data.alpaca.markets/v2/stocks/{sym}/quotes",
                {"start": iso(t - pd.Timedelta(seconds=back)), "end": iso(t), "limit": 30, "feed": "sip", "sort": "desc"})
        for q in j.get("quotes") or []:
            if q["bp"] > 0 and q["ap"] > q["bp"] and (q["ap"] - q["bp"]) / q["bp"] < 0.02:
                return (q["bp"], q["ap"])
    return (np.nan, np.nan)


# ------------------------------------------------------------------------------------------------ option data
def option_bars(symbols, day, start="09:30", end="16:00", timeframe="1Min"):
    """1-minute OPRA bars for OCC symbols on one day (ET window) -> long DataFrame(sym, m, o,h,l,c,v,vw,n);
    m = minutes after 09:30 (bar m covers [m, m+1))."""
    assert_open(day)
    out = []
    for i in range(0, len(symbols), 100):
        ch = symbols[i:i + 100]; tok = None
        while True:
            p = dict(symbols=",".join(ch), timeframe=timeframe, start=iso(et(day, start)), end=iso(et(day, end)), limit=10000)
            if tok:
                p["page_token"] = tok
            j = get("https://data.alpaca.markets/v1beta1/options/bars", p)
            for s, bl in (j.get("bars") or {}).items():
                out += [(s, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"], b.get("vw", np.nan), b.get("n", 0)) for b in bl]
            tok = j.get("next_page_token")
            if not tok:
                break
    D = pd.DataFrame(out, columns=["sym", "t", "o", "h", "l", "c", "v", "vw", "n"])
    if len(D):
        t = pd.to_datetime(D.t, utc=True).dt.tz_convert(TZ)
        D["m"] = ((t - et(day, "09:30")).dt.total_seconds() // 60).astype(int)
        D = D.drop(columns="t")
    else:
        D["m"] = []
    return D


def option_daily(symbols, start, end):
    assert_open(start, end)
    out = []
    for i in range(0, len(symbols), 100):
        ch = symbols[i:i + 100]; tok = None
        while True:
            p = dict(symbols=",".join(ch), timeframe="1Day", start=f"{start}T00:00:00Z", end=f"{end}T23:59:00Z", limit=10000)
            if tok:
                p["page_token"] = tok
            j = get("https://data.alpaca.markets/v1beta1/options/bars", p)
            for s, bl in (j.get("bars") or {}).items():
                out += [(s, b["t"][:10], b["c"], b["v"], b.get("n", 0)) for b in bl]
            tok = j.get("next_page_token")
            if not tok:
                break
    return pd.DataFrame(out, columns=["sym", "date", "c", "v", "n"])


occ = od.occ_symbol
parse_occ = od.parse_occ


# ----------------------------------------------------------------------------------------------------- pricing
def bs(S, K, T, sig, call, r=0.04):
    return od.bs_price(S, K, T, sig, call, r)


def bs_delta(S, K, T, sig, call, r=0.04):
    if T <= 0 or sig <= 0:
        return (1.0 if S > K else 0.0) if call else (-1.0 if S < K else 0.0)
    return od.bs_delta(S, K, T, sig, call, r)


def iv(price, S, K, T, call):
    return od.implied_vol(price, S, K, T, call, lo=0.02, hi=6.0)


def t_years(day, m, expiry):
    """calendar time (years) from minute m after 09:30 on day to 16:00 ET on expiry; floor 10 minutes."""
    t0 = et(day, "09:30") + pd.Timedelta(minutes=int(m))
    t1 = et(expiry, "16:00")
    return max((t1 - t0).total_seconds(), 600) / (365.0 * 86400)


# --------------------------------------------------------------------------------------------------- costs
SPREAD = {}          # (name, dte bucket, delta bucket) -> full spread % of mid (median of the live snapshots)
FEE = 0.05 / 100     # $ per share-equivalent per side ($0.05 per contract)


def load_spreads(path=HERE / "spreads_intraday.csv"):
    if path.exists():
        S = pd.read_csv(path, comment="#", dtype={"dte_b": str})
        for r in S.itertuples(index=False):
            SPREAD[(r.under, str(r.dte_b), f"{float(r.delta_b):.1f}")] = float(r.spr_pct)
    return SPREAD


def half_spread(name, dte_b, delta_b, stress=1.5, open_mult=1.0):
    return SPREAD[(name, dte_b, delta_b)] * stress * open_mult / 200.0


def dte_bucket(d):
    return "0" if d == 0 else "1-2" if d <= 2 else "3-7" if d <= 7 else "8-14" if d <= 14 else None


# --------------------------------------------------------------------------------------------------- stats
def clustered_t(x, cl):
    """mean and t of x with standard errors clustered by cl (e.g. date)."""
    x = np.asarray(x, float); cl = np.asarray(cl)
    n = len(x)
    if n < 3:
        return (np.nan, np.nan)
    m = x.mean()
    g = pd.Series(x - m).groupby(cl).sum().to_numpy()
    G = len(g)
    if G < 3:
        return (m, np.nan)
    se = math.sqrt((g ** 2).sum() * G / (G - 1)) / n
    return (m, m / se if se > 0 else np.nan)


def gap_t(xs, cs, xr, cr):
    """difference in means (signal - random) with cluster-robust SE (clusters = dates, both groups pooled)."""
    xs = np.asarray(xs, float); xr = np.asarray(xr, float)
    if len(xs) < 3 or len(xr) < 3:
        return (np.nan, np.nan)
    ms, mr = xs.mean(), xr.mean()
    # influence functions of each mean, summed by cluster over both groups
    inf = pd.concat([pd.Series((xs - ms) / len(xs), index=np.asarray(cs)),
                     pd.Series(-(xr - mr) / len(xr), index=np.asarray(cr))])
    g = inf.groupby(level=0).sum().to_numpy(); G = len(g)
    se = math.sqrt((g ** 2).sum() * G / (G - 1))
    return (ms - mr, (ms - mr) / se if se > 0 else np.nan)


def bs_vec(S, K, T, sig, call, r=0.04):
    from scipy.special import ndtr
    S, K, T, sig = (np.asarray(x, float) for x in (S, K, T, sig))
    call = np.asarray(call, bool)
    sq = sig * np.sqrt(T)
    d1 = (np.log(S / K) + (r + sig * sig / 2) * T) / sq
    d2 = d1 - sq
    c = S * ndtr(d1) - K * np.exp(-r * T) * ndtr(d2)
    p = K * np.exp(-r * T) * ndtr(-d2) - S * ndtr(-d1)
    return np.where(call, c, p)


def iv_vec(price, S, K, T, call, lo=0.02, hi=6.0, it=60):
    """vectorised bisection implied vol; NaN where the price is outside [BS(lo), BS(hi)]."""
    price = np.asarray(price, float)
    a = np.full(price.shape, lo); b = np.full(price.shape, hi)
    ok = (bs_vec(S, K, T, a, call) <= price) & (bs_vec(S, K, T, b, call) >= price)
    for _ in range(it):
        m = (a + b) / 2
        f = bs_vec(S, K, T, m, call) < price
        a = np.where(f, m, a); b = np.where(f, b, m)
    return np.where(ok, (a + b) / 2, np.nan)
