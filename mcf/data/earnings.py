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
import time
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
KEEP_DAYS = 21        # EARNFIX: saved calendars older than this are deleted when a new one is saved
BUDGET_S = 210        # EARNFIX: wall-clock cap on all Nasdaq requests of one blackout() call, then fall back at once
AHEAD_MIN_S = 60      # EARNFIX: the look-ahead runs only with at least this much of the budget left (after the window)
REUSE_DAYS = 2        # EARNFIX: a calendar saved <= this many days ago that reaches far enough ahead skips the look-ahead
NEWS_PAGE_LIMIT = 1000  # EARNFIX: items per 50-symbol news request; alpaca-py pages internally (50 per page)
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


class BudgetSpent(TimeoutError):
    """The earnings fetch's wall-clock budget (BUDGET_S) is used up."""


def _http_get(url: str, tries: int = TRIES, sleep=None, deadline: float | None = None, clock=None):
    """GET with (connect, read) timeouts and retries with linear backoff (EARNFIX). With `deadline` (a `clock()`
    value) no request or backoff runs past it: the timeouts shrink to the time left, then BudgetSpent."""
    import requests

    sleep, clock = sleep or time.sleep, clock or time.monotonic
    for k in range(tries):
        left = None if deadline is None else deadline - clock()
        if left is not None and left <= 1:
            raise BudgetSpent("earnings fetch budget spent")
        read = TIMEOUT[1] if left is None else max(1.0, min(TIMEOUT[1], left))
        try:
            resp = requests.get(url, headers=HEADERS, timeout=(min(TIMEOUT[0], read), read))
            resp.raise_for_status()
            return resp.json()
        except Exception:
            wait = BACKOFF * (k + 1)
            if k == tries - 1 or (deadline is not None and deadline - clock() <= wait + 1):
                raise
            sleep(wait)


def _alpaca_news(symbols: list[str], start: date, end: date, limit: int = NEWS_PAGE_LIMIT) -> dict[str, list[str]]:
    """Earnings/results headlines per symbol in [start, end]. EARNFIX: `limit` is the total per 50-symbol request;
    alpaca-py pages internally (50 items per page) and does not expose next_page_token for news, so no hand loop."""
    from alpaca.data.historical.news import NewsClient
    from alpaca.data.requests import NewsRequest

    cli = NewsClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])
    out: dict[str, list[str]] = {}
    want = set(symbols)
    for i in range(0, len(symbols), 50):
        req = NewsRequest(symbols=",".join(symbols[i:i + 50]), start=pd.Timestamp(start).to_pydatetime(),
                          end=pd.Timestamp(end + timedelta(days=1)).to_pydatetime(), limit=limit)
        for n in (cli.get_news(req).data or {}).get("news", []):
            if NEWS_RX.search(n.headline or ""):
                for s in n.symbols or []:
                    if s in want:
                        out.setdefault(s, []).append(str(n.created_at)[:10])
    return {s: sorted(set(v)) for s, v in out.items()}


def _save_calendar(state_dir: Path, day: date, cal: dict[str, list[str]], covers: date) -> None:
    """Keep the day's full Nasdaq calendar (every symbol, window + HORIZON) for a later outage."""
    d = Path(state_dir) / CAL_DIR
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob("*.json"):   # prune: keep KEEP_DAYS of history
        try:
            if (day - date.fromisoformat(f.stem)).days > KEEP_DAYS:
                f.unlink()
        except ValueError:
            pass
    (d / f"{day}.json").write_text(json.dumps({"day": str(day), "covers": str(covers),
                                               "symbols": {s: sorted(set(v)) for s, v in sorted(cal.items())}}))


def _recent(day: date, state_dir: Path, reach: date) -> dict | None:
    """A calendar saved 1..REUSE_DAYS days before `day` whose `covers` reaches `reach` (the newest one), else None."""
    for f in sorted((Path(state_dir) / CAL_DIR).glob("*.json"), reverse=True):
        try:
            age = (day - date.fromisoformat(f.stem)).days
            if not 0 < age <= REUSE_DAYS:
                continue
            c = json.loads(f.read_text())
        except Exception:
            continue
        if str(c.get("covers", "")) >= str(reach):
            return c
    return None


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


