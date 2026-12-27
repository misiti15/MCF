"""Weekly Session replay refresh (research/replay_weekly/run.py, owner 2026-12-17): the leaderboard list, the
partial-pack guard and the per-setup figures (wo_best = avg R w/o best day). Educational only - not financial advice."""
import importlib.util
import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def _mod():
    spec = importlib.util.spec_from_file_location("replay_weekly_run", ROOT / "research" / "replay_weekly" / "run.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules["replay_weekly_run"] = m
    spec.loader.exec_module(m)
    return m


def test_leaderboard_list(tmp_path):
    m = _mod()
    (tmp_path / "docs" / "live").mkdir(parents=True)
    (tmp_path / "docs" / "live" / "assignments.json").write_text(json.dumps(
        {"accounts": {"primary": ["A", "B"], "graveyard": ["G"], "testingf": ["C"]}}))
    assert m.leaderboard(tmp_path) == {"primary": ["A", "B"], "testingf": ["C"]}
    assert "graveyard" in m.leaderboard(tmp_path, graveyard=True)


def test_partial_pack_is_skipped(tmp_path, monkeypatch):
    m = _mod()
    monkeypatch.setattr(m.store, "PACKS", tmp_path)
    df = pd.DataFrame({"symbol": ["X"], "ts": [pd.Timestamp("2026-12-15 15:00", tz="UTC")], "open": [1.0],
                       "high": [1.0], "low": [1.0], "close": [1.0], "volume": [10]})
    m.store.write_pack(df, tmp_path / "1min-2026-12-15.parquet", {"fetched_at": "2026-12-15 10:44:41-05:00"})
    m.store.write_pack(df, tmp_path / "1min-2026-12-16.parquet", {"fetched_at": "2026-12-16 17:34:51-05:00"})
    ok, why = m.pack_complete(date(2026, 12, 15))
    assert not ok and "partial" in why
    assert m.pack_complete(date(2026, 12, 16)) == (True, "")
    assert m.pack_complete(date(2026, 12, 14))[0] is False          # no pack
    # half day (13:00 close): a pack fetched after 13:05 is complete
    m.store.write_pack(df, tmp_path / "1min-2026-12-24.parquet", {"fetched_at": "2026-12-24 14:10:00-05:00"})
    assert m.pack_complete(date(2026, 12, 24)) == (True, "")


def test_stats_wo_best():
    m = _mod()
    x = pd.DataFrame({"day": ["d1", "d1", "d2", "d3"], "r": [2.0, 1.0, -0.5, 0.1], "setup": "A"})
    st = m.stats_of(x)
    assert st["trades"] == 4 and st["sessions"] == 3
    assert abs(st["avg_r"] - 0.65) < 1e-9
    assert abs(st["wo_best"] - (-0.2)) < 1e-9                         # d1 (+3R) left out: (-0.5 + 0.1) / 2
    assert st["date"] == "d3"
