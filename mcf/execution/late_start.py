"""Late-start alert (ACCEL-LATESTART, owner 2026-12-24: "yes, alert only"). Educational only - not financial advice.

A trading job must be polling before the 09:50 decision bar (no entry before 09:50, PROT-05). On 12-17 and 12-18 every
account's first poll came at 09:53-09:54 and the 09:50 bucket was lost everywhere (research/accel_1222/REPORT.md,
track livelost). Owner: "this should never happen. It should always start automatically" - so this is only a BACKSTOP
alert; the root fix is the job start itself (OPEN_ITEMS OPS-SCHED-0847 and the session guard, which keep starting jobs).

What it does, from .github/workflows/late-start.yml (its own workflow, a few runs a day, ~10:05-10:45 ET):
  * reads each account's state branch through the GitHub contents API (GET only): today's polls/<D>/ chunk list (the
    first row of the earliest chunk = the job's first poll) and status.json (session_date, asof, phase);
  * decides per account: ok (first poll <= 09:49:59 ET), late_start (first poll at/after 09:50:00 ET), no_polls (no
    poll recorded for today by 10:05 ET although a job may be running) or no_job (status.json not from today by 10:05);
  * alerts on any of the last three through the system-fault channel the runner already uses (LR5 / LR7 _notify):
    a GitHub ::error:: annotation, the job summary, and a push to the repository secret MCF_ALERT_WEBHOOK when it is set
    (JSON {"text"}; nothing is sent while it is unset); the run then ends red (exit 1). A later run on the same day that
    finds an earlier red run of this workflow does not push again (annotation + summary only): one fault, one push.

It NEVER starts, restarts, dispatches or changes a trading job, never touches orders, positions, setups or config,
and writes nothing to any branch (owner 2026-11-23: monitors message only for system faults)."""

from __future__ import annotations

import argparse
import gzip
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import time

import pandas as pd

NY = "America/New_York"
DECISION_BAR = time(9, 50)        # the first decision bar a job must catch (live.no_entry_before 09:50)
LATE_FROM = "09:50:00"            # first poll at or after this = the 09:50 bucket was lost (ACCEL livelost)
GRACE = time(10, 5)               # by now a job that polls has pushed its first chunk (pushes every ~10-15 min)
WINDOW_END = time(10, 45)         # checks after this are left to the glitch check / watchdog
ACCOUNTS = ("primary", "testing", "testing2", "gen", "graveyard", "livelab", "explore1", "testingd", "testinge", "testingf")
WORKFLOW = "late-start.yml"


def state_branch(account: str) -> str:
    return "mcf-data" if account == "primary" else f"mcf-data-{account}"


def decide(now: pd.Timestamp, market_open_today: bool, seen: dict) -> dict:
    """Pure decision. seen = {account: {"first_poll": "HH:MM:SS" | None, "session_date": str | None,
    "asof": str | None, "phase": str | None, "error": str | None}}."""
    now = now.tz_convert(NY)
    day = now.strftime("%Y-%m-%d")
    out = {"at": str(now), "day": day, "action": "none", "alerts": [], "accounts": {}}
    if now.weekday() >= 5 or not (DECISION_BAR <= now.time() < WINDOW_END):
        out["note"] = f"outside {DECISION_BAR:%H:%M}-{WINDOW_END:%H:%M} ET weekdays"
        return out
    if not market_open_today:
        out["note"] = "not a market day (holiday)"
        return out
    for a, s in seen.items():
        fp, sd = s.get("first_poll"), s.get("session_date")
        if s.get("error") and fp is None:
            verdict = "unknown"                      # a read failure is not a trading fault; reported, no alert
            text = f"could not read the state branch: {s['error']}"
        elif fp is not None and fp < LATE_FROM:
            verdict, text = "ok", f"first poll {fp} ET"
        elif fp is not None:
            verdict, text = "late_start", f"first poll {fp} ET, at or after {LATE_FROM}: the 09:50 decision bar was missed"
        elif now.time() < GRACE:
            verdict, text = "pending", "no poll chunk pushed yet (checked again after 10:05)"
        elif sd == day:
            verdict, text = "no_polls", (f"status.json is from today (asof {s.get('asof')}, phase {s.get('phase')}) "
                                         f"but no poll is recorded for {day} by {now:%H:%M} ET")
        else:
            verdict, text = "no_job", f"no trading job seen today by {now:%H:%M} ET (status.json session_date {sd})"
        out["accounts"][a] = {"verdict": verdict, "text": text}
        if verdict in ("late_start", "no_polls", "no_job"):
            out["alerts"].append({"account": a, "kind": verdict, "text": text})
    if out["alerts"]:
        out["action"] = "alert"
    return out


