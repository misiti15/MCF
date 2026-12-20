"""Daily dashboard data refresh on the code branch (owner 2026-12-04: the leaderboard showed C20 as of 11-30 because the
nightly writes docs/live/c20.json only to the research branch). REPORT ONLY: reads the account journals (read-only
copies of the mcf-data* branches) and writes dashboard files; no order, setup, exit, risk or config is read for trading
or written.

    python -m mcf.report.dash_refresh [--day YYYY-MM-DD] [--remote origin] [--research-branch <branch>] [--no-spy]
      -> docs/live/c20.json            (mcf.report.c20.build: the leaderboard's C20 rank)
         docs/live/missed_whatif.json  (mcf.report.missed_whatif: the SIMULATED "Missed (what-if)" line)
         docs/live/solo_spy.json       (mcf.report.solo_spy; needs read-only market data keys; with --no-spy the
                                        research branch's newer copy is taken instead)
         docs/live/vetted_book.json    (mcf.report.vetted_book: Vetted book weekly forward scorecard)
         docs/live/new_setups.json     (mcf.report.new_setups: "New this week" on the leaderboard)
         docs/live/expected.json       (mcf.report.expected: expected avg R + MCF rank with the owner's session gates,
                                        the leaderboard's '#' column; owner 2026-12-20, display only)
         docs/live/decisions.json      (copied from the research branch, where the nightly brief keeps it)
         docs/live/footrace.json       (copied from the research branch when newer: the Graveyard foot-race plan the
                                        session reads before the open; the nightly writes it there - FR-PLAN-SYNC)
Each part runs on its own: one failing never stops the others (the run prints a warning and the file stays as it was).
Run by .github/workflows/primary-candidates.yml after the close. Educational only - not financial advice."""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DECISIONS = ROOT / "docs" / "live" / "decisions.json"
RESEARCH_BRANCH = "claude/charming-mccarthy-i3rhhr"
REPO_URL = "https://github.com/misiti15/MCF/blob/"
DISCLAIMER = "Educational only — not financial advice."
DEC_KEYS = {"code", "title", "what", "recommend", "numbers", "why", "link", "status", "answered"}


def fix_links(cards: list[dict], branch: str, root: Path = ROOT) -> list[dict]:
    """A card's repo-relative link that exists only on the research branch becomes a GitHub link to that branch."""
    for c in cards:
        ln = str(c.get("link") or "")
        if ln and not ln.startswith("http") and not (root / ln).exists():
            c["link"] = REPO_URL + branch + "/" + ln
    return cards


def sync_decisions(remote: str = "origin", branch: str = RESEARCH_BRANCH) -> str:
    raw = subprocess.run(["git", "-C", str(ROOT), "show", f"{remote}/{branch}:docs/live/decisions.json"],
                         capture_output=True, text=True).stdout
    if not raw.strip():
        return f"decisions.json: not on {remote}/{branch}, left as it is"
    cards = json.loads(raw)
    if not isinstance(cards, list) or not cards or any(set(c) != DEC_KEYS for c in cards):
        return "decisions.json: research copy failed the schema check, left as it is"
    cards = fix_links(cards, branch)
    DECISIONS.write_text(json.dumps(cards, indent=1, ensure_ascii=False) + "\n")
    return f"decisions.json: {len(cards)} cards, {sum(c['status'] == 'open' for c in cards)} open (from {branch})"


def copy_if_newer(name: str, remote: str = "origin", branch: str = RESEARCH_BRANCH) -> str:
    """docs/live/<name> from the research branch when its `asof` is newer than the code branch's copy (files the
    nightly builds there and this run cannot, e.g. Solo vs SPY without market-data keys)."""
    raw = subprocess.run(["git", "-C", str(ROOT), "show", f"{remote}/{branch}:docs/live/{name}"],
                         capture_output=True, text=True).stdout
    if not raw.strip():
        return f"{name}: not on {remote}/{branch}"
    new = json.loads(raw)
    path = ROOT / "docs" / "live" / name
    try:
        old = json.loads(path.read_text())
    except (OSError, ValueError):
        old = {}
    if str(new.get("asof") or "") <= str(old.get("asof") or ""):
        return f"{name}: code-branch copy is current ({old.get('asof')})"
    path.write_text(raw if raw.endswith("\n") else raw + "\n")
    return f"{name}: copied from {branch} (as of {new.get('asof')})"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Daily dashboard data refresh (report only)")
    ap.add_argument("--day", help="last completed session (default: latest lot date in the journals)")
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--research-branch", default=RESEARCH_BRANCH)
    ap.add_argument("--no-spy", action="store_true", help="skip the SPY fetch (Solo vs SPY card left as it is)")
    a = ap.parse_args(argv)
    from . import c20 as C20
    from . import missed_whatif as MW
    from . import new_setups as NS
    from . import vetted_book as VB

    msg, failed = [], 0

    def run(name, fn):
        nonlocal failed
        try:
            msg.append(fn())
        except Exception as e:  # noqa: BLE001 - each part is independent; the file stays as it was
            failed += 1
            msg.append(f"::warning::{name} not refreshed ({type(e).__name__}: {e})")

    J = C20.read_journals(a.remote, since=MW.START)
    t = J["trades"]
    from .primary_candidates import last_closed_day
    day = a.day or last_closed_day(t["date"] if len(t) else [])
    t = t[t["date"] <= day] if len(t) else t
    asg = C20._load_assign()
    doc = {}

    def c20():
        doc.update(C20.build(t, asg, day))
        C20.OUT.write_text(json.dumps(doc, indent=1) + "\n")
        return f"C20 board {day}: {len(doc['setups'])} setups, {doc['lots']} lots -> {C20.OUT.relative_to(ROOT)}"

    run("c20.json", c20)
    if doc:
        run("missed_whatif.json", lambda: MW.main_from(J["skipped"], J["whatif"], doc, day))
        if not a.no_spy:
            from . import solo_spy as SS
            run("solo_spy.json", lambda: SS.main_from(t, doc, day))
    if a.no_spy:
        run("solo_spy.json", lambda: copy_if_newer("solo_spy.json", a.remote, a.research_branch))
    run("vetted_book.json", lambda: VB.main_from(t, day))
    run("new_setups.json", lambda: NS.main_from(t, asg, day))
    from . import expected as EXP   # owner 2026-12-20: expected avg R + MCF rank (the leaderboard's '#'), display only
    run("expected.json", lambda: EXP.main_from(t, asg, day))
    run("decisions.json", lambda: sync_decisions(a.remote, a.research_branch))
    run("footrace.json", lambda: copy_if_newer("footrace.json", a.remote, a.research_branch))
    print("\n".join(msg))
    print(DISCLAIMER)
    return 1 if failed and not doc else 0


if __name__ == "__main__":
    raise SystemExit(main())
