"""OPS-POLL-A1214 (housekeeping 2026-12-14): the shadow-only (`only`) scan stops at the deadline itself, not only when
its remembered cost says so. The OPS-POLL-A1210 guard estimates a scan from the scans this process ran; the standby run
that takes over at ~14:25 starts with no memory, so its first decision-poll scan ran unguarded (Testing A 12-11 and
12-14: the 14:35 decision poll took 382 s, the 14:40 decision minute was never polled). The scan now stops before the
next symbol once live time + scan time reaches shadow.extras_deadline_s; symbols not reached are evaluated on the next
poll. Educational only - not financial advice."""
from types import SimpleNamespace

import pandas as pd

from mcf.execution import shadow as SH
from tests.test_shadow_mode import Strat, _bars, _runner


class _Clock:
    def __init__(self):
        self.t = 0.0

    def perf_counter(self):
        return self.t


class SlowStrat(Strat):
    """Every symbol evaluation costs `cost_s` seconds on the fake clock."""

    def __init__(self, name, clock, cost_s, **kw):
        super().__init__(name, **kw)
        self.clock, self.cost_s, self.seen_symbols = clock, cost_s, []

    def signals(self, ctx):
        self.clock.t += self.cost_s
        self.seen_symbols.append(ctx.symbol)
        return super().signals(ctx)


def _ctxs(now: str, symbols=("AAA", "BBB", "CCC")):
    b = _bars(n=60)
    cut = pd.Timestamp(f"2026-11-16 {now}", tz="America/New_York")
    return {s: SimpleNamespace(symbol=s, bars=b[b.index < cut], avg_dollar_volume=5e8) for s in symbols}


def _poll(r, now: str, live_ms: float, symbols=("AAA", "BBB", "CCC")):
    sh = r.shadow
    sh.begin_poll()
    sh.poll(pd.Timestamp(f"2026-11-16 {now}:03", tz="America/New_York"), {}, _ctxs(now, symbols), live_ms)


def test_cold_start_scan_stops_at_the_deadline(tmp_path, monkeypatch):
    clock = _Clock()
    monkeypatch.setattr(SH, "_time", clock)
    s = SlowStrat("X", clock, cost_s=100.0, at="10:00")
    r, _ = _runner(tmp_path, monkeypatch, extras=[s])
    assert not r.shadow._extras_cost                       # fresh process (standby run): no cost memory
    _poll(r, "10:01", live_ms=50_000)                      # 50 s live; budget left 150 s; each symbol costs 100 s
    assert s.seen_symbols == ["AAA", "BBB"]                # stopped before CCC (200 s > 150 s), not after all three
    assert r.shadow.stats["extras_cut"] == 1
    assert r.health["shadow"]["extras_cut"] == 1
    assert r.shadow._extras_cost[-1] == 200_000            # the cut scan's cost is remembered


def test_guard_learns_from_a_cut_scan(tmp_path, monkeypatch):
    clock = _Clock()
    monkeypatch.setattr(SH, "_time", clock)
    s = SlowStrat("X", clock, cost_s=100.0, at="10:00")
    r, _ = _runner(tmp_path, monkeypatch, extras=[s])
    _poll(r, "10:01", live_ms=50_000)
    _poll(r, "10:02", live_ms=50_000)                      # 50 s + the remembered 200 s > 200 s: deferred
    assert r.shadow.stats["extras_deferred"] == 1 and len(s.seen_symbols) == 2


def test_symbols_not_reached_are_evaluated_next_poll(tmp_path, monkeypatch):
    clock = _Clock()
    monkeypatch.setattr(SH, "_time", clock)
    s = SlowStrat("X", clock, cost_s=1.0, at="11:00")      # no signal: nothing enters, every symbol stays open
    r, _ = _runner(tmp_path, monkeypatch, extras=[s])
    _poll(r, "10:01", live_ms=198_500)                     # 1.5 s left: AAA and BBB, CCC not reached
    assert s.seen_symbols == ["AAA", "BBB"] and r.shadow.stats["extras_cut"] == 1
    _poll(r, "10:02", live_ms=5_000)                       # fast poll: the whole scan runs again, CCC included
    assert s.seen_symbols[2:] == ["AAA", "BBB", "CCC"]
    assert r.shadow.stats["extras_cut"] == 1


def test_fast_scan_is_not_cut(tmp_path, monkeypatch):
    clock = _Clock()
    monkeypatch.setattr(SH, "_time", clock)
    s = SlowStrat("X", clock, cost_s=1.0, at="10:00")
    r, _ = _runner(tmp_path, monkeypatch, extras=[s])
    _poll(r, "10:01", live_ms=100_000)
    assert s.seen_symbols == ["AAA", "BBB", "CCC"]
    assert r.shadow.stats["extras_cut"] == 0 and r.shadow.stats["extras_deferred"] == 0


def test_deadline_zero_never_cuts(tmp_path, monkeypatch):
    clock = _Clock()
    monkeypatch.setattr(SH, "_time", clock)
    s = SlowStrat("X", clock, cost_s=100.0, at="10:00")
    r, _ = _runner(tmp_path, monkeypatch, extras=[s])
    r.shadow.deadline_ms = 0
    _poll(r, "10:01", live_ms=10_000_000)
    assert s.seen_symbols == ["AAA", "BBB", "CCC"] and r.shadow.stats["extras_cut"] == 0
