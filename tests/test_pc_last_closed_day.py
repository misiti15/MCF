"""last_closed_day (2026-12-15): a primary-candidates run during a session must not stamp the running session as closed
(the dashboard's live Today row shows only for a session newer than the file's asof). Educational only - not financial advice."""
import pandas as pd

from mcf.report.primary_candidates import last_closed_day

ET = "America/New_York"
D = ["2026-12-11", "2026-12-14", "2026-12-15"]


def test_mid_session_uses_prior_session():
    assert last_closed_day(D, pd.Timestamp("2026-12-15 10:49", tz=ET)) == "2026-12-14"


def test_after_close_uses_today():
    assert last_closed_day(D, pd.Timestamp("2026-12-15 16:55", tz=ET)) == "2026-12-15"


def test_next_morning_uses_latest():
    assert last_closed_day(D, pd.Timestamp("2026-12-16 06:30", tz=ET)) == "2026-12-15"


def test_weekend_and_empty():
    assert last_closed_day(["2026-12-11"], pd.Timestamp("2026-12-12 11:00", tz=ET)) == "2026-12-11"
    assert last_closed_day([], pd.Timestamp("2026-12-15 10:00", tz=ET)) == "2026-12-15"
