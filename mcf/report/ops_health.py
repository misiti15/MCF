"""Ops health lines (WK-03a / WK-07, 2027-01-02): journal size alarm for the 10 state branches + free disk space.

GitHub rejects a push holding a file over 100 MB, so a journal.db that grows past it would first show up as a rejected
state push. This module turns that into an early warning:

    warn   at >= 85 MB   (GitHub ::warning:: / "ALERT" in the nightly block)
    fault  at >= 92 MB   (system-fault channel: ::error:: + MCF_ALERT_WEBHOOK when set, as late_start.push)

MB here = 1,000,000 bytes (GitHub's limit is 100 MiB = 104.9 MB, so every threshold errs early). The projected cross
date = today + ceil((100 MB - size) / growth per session) weekdays (holidays ignored -> the date errs early); growth =
the measured average over the last <= 10 recorded sessions in research/reps2/nightly/journal_sizes.jsonl, else an
ASSUMED 1.5 MB / session (the top of the 0.8-1.5 MB measured on the Graveyard journal in December 2026).

    python -m mcf.report.ops_health --state-dir state     # EOD job: this account's journal (never fails the job)
    python -m mcf.report.ops_health --branches            # nightly loop: all 10 branches (git fetch first) + disk line

Read-only: sizes come from `git ls-tree -l` / os.stat; nothing is archived, rewritten or deleted (journals are never
rewritten, DQ-P3). Not on the trading path. Educational only - not financial advice."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HISTORY = ROOT / "research" / "reps2" / "nightly" / "journal_sizes.jsonl"
MB = 1_000_000
WARN_MB, FAULT_MB, LIMIT_MB = 85.0, 92.0, 100.0
ASSUMED_GROWTH_MB = 1.5
GROWTH_SESSIONS = 10
DISK_ALERT_GB = 10.0
BRANCHES = {"primary": "mcf-data", "testing": "mcf-data-testing", "testing2": "mcf-data-testing2",
            "explore1": "mcf-data-explore1", "livelab": "mcf-data-livelab", "testingd": "mcf-data-testingd",
            "testinge": "mcf-data-testinge", "testingf": "mcf-data-testingf", "gen": "mcf-data-gen",
            "graveyard": "mcf-data-graveyard"}


def size_status(size_bytes: int | None) -> str:
    """'ok' below 85 MB, 'warn' from 85 MB, 'fault' from 92 MB; 'unknown' when the size could not be read."""
    if size_bytes is None:
        return "unknown"
    mb = size_bytes / MB
    return "fault" if mb >= FAULT_MB else "warn" if mb >= WARN_MB else "ok"


def add_sessions(day: dt.date, n: int) -> dt.date:
    """day + n weekdays (holidays ignored, so the result is never later than the real session date)."""
    d = day
    while n > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def growth_mb(points: list[tuple[str, int]]) -> tuple[float, bool]:
    """(MB per session, measured?) from (day, bytes) points: average step over the last <= 10 distinct days.
    Fewer than 2 days, or no growth (e.g. after an archive), -> the assumed 1.5 MB / session."""
    by_day = dict(sorted((d, int(b)) for d, b in points if b))
    days = sorted(by_day)[-(GROWTH_SESSIONS + 1):]
    if len(days) < 2:
        return ASSUMED_GROWTH_MB, False
    g = (by_day[days[-1]] - by_day[days[0]]) / MB / (len(days) - 1)
    return (round(g, 3), True) if g > 0 else (ASSUMED_GROWTH_MB, False)


def projected_cross(size_bytes: int, per_session_mb: float, today: dt.date, limit_mb: float = LIMIT_MB) -> dt.date:
    """First session date on which the journal is projected to reach limit_mb (today when it is already there)."""
    left = limit_mb - size_bytes / MB
    if left <= 0:
        return today
    return add_sessions(today, math.ceil(left / max(per_session_mb, 1e-6)))


def check(sizes: dict[str, int | None], history: dict[str, list[tuple[str, int]]] | None = None,
          today: dt.date | None = None) -> dict:
    """sizes: account -> journal.db bytes (None = unreadable). Pure (testable)."""
    today = today or dt.date.today()
    out = {}
    for acct, b in sizes.items():
        st = size_status(b)
        row = {"bytes": b, "mb": None if b is None else round(b / MB, 1), "status": st}
        if b is not None:
            g, measured = growth_mb(list((history or {}).get(acct) or []) + [(today.isoformat(), b)])
            row.update(growth_mb=g, growth_measured=measured, cross_date=projected_cross(b, g, today).isoformat(),
                       sessions_left=max(0, math.ceil((LIMIT_MB - b / MB) / g)))
        out[acct] = row
    return out


def _row_text(acct: str, r: dict) -> str:
    return (f"{acct} journal.db {r['mb']} MB, +{r['growth_mb']} MB/session "
            f"({'measured' if r['growth_measured'] else 'assumed'}), projected to reach {LIMIT_MB:.0f} MB on "
            f"{r['cross_date']} ({r['sessions_left']} sessions)")


def ops_line(res: dict, free_gb: float | None = None) -> str:
    """The brief's ops line(s): one FYI line when all is well, ALERT lines for warn / fault / low disk."""
    known = {a: r for a, r in res.items() if r["bytes"] is not None}
    lines = []
    for a, r in sorted(known.items(), key=lambda kv: -kv[1]["bytes"]):
        if r["status"] == "fault":
            lines.append(f"- ALERT | SYSTEM FAULT journal size: {_row_text(a, r)} (>= {FAULT_MB:.0f} MB; GitHub "
                         "rejects a state push over 100 MB).")
        elif r["status"] == "warn":
            lines.append(f"- ALERT | Journal size warning: {_row_text(a, r)} (>= {WARN_MB:.0f} MB).")
    unknown = sorted(a for a, r in res.items() if r["bytes"] is None)
    if unknown:
        lines.append(f"- ALERT | Journal size not read for: {', '.join(unknown)} (branch not fetched?).")
    if known:
        a, r = max(known.items(), key=lambda kv: kv[1]["bytes"])
        rest = ", ".join(f"{k} {v['mb']}" for k, v in sorted(known.items(), key=lambda kv: -kv[1]["bytes"]) if k != a)
        lines.append(f"- FYI | Ops: largest {_row_text(a, r)}; warn {WARN_MB:.0f} / fault {FAULT_MB:.0f} MB. "
                     f"Others (MB): {rest or 'none'}.")
    if free_gb is not None:
        lines.append(f"- {'ALERT' if free_gb < DISK_ALERT_GB else 'FYI'} | Disk: {free_gb:.1f} GB free"
                     + (f" (under {DISK_ALERT_GB:.0f} GB: clear stale scratch worktrees / caches older than 7 days, "
                        "research/week_review_1231/wk07/NOTES.md)." if free_gb < DISK_ALERT_GB else "."))
    return "\n".join(lines)


