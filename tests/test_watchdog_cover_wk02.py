"""WK-02 (2027-01-02): the trade jobs' watchdog starts must last to the close. Educational only - not financial advice.

Simulates the ten per-account helper loops (run_watchdog_loop: first wake idx minutes after the job start, then every
WATCHDOG_EVERY_MIN) against the pure decide_watchdog / bot_dispatches pair on a virtual clock."""
import pandas as pd
import pytest

from mcf.execution import handover as ho
from mcf.execution import session_guard as sg

DAY = "2027-01-04"   # a Monday
BOT = {"login": "github-actions[bot]"}


def _t(hhmm: str) -> pd.Timestamp:
    return pd.Timestamp(f"{DAY} {hhmm}", tz="America/New_York")


def _simulate(job_start: str, loops_end: str, n_loops: int = len(sg.ACCOUNTS), latency_s: int = 0):
    """-> (dispatch times, decisions that came back 'capped'). Every loop ends at loops_end (the trade job ends)."""
    every = pd.Timedelta(minutes=ho.WATCHDOG_EVERY_MIN)
    wakes = []
    for idx in range(n_loops):
        t = _t(job_start) + pd.Timedelta(seconds=idx * ho.WATCHDOG_EVERY_MIN * 60 / max(1, n_loops))
        while t < _t(loops_end):
            wakes.append(t)
            t += every + pd.Timedelta(seconds=latency_s)      # the API calls make each lap a little longer than 10 min
    runs, capped = [], 0
    for now in sorted(wakes):
        d = ho.decide_watchdog(now, True, runs, ho.bot_dispatches(runs))
        capped += d["action"] == "capped"
        if d["action"] == "dispatch":
            runs.append({"status": "completed", "event": "workflow_dispatch", "triggering_actor": BOT,
                         "created_at": now.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")})
    return [pd.Timestamp(r["created_at"]).tz_convert("America/New_York") for r in runs], capped


def _max_gap_min(ts, start, end):
    edges = [start] + ts + [end]
    return max((b - a).total_seconds() / 60 for a, b in zip(edges, edges[1:]))


@pytest.mark.parametrize("job_start", ["08:48", "08:51", "08:55", "09:33"])
@pytest.mark.parametrize("latency_s", [0, 4])
def test_full_day_is_covered_to_the_close(job_start, latency_s):
    ts, capped = _simulate(job_start, "16:06", latency_s=latency_s)
    assert ho.WATCHDOG_MAX_DISPATCHES == 60 and ho.WATCHDOG_MIN_GAP_MIN == 8        # the gap is left alone
    assert capped == 0 and len(ts) < ho.WATCHDOG_MAX_DISPATCHES
    assert len(ts) > 45                                                             # why the old cap of 45 ran out
    assert all(_t("09:35") <= t < _t("16:06") for t in ts)
    assert _max_gap_min(ts, _t("09:35"), _t("16:06")) <= 12
    assert any(t >= _t("15:55") for t in ts)                                        # cover through the 15:55 flatten


def test_old_cap_ended_cover_before_the_close(monkeypatch):
    monkeypatch.setattr(ho, "WATCHDOG_MAX_DISPATCHES", 45)
    ts, capped = _simulate("08:48", "16:06")
    assert capped > 0 and len(ts) == 45 and max(ts) < _t("15:55")


@pytest.mark.parametrize("loops_end", ["13:06", "16:06"])     # jobs end after the 12:55 flatten / helpers left running
def test_half_day_is_covered_to_the_1300_close(loops_end):
    ts, capped = _simulate("08:48", loops_end)
    assert capped == 0 and len(ts) < ho.WATCHDOG_MAX_DISPATCHES
    half = [t for t in ts if t < _t("13:06")]
    assert _max_gap_min(half, _t("09:35"), _t("13:06")) <= 12
    assert any(_t("12:55") <= t < _t("13:06") for t in half)


def test_fewer_loops_still_stay_under_the_cap():
    for n in (1, 2, 5):                                       # accounts off / jobs dead: every start is a 10-min lap
        ts, capped = _simulate("08:48", "16:06", n_loops=n)
        assert capped == 0 and len(ts) < ho.WATCHDOG_MAX_DISPATCHES
