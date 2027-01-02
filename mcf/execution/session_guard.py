"""Session guard (owner 2026-10-26): start the trading session when GitHub's schedule did not.

On 2026-10-26 GitHub fired no scheduled run at all (trade.yml, watchdog.yml) and the session started by hand at 10:30 ET.
This guard runs from .github/workflows/session-guard.yml (many cron lines, plus workflow_dispatch so an outside caller -
the Claude scheduled task - can fire it when GitHub cron is down) and from that caller directly.

Rule: on a market day between 08:40 and 15:30 ET, every account with keys must have a trade.yml job that is queued or
in progress. If one does not (no run today, a crashed job, the 6-hour job limit hit and no standby run behind it), it
dispatches trade.yml. A second run is harmless: each account's job waits in its concurrency group behind a live one and
the live runner resumes from the state branch. At most MAX_DISPATCHES guard dispatches a day, so a job that dies at once
cannot loop. GitHub API (GITHUB_TOKEN) and the Alpaca calendar (GET only).

WK-08 (2027-01-02): the decision reads EVERY trade.yml run created today, so a finished morning run followed by a live
relay (hand-over) run is "covered". An outside catch-up check must take this module's decision
(`python -m mcf.execution.session_guard --mode dry` prints it, dispatching nothing), never the state of one run: on
2026-12-29 a check that read only the morning run dispatched a duplicate at 14:33 ET (cancelled; no effect).
Educational only - not financial advice."""

from __future__ import annotations

import argparse
import json
import os
import urllib.parse
import urllib.request
from datetime import time
from pathlib import Path

import pandas as pd

NY = "America/New_York"
WINDOW = (time(8, 40), time(15, 30))
ACCOUNTS = ("primary", "testing", "testing2", "gen", "graveyard", "livelab", "explore1",   # livelab/explore1: owner 2026-11-03
            "testingd", "testinge", "testingf")                                          # Testing D/E/F: owner 2026-11-11
ACTIVE = {"queued", "in_progress", "waiting", "requested", "pending"}
MAX_DISPATCHES = 8   # shared with handover.py's successor dispatches (owner 2026-11-05; was 6)
WORKFLOW = "trade.yml"
TITLE = "trade"


def _ts(s) -> pd.Timestamp:
    t = pd.Timestamp(s)
    return t.tz_localize("UTC") if t.tzinfo is None else t


def decide(now: pd.Timestamp, market_open_today: bool, runs: list[dict], jobs: dict, accounts: list[str],
           guard_dispatches_today: int, close: time = time(16, 0)) -> dict:
    """Pure decision. runs = trade.yml runs (id, status, created_at); jobs = {run_id: [{name, status}]}.
    close: today's calendar close (LR1): the window ends 30 min before it at the latest (12:30 on a 13:00 half day)."""
    from datetime import datetime, timedelta

    now = now.tz_convert(NY)
    end = min(WINDOW[1], (datetime.combine(now.date(), close) - timedelta(minutes=30)).time())
    out = {"at": str(now), "action": "none", "missing": [], "active_runs": [], "reasons": []}
    if now.weekday() >= 5 or not (WINDOW[0] <= now.time() < end):
        out["note"] = f"outside {WINDOW[0]:%H:%M}-{end:%H:%M} ET weekdays"
        return out
    if not market_open_today:
        out["note"] = "not a market day (holiday)"
        return out
    covered = set()
    for r in runs:
        if r.get("status") not in ACTIVE:
            continue
        out["active_runs"].append(r.get("id"))
        js = jobs.get(r.get("id"))
        if not js:                       # run queued, jobs not created yet: counts for every account
            covered.update(accounts)
            continue
        for j in js:
            name = j.get("name", "")
            acct = name[name.find("(") + 1:name.rfind(")")] if "(" in name else ""
            if j.get("status") in ACTIVE and acct:
                covered.add(acct)
    out["missing"] = [a for a in accounts if a not in covered]
    if not out["missing"]:
        return out
    if guard_dispatches_today >= MAX_DISPATCHES:
        out["action"] = "capped"
        out["reasons"].append(f"{guard_dispatches_today} guard dispatches today (cap {MAX_DISPATCHES}): not dispatching")
        return out
    out["action"] = "dispatch"
    out["reasons"].append("no queued / running trade job for " + ", ".join(out["missing"]))
    return out


