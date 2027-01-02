"""HK-0102 report-only columns: (1) target exits as a share of lots that HAVE a target, with SPY's 09:50->15:55 range
beside it (EOD report + Daily Brief; GW10 proposal 1); (2) per-pick 2-year-screen best-day share, avg R w/o top 2 days
and day-clustered t in the Setup Generator run report (GW6 P2), without changing pick selection.
Educational only — not financial advice."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from mcf.report import targets as T

ROOT = Path(__file__).resolve().parents[1]


def _lots():
    return pd.DataFrame({"date": ["2026-12-30"] * 4 + ["2026-12-31"] * 2,
                         "target": [10.5, 11.0, None, None, 9.0, None],
                         "exit_reason": ["target", "stop", "flatten", "stop", "stop", "flatten"]})


def test_target_stats_split_all_lots_and_target_lots():
    st = T.target_stats(_lots()[lambda x: x.date == "2026-12-30"])
    assert st["lots"] == 4 and st["with_target"] == 2 and st["no_target"] == 2 and st["target_exits"] == 1
    assert st["share_all"] == 0.25 and st["share_of_target_lots"] == 0.5
    line = T.line(st, 0.853)
    assert "1 of 4 lots (25%)" in line and "1 of the 2 lots that have a target (50%)" in line
    assert "SPY 09:50→15:55 range 0.85%" in line
    assert "not available" in T.line(st, None)
    empty = T.target_stats(_lots().iloc[0:0])
    assert empty["share_of_target_lots"] is None and "no closed lots" in T.line(empty, None)
    none_t = T.target_stats(pd.DataFrame({"target": [None], "exit_reason": ["stop"]}))
    assert none_t["share_of_target_lots"] is None and "no lot had a target" in T.line(none_t, 1.0)


def _spy(day="2026-12-30", hi_at="11:00", lo_at="14:00"):
    ts = pd.date_range(f"{day} 09:30", f"{day} 15:59", freq="1min", tz="America/New_York")
    b = pd.DataFrame({"open": 100.0, "high": 100.1, "low": 99.9, "close": 100.0, "volume": 1.0}, index=ts)
    b.loc[ts < pd.Timestamp(f"{day} 09:50", tz="America/New_York"), ["high", "low"]] = [105.0, 95.0]  # excluded
    b.loc[pd.Timestamp(f"{day} {hi_at}", tz="America/New_York"), "high"] = 100.6
    b.loc[pd.Timestamp(f"{day} {lo_at}", tz="America/New_York"), "low"] = 99.6
    b.loc[pd.Timestamp(f"{day} 15:58", tz="America/New_York"), "high"] = 110.0                      # after 15:55
    return b


def test_spy_range_uses_0950_to_1555_only():
    r = T.spy_ranges(_spy())
    assert r == {"2026-12-30": pytest.approx(1.0, abs=1e-6)}      # (100.6 - 99.6) / 100 = 1.00%
    both = T.spy_ranges(pd.concat([_spy("2026-12-30"), _spy("2026-12-31")]))
    assert set(both) == {"2026-12-30", "2026-12-31"}
    assert T.spy_ranges(None) == {}


def test_history_labels_exact_dates():
    h = T.history(_lots(), {"2026-12-30": 0.51}, "2026-12-31")
    assert [x["date"] for x in h] == ["2026-12-30", "2026-12-31"]
    assert h[0]["spy_range_pct"] == 0.51 and h[1]["spy_range_pct"] is None and h[1]["share_of_target_lots"] == 0.0


def _journal(tmp_path):
    from mcf.journal import Journal

    j = Journal(str(tmp_path / "j.db"))
    rid = j.get_or_create_run("paper", "MCF Update (live paper)")
    base = {"symbol": "AAA", "strategy": "S1", "side": 1, "signal_time": "2026-12-30 10:00:00-05:00",
            "entry_time": "2026-12-30 10:00:00-05:00", "exit_time": "2026-12-30 11:00:00-05:00", "entry": 100.0,
            "stop": 99.0, "shares": 10, "pnl": 10.0, "r_multiple": 1.0, "meta": ""}
    rows = [dict(base, date="2026-12-30", target=101.0, exit=101.0, exit_reason="target"),
            dict(base, date="2026-12-30", target=101.0, exit=99.0, exit_reason="stop", pnl=-10.0, r_multiple=-1.0),
            dict(base, date="2026-12-30", target=None, exit=100.5, exit_reason="flatten", pnl=5.0, r_multiple=0.5)]
    j.add_trades(rid, pd.DataFrame(rows))
    return j, rid


def test_eod_report_shows_target_line(tmp_path):
    from mcf.report import eod

    j, rid = _journal(tmp_path)
    rep = eod.build(j, rid, "2026-12-30", _spy(), None, spy_hist=_spy())
    h = rep["html"]
    assert "Target exits</h3>" in h and "1 of the 2 lots that have a target (50%)" in h
    assert "SPY 09:50→15:55 range 1.00%" in h and "Lots with a target" in h and "2026-12-30" in h
    assert "Educational only — not financial advice" in h
    # no SPY bars: the line still renders, range marked unavailable
    assert "range not available" in eod.build(j, rid, "2026-12-30", None, None)["html"]


def test_brief_shows_target_line(tmp_path):
    from mcf.report.brief import build_brief

    j, _ = _journal(tmp_path)
    subject, text, html_body = build_brief(j, "2026-12-30", "paper", spy_bars=_spy())
    assert "1 of the 2 lots that have a target (50%)" in text and "SPY 09:50→15:55 range 1.00%" in text
    assert "lots that have a target" in html_body and "Educational only — not financial advice." in text


def _panel():
    class P:
        pass

    p = P()
    n = 12
    p.a = {"tod": np.array([950, 1000, 1010] * 4, np.int16), "adv20": np.full(n, 1e8, np.float32),
           "spy_fo": np.full(n, 0.5, np.float32), "rsi2": np.array([50, 5, 5] * 4, np.float16),
           "r_long_t1s1": np.array([0, 3, 1, 0, -1, 1, 0, 1, -1, 0, 0.5, 1], np.float32)}
    p.sd = np.repeat(np.arange(4), 3).astype(np.int32)
    p.day = np.repeat(np.arange(4), 3).astype(np.int32)
    p.split = np.array([0] * 6 + [1] * 6, np.int8)
    p.day_regime = np.array([2, 0, 2, 0], np.int8)
    p.n_days, p.n_days_split = 4, [2, 2]
    p.control = lambda out, idx: np.zeros(len(idx))
    return p


def test_generator_pick_robust_columns():
    from mcf.research.generator import screen as S
    from mcf.research.generator.spec import Spec

    s = Spec("long", "OPEN", "t1s1", 20e6, [("spy_fo", ">", 0.0), ("rsi2", "<=", 10.0)])
    rb = S.robust_stats(_panel(), s)
    # first qualifying bar per symbol-day: R = [3, -1, 1, 0.5] on days 0..3, total 3.5
    assert rb["source"] == "2-year screen" and rb["n"] == 4 and rb["days"] == 4
    assert rb["best_day_share"] == pytest.approx(3 / 3.5, abs=1e-3)
    assert rb["avg_r_wo_best_day"] == pytest.approx(0.5 / 3, abs=1e-4)
    assert rb["avg_r_wo_top2_days"] == pytest.approx(-0.5 / 2, abs=1e-4)
    from mcf.analytics.robust import day_t

    assert rb["day_t"] == pytest.approx(round(day_t([3, -1, 1, 0.5]), 2))
    # report only: evaluate() / rank() output is unchanged by the new columns
    assert "robust" not in S.evaluate(_panel(), s) and "best_day_share" not in S.evaluate(_panel(), s)


def test_generator_pick_selection_code_does_not_read_robust():
    src = (ROOT / "mcf/research/generator/screen.py").read_text()
    for fn in ("def rank(", "def pick(", "def _pick_pass("):
        body = src.split(fn, 1)[1].split("\ndef ", 1)[0]
        assert "robust" not in body
    ap = (ROOT / "mcf/research/generator/apply.py").read_text()
    assert ap.index("S.pick(") < ap.index("S.robust_stats(")
