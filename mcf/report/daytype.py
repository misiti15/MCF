"""SPY day-type columns (owner 2026-12-22 "Yes do both"). REPORT / DISPLAY ONLY: no ranking, gating, setup, exit, sizing
or trading-config change. The day type is known only after the close, so it is NEVER a live switch (rule 26 guardrail).

Why: the old Primary's 11-16 lineup (RW3 / RW5 gap-down shorts) made money only on down days, before and after its peak
(RW5 -0.24R on up days before, -0.34R after), and nothing on the dashboard showed it.

Day type = SPY return from the 09:50 reference to the close (owner anchor rule 2026-11-14): reference = close of the
09:45-09:50 5-minute bar, close = close of the 15:55-16:00 5-minute bar (SIP, split-adjusted). Buckets: up > +0.3%,
down < -0.3%, flat in between - the same definition as research/bdi/upshort_1222/live_diag.py (live_daytypes.csv
columns spy950c / bucket, research branch claude/charming-mccarthy-i3rhhr).

Per setup: "Up / Flat / Down: avg R (trades)" on the caller's own lots and cost basis (LR8 R after costs, the card's
`r`), plus the plain flag "down-day only": up-day avg R <= -0.10 over >= 10 up-day trades while the down-day avg R > 0.

Cache: docs/live/spy_daytypes.json ({date: {spy950c, bucket}}, closed sessions only); missing sessions are fetched with
the read-only Alpaca market-data GET (mcf.replay.store._fetch_bars, keys from env, never printed). A session without a
15:55 bar (still running, or no data) is left unknown and retried on the next run.
Educational only - not financial advice."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "docs" / "live" / "spy_daytypes.json"
TZ = "America/New_York"
THRESH = 0.3                     # % from the 09:50 reference to the close
REF_BAR, CLOSE_BAR = 945, 1555   # 5-minute bar starts (HHMM): close of 09:45 = 09:50 price; close of 15:55 = the close
BUCKETS = ("up", "flat", "down")
DOWN_ONLY_UP_MAX, DOWN_ONLY_UP_MIN_N = -0.10, 10
NOTE = ("Day type = SPY from the 09:50 reference to the close (up > +0.3%, down < -0.3%, flat between; owner anchor rule "
        "11-14). Known only after the close: display only, never a live switch. 'down-day only' = up-day avg R <= -0.10 "
        "over >= 10 up-day trades while the down-day avg R is > 0.")


def bucket(x) -> str | None:
    """'up' if > +0.3%, 'down' if < -0.3%, else 'flat'; None for a missing value."""
    if x is None or pd.isna(x):
        return None
    return "up" if x > THRESH else "down" if x < -THRESH else "flat"


def from_5m(bars: pd.DataFrame) -> dict[str, dict]:
    """SPY 5-minute bars (column `ts` UTC or a tz-aware index, `close`) -> {date: {spy950c, bucket}} for every session
    that has both the 09:45 and the 15:55 bar."""
    if bars is None or not len(bars):
        return {}
    ts = pd.DatetimeIndex(pd.to_datetime(bars["ts"], utc=True) if "ts" in bars else bars.index)
    ts = ts.tz_localize("UTC") if ts.tz is None else ts
    ts = ts.tz_convert(TZ)
    x = pd.DataFrame({"date": ts.strftime("%Y-%m-%d"), "tod": ts.hour * 100 + ts.minute,
                      "close": pd.Series(bars["close"]).astype(float).to_numpy()})
    ref = x[x.tod == REF_BAR].groupby("date")["close"].last()
    cls = x[x.tod == CLOSE_BAR].groupby("date")["close"].last()
    out = {}
    for d in sorted(set(ref.index) & set(cls.index)):
        v = (cls[d] / ref[d] - 1) * 100
        out[d] = {"spy950c": round(float(v), 3), "bucket": bucket(v)}
    return out


def _read_cache(path: Path) -> dict:
    try:
        return (json.loads(path.read_text()) or {}).get("days") or {}
    except (OSError, ValueError):
        return {}


def _write_cache(days: dict, path: Path) -> None:
    doc = {"note": NOTE + " Source: Alpaca SIP 5-minute SPY bars (read-only GET). Built by mcf/report/daytype.py. "
                          "Educational only — not financial advice.",
           "threshold_pct": THRESH, "days": {d: days[d] for d in sorted(days)}}
    path.write_text(json.dumps(doc, indent=1) + "\n")


def _fetch(dates: list[str]) -> dict[str, dict]:
    from ..replay.store import _fetch_bars

    lo, hi = min(dates), max(dates)
    hi_n = (pd.Timestamp(hi) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    df = _fetch_bars(["SPY"], f"{lo}T13:00:00Z", f"{hi_n}T00:00:00Z", "5Min")
    got = from_5m(df)
    return {d: v for d, v in got.items() if d in set(dates)}


def load(dates, day: str | None = None, fetch: bool = True, path: Path = CACHE, fetcher=None) -> tuple[dict, str | None]:
    """{date: bucket} for `dates` (closed sessions <= `day`), from the cache plus a fetch of the missing ones (cache
    updated). Returns (buckets, error or None); on a failed fetch the cached days are still returned."""
    want = sorted({str(d)[:10] for d in dates if d is not None and (day is None or str(d)[:10] <= day)})
    cache = _read_cache(path)
    miss = [d for d in want if d not in cache]
    err = None
    if miss and fetch:
        try:
            new = (fetcher or _fetch)(miss)
            if new:
                cache.update(new)
                _write_cache(cache, path)
            if len(new) < len(miss):
                err = f"{len(miss) - len(new)} session(s) without SPY 09:50/15:55 bars"
        except Exception as e:  # noqa: BLE001 - display only: show what the cache has
            err = f"SPY 5-minute bars not fetched ({type(e).__name__})"
    elif miss:
        err = f"{len(miss)} session(s) not in the cache"
    return {d: cache[d]["bucket"] for d in want if d in cache and cache[d].get("bucket")}, err


def _avg(r: pd.Series) -> float | None:
    return round(float(r.mean()), 3) if len(r) else None


def down_day_only(cells: dict) -> bool:
    up, dn = cells.get("up") or {}, cells.get("down") or {}
    return bool((up.get("trades") or 0) >= DOWN_ONLY_UP_MIN_N and up.get("avg_r") is not None
                and up["avg_r"] <= DOWN_ONLY_UP_MAX and dn.get("avg_r") is not None and dn["avg_r"] > 0)


def text(cells: dict) -> str:
    f = lambda c: "–" if not c or c.get("avg_r") is None else f"{c['avg_r']:+.2f} ({c['trades']})"
    return " / ".join(f"{b.capitalize()} {f(cells.get(b))}" for b in BUCKETS)


def split(frame: pd.DataFrame, buckets: dict, key: str = "setup", r: str = "r", date: str = "date",
          only=None) -> dict[str, dict]:
    """Per `key` value: {up, flat, down: {avg_r, trades}, unknown (lots on days with no day type), down_day_only, text}.
    `frame` = the caller's lots (its own cost basis); `only` limits the keys computed."""
    if frame is None or not len(frame):
        return {}
    x = frame[[key, date, r]].copy()
    if only is not None:
        x = x[x[key].isin(set(only))]
    x["b"] = x[date].astype(str).str[:10].map(buckets)
    out = {}
    for s, g in x.groupby(key):
        cells = {b: {"avg_r": _avg(g.loc[g["b"] == b, r].astype(float)), "trades": int((g["b"] == b).sum())} for b in BUCKETS}
        cells["unknown"] = int(g["b"].isna().sum())
        cells["down_day_only"] = down_day_only(cells)
        cells["text"] = text(cells)
        out[str(s)] = cells
    return out
