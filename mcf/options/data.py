"""Read-only Alpaca MARKET DATA for the options watch (ported from research/options_1201/data/optdata.py).

Every call is an HTTPS GET on data.alpaca.markets to one of ALLOWED_PATHS; anything else raises before a request is
made. There is no trading host, no order, position or account endpoint here. Keys come from ALPACA_API_KEY /
ALPACA_SECRET_KEY and are only ever sent as request headers (never printed or written).
Educational only - not financial advice."""

from __future__ import annotations

import datetime as dt
import json
import os
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

BASE = "https://data.alpaca.markets"
ALLOWED_PATHS = ("/v2/stocks/bars", "/v2/stocks/snapshots", "/v1beta1/options/snapshots/", "/v1beta1/options/bars")
NY = "America/New_York"


def _check(path: str) -> None:
    if not path.startswith(ALLOWED_PATHS) or ".." in path:
        raise ValueError(f"options watch: {path!r} is not an allowed market-data GET")


def http_get(path: str, params: dict) -> dict:
    """The only network call of the options watch: GET BASE + path (allow-listed) with the data keys as headers."""
    _check(path)
    url = BASE + path + "?" + urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
    req = urllib.request.Request(url, method="GET", headers={"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"],
                                                             "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read() or b"{}")


def _paged(path: str, params: dict, key: str, getter=None) -> dict:
    get = getter or http_get
    out: dict = {}
    tok = None
    for _ in range(200):
        p = dict(params, page_token=tok) if tok else dict(params)
        j = get(path, p) or {}
        for s, v in (j.get(key) or {}).items():
            if isinstance(v, list):
                out.setdefault(s, []).extend(v)
            else:
                out[s] = v
        tok = j.get("next_page_token")
        if not tok:
            break
    return out


def _bars_frame(rows: list) -> pd.DataFrame:
    df = pd.DataFrame(rows).rename(columns=dict(o="open", h="high", l="low", c="close", v="volume", n="trades",
                                                vw="vwap"))
    df.index = pd.DatetimeIndex(pd.to_datetime(df.pop("t"), utc=True)).tz_convert(NY)
    return df.sort_index()


# ---------- symbols ----------
def occ_symbol(under: str, expiry: dt.date, call: bool, strike: float) -> str:
    """OCC symbol, e.g. occ_symbol('SPY', date(2025, 6, 20), True, 600) -> 'SPY250620C00600000'."""
    return f"{under}{expiry:%y%m%d}{'C' if call else 'P'}{int(round(strike * 1000)):08d}"


def parse_occ(sym: str) -> dict:
    return dict(under=sym[:-15], expiry=dt.date(2000 + int(sym[-15:-13]), int(sym[-13:-11]), int(sym[-11:-9])),
                call=sym[-9] == "C", strike=int(sym[-8:]) / 1000)


# ---------- stocks ----------
def stock_bars(symbols, start, end, timeframe: str = "1Min", feed: str = "sip", adjustment: str = "raw",
               getter=None) -> dict[str, pd.DataFrame]:
    """Bars per symbol (ET-indexed, bar start time). start / end: ISO strings or datetimes (tz-aware)."""
    syms = sorted(set(symbols))
    out: dict[str, pd.DataFrame] = {}
    for i in range(0, len(syms), 100):
        raw = _paged("/v2/stocks/bars", dict(symbols=",".join(syms[i:i + 100]), timeframe=timeframe,
                                             start=pd.Timestamp(start).isoformat(), end=pd.Timestamp(end).isoformat(),
                                             feed=feed, adjustment=adjustment, limit=10000), "bars", getter)
        out.update({s: _bars_frame(v) for s, v in raw.items() if v})
    return out


def stock_snapshots(symbols, feed: str = "sip", getter=None) -> pd.DataFrame:
    """Latest trade / daily bar / previous daily bar per symbol (for the in-play scan)."""
    get = getter or http_get
    rows = []
    syms = sorted(set(symbols))
    for i in range(0, len(syms), 100):
        j = get("/v2/stocks/snapshots", dict(symbols=",".join(syms[i:i + 100]), feed=feed)) or {}
        j = j.get("snapshots", j)
        for s, v in j.items():
            d, p, t = (v or {}).get("dailyBar") or {}, (v or {}).get("prevDailyBar") or {}, (v or {}).get("latestTrade") or {}
            if not (d and p and t):
                continue
            rows.append(dict(symbol=s, last=t.get("p"), open=d.get("o"), volume_today=d.get("v"),
                             prev_close=p.get("c"), prev_volume=p.get("v")))
    return pd.DataFrame(rows, columns=["symbol", "last", "open", "volume_today", "prev_close", "prev_volume"])


# ---------- options ----------
def chain_snapshot(under: str, spot: float, today: dt.date, max_dte: int = 14, band: float = 0.08,
                   opt_type: str | None = None, feed: str = "opra", min_dte: int = 0, getter=None) -> pd.DataFrame:
    """Contracts within +/-band of spot and min_dte..max_dte days: bid/ask/mid/spread %, IV, greeks, today's and the
    previous session's volume (the market-data snapshot carries no open interest)."""
    p = dict(feed=feed, limit=1000, type=opt_type, expiration_date_gte=str(today + dt.timedelta(days=min_dte)),
             expiration_date_lte=str(today + dt.timedelta(days=max_dte)),
             strike_price_gte=round(spot * (1 - band), 2), strike_price_lte=round(spot * (1 + band), 2))
    snaps = _paged(f"/v1beta1/options/snapshots/{under}", p, "snapshots", getter)
    rows = []
    for sym, v in snaps.items():
        q, g, db, pb = (v.get("latestQuote") or {}, v.get("greeks") or {}, v.get("dailyBar") or {},
                        v.get("prevDailyBar") or {})
        o = parse_occ(sym)
        bid, ask = float(q.get("bp") or 0), float(q.get("ap") or 0)
        mid = (bid + ask) / 2 if bid > 0 and ask > 0 else np.nan
        bar_day = str(pd.Timestamp(db["t"]).tz_convert(NY).date()) if db.get("t") else ""
        rows.append(dict(symbol=sym, under=under, type="C" if o["call"] else "P", strike=o["strike"],
                         expiry=o["expiry"], dte=(o["expiry"] - today).days, spot=spot, bid=bid, ask=ask, mid=mid,
                         spr_pct=(ask - bid) / mid * 100 if mid == mid else np.nan,
                         iv=v.get("impliedVolatility"), delta=g.get("delta"), gamma=g.get("gamma"),
                         theta=g.get("theta"), vega=g.get("vega"),
                         day_vol=float(db.get("v") or 0) if bar_day == str(today) else 0.0,
                         prev_vol=float(pb.get("v") or 0), quote_t=q.get("t")))
    return pd.DataFrame(rows)


def option_bars(symbols, start, end, timeframe: str = "1Min", getter=None) -> dict[str, pd.DataFrame]:
    """Option OHLCV bars from real trades (minutes without a trade have no bar)."""
    raw = _paged("/v1beta1/options/bars", dict(symbols=",".join(sorted(set(symbols))), timeframe=timeframe,
                                               start=pd.Timestamp(start).isoformat(), end=pd.Timestamp(end).isoformat(),
                                               limit=10000), "bars", getter)
    return {s: _bars_frame(v) for s, v in raw.items() if v}
