"""Earnings blackout (owner rule 2026-10-07): no trades within N trading days of a company's earnings, either side.

Source: the public Nasdaq earnings calendar (api.nasdaq.com, no key), one request per calendar date. If it cannot be
reached, the Alpaca news feed is the fallback: headlines that mention earnings/results in the past N trading days
(the forward side is then unknown, which the status reports). Results are cached per session in
state/earnings/<date>.json so every job of the day uses the same list.

EARNFIX (2027-01-02, GW18: from 2026-12-18 every first Nasdaq request read-timed-out on the runners, so the blackout ran
on the thin news fallback): the Nasdaq GET retries with backoff and a longer read timeout; on a good day the calendar is
also fetched HORIZON weekdays past the window and saved (all symbols) in state/earnings_cal/<date>.json, and on an outage
day the newest such file (<= CARRY_DAYS old) that reaches today's window end stands in for Nasdaq (cut to today's
window, news hits added). The rule (±N trading days, Nasdaq as the source) is unchanged. Educational only — not
financial advice.
"""
from __future__ import annotations

import json
import os
import re
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

NASDAQ = "https://api.nasdaq.com/api/calendar/earnings?date={d}"
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
           "Accept": "application/json, text/plain, */*", "Accept-Language": "en-US,en;q=0.9",
           "Origin": "https://www.nasdaq.com", "Referer": "https://www.nasdaq.com/"}
TIMEOUT = (5, 30)     # EARNFIX: (connect, read) seconds; was a flat 15 s
TRIES = 3             # EARNFIX: 1 try + 2 retries, backoff BACKOFF * k seconds
BACKOFF = 3
HORIZON = 10          # EARNFIX: on a good day also fetch this many weekdays past the window (the carried calendar)
CARRY_DAYS = 14       # EARNFIX: a saved calendar older than this (calendar days) never stands in
CAL_DIR = "earnings_cal"
NEWS_RX = re.compile(r"\b(earnings|quarterly results|Q[1-4] (?:20\d\d )?results|reports? (?:first|second|third|fourth)[- ]quarter)\b", re.I)


def window(day: date, n: int) -> list[date]:
    """Weekdays within n trading days before and after `day` (holidays count as days; slightly conservative)."""
    d = pd.Timestamp(day)
    return [x.date() for x in pd.bdate_range(d - pd.offsets.BDay(n), d + pd.offsets.BDay(n))]


def _nasdaq(dates: list[date], get) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for d in dates:
        r = get(NASDAQ.format(d=d.isoformat()))
        rows = ((r or {}).get("data") or {}).get("rows") or []
        for row in rows:
            sym = (row.get("symbol") or "").strip().upper()
            if sym:
                out.setdefault(sym, []).append(d.isoformat())
    return out


def _http_get(url: str, tries: int = TRIES, sleep=None):
    """GET with (connect, read) timeouts and retries with linear backoff (EARNFIX)."""
    import time

    import requests

    sleep = sleep or time.sleep
    for k in range(tries):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
            resp.raise_for_status()
            return resp.json()
        except Exception:
            if k == tries - 1:
                raise
            sleep(BACKOFF * (k + 1))


def _alpaca_news(symbols: list[str], start: date, end: date, max_pages: int = 20) -> dict[str, list[str]]:
    from alpaca.data.historical.news import NewsClient
    from alpaca.data.requests import NewsRequest

    cli = NewsClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])
    out: dict[str, list[str]] = {}
    want = set(symbols)
    for i in range(0, len(symbols), 50):
        req = NewsRequest(symbols=",".join(symbols[i:i + 50]), start=pd.Timestamp(start).to_pydatetime(),
                          end=pd.Timestamp(end + timedelta(days=1)).to_pydatetime(), limit=50)
        for _ in range(max_pages):   # EARNFIX: page through (limit=50 alone kept only the newest 50 items per batch)
            page = cli.get_news(req)
            for n in (page.data or {}).get("news", []):
                if NEWS_RX.search(n.headline or ""):
                    for s in n.symbols or []:
                        if s in want:
                            out.setdefault(s, []).append(str(n.created_at)[:10])
            token = getattr(page, "next_page_token", None)
            if not token:
                break
            req.page_token = token
    return {s: sorted(set(v)) for s, v in out.items()}


