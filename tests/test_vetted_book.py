"""Vetted book weekly forward scorecard (owner 2026-12-04) and New this week: as-of picks use only data before the Monday,
costs applied, identical signals once, Graveyard excluded. Educational only - not financial advice."""
from __future__ import annotations

import pandas as pd

from mcf.report import dash_refresh as DR
from mcf.report import new_setups as NS
from mcf.report import vetted_book as VB

BAR = {"t": {"trades": 4, "sessions": 2}}


def _lots(rows):
    """rows: (setup, date, r[, account[, symbol[, minute]]])"""
    out = []
    for i, x in enumerate(rows):
        s, d, r = x[:3]
        acct = x[3] if len(x) > 3 else "testing2"
        sym = x[4] if len(x) > 4 else f"S{i}"
        out.append({"strategy": s, "symbol": sym, "date": d, "entry_time": f"{d}T10:{(x[5] if len(x) > 5 else i % 60):02d}",
                    "account": acct, "r": r})
    return VB.prepare(pd.DataFrame(out))


def _history(extra=()):
    # A: 4 good trades over 2 sessions in the week of 11-02 -> vetted at Monday 11-09
    rows = [("A", "2026-11-02", 1.0), ("A", "2026-11-02", 0.5), ("A", "2026-11-03", 0.5), ("A", "2026-11-03", 0.2),
            ("A", "2026-11-10", -1.0), ("A", "2026-11-11", 2.0), ("A", "2026-11-12", -0.5),
            ("B", "2026-11-10", 0.3)]
    return _lots(rows + list(extra))


def test_asof_pick_excludes_future_data():
    # B earns a great record only from 11-10 on: it must NOT be in the 11-09 group, even though the full record qualifies
    fut = [("B", d, 3.0) for d in ("2026-11-10", "2026-11-11", "2026-11-12", "2026-11-13")]
    lots = _history(fut)
    assert VB.picks(lots, "2026-11-09", 4, 2) == ["A"]
    assert "B" not in VB.picks(lots, "2026-11-10", 4, 2)          # a lot dated on the Monday itself is not "before"
    assert set(VB.picks(lots, "2026-11-16", 4, 2)) == {"A", "B"}  # known by the next Monday
    doc = VB.build(lots, "2026-11-13", bars=BAR)
    wk = {w["week"]: w for w in doc["bars"]["t"]["weeks"]}
    assert list(wk) == ["2026-11-09"]                            # no setup vetted before the 11-02 week
    w = wk["2026-11-09"]
    assert [m["setup"] for m in w["members"]] == ["A"]
    assert w["week_r"] == 0.5 and w["trades"] == 3               # only A's lots that week
    assert w["sessions"] == 4 and w["days"][-1] == {"date": "2026-11-13", "trades": 0, "r": 0.0}   # flat day counted
    assert w["week_r_exbest"] == -1.5 and w["worst_day"] == -1.0 and w["green_days"] == 1
    assert w["complete"] is True


def test_bar_needs_positive_total_and_exbest():
    one_day = [("C", "2026-11-02", 5.0), ("C", "2026-11-03", -0.2), ("C", "2026-11-03", -0.2), ("C", "2026-11-03", -0.2)]
    lots = _history(one_day)
    assert "C" not in VB.picks(lots, "2026-11-09", 4, 2)          # total > 0 but negative without its best day


def test_costs_applied_when_no_r_column(monkeypatch):
    raw = pd.DataFrame([{"strategy": "A", "symbol": "X", "date": "2026-11-20", "entry_time": "2026-11-20T10:00",
                         "account": "testing", "r_multiple": 1.0}])
    seen = {}

    def fake_cost(df, cfg):
        seen["called"] = True
        return df["r_multiple"] - 0.07

    monkeypatch.setattr("mcf.costs.cost_r_lr8", fake_cost)
    x = VB.prepare(raw, cfg={})
    assert seen.get("called") and abs(float(x["r"].iloc[0]) - 0.93) < 1e-9


def test_dedupe_and_graveyard_excluded():
    rows = [("A", "2026-11-02", 1.0, "testing", "X", 5), ("A", "2026-11-02", 1.0, "testing2", "X", 5),   # same signal twice
            ("A", "2026-11-02", 9.0, "graveyard", "Y", 7)]
    x = _lots(rows)
    assert len(x) == 1 and float(x["r"].sum()) == 1.0


def test_week_in_progress_marked():
    lots = _history()
    doc = VB.build(lots, "2026-11-11", bars=BAR)
    w = doc["bars"]["t"]["weeks"][-1]
    assert w["week"] == "2026-11-09" and w["complete"] is False and w["week_r"] == 1.0
    assert doc["source"] == "Live" and "not financial advice" in doc["disclaimer"]