def disk_free_gb(path: str | Path = ROOT) -> float:
    return shutil.disk_usage(str(path)).free / 1e9


def branch_sizes(root: Path = ROOT, remote: str = "origin") -> dict[str, int | None]:
    """journal.db blob size on every state branch, from the fetched remote refs (no checkout, no download)."""
    out: dict[str, int | None] = {}
    for acct, br in BRANCHES.items():
        r = subprocess.run(["git", "-C", str(root), "ls-tree", "-l", f"{remote}/{br}", "journal.db"],
                           capture_output=True, text=True)
        parts = r.stdout.split()
        out[acct] = int(parts[3]) if r.returncode == 0 and len(parts) >= 4 and parts[3].isdigit() else None
    return out


def read_history(path: Path = HISTORY) -> dict[str, list[tuple[str, int]]]:
    out: dict[str, list[tuple[str, int]]] = {}
    if path.exists():
        for ln in path.read_text().splitlines():
            try:
                d = json.loads(ln)
            except ValueError:
                continue
            for a, b in (d.get("bytes") or {}).items():
                if b:
                    out.setdefault(a, []).append((d["day"], int(b)))
    return out


def append_history(day: str, sizes: dict[str, int | None], path: Path = HISTORY) -> None:
    """One row per day (a re-run of the same day replaces its row)."""
    rows = []
    if path.exists():
        for ln in path.read_text().splitlines():
            try:
                if json.loads(ln).get("day") != day:
                    rows.append(ln)
            except ValueError:
                continue
    rows.append(json.dumps({"day": day, "bytes": sizes}, sort_keys=True))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(rows) + "\n")


def nightly(day: str | None = None, root: Path = ROOT, history: Path = HISTORY, record: bool = True) -> str:
    """The nightly loop's ops lines: all 10 branches + free disk. Appends the sizes to the history file."""
    today = dt.date.fromisoformat(day) if day else dt.date.today()
    sizes = branch_sizes(root)
    res = check(sizes, read_history(history), today)
    if record and any(v is not None for v in sizes.values()):
        append_history(today.isoformat(), sizes, history)
    return ops_line(res, disk_free_gb(root))


def eod(state_dir: str, account: str | None = None) -> dict:
    """EOD job: this account's journal after the report is saved. Annotation only; a fault also goes to the system-fault
    webhook (MCF_ALERT_WEBHOOK, when set). Never raises: the report job must not fail on this check."""
    account = account or os.environ.get("MCF_ACCOUNT") or "primary"
    p = Path(state_dir) / "journal.db"
    res = check({account: p.stat().st_size if p.exists() else None})
    r = res[account]
    if r["status"] == "fault":
        text = _row_text(account, r) + f". Over {FAULT_MB:.0f} MB: GitHub rejects a state push over 100 MB."
        print(f"::error title=MCF {account} journal-size::{text}", flush=True)
        try:
            from mcf.execution.late_start import push
            r["pushed"] = push(f"MCF system fault (journal size): {text} Alert only - nothing was changed.")
        except Exception as e:  # noqa: BLE001
            print(f"alert push failed: {type(e).__name__}")
    elif r["status"] == "warn":
        print(f"::warning title=MCF {account} journal-size::{_row_text(account, r)} (warn at {WARN_MB:.0f} MB)", flush=True)
    else:
        print(f"journal size {account}: {r['mb']} MB ({r['status']})", flush=True)
    return res


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--state-dir")
    p.add_argument("--branches", action="store_true")
    p.add_argument("--day")
    p.add_argument("--no-record", action="store_true")
    a = p.parse_args(argv)
    if a.state_dir:
        return eod(a.state_dir)
    txt = nightly(a.day, record=not a.no_record)
    print(txt + "\n\nEducational only — not financial advice.")
    return txt


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001 - a health line must never break the job that prints it
        print(f"::warning::ops_health failed: {type(e).__name__}: {e}")
