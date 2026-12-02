"""HALT-SCALE-1202 (owner 2026-12-02 ~15:56 ET; from session 2026-12-03): in the 8 testing accounts (Testing A-H) the fixed
-20R account halt is off, the per-setup -2R stop counts closed + open R (LATCH-OPEN), and a catastrophe-only backstop
blocks new entries at closed + open R <= -(2.5R x N), N = setups enabled in the account's config at session start.
Gen and the Graveyard stay exactly as they were. SHOCK-V is unchanged (16R / 2 min, 24R / 10 min).
Educational only - not financial advice."""
from types import SimpleNamespace

import pytest

from mcf.config import load_config
from mcf.execution import runner as R
from mcf.execution import safety as S
from mcf.execution.risk import RiskManager
from mcf.strategies.base import Signal
from tests.test_live_ready_lr import Broker

# Testing A..H = testing2, explore1, livelab, testingd, testinge, testingf, testing, primary
TESTING_A_H = ["testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "testing", "primary"]


def _cfg(monkeypatch, acct, asof="2026-12-03"):
    monkeypatch.setenv("MCF_ACCOUNT", acct)
    return load_config(asof=asof)


def _sig(sym="AAA", setup="S1"):
    return Signal(sym, setup, 1, 4, stop=49.0, target=52.0)


def _enabled(cfg):
    return [k for k, v in (cfg.get("strategies") or {}).items() if (v or {}).get("enabled", True)]


@pytest.mark.parametrize("acct", TESTING_A_H)
def test_testing_accounts_no_fixed_halt_backstop_2p5_x_n(monkeypatch, acct):
    cfg = _cfg(monkeypatch, acct)
    assert cfg["account"]["max_daily_loss_r"] is None, acct                  # the -20R halt is gone
    assert cfg["account"]["max_setup_daily_loss_r"] == 2.0, acct            # the -2R stop stays
    rm = RiskManager(cfg, 100000)
    assert rm.latch_counts_open and rm.latch_open_r is None, acct           # latch on closed + open at the setup's 2R
    assert rm.scaled.enabled and not rm.safety_refused, acct
    n = len(_enabled(cfg))
    assert n > 0, acct
    rm.scaled.n = n                                                         # what the runner sets at session start
    assert rm.scaled.level() == (pytest.approx(2.5 * n), "fixed: floor x N"), acct
    for sigma in (0.5, 5.0, 500.0):                                         # sigma can never move it
        rm.scaled.sigma = sigma
        assert rm.scaled.level()[0] == pytest.approx(2.5 * n), acct
    # SHOCK-V unchanged: its floors, even now that X is known
    sv = S.ShockV(cfg["risk"]["shock_v"], acct)
    assert sv.enabled and sv.thresholds(2.5 * n) == (16.0, 24.0) and (sv.v1_min, sv.v2_min) == (2, 10), acct
    # other ARENA rules untouched
    assert (cfg["live"]["burst_max_entries"], cfg["live"]["max_stop_cost_r"], cfg["live"]["block_twin_same_symbol"]) == (30, 0.15, True)
    assert cfg["account"]["risk_per_trade_pct"] == 0.125


@pytest.mark.parametrize("acct", TESTING_A_H)
def test_runner_sets_n_to_the_session_lineup(tmp_path, monkeypatch, acct):
    cfg = _cfg(monkeypatch, acct)
    cfg["data"]["journal_path"] = str(tmp_path / "j.db")
    lineup = [SimpleNamespace(name=f"S{i}") for i in range(18)]
    r = R.PaperRunner(cfg, lineup, {}, broker=Broker())
    assert r.risk.scaled.n == 18 and r.risk.scaled.level()[0] == pytest.approx(45.0)   # e.g. Testing E 12-02: 18 -> -45R
    assert r.risk.include_open                                                         # closed + open (LR3 basis)


def test_halt_fires_at_minus_2p5n_and_not_before(monkeypatch):
    cfg = _cfg(monkeypatch, "testinge")
    rm = RiskManager(cfg, 100000)
    rm.include_open = True
    rm.scaled.n = 18                                                        # X = 45
    rm.state.realized_r, rm.state.open_r = -18.84, -4.88                    # Testing E 15:51 ET 12-02: the -20R halt fired
    assert rm.check(_sig(), 50.0) == (True, "ok")
    rm.state.realized_r, rm.state.open_r = -40.0, -4.99                     # -44.99: still trading
    assert rm.check(_sig(), 50.0) == (True, "ok")
    rm.state.open_r = -5.0                                                  # -45.0: halted
    assert rm.check(_sig(), 50.0) == (False, "scaled loss limit")
    rm.state.realized_r, rm.state.open_r = 0.0, 0.0                         # sticky for the day
    assert rm.check(_sig("BBB"), 50.0) == (False, "scaled loss limit")


def test_latch_counts_open_r(monkeypatch):
    cfg = _cfg(monkeypatch, "testinge")
    rm = RiskManager(cfg, 100000)
    rm.state.realized_r_by_strategy = {"S1": -1.0, "S2": -1.0}
    rm.state.open_r_by_strategy = {"S1": -1.2, "S2": -0.9}
    assert rm.check(_sig(setup="S1"), 50.0) == (False, "setup daily loss limit (open)")   # -2.2 <= -2
    assert rm.check(_sig("BBB", setup="S2"), 50.0) == (True, "ok")                       # -1.9 > -2
    rm.state.open_r_by_strategy = {"S1": +3.0}                                            # latched: no undo
    assert rm.check(_sig("CCC", setup="S1"), 50.0)[1] == "setup daily loss limit (open)"


def test_gen_unchanged(monkeypatch):
    cfg = _cfg(monkeypatch, "gen")
    a = cfg["account"]
    assert a["max_daily_loss_r"] == 20 and a["max_setup_daily_loss_r"] == 2.0
    rm = RiskManager(cfg, 100000)
    assert not rm.latch_counts_open and not rm.scaled.enabled
    sv = S.ShockV(cfg["risk"]["shock_v"], "gen")
    assert sv.enabled and sv.thresholds(None) == (16.0, 24.0) and (sv.v1_frac, sv.v2_frac) == (0.5, 0.75)
    # closed-R latch only, -20R halt on closed + open
    rm.state.realized_r_by_strategy, rm.state.open_r_by_strategy = {"S1": -1.0}, {"S1": -1.2}
    assert rm.check(_sig(setup="S1"), 50.0) == (True, "ok")
    rm.include_open = True
    rm.state.realized_r, rm.state.open_r = -18.84, -4.88
    assert rm.check(_sig("BBB"), 50.0) == (False, "daily loss limit")
    # even with the switches forced on, Gen is not in their account lists
    cfg["risk"]["latch_counts_open"] = True
    cfg["risk"]["scaled_halt"] = {**cfg["risk"]["scaled_halt"], "enabled": True}
    rm2 = RiskManager(cfg, 100000)
    assert not rm2.latch_counts_open and not rm2.scaled.enabled


def test_graveyard_unchanged(monkeypatch):
    cfg = _cfg(monkeypatch, "graveyard")
    a = cfg["account"]
    assert (a["max_daily_loss_r"], a["max_setup_daily_loss_r"], a["risk_per_trade_pct"]) == (120, 2.0, 0.25)
    rm = RiskManager(cfg, 100000)
    assert not rm.latch_counts_open and not rm.scaled.enabled
    assert not S.ShockV(cfg["risk"]["shock_v"], "graveyard").enabled
    rm.state.realized_r_by_strategy, rm.state.open_r_by_strategy = {"S1": -1.0}, {"S1": -1.2}
    assert rm.check(_sig(setup="S1"), 50.0) == (True, "ok")
    rm.state.realized_r = -120.0
    assert rm.check(_sig("BBB"), 50.0) == (False, "daily loss limit")


def test_neutral_base_unchanged(monkeypatch):
    monkeypatch.delenv("MCF_ACCOUNT", raising=False)
    cfg = load_config()       # MCF_ACCOUNT unset (conftest / research tools): default.yaml alone, switches off
    assert cfg["account"]["max_daily_loss_r"] == 20
    rm = RiskManager(cfg, 100000)
    assert not rm.latch_counts_open and not rm.scaled.enabled