def _keep_calendar(state_dir: Path, day: date, dates: list[date], cal: dict, get, left: float, log) -> None:
    """Save today's calendar with a forward part. The look-ahead (HORIZON weekdays) is fetched only when no calendar
    saved in the last REUSE_DAYS days already reaches HORIZON - 2 weekdays past today's window, and only with at least
    AHEAD_MIN_S of the budget left; otherwise the forward part comes from the newest recent calendar (today's window
    always from today's fetch)."""
    ahead = [x.date() for x in pd.bdate_range(pd.Timestamp(dates[-1]) + pd.offsets.BDay(1), periods=HORIZON)]
    end = dates[-1].isoformat()
    full = {s: list(v) for s, v in cal.items()}
    prev = _recent(day, state_dir, ahead[-3])
    if prev is None and left >= AHEAD_MIN_S:
        try:
            for s, v in _nasdaq(ahead, get).items():
                full.setdefault(s, []).extend(v)
            _save_calendar(state_dir, day, full, ahead[-1])
            return
        except Exception as e:
            log(f"earnings: look-ahead fetch stopped ({e})")
            full = {s: list(v) for s, v in cal.items()}
            prev = _recent(day, state_dir, ahead[0])
    if prev is None:
        _save_calendar(state_dir, day, full, dates[-1])   # window only: too short to stand in later
        return
    for s, v in (prev.get("symbols") or {}).items():
        fwd = [x for x in v if x > end]
        if fwd:
            full.setdefault(s, []).extend(fwd)
    _save_calendar(state_dir, day, full, date.fromisoformat(str(prev["covers"])))


def blackout(day: date, symbols: list[str], n: int, state_dir: str | Path | None = None, get=None, log=print,
             budget_s: float = BUDGET_S, clock=time.monotonic) -> dict:
    """{"symbols": {SYM: [dates]}, "source": ..., "complete": bool} for symbols with earnings within ±n trading days.
    All Nasdaq requests share one wall-clock budget (budget_s); when it is spent the fallback runs at once."""
    cache = Path(state_dir) / "earnings" / f"{day}.json" if state_dir else None
    if cache and cache.exists():
        return json.loads(cache.read_text())
    dates = window(day, n)
    deadline, base = clock() + budget_s, get or _http_get

    def get(url):
        if clock() >= deadline:
            raise BudgetSpent(f"earnings fetch budget ({budget_s:.0f} s) spent")
        return base(url, deadline=deadline, clock=clock) if base is _http_get else base(url)

    want = set(symbols)
    res = {"day": str(day), "days": n, "source": "nasdaq", "complete": True, "symbols": {}}
    try:
        cal = _nasdaq(dates, get)
        if not cal:
            raise RuntimeError("empty calendar")
        res["symbols"] = {s: v for s, v in cal.items() if s in want}
        if state_dir:   # EARNFIX: keep the calendar (+HORIZON weekdays) so a later outage can carry the forward side
            try:
                _keep_calendar(Path(state_dir), day, dates, cal, get, deadline - clock(), log)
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
        if frm:   # a stand-in, never a fresh Nasdaq list: complete stays false, source and age say what it is
            for s, v in carried.items():
                if s in want:
                    res["symbols"][s] = sorted(set(res["symbols"].get(s, [])) | set(v))
            res.update(source=f"nasdaq-carried-{frm}" + ("+news" if res["source"] == "alpaca-news" else ""),
                       complete=False, carried_from=frm, carried_age_days=(day - date.fromisoformat(frm)).days)
    if cache:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(res, indent=1))
    log(f"earnings blackout ±{n} trading days ({res['source']}): {len(res['symbols'])} symbols excluded")
    return res
