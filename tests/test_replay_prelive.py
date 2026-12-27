"""Pre-live Session replay recorder (owner 2026-12-27, record only): batch parsing and the per-setup row math.
Educational only - not financial advice."""
import importlib.util
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def _mod():
    spec = importlib.util.spec_from_file_location("prelive_run", ROOT / "research" / "replay_prelive" / "run.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_ledger_batch_targets_skip_gen_switch_off():
    m = _mod()
    setups, eff = m.from_ledger("GEN-FILL-1221")
    assert eff == "2026-12-21"
    assert len(setups) == 9 and "gen" not in set(setups.values())
    assert setups["GEN-261221-02-RSI5le25-PDLdistlem0p59-OPEN-BRopgt0p65-hold-long"] == "testingd"


def test_parse_setups():
    m = _mod()
    assert m.parse_setups("a-b@testingd, c@explore1") == {"a-b": "testingd", "c": "explore1"}


def test_setup_row_figures():
    m = _mod()
    L = pd.DataFrame({"day": ["d1", "d1", "d2", "d3"], "r": [1.0, -0.5, 2.0, -1.0], "cost_r": [0.1] * 4})
    row = m.setup_row(L, 4)
    assert row["trades"] == 4 and row["total_r"] == 1.5 and row["avg_r"] == 0.375
    assert row["avg_r_wo_best_day"] == round((1.5 - 2.0) / 3, 3)          # best day d2 (+2.0) left out
    assert row["best_day_share"] == round(2.0 / 1.5, 3)
    assert row["trades_per_session"] == 1.0
    empty = m.setup_row(pd.DataFrame(columns=["day", "r", "cost_r"]), 20)
    assert empty["trades"] == 0 and empty["avg_r"] is None
