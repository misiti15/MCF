"""WK-03a / WK-07: journal size alarm thresholds, projected cross date, ops line, EOD annotation."""
import datetime as dt
import sqlite3

import yaml

from mcf.report import ops_health as OH

MB = OH.MB
DAY = dt.date(2027, 1, 4)   # a Monday


def test_thresholds():
    assert OH.size_status(80_121_856) == "ok"
    assert OH.size_status(85 * MB - 1) == "ok"
    assert OH.size_status(85 * MB) == "warn"
    assert OH.size_status(92 * MB - 1) == "warn"
    assert OH.size_status(92 * MB) == "fault"
    assert OH.size_status(120 * MB) == "fault"
    assert OH.size_status(None) == "unknown"
    assert (OH.WARN_MB, OH.FAULT_MB, OH.LIMIT_MB) == (85.0, 92.0, 100.0)
    assert OH.LIMIT_MB * MB < 100 * 1024 * 1024        # every threshold errs early vs GitHub's 100 MiB


def test_all_ten_state_branches():
    assert len(OH.BRANCHES) == 10
    wf = yaml.safe_load(open(OH.ROOT / ".github" / "workflows" / "eod.yml"))
    assert set(wf["jobs"]["report"]["strategy"]["matrix"]["account"]) == set(OH.BRANCHES)
    from mcf.report.arena_reps import BRANCHES
    assert BRANCHES == OH.BRANCHES


def test_projected_cross_date_skips_weekends():
    assert OH.add_sessions(dt.date(2027, 1, 1), 1) == dt.date(2027, 1, 4)      # Friday -> Monday
    # 80 MB, +1.5 MB / session -> 14 sessions (ceil 13.33) from Monday 01-04 = Friday 01-22
    assert OH.projected_cross(80 * MB, 1.5, DAY) == dt.date(2027, 1, 22)
    assert OH.projected_cross(101 * MB, 1.5, DAY) == DAY


def test_growth_measured_and_assumed():
    assert OH.growth_mb([("2027-01-04", 80 * MB)]) == (OH.ASSUMED_GROWTH_MB, False)
    pts = [("2026-12-30", 78 * MB), ("2026-12-31", 79 * MB), ("2027-01-04", 80 * MB)]
    assert OH.growth_mb(pts) == (1.0, True)
    assert OH.growth_mb([("2026-12-31", 90 * MB), ("2027-01-04", 40 * MB)]) == (OH.ASSUMED_GROWTH_MB, False)  # archived
    many = [(f"2026-11-{d:02d}", d * MB) for d in range(1, 31)]
    assert OH.growth_mb(many) == (1.0, True)


def test_check_and_ops_line():
    hist = {"graveyard": [("2026-12-31", 84 * MB)]}
    res = OH.check({"primary": 27 * MB, "graveyard": 86 * MB, "gen": 93 * MB, "testingd": None}, hist, DAY)
    assert res["primary"]["status"] == "ok" and res["graveyard"]["status"] == "warn" and res["gen"]["status"] == "fault"
    assert res["graveyard"]["growth_mb"] == 2.0 and res["graveyard"]["growth_measured"]
    assert res["graveyard"]["sessions_left"] == 7 and res["graveyard"]["cross_date"] == "2027-01-13"
    assert not res["primary"]["growth_measured"]
    txt = OH.ops_line(res, free_gb=7.5)
    assert "SYSTEM FAULT journal size: gen" in txt and "Journal size warning: graveyard" in txt
    assert "not read for: testingd" in txt and "2027-01-13" in txt
    assert "ALERT | Disk: 7.5 GB free" in txt
    ok = OH.ops_line(OH.check({"primary": 27 * MB, "graveyard": 80 * MB}, None, DAY), free_gb=21.0)
    assert "ALERT" not in ok and "largest graveyard journal.db 80.0 MB" in ok and "2027-01-22" in ok
    assert "FYI | Disk: 21.0 GB free." in ok


def test_history_roundtrip(tmp_path):
    h = tmp_path / "sizes.jsonl"
    OH.append_history("2027-01-04", {"graveyard": 80 * MB, "gen": None}, h)
    OH.append_history("2027-01-05", {"graveyard": 81 * MB}, h)
    OH.append_history("2027-01-05", {"graveyard": 82 * MB}, h)      # re-run replaces the day's row
    assert len(h.read_text().splitlines()) == 2
    assert OH.read_history(h) == {"graveyard": [("2027-01-04", 80 * MB), ("2027-01-05", 82 * MB)]}


def test_eod_annotations(tmp_path, capsys, monkeypatch):
    monkeypatch.delenv("MCF_ALERT_WEBHOOK", raising=False)
    sqlite3.connect(tmp_path / "journal.db").close()
    (tmp_path / "journal.db").write_bytes(b"\0" * 1000)
    assert OH.eod(str(tmp_path), "primary")["primary"]["status"] == "ok"
    assert "::" not in capsys.readouterr().out
    monkeypatch.setattr(OH, "MB", 10)                                # 1000 bytes = 100 "MB" -> fault
    r = OH.eod(str(tmp_path), "graveyard")["graveyard"]
    assert r["status"] == "fault" and r["pushed"] is False
    assert "::error title=MCF graveyard journal-size::" in capsys.readouterr().out
    monkeypatch.setattr(OH, "MB", 11.5)                              # ~87 "MB" -> warn
    assert OH.eod(str(tmp_path), "gen")["gen"]["status"] == "warn"
    assert "::warning title=MCF gen journal-size::" in capsys.readouterr().out
    assert OH.eod(str(tmp_path / "missing"), "gen")["gen"]["status"] == "unknown"