# ------------------------------------------------------------------------------------------------ GitHub reads (GET)
def _gh(path: str, raw: bool = False):
    repo, tok = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}{path}",
                                 headers={"Authorization": f"Bearer {tok}",
                                          "Accept": "application/vnd.github.raw" if raw else "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        b = r.read()
    return b if raw else (json.loads(b) if b else None)


def first_poll_from_chunk(blob: bytes) -> str | None:
    """First poll time ("t") in a polls/<D>/<HHMMSS>.jsonl.gz chunk."""
    try:
        txt = gzip.decompress(blob).decode()
    except OSError:
        txt = blob.decode(errors="replace")
    ts = []
    for line in txt.splitlines():
        try:
            t = json.loads(line).get("t")
        except ValueError:
            continue
        if isinstance(t, str) and len(t) >= 8:
            ts.append(t[:8])
    return min(ts) if ts else None


def read_account(account: str, day: str) -> dict:
    ref = urllib.parse.quote(state_branch(account), safe="")
    s = {"first_poll": None, "session_date": None, "asof": None, "phase": None, "error": None}
    try:
        st = json.loads(_gh(f"/contents/status.json?ref={ref}", raw=True))
        s.update(session_date=st.get("session_date"), asof=st.get("asof_et") or st.get("asof"), phase=st.get("phase"))
    except Exception as e:  # noqa: BLE001 - a missing / unreadable status is reported, never fatal
        s["error"] = f"status.json: {type(e).__name__}"
    try:
        ls = _gh(f"/contents/polls/{day}?ref={ref}") or []
    except urllib.error.HTTPError as e:
        ls = [] if e.code == 404 else None
        if ls is None:
            s["error"] = f"polls list: HTTP {e.code}"
    except Exception as e:  # noqa: BLE001
        ls, s["error"] = None, f"polls list: {type(e).__name__}"
    names = sorted(x["name"] for x in (ls or []) if str(x.get("name", "")).endswith(".jsonl.gz"))
    if names:
        try:
            s["first_poll"] = first_poll_from_chunk(_gh(f"/contents/polls/{day}/{names[0]}?ref={ref}", raw=True))
        except Exception as e:  # noqa: BLE001
            s["error"] = f"poll chunk: {type(e).__name__}"
    return s


def earlier_run_today(day: str) -> bool:
    """True when an earlier run of this workflow today already ended with an alert (conclusion failure: it pushed)."""
    since = pd.Timestamp(day, tz=NY).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        runs = (_gh(f"/actions/workflows/{WORKFLOW}/runs?per_page=20&created=" + urllib.parse.quote(">=" + since))
                or {}).get("workflow_runs", [])
    except Exception:  # noqa: BLE001 - unknown: push (a duplicate message beats a missed one)
        return False
    me = str(os.environ.get("GITHUB_RUN_ID") or "")
    return any(str(r.get("id")) != me and r.get("conclusion") == "failure" for r in runs)


def push(text: str) -> bool:
    url = os.environ.get("MCF_ALERT_WEBHOOK")
    if not url:
        return False
    try:
        req = urllib.request.Request(url, method="POST", headers={"Content-Type": "application/json"},
                                     data=json.dumps({"text": text}).encode())
        urllib.request.urlopen(req, timeout=10).close()
        return True
    except Exception as e:  # noqa: BLE001
        print(f"alert push failed: {type(e).__name__}")
        return False


def notify(d: dict, repeat: bool) -> dict:
    """System-fault channel (as the runner's _notify): ::error:: annotations always; one webhook push per day."""
    for al in d["alerts"]:
        print(f"::error title=MCF {al['account']} {al['kind']}::{al['text']}", flush=True)
    if d["alerts"] and not repeat:
        names = ", ".join(f"{al['account']} ({al['kind']})" for al in d["alerts"])
        d["pushed"] = push(f"MCF late start {d['day']}: {names}. Alert only - nothing was restarted or changed. "
                           "Root fix: job start (OPS-SCHED-0847).")
    else:
        d["pushed"] = False
        if d["alerts"]:
            d["note"] = "an earlier run today already reported; annotations only"
    return d


def _summary(d: dict) -> str:
    lines = ["## Late-start check (alert only)", "", f"- at: {d['at']}", f"- action: **{d['action']}**"]
    if d.get("note"):
        lines.append(f"- note: {d['note']}")
    lines += [f"- {a}: {v['verdict']} - {v['text']}" for a, v in d.get("accounts", {}).items()]
    return "\n".join(lines + ["", "_Nothing is restarted or changed. Educational only - not financial advice._", ""])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--accounts", default=",".join(ACCOUNTS), help="accounts whose keys are set (comma list)")
    a = ap.parse_args(argv)
    from .session_guard import has_setups, market_open_today

    now = pd.Timestamp.now(tz=NY)
    day = now.strftime("%Y-%m-%d")
    accts = [x for x in a.accounts.split(",") if x and has_setups(x)]
    d = decide(now, True, {})                       # window / weekday check before any read
    if d.get("note"):
        print(json.dumps(d))
    else:
        seen = {x: read_account(x, day) for x in accts}
        d = decide(now, market_open_today(day), seen)
        d = notify(d, repeat=d["action"] == "alert" and earlier_run_today(day))
        print(json.dumps(d, default=str))
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(_summary(d))
    return d


def cli(argv=None) -> int:
    """Exit 1 when there is an alert: the red run is part of the alert (and tells a later run it was reported)."""
    return 1 if main(argv).get("action") == "alert" else 0


if __name__ == "__main__":
    sys.exit(cli())
