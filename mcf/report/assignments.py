"""Setup assignments for the dashboard (owner 2026-10-20): which account(s) each setup is live in RIGHT NOW, straight
from the configs, with the time of the last promotion / demotion / move. The leaderboard uses this instead of the
`live` flags of last night's scorecards, so a move shows at once.

    python -m mcf.report.assignments            # rewrite docs/live/assignments.json (keeps earlier 'since' times)
    python -m mcf.report.assignments --at "2026-10-22 16:00"   # stamp the change at the time it takes effect (ET),
                                                 # e.g. a move prepared in market hours and merged after the close

tests/test_assignments.py fails when docs/live/assignments.json does not match the configs, so every config change
that moves a setup must regenerate it in the same commit. Educational only - not financial advice.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "live" / "assignments.json"
# Display names (owner 2026-11-11 rename; keys unchanged): testing = On Deck (promotion candidates),
# testing2 / explore1 / livelab = Testing A / B / C, testingd / testinge / testingf = Testing D / E / F (the testing areas).
ACCOUNTS = {"primary": "Testing H", "testing": "Testing G", "testing2": "Testing A", "gen": "Setup Generator"}
if (ROOT / "config" / "account_graveyard.yaml").exists():      # the Graveyard account, once it exists
    ACCOUNTS["graveyard"] = "Graveyard"
# Testing C (livelab) + Testing B (explore1) (owner 2026-11-03; renamed 2026-11-11), once their overlays exist
# Testing D / E / F (owner 2026-11-11; testingd / testinge / testingf), once their overlays exist
for _k, _v in (("livelab", "Testing C"), ("explore1", "Testing B"), ("testingd", "Testing D"), ("testinge", "Testing E"),
               ("testingf", "Testing F")):
    if (ROOT / "config" / f"account_{_k}.yaml").exists():
        ACCOUNTS[_k] = _v
# Split copies (owner 2026-10-20, "Goals for copies"): the only accounts where one setup may run twice, each copy on
# its own half of the tickers (ticker_split). Never Primary, Graveyard or the Setup Generator.
SPLIT_ACCOUNTS = ("testing", "testing2")
# Low-rep homes (owner 2026-11-04): setups with little or no live history rotate through these for reps. Their setups
# show on the leaderboard with the account tag, EXCEPT one that came from the Graveyard ("no_leaderboard": true).
LOWREP_ACCOUNTS = ("explore1", "livelab")


def no_leaderboard(entry: dict) -> bool:
    """Owner 2026-11-04: a setup live only in Testing B / Testing C (explore1 / livelab) that came from the Graveyard stays off the leaderboard.
    A Graveyard GUEST (GY-BENCH, entry "guest") coming home is not Graveyard-origin: it stays on the leaderboard."""
    here, came = entry.get("accounts") or [], entry.get("from") or []
    if (entry.get("guest") or {}).get("account") == "graveyard":
        return False
    return bool(here) and set(here) <= set(LOWREP_ACCOUNTS) and "graveyard" in came


def next_session(now: datetime | None = None) -> str:
    """The session a change stamped `now` (ET) applies to: today before 16:00 on a trading day, else the next trading
    day (weekends and NYSE holidays skipped: mcf.execution.market_calendar.HOLIDAYS, inspector 11-27 - a move stamped
    on Wed 2026-11-25 evening was dated Thanksgiving 2026-11-26)."""
    now = now or datetime.now(ZoneInfo("America/New_York"))
    d = now.date()
    if not _is_session(d) or (now.hour, now.minute) >= (16, 0):
        d = _wd(d, 1)
    return d.isoformat()


def _strategies(asof: str | None = None) -> dict[str, dict]:
    """account -> its merged `strategies` block, exactly as the live runner loads it (default.yaml + account overlay),
    with the date-scoped rotation (mcf/rotation.py: benched / guest windows) resolved for session `asof`."""
    from ..config import load_config

    old = os.environ.get("MCF_ACCOUNT")
    out = {}
    try:
        for a in ACCOUNTS:
            os.environ["MCF_ACCOUNT"] = a
            out[a] = load_config(asof=asof).get("strategies") or {}
    finally:
        if old is None:
            os.environ.pop("MCF_ACCOUNT", None)
        else:
            os.environ["MCF_ACCOUNT"] = old
    return out


def current(strategies: dict | None = None, asof: str | None = None) -> dict[str, list[str]]:
    """account -> sorted enabled setups, exactly as the live runner loads them (default.yaml + account overlay)."""
    strategies = strategies if strategies is not None else _strategies(asof)
    return {a: sorted(k for k, v in st.items() if isinstance(v, dict) and v.get("enabled")) for a, st in strategies.items()}


def splits(strategies: dict | None = None) -> dict[str, dict[str, dict]]:
    """setup -> {account: {part, of}} for enabled split copies (ticker_split, owner 2026-10-20 'Goals for copies')."""
    strategies = strategies if strategies is not None else _strategies()
    out: dict[str, dict[str, dict]] = {}
    for a, st in strategies.items():
        for k, v in st.items():
            if isinstance(v, dict) and v.get("enabled") and v.get("ticker_split"):
                ts = v["ticker_split"]
                out.setdefault(k, {})[a] = {"part": int(ts["part"]), "of": int(ts["of"])}
    return out


def archived(strategies: dict | None = None) -> dict[str, dict]:
    """setup -> {account, from, code} for setups archived under GY-LIFE (owner GY-ARCHIVE-20 yes 2026-11-18): disabled
    with an `archived` marker; record kept, re-testable, never deleted. The dashboard tags them "archived"."""
    strategies = strategies if strategies is not None else _strategies()
    out: dict[str, dict] = {}
    for a, st in strategies.items():
        for k, v in st.items():
            m = v.get("archived") if isinstance(v, dict) else None
            if isinstance(m, dict) and not v.get("enabled"):
                out[k] = {"account": a, "from": str(m.get("from")), "code": m.get("code")}
    return out


def shadow_lane() -> dict[str, str]:
    """setup -> account for the REPS2-LANE shadow-only setups (owner yes 2026-11-18): the file each account config names
    in `shadow_setups_from`. One dashboard tag ("shadow lane"), no new column. Never raises."""
    from ..config import CONFIG_DIR
    from ..execution.shadow import lane_setups
    import yaml

    out: dict[str, str] = {}
    for a in ACCOUNTS:
        try:
            cfg = yaml.safe_load((CONFIG_DIR / f"account_{a}.yaml").read_text()) or {}
        except Exception:
            continue
        for n in lane_setups(cfg):
            out.setdefault(n, a)
    return out


def _is_session(d: date) -> bool:
    from ..execution.market_calendar import is_trading_day   # offline holiday list; no calendar call

    return is_trading_day(d)


def _wd(d: date, step: int) -> date:
    """The next (step 1) / previous (step -1) trading day: weekends and NYSE holidays skipped."""
    d += timedelta(days=step)
    while not _is_session(d):
        d += timedelta(days=step)
    return d


def sessions_around(since: str | None) -> tuple[str | None, str | None]:
    """(last session in the old account, first session in the new one) for a move stamped `since` ("YYYY-MM-DD HH:MM ET").
    Owner 2026-10-30: a moved setup's tag must say which session it moved around, so 'last session' numbers are never
    read as the new account's. Moves happen outside market hours: before 09:30 on a weekday -> that day's session is the
    first one in the new account; otherwise the next trading day (weekends and NYSE holidays skipped)."""
    if not since:
        return None, None
    try:
        t = datetime.strptime(since[:16], "%Y-%m-%d %H:%M")
    except ValueError:
        return None, None
    d = t.date()
    first = d if _is_session(d) and (t.hour, t.minute) < (9, 30) else _wd(d, 1)
    return _wd(first, -1).isoformat(), first.isoformat()


def windows(strategies: dict) -> dict[str, dict]:
    """setup -> {"benched": {account, from, until, reason}} / {"guest": {account, home, from, until}} from the configs'
    date-scoped rotation keys (whatever the date), so the dashboard can say "benched to <date>" / "guest until <date>"."""
    out: dict[str, dict] = {}
    for a, st in strategies.items():
        for k, v in st.items():
            if not isinstance(v, dict):
                continue
            b, g = v.get("benched"), v.get("guest")
            if isinstance(b, dict) and not b.get("away"):
                out.setdefault(k, {})["benched"] = {"account": a, "from": str(b.get("from")), "until": str(b.get("until")),
                                                    "reason": b.get("reason")}
            if isinstance(g, dict):
                out.setdefault(k, {})["guest"] = {"account": a, "home": g.get("home"), "from": str(g.get("from")),
                                                  "until": str(g.get("until"))}
    return out


def resting(strategies: dict, asof: str | None) -> dict[str, str]:
    """setup -> its account, for setups benched (resting, not away) on session `asof`: still assigned there (record and
    leaderboard row kept, shown with its `benched` window) though the runner leaves them out that session."""
    from ..rotation import in_window, session_date

    d = session_date(asof)
    return {k: a for a, st in strategies.items() for k, v in st.items()
            if isinstance(v, dict) and isinstance(v.get("benched"), dict) and not v["benched"].get("away")
            and in_window(v["benched"], d)}


def setup_accounts(acc: dict[str, list[str]], rest: dict[str, str], name: str) -> list[str]:
    """Where `name` is assigned: the accounts that run it this session, plus its own account while it is benched."""
    return sorted({a for a, v in acc.items() if name in v} | ({rest[name]} if name in rest else set()))


def build(prev: dict | None = None, now: datetime | None = None, asof: str | None = None) -> dict:
    now = now or datetime.now(ZoneInfo("America/New_York"))
    stamp = now.strftime("%Y-%m-%d %H:%M ET")
    asof = asof or next_session(now)
    strat = _strategies(asof)
    win = windows(strat)
    rest = resting(strat, asof)
    acc = current(strat)
    split = splits(strat)
    arch = archived(strat)
    lane = shadow_lane()
    prev = prev or {}
    pset = {k: set(v.get("accounts", [])) for k, v in (prev.get("setups") or {}).items()}
    setups, changes = {}, []
    for name in sorted({s for v in acc.values() for s in v} | set(pset) | set(rest) | set(arch)):
        here = setup_accounts(acc, rest, name)
        before = pset.get(name)
        old = (prev.get("setups") or {}).get(name) or {}
        if before is None or before != set(here):
            since = stamp if prev else old.get("since")
            if prev:
                changes.append({"setup": name, "from": sorted(before or []), "to": here})
            setups[name] = {"accounts": here, "since": since, "from": sorted(before) if before else old.get("from")}
        else:
            setups[name] = {"accounts": here, "since": old.get("since"), "from": old.get("from")}
        if setups[name].get("from") and setups[name].get("since"):
            lo, fi = sessions_around(setups[name]["since"])
            setups[name]["last_old_session"], setups[name]["first_session"] = lo, fi
        setups[name].update(win.get(name) or {})
        if no_leaderboard(setups[name]):
            setups[name]["no_leaderboard"] = True
        if name in arch and not here:
            setups[name]["archived"] = arch[name]
        if name in lane:
            setups[name]["shadow_lane"] = lane[name]
        if name in split:
            # split copies: one setup in both testing accounts, each on its own half of the tickers (stats combined)
            setups[name]["split"] = split[name]
    last = prev.get("last_change")
    if changes:
        last = {"at": stamp, "changes": changes}
    return {"note": "Live setup assignments from the configs; updated with every promotion / demotion / move. "
                    "Educational only - not financial advice.",
            "asof_session": asof, "accounts": acc, "labels": ACCOUNTS, "setups": setups, "last_change": last}


def write(seed: dict | None = None, now: datetime | None = None, asof: str | None = None) -> dict:
    prev = json.loads(OUT.read_text()) if OUT.exists() else None
    d = build(prev, now, asof)
    if seed:
        d.update(seed.get("top", {}))
        for k, v in (seed.get("setups") or {}).items():
            d["setups"].setdefault(k, {}).update(v)
    OUT.write_text(json.dumps(d, indent=1) + "\n")
    return d


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--at", help="effective time 'YYYY-MM-DD HH:MM' (ET) for the stamp; default now. A move stamped at "
                                 "or after 16:00 shows on the dashboard as taking effect the next session.")
    ap.add_argument("--asof", help="session date YYYY-MM-DD the assignments are resolved for (benched / guest windows); "
                                   "default: today before 16:00 ET on a trading day, else the next trading day")
    a = ap.parse_args()
    at = datetime.strptime(a.at, "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo("America/New_York")) if a.at else None
    d = write(now=at, asof=a.asof)
    print(json.dumps(d.get("last_change"), indent=1))
    sys.exit(0)
