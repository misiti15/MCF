"""Read-only Alpaca OPTIONS market-data helpers + Black-Scholes fallback (options_1201 data scout).

Educational only — not financial advice.  Research only: market-data GET endpoints on
data.alpaca.markets; no trading endpoints, no orders.  Keys come from ALPACA_API_KEY /
ALPACA_SECRET_KEY in the environment and are never written anywhere.
NEVER request dates inside the locked block 2024-11-01..2025-02-28 (use `assert_not_locked`).

Usage (from repo root):  import sys; sys.path.insert(0, "research/options_1201/data"); import optdata as od
"""
from __future__ import annotations

import datetime as dt
import math
import os

import numpy as np
import pandas as pd
import requests

BASE = "https://data.alpaca.markets"
LOCK = (dt.date(2024, 11, 1), dt.date(2025, 2, 28))
HIST_START = dt.date(2024, 1, 18)      # first day Alpaca serves option bars/trades (probed 2026-12-01)
FEE_PER_CONTRACT_SIDE = 0.05           # $ per contract per side: regulatory/clearing fees, conservative (commission-free broker)


def _h():
    return {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}


def _get(path, params):
    r = requests.get(BASE + path, headers=_h(), params=params, timeout=60)
    r.raise_for_status()
    return r.json()


def assert_not_locked(start, end):
    s, e = pd.Timestamp(start).date(), pd.Timestamp(end).date()
    if not (e < LOCK[0] or s > LOCK[1]):
        raise ValueError(f"{s}..{e} overlaps the locked block {LOCK[0]}..{LOCK[1]}")


# ---------- symbols ----------
def occ_symbol(under: str, expiry: dt.date, call: bool, strike: float) -> str:
    """OCC symbol, e.g. occ_symbol('SPY', date(2025,6,20), True, 600) -> 'SPY250620C00600000'."""
    return f"{under}{expiry:%y%m%d}{'C' if call else 'P'}{int(round(strike * 1000)):08d}"


def parse_occ(sym: str) -> dict:
    return dict(under=sym[:-15], expiry=dt.date(2000 + int(sym[-15:-13]), int(sym[-13:-11]), int(sym[-11:-9])),
                call=sym[-9] == "C", strike=int(sym[-8:]) / 1000)


def third_friday(y: int, m: int) -> dt.date:
    d = dt.date(y, m, 15)
    return d + dt.timedelta((4 - d.weekday()) % 7)   # NB: holiday Fridays (e.g. Good Friday) expire Thursday


# ---------- live chain (today only: quotes + greeks + IV) ----------
def chain_snapshot(under, spot, today=None, max_dte=50, band=0.10, feed="opra") -> pd.DataFrame:
    """All contracts within +/-band of spot and 0..max_dte days.  Fields: bid/ask/mid/spread%,
    IV, delta/gamma/theta/vega, today's volume.  Greeks/IV only exist in live snapshots, not history."""
    today = today or dt.date.today()
    rows, tok = [], None
    while True:
        p = dict(feed=feed, limit=1000, expiration_date_gte=str(today),
                 expiration_date_lte=str(today + dt.timedelta(days=max_dte)),
                 strike_price_gte=round(spot * (1 - band), 2), strike_price_lte=round(spot * (1 + band), 2))
        if tok:
            p["page_token"] = tok
        j = _get(f"/v1beta1/options/snapshots/{under}", p)
        for sym, v in j.get("snapshots", {}).items():
            q, g, db = v.get("latestQuote") or {}, v.get("greeks") or {}, v.get("dailyBar") or {}
            o = parse_occ(sym)
            bid, ask = q.get("bp", 0), q.get("ap", 0)
            mid = (bid + ask) / 2 if bid and ask else np.nan
            rows.append(dict(symbol=sym, under=under, type="C" if o["call"] else "P", strike=o["strike"],
                             expiry=o["expiry"], dte=(o["expiry"] - today).days, spot=spot, mny=o["strike"] / spot - 1,
                             bid=bid, ask=ask, mid=mid, spr_pct=(ask - bid) / mid * 100 if mid == mid else np.nan,
                             iv=v.get("impliedVolatility"), delta=g.get("delta"), gamma=g.get("gamma"),
                             theta=g.get("theta"), vega=g.get("vega"),
                             day_vol=db.get("v", 0) if db.get("t", "").startswith(str(today)) else 0,
                             quote_t=q.get("t")))
        tok = j.get("next_page_token")
        if not tok:
            return pd.DataFrame(rows)


# ---------- history (2024-01-18 onward: bars + trades; NO historical quotes/greeks/IV) ----------
def option_bars(symbols, start, end, timeframe="1Day") -> dict[str, pd.DataFrame]:
    """Historical OHLCV/vwap/trade-count bars for up to ~100 OCC symbols per call.  Bars exist only for
    periods with trades (illiquid strikes have gaps).  Symbols that never existed simply return nothing,
    so the strike grid can be probed by asking for several candidate strikes at once."""
    assert_not_locked(start, end)
    out, tok = {}, None
    while True:
        p = dict(symbols=",".join(symbols), timeframe=timeframe, start=str(start), end=str(end), limit=10000)
        if tok:
            p["page_token"] = tok
        j = _get("/v1beta1/options/bars", p)
        for s, v in (j.get("bars") or {}).items():
            out.setdefault(s, []).extend(v)
        tok = j.get("next_page_token")
        if not tok:
            break
    return {s: pd.DataFrame(v).rename(columns=dict(o="open", h="high", l="low", c="close", v="volume", n="trades", vw="vwap"))
            .assign(t=lambda x: pd.to_datetime(x.t)).set_index("t") for s, v in out.items()}


