"""Owner 2026-10-27: Primary positions ~$4,000 (77 slots); the testing accounts keep their own sizing."""
import os

from mcf.backtest.engine import slot_notional
from mcf.config import load_config


def _acct(name, monkeypatch):
    monkeypatch.setenv("MCF_ACCOUNT", name)
    return load_config()["account"]


def test_primary_slot_about_4000(monkeypatch):
    # ARENA-1201 U2 (owner 2026-12-01; from 2026-12-02): Testing H (was Primary) runs the uniform testing size (~$500 a slot)
    a = _acct("primary", monkeypatch)
    assert a["slots"] == a["max_concurrent_positions"] == 400 and a["max_positions_per_strategy"] == 100
    assert 450 <= slot_notional({**a, "equity": 95718.71}) <= 500
    assert a["slots"] * slot_notional({**a, "equity": 95718.71}) <= 321000   # inside paper intraday buying power
    monkeypatch.delenv("MCF_ACCOUNT")
    b = load_config()["account"]                                              # the neutral base keeps the old Primary sizing
    assert b["slots"] == 77 and 3900 <= slot_notional({**b, "equity": 95718.71}) <= 4100


def test_testing_accounts_unchanged(monkeypatch):
    assert _acct("testing", monkeypatch)["slots"] == 400
    assert _acct("testing2", monkeypatch)["slots"] == 400   # ARENA-1201 U2 2026-12-02 (was 800 from TSZ1 2026-11-17)