def _gh(path: str, method: str = "GET", body: dict | None = None):
    repo, tok = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}{path}", method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read()
    return json.loads(raw) if raw else None


def market_open_today(day: str) -> bool:
    """Alpaca trading calendar (GET only). Unreachable -> assume a market day (the runner itself exits on holidays)."""
    key, sec = os.environ.get("ALPACA_API_KEY"), os.environ.get("ALPACA_SECRET_KEY")
    if not key or not sec:
        return True
    req = urllib.request.Request(f"https://paper-api.alpaca.markets/v2/calendar?start={day}&end={day}",
                                 headers={"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": sec})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            cal = json.loads(r.read())
        return any(c.get("date") == day for c in cal)
    except Exception as e:  # noqa: BLE001 - guard must not fail on a calendar hiccup
        print(f"calendar unreachable ({e}); assuming a market day")
        return True


def has_setups(account: str, config_dir: Path | None = None) -> bool:
    """False only for a strategies_exclusive overlay with no enabled setup (e.g. Live Lab / Explore 1 before
    their first setups, owner 2026-11-03): trade.yml skips such an account after ~1 minute, so the guard must not count
    it as a missing session (it would re-dispatch trade.yml up to MAX_DISPATCHES times a day). Unreadable -> True."""
    if account == "primary":
        return True
    f = (config_dir or Path(__file__).resolve().parents[2] / "config") / f"account_{account}.yaml"
    try:
        import yaml

        over = yaml.safe_load(f.read_text()) or {}
    except Exception:  # noqa: BLE001 - missing file / no PyYAML: keep guarding the account
        return True
    if not over.get("strategies_exclusive"):
        return True
    return any(isinstance(v, dict) and v.get("enabled") for v in (over.get("strategies") or {}).values())


def run(accounts: list[str], ref: str, mode: str) -> dict:
    now = pd.Timestamp.now(tz=NY)
    day = now.strftime("%Y-%m-%d")
    since = pd.Timestamp(day, tz=NY).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    runs = (_gh(f"/actions/workflows/{WORKFLOW}/runs?per_page=50&created=" + urllib.parse.quote(">=" + since)) or {}).get("workflow_runs", [])
    jobs = {}
    for r in runs:
        if r.get("status") in ACTIVE:
            jobs[r["id"]] = (_gh(f"/actions/runs/{r['id']}/jobs?per_page=50") or {}).get("jobs", [])
    mine = sum(1 for r in runs if r.get("event") == "workflow_dispatch"
               and (r.get("triggering_actor") or {}).get("login") == "github-actions[bot]")
    from .market_calendar import session_close

    d = decide(now, market_open_today(day), runs, jobs, accounts, mine, session_close(day))
    d["guard_dispatches_today"] = mine
    d["mode"] = mode
    if d["action"] == "dispatch" and mode == "act":
        ref = ref or (_gh("") or {}).get("default_branch") or "main"   # a schedule event may carry no default_branch
        _gh(f"/actions/workflows/{WORKFLOW}/dispatches", "POST", {"ref": ref, "inputs": {"dry_run": "false"}})
        d["dispatched"] = True
        print(f"dispatched {WORKFLOW} on {ref}: " + "; ".join(d["reasons"]))
    else:
        print(json.dumps(d, default=str))
    return d


def _summary(d: dict) -> str:
    lines = ["## Session guard", "", f"- at: {d['at']}", f"- action: **{d['action']}**" + (" (sent)" if d.get("dispatched") else "")]
    lines += [f"- {k}: {d[k]}" for k in ("note", "missing", "active_runs", "guard_dispatches_today") if d.get(k) not in (None, [])]
    lines += [f"- {r}" for r in d.get("reasons", [])]
    return "\n".join(lines + ["", "_Educational only - not financial advice._", ""])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--accounts", default=",".join(ACCOUNTS), help="accounts whose keys are set (comma list)")
    ap.add_argument("--ref", default=os.environ.get("GITHUB_REF_NAME") or "main")
    ap.add_argument("--mode", default="act", choices=["dry", "act"])
    a = ap.parse_args(argv)
    accts = [x for x in a.accounts.split(",") if x]
    idle = [x for x in accts if not has_setups(x)]
    if idle:
        print("no setup enabled (trade.yml skips them): " + ", ".join(idle))
    d = run([x for x in accts if x not in idle], a.ref, a.mode)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(_summary(d))
    return d


if __name__ == "__main__":
    main()
