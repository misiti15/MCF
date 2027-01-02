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


# ------------------------------------------------------------------------------------------------ WK-08 (2027-01-02)
def test_timing_flags_and_the_0900_deadline():
    m = _mod()
    eve = m.timing("2026-12-28T01:08Z", "2026-12-28")                 # GEN-WEEKLY-1227: Sunday 20:08 ET
    assert eve == {"flag": "pre-start", "recorded_et": "2026-12-27 20:08 ET", "before_0900_et": True}
    late = m.timing("2026-12-29T14:35Z", "2026-12-29")                # GEN-EXTRA-1228: 09:35 ET on the live-start day
    assert late["flag"] == "late: post-start" and late["recorded_et"] == "2026-12-29 09:35 ET" and not late["before_0900_et"]
    early = m.timing("2026-12-29T13:40Z", "2026-12-29")               # 08:40 ET the same morning: late flag, deadline met
    assert early["flag"] == "late: post-start" and early["before_0900_et"]
    assert not m.timing("2026-12-29T14:00Z", "2026-12-29")["before_0900_et"]   # 09:00:00 ET is not before 09:00


def test_eta_warns_when_the_replay_cannot_finish_by_0900():
    m = _mod()
    e = m.eta("2026-12-29T13:25Z", "2026-12-29", 20, 3)               # started at the 08:25 ET merge: 7 rounds of 10 min + 5
    assert e["minutes"] == 75 and e["finish_et"] == "2026-12-29 09:40 ET" and not e["on_time"]
    assert e["latest_start_et"] == "2026-12-29 07:45 ET"
    assert m.eta("2026-12-28T23:00Z", "2026-12-29", 20, 3)["on_time"]  # the evening before
    assert m.eta("2026-12-29T13:25Z", "2026-12-29", 0, 3)["on_time"]   # everything cached: 5 minutes
