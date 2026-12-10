"""OPS-POLL-A1210 (housekeeping 2026-12-10): the shadow-only (`only`) scan never pushes the live loop past its next
decision minute. Testing A 12-10: the every-other-poll budget guard put the lane's 46-setup scan on alternate decision
polls (+75-130 s each; decision cycle 310 s vs 182 s), so 6 five-minute decision minutes were never polled.
The guard skips the scan when live time + the scan's recent cost > shadow.extras_deadline_s (default 200 s).
Educational only - not financial advice."""
import pandas as pd

from tests.test_shadow_mode import Strat, _bars, _runner


def _ctxs(now: str):
    from types import SimpleNamespace
    b = _bars(n=60)
    cut = pd.Timestamp(f"2026-11-16 {now}", tz="America/New_York")
    return {"AAA": SimpleNamespace(symbol="AAA", bars=b[b.index < cut], avg_dollar_volume=5e8)}


def _poll(r, now: str, live_ms: float):
    sh = r.shadow
    sh.begin_poll()
    sh.poll(pd.Timestamp(f"2026-11-16 {now}:03", tz="America/New_York"), {}, _ctxs(now), live_ms)


def test_default_deadline_is_200_s(tmp_path, monkeypatch):
    r, _ = _runner(tmp_path, monkeypatch, extras=[Strat("X", at="10:00")])
    assert r.shadow.deadline_ms == 200_000
    from mcf.config import load_config
    assert load_config()["shadow"]["extras_deadline_s"] == 200


def test_scan_runs_when_live_part_is_fast(tmp_path, monkeypatch):
    s = Strat("X", at="10:00")
    r, _ = _runner(tmp_path, monkeypatch, extras=[s])
    _poll(r, "10:01", live_ms=5_000)
    assert s.calls == 1
    assert r.shadow.stats["extras_deferred"] == 0
    assert len(r.shadow._extras_cost) == 1                  # the scan's own cost is remembered


def test_scan_skipped_when_live_part_already_slow(tmp_path, monkeypatch):
    s = Strat("X", at="10:00")
    r, _ = _runner(tmp_path, monkeypatch, extras=[s])
    _poll(r, "10:01", live_ms=210_000)                      # live decisions alone took 210 s
    assert s.calls == 0
    assert r.shadow.stats["extras_deferred"] == 1
    assert r.health["shadow"]["extras_deferred"] == 1


def test_scan_skipped_when_recent_scan_cost_would_overrun(tmp_path, monkeypatch):
    s = Strat("X", at="10:00")
    r, _ = _runner(tmp_path, monkeypatch, extras=[s])
    r.shadow._extras_cost.extend([400.0, 110_000.0])          # one recent decision-poll scan took 110 s
    _poll(r, "10:01", live_ms=120_000)                      # 120 + 110 s > 200 s
    assert s.calls == 0 and r.shadow.stats["extras_deferred"] == 1
    _poll(r, "10:02", live_ms=60_000)                       # 60 + 110 s fits: scanned again
    assert s.calls == 1


def test_deadline_zero_turns_the_guard_off(tmp_path, monkeypatch):
    s = Strat("X", at="10:00")
    r, _ = _runner(tmp_path, monkeypatch, extras=[s])
    r.shadow.deadline_ms = 0
    _poll(r, "10:01", live_ms=10_000_000)
    assert s.calls == 1 and r.shadow.stats["extras_deferred"] == 0