def _save_calendar(state_dir: Path, day: date, cal: dict[str, list[str]], covers: date) -> None:
    """Keep the day's full Nasdaq calendar (every symbol, window + HORIZON) for a later outage."""
    d = Path(state_dir) / CAL_DIR
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{day}.json").write_text(json.dumps({"day": str(day), "covers": str(covers),
                                               "symbols": {s: sorted(set(v)) for s, v in sorted(cal.items())}}))


def _carried(day: date, n: int, state_dir: Path | None) -> tuple[dict[str, list[str]], str | None]:
    """The newest saved calendar (earnings_cal/<d>.json, d < day, <= CARRY_DAYS old) that reaches today's window end,
    cut to today's window: ({SYM: [dates]}, d). ({}, None) when there is none."""
    if not state_dir:
        return {}, None
    w = window(day, n)
    lo, hi = w[0].isoformat(), w[-1].isoformat()
    for f in sorted((Path(state_dir) / CAL_DIR).glob("*.json"), reverse=True):
        d = f.stem
        try:
            dd = date.fromisoformat(d)
            if dd >= day or (day - dd).days > CARRY_DAYS:
                continue
            c = json.loads(f.read_text())
        except Exception:
            continue
        if str(c.get("covers", "")) < hi:
            continue      # does not reach today's window end (forward side unknown): not a stand-in
        return {s: [x for x in v if lo <= x <= hi] for s, v in (c.get("symbols") or {}).items()
                if any(lo <= x <= hi for x in v)}, d
    return {}, None


def blackout(day: date, symbols: list[str], n: int, state_dir: str | Path | None = None, get=None, log=print) -> dict:
    """{"symbols": {SYM: [dates]}, "source": ..., "complete": bool} for symbols with earnings within ±n trading days."""
    cache = Path(state_dir) / "earnings" / f"{day}.json" if state_dir else None
    if cache and cache.exists():
        return json.loads(cache.read_text())
    dates = window(day, n)
    get = get or _http_get
    want = set(symbols)
    res = {"day": str(day), "days": n, "source": "nasdaq", "complete": True, "symbols": {}}
    try:
        cal = _nasdaq(dates, get)
        if not cal:
            raise RuntimeError("empty calendar")
        res["symbols"] = {s: v for s, v in cal.items() if s in want}
        if state_dir:   # EARNFIX: keep the calendar (+HORIZON weekdays) so a later outage can carry the forward side
            try:
                ahead = [x.date() for x in pd.bdate_range(pd.Timestamp(dates[-1]) + pd.offsets.BDay(1), periods=HORIZON)]
                full = {s: list(v) for s, v in cal.items()}
                for s, v in _nasdaq(ahead, get).items():
                    full.setdefault(s, []).extend(v)
                _save_calendar(Path(state_dir), day, full, ahead[-1])
            except Exception as e:   # never affects today's list
                log(f"earnings: forward calendar not saved ({e})")
    except Exception as e:
        carried, frm = _carried(day, n, Path(state_dir) if state_dir else None)
        log(f"::warning::earnings: Nasdaq calendar unavailable ({e}); "
            + (f"using the calendar saved on {frm} + Alpaca news" if frm else "falling back to Alpaca news (past side only)"))
        res.update(source="alpaca-news", complete=False)
        try:
            res["symbols"] = _alpaca_news(sorted(symbols), dates[0], day)
        except Exception as e2:
            log(f"::warning::earnings: news fallback failed too ({e2})" + ("" if frm else "; no blackout applied"))
            res.update(source="none", symbols={})
        if frm:
            for s, v in carried.items():
                if s in want:
                    res["symbols"][s] = sorted(set(res["symbols"].get(s, [])) | set(v))
            res.update(source=f"nasdaq-carried-{frm}" + ("+news" if res["source"] == "alpaca-news" else ""), complete=True)
    if cache:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(res, indent=1))
    log(f"earnings blackout ±{n} trading days ({res['source']}): {len(res['symbols'])} symbols excluded")
    return res
