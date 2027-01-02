"""WK-08 (2027-01-02) regression pins. Educational only - not financial advice.

1. 2026-12-25 and 2027-01-01 are not sessions (the ACCEL-LEDGER nightly counted the 12-25 roster file as one; its
   seats() now asks market_calendar.is_trading_day - research/accel/ledger/NIGHTLY.md erratum 2026-12-31).
2. The session catch-up check must read ALL of the day's trade runs. On 2026-12-29 a caller looked at the morning run
   only (finished at its hand-over), missed the relay run started 14:03 ET and dispatched a duplicate at 14:33 ET
   (cancelled, no effect). session_guard.run() already reads every run of the day; these tests keep it that way, and
   `python -m mcf.execution.session_guard --mode dry` is the read-only check an outside caller should use."""
import pandas as pd

from mcf.execution import market_calendar as mc
from mcf.execution import session_guard as sg

ACC = ["primary", "testing", "testing2", "gen", "graveyard"]


def test_christmas_and_new_year_are_not_sessions():
    assert not mc.is_trading_day("2026-12-25") and not mc.is_trading_day("2027-01-01")
    assert mc.is_trading_day("2026-12-24")                                   # half day (13:00 close) is a session
    days = [d.strftime("%Y-%m-%d") for d in pd.date_range("2026-12-21", "2027-01-05") if mc.is_trading_day(d)]
    assert days == ["2026-12-21", "2026-12-22", "2026-12-23", "2026-12-24", "2026-12-28", "2026-12-29", "2026-12-30",
                    "2026-12-31", "2027-01-04", "2027-01-05"]
    assert mc.next_trading_day("2026-12-24").isoformat() == "2026-12-28"
    assert mc.next_trading_day("2026-12-31").isoformat() == "2027-01-04"
    assert mc.next_trading_day("2027-01-04", -1).isoformat() == "2026-12-31"
    # 7-session blocks from 2026-12-01 (the ACCEL-LEDGER anchors): 12-25 inside the count would end the block a day early
    sess = [d.strftime("%Y-%m-%d") for d in pd.date_range("2026-12-01", "2027-01-31") if mc.is_trading_day(d)]
    assert sess[::7][:5] == ["2026-12-01", "2026-12-10", "2026-12-21", "2026-12-31", "2027-01-12"]


def _jobs(status):
    return [{"name": f"session ({a})", "status": status} for a in ACC]


def at(hm, day="2026-12-29"):
    return pd.Timestamp(f"{day} {hm}", tz="America/New_York")


def test_relay_run_after_the_morning_run_counts():
    """12-29, 14:33 ET: morning run 52532116289 handed over and finished; relay run 52592157046 (14:03 ET) is live."""
    morning = {"id": 52532116289, "status": "completed", "conclusion": "success"}
    relay = {"id": 52592157046, "status": "in_progress"}
    d = sg.decide(at("14:33"), True, [relay, morning], {relay["id"]: _jobs("in_progress")}, ACC, 1)
    assert d["action"] == "none" and d["missing"] == [] and d["active_runs"] == [relay["id"]]
    only_morning = sg.decide(at("14:33"), True, [morning], {}, ACC, 1)      # what reading one run would conclude
    assert only_morning["action"] == "dispatch" and only_morning["missing"] == ACC


def test_run_reads_every_trade_run_of_the_day(monkeypatch):
    calls = []
    runs = [{"id": 3, "status": "in_progress", "event": "workflow_dispatch", "triggering_actor": {"login": "github-actions[bot]"}},
            {"id": 2, "status": "completed", "event": "workflow_dispatch", "triggering_actor": {"login": "owner"}},
            {"id": 1, "status": "completed", "event": "schedule"}]

    def gh(path, method="GET", body=None):
        calls.append((method, path))
        if "/runs?" in path:
            return {"workflow_runs": runs}
        if path == "/actions/runs/3/jobs?per_page=50":
            return {"jobs": _jobs("in_progress")}
        raise AssertionError(path)

    monkeypatch.setattr(sg, "_gh", gh)
    monkeypatch.setattr(sg, "market_open_today", lambda day: True)
    monkeypatch.setattr(pd.Timestamp, "now", classmethod(lambda cls, tz=None: at("14:33")))
    d = sg.run(ACC, "main", "act")
    assert d["action"] == "none" and d["guard_dispatches_today"] == 1 and not d.get("dispatched")
    assert not [c for c in calls if c[0] == "POST"]                          # nothing dispatched
    q = [p for m, p in calls if "/runs?" in p][0]
    assert "per_page=50" in q and "created=" in q and "2026-12-29" in q     # the whole day, not the first run