def test_new_setups():
    t = pd.DataFrame([{"strategy": "OLD", "date": "2026-11-01", "r": 1.0}, {"strategy": "NEW", "date": "2026-12-02", "r": -0.5},
                      {"strategy": "NEW", "date": "2026-12-03", "r": 0.25}, {"strategy": "GENX", "date": "2026-12-03", "r": 1.0}])
    asg = {"labels": {"testingd": "Testing D"}, "setups": {
        "OLD": {"accounts": ["testingd"], "since": "2026-12-01 16:05 ET", "from": ["testinge"]},
        "NEW": {"accounts": ["testingd"], "since": "2026-12-01 16:05 ET", "from": None},
        "FRESH": {"accounts": ["testingd"], "since": "2026-12-03 16:05 ET", "from": None},
        "GENX": {"accounts": ["gen"], "since": "2026-12-02 16:05 ET", "from": None},
        "GYX": {"accounts": ["graveyard"], "since": "2026-12-02 16:05 ET", "from": None}}}
    d = NS.build(t, asg, {"NEW": {"name": "New one"}}, "2026-12-04")
    got = {r["setup"]: r for r in d["setups"]}
    assert set(got) == {"NEW", "FRESH"}
    assert got["NEW"]["trades"] == 2 and got["NEW"]["total_r"] == -0.25 and got["NEW"]["name"] == "New one"
    assert got["FRESH"]["trades"] == 0 and got["FRESH"]["first_live"] is None
    assert [m["setup"] for m in d["moved"]] == ["OLD"]


def test_decision_links_point_to_research_branch(tmp_path):
    cards = [{"link": "research/only_on_research.md"}, {"link": "https://x"}, {"link": "README.md"}]
    (tmp_path / "README.md").write_text("x")
    out = DR.fix_links(cards, "br", root=tmp_path)
    assert out[0]["link"] == DR.REPO_URL + "br/research/only_on_research.md"
    assert out[1]["link"] == "https://x" and out[2]["link"] == "README.md"


# ---------------------------------------------------------------------- path-to-live contender bar (Virtual Primary book)
def _contender_lots(extra=()):
    """C: 16 regime-clean sessions x 4 lots, steady small wins with one red lot a day -> passes step 1 by 12-28.
    D: same reps but one big day carries it (best-day share >= 50%) -> fails. E: a pre-ARENA record only -> never counts."""
    days = pd.bdate_range("2026-12-02", periods=16).strftime("%Y-%m-%d")
    rows = []
    for k, d in enumerate(days):
        rows += [("C", d, 0.9, "testing2", f"C{k}a", 1), ("C", d, 0.7, "testing2", f"C{k}b", 2),
                 ("C", d, 0.5, "testing2", f"C{k}c", 3), ("C", d, -0.5 - 0.05 * (k % 3), "testing2", f"C{k}d", 4)]
        big = 30.0 if k == 0 else -0.05
        rows += [("D", d, big, "testinge", f"D{k}a", 5)] + [("D", d, 0.01, "testinge", f"D{k}{j}", 6 + j) for j in range(3)]
    rows += [("E", d, 1.0, "testingd", f"E{k}", 9) for k, d in enumerate(pd.bdate_range("2026-10-01", periods=20).strftime("%Y-%m-%d"))]
    return _lots(rows + list(extra))


def test_contender_bar_regime_clean_and_one_day_check():
    lots = _contender_lots()
    assert VB.contender_picks(lots, "2026-12-21") == []                       # 13 sessions so far: below the 15-session bar
    assert VB.contender_picks(lots, "2026-12-28") == ["C"]                    # 16 sessions, 64 trades: C passes, D is a 1-day record
    tb = VB.contender_table(lots, "2026-12-28")
    assert "E" not in tb.index                                                # pre-ARENA lots never count
    assert tb.at["D", "best_share"] >= 0.5 and not tb.at["D", "passes"]
    assert tb.at["C", "day_t"] >= 1.5 and tb.at["C", "shrunk"] > 0


def test_contender_bar_in_build_and_control():
    lots = _contender_lots([("C", "2026-12-28", 0.5, "testing2", "Cx", 1), ("D", "2026-12-28", -0.2, "testinge", "Dx", 2)])
    doc = VB.build(lots, "2026-12-28", now="t")
    c = doc["bars"][VB.CONTENDER]
    assert c["kind"] == VB.CONTENDER and c["since"] == VB.ARENA
    assert [w["week"] for w in c["weeks"]] == ["2026-12-28"]                  # weeks before the first contender are skipped
    w = c["weeks"][0]
    assert [m["setup"] for m in w["members"]] == ["C"] and w["week_r"] == 0.5
    assert w["control"]["pool"] == 2 and 0 <= w["control"]["pctile"] <= 100
    assert set(doc["bars"]) == {"30/15", "20/8", VB.CONTENDER}
