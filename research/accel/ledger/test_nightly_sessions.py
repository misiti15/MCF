"""WK-08 (2027-01-02) regression test for the ACCEL-LEDGER nightly: market holidays are not sessions.

    python -m pytest -q research/accel/ledger/test_nightly_sessions.py

The data branches hold a setups/<date>.json roster file for Fri 2026-12-25 (and may for 2027-01-01). Before the
2026-12-31 erratum nightly.py counted 12-25 as a session (seat_sessions_to_date one too high, block anchor one day
early). Pinned here: seats() skips both holidays, keeps the 12-24 half day, and the anchors are 12-01, 12-10, 12-21,
12-31, 2027-01-12. No data branch, journal or network is read. Educational only - not financial advice."""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nightly  # noqa: E402

ROSTER = {"strategies": {"S1": {"enabled": True}, "S2": {"enabled": True}, "S3": {"enabled": False}},
          "rotation": {"benched": ["S2"]}}


def _fake_git(days):
    def git(*a, ok=False):
        if a[0] == "ls-tree":
            return "\n".join(f"setups/{d}.json" for d in days).encode() if a[2] == "origin/mcf-data-testing2" else b""
        if a[0] == "show":
            return json.dumps(ROSTER).encode()
        raise AssertionError(a)
    return git


def test_holiday_roster_files_are_not_sessions(monkeypatch):
    days = ["2026-12-23", "2026-12-24", "2026-12-25", "2026-12-28", "2026-12-31", "2027-01-01", "2027-01-02", "2027-01-04"]
    monkeypatch.setattr(nightly, "git", _fake_git(days))
    se = nightly.seats("2027-01-04")
    got = nightly.sessions(se)
    assert got == ["2026-12-23", "2026-12-24", "2026-12-28", "2026-12-31", "2027-01-04"]
    assert "2026-12-25" not in got and "2027-01-01" not in got and "2027-01-02" not in got   # Christmas, New Year, Saturday
    assert set(se.account) == {"testing2"} and set(se.setup) == {"S1", "S2"}                 # S3 is not enabled
    assert se[se.setup == "S2"].seated.sum() == 0 and se[se.setup == "S1"].seated.all()      # benched = not seated
    assert list(nightly.sessions(nightly.seats("2026-12-28"))) == ["2026-12-23", "2026-12-24", "2026-12-28"]   # no look-ahead


def test_block_anchors_skip_the_holidays():
    days = [d.strftime("%Y-%m-%d") for d in pd.date_range("2026-11-23", "2027-01-31") if nightly.is_trading_day(d)]
    assert "2026-12-25" not in days and "2027-01-01" not in days and "2026-11-26" not in days
    assert nightly.anchors(days)[:5] == ["2026-12-01", "2026-12-10", "2026-12-21", "2026-12-31", "2027-01-12"]
    with_holiday = sorted(days + ["2026-12-25"])                 # the bug: the block matured on 12-30, one day early
    assert nightly.anchors(with_holiday)[3] == "2026-12-30"