def underlying_daily(symbols, start, end, adjustment="raw") -> pd.DataFrame:
    """SIP daily bars (raw = unadjusted, needed to match option strikes).  Returns long frame."""
    assert_not_locked(start, end)
    rows, tok = [], None
    while True:
        p = dict(symbols=",".join(symbols), timeframe="1Day", start=str(start), end=str(end), feed="sip",
                 adjustment=adjustment, limit=10000)
        if tok:
            p["page_token"] = tok
        j = _get("/v2/stocks/bars", p)
        for s, v in (j.get("bars") or {}).items():
            rows += [dict(symbol=s, date=b["t"][:10], open=b["o"], high=b["h"], low=b["l"], close=b["c"], vwap=b["vw"], volume=b["v"]) for b in v]
        tok = j.get("next_page_token")
        if not tok:
            return pd.DataFrame(rows)


# ---------- Black-Scholes fallback ----------
def _ncdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def bs_price(S, K, T, sigma, call=True, r=0.04, q=0.0):
    """European BS price (fine for 1-30 DTE on non-dividend-dated days; US equity options are American)."""
    if T <= 0 or sigma <= 0:
        return max(0.0, (S - K) if call else (K - S))
    d1 = (math.log(S / K) + (r - q + sigma * sigma / 2) * T) / (sigma * math.sqrt(T))
    d2 = d1 - sigma * math.sqrt(T)
    if call:
        return S * math.exp(-q * T) * _ncdf(d1) - K * math.exp(-r * T) * _ncdf(d2)
    return K * math.exp(-r * T) * _ncdf(-d2) - S * math.exp(-q * T) * _ncdf(-d1)


def bs_delta(S, K, T, sigma, call=True, r=0.04):
    d1 = (math.log(S / K) + (r + sigma * sigma / 2) * T) / (sigma * math.sqrt(T))
    return _ncdf(d1) if call else _ncdf(d1) - 1


def implied_vol(price, S, K, T, call=True, r=0.04, lo=0.01, hi=5.0):
    """Bisection IV from an observed option price (e.g. a daily bar vwap).  NaN if out of bounds."""
    f = lambda s: bs_price(S, K, T, s, call, r) - price
    if T <= 0 or f(lo) > 0 or f(hi) < 0:
        return float("nan")
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) < 0 else (lo, m)
    return (lo + hi) / 2


# ---------- cost model (from the 2026-12-01 15:24 ET snapshot, research/options_1201/data/spreads_20261201.csv) ----------
# Full bid-ask spread as % of mid for near-the-money contracts.  A round trip (buy at ask, sell at bid) pays
# ONE full spread; each side pays half.  Values are the observed medians rounded UP and given a floor.
SPREAD_PCT = {   # name: (3-7 DTE, 8-14 DTE, 15-30 DTE, 31-50 DTE)
    "SPY": (1.5, 1.5, 1.5, 1.0), "QQQ": (1.5, 1.5, 1.5, 1.5), "IWM": (2.5, 2.5, 2.5, 2.0), "NVDA": (2.0, 3.0, 2.5, 2.5),
    "AAPL": (4.0, 6.5, 4.0, 5.0), "MSFT": (5.0, 5.0, 4.0, 3.0), "AMZN": (4.0, 7.0, 4.0, 3.0), "META": (3.0, 10.5, 4.0, 3.0),
    "GOOGL": (5.0, 6.5, 4.5, 3.5), "TSLA": (3.0, 5.0, 3.0, 3.5), "AMD": (3.0, 7.0, 6.0, 4.5), "GLD": (5.5, 4.5, 3.0, 2.0),
    "TLT": (9.0, 6.0, 3.5, 2.5), "XOM": (11.0, 11.5, 8.5, 6.5), "JPM": (16.5, 10.0, 7.5, 9.0), "SMH": (13.0, 11.0, 8.0, 6.5),
    "DIA": (17.5, 16.5, 16.0, 16.0), "XLK": (16.5, 17.0, 12.0, 11.5), "XLE": (22.0, 16.5, 10.5, 9.0),
    "XLF": (27.5, 28.5, 19.5, 13.5), "XLV": (52.0, 45.5, 31.0, 20.5),
}
DEFAULT_SPREAD_PCT = 10.0   # names not measured: assume poor liquidity until a snapshot says otherwise


def spread_pct(under: str, dte: int, stress: float = 1.5) -> float:
    """Full spread % of mid to charge for a near-the-money contract.  stress=1.5 is the default haircut for
    open/close timing, wider OTM strikes and a single-day measurement.  0-2 DTE uses the 3-7 bucket."""
    row = SPREAD_PCT.get(under)
    if row is None:
        return DEFAULT_SPREAD_PCT * stress
    i = 0 if dte <= 7 else 1 if dte <= 14 else 2 if dte <= 30 else 3
    return row[i] * stress


def round_trip_cost(under: str, dte_entry: int, mid_entry: float, mid_exit: float, dte_exit: int | None = None,
                    stress: float = 1.5) -> float:
    """$ cost per share-equivalent of buying at mid+half-spread and selling at mid-half-spread, plus fees."""
    dte_exit = dte_entry if dte_exit is None else dte_exit
    return (mid_entry * spread_pct(under, dte_entry, stress) / 200 + mid_exit * spread_pct(under, dte_exit, stress) / 200
            + 2 * FEE_PER_CONTRACT_SIDE / 100)
