"""Primary candidates card (owner 2026-12-02): group selection (eligibility, N, Graveyard excluded), window sums, rule-change
notes, membership tracking and the dashboard wiring / ARENA labels. Report only. Educational only - not financial advice."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from mcf.report import primary_candidates as PC

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "docs" / "live" / "index.html").read_text()


def _trades(spec, account="testing2"):
    """spec: {(setup, date): [r, ...]} -> live lots (entry minutes in order)."""
    rows = []
    for (s, d), rs in spec.items():
        acct = account(s) if callable(account) else account
        for i, r in enumerate(rs):
            rows.append({"account": acct, "strategy": s, "symbol": f"S{i}", "date": d,
                         "entry_time": f"{d} 10:{i // 60:02d}:{i % 60:02d}", "r": r})
    return pd.DataFrame(rows)


def _assign(live: dict, setups: dict | None = None):
    acc = {}
    for s, a in live.items():
        acc.setdefault(a, []).append(s)
    return {"accounts": acc, "setups": setups or {}}


DAYS = ["2026-11-24", "2026-11-25", "2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03"]


def _even(setup, r_per_day, n_per_day=5, days=DAYS):
    return {(setup, d): [r_per_day / n_per_day] * n_per_day for d in days}


def test_eligibility_rules_and_top_n():
    spec = {}
    for k, r in enumerate([3.0, 2.5, 2.0, 1.5, 1.0, 0.8]):          # A0..A5 eligible, best C20 first
        spec.update(_even(f"A{k}", r))
    spec.update(_even("LOW", 5.0, n_per_day=3))                      # 18 trades < 20: low rep
    spec.update({("ONE", d): [0.0] * 5 for d in DAYS[:-1]})            # carried by one day: w/o best day = 0
    spec[("ONE", DAYS[-1])] = [20.0] * 5
    spec.update(_even("GYO", 4.0))                                    # Graveyard-origin
    spec.update(_even("OFF", 4.0))                                    # not live now
    spec.update(_even("GUEST", 0.5))                                  # Graveyard guest home: eligible
    live = {s: "testing2" for s in ["A0", "A1", "A2", "A3", "A4", "A5", "LOW", "ONE", "GYO", "GUEST"]}
    live["A2"] = "primary"
    setups = {"GYO": {"accounts": ["livelab"], "from": ["graveyard"]},
              "GUEST": {"accounts": ["testinge"], "from": ["graveyard"], "guest": {"account": "graveyard"}}}
    asg = _assign(live, setups)
    asg["accounts"].setdefault("graveyard", []).append("OFF")          # live only in the Graveyard -> not eligible
    el = PC.eligibility(PC.per_setup(PC.C20.lots_frame(_trades(spec))), asg)
    assert set(el[el.eligible].index) == {"A0", "A1", "A2", "A3", "A4", "A5", "GUEST"}
    assert "< 20 live trades" in el.at["LOW", "why_not"]
    assert "avg R w/o best day <= 0" in el.at["ONE", "why_not"]
    assert el.at["GYO", "why_not"] == ["Graveyard-origin"]
    assert "not live outside the Graveyard" in el.at["OFF", "why_not"]
    assert PC.members(el, 3) == ["A0", "A1", "A2"] and PC.members(el, 5) == ["A0", "A1", "A2", "A3", "A4"]
    assert len(PC.members(el, 12)) == 7


def test_graveyard_lots_never_count():
    spec = _even("X", 1.0)
    t = pd.concat([_trades(spec, "testing2"), _trades({("X", "2026-12-03"): [-50.0] * 30}, "graveyard")])
    doc = PC.build(t, _assign({"X": "testing2"}), "2026-12-03", ledger=[], now="t")
    assert doc["lots"] == 30 and doc["groups"]["10"]["windows"]["all"]["r"] == pytest.approx(6.0)


def test_window_sums_green_days_and_best_day():
    spec = {("A", "2026-11-24"): [1.0] * 20, ("A", "2026-11-30"): [-0.2] * 5, ("A", "2026-12-01"): [0.4] * 5,
            ("A", "2026-12-02"): [0.1] * 5, ("B", "2026-12-01"): [0.2] * 5, ("B", "2026-12-02"): [0.3] * 25}
    doc = PC.build(_trades(spec), _assign({"A": "primary", "B": "explore1"}), "2026-12-02", ledger=[], now="t", n_default=10)
    w = doc["groups"]["10"]["windows"]
    assert sorted(doc["groups"]["10"]["members"]) == ["A", "B"]
    assert w["today"]["r"] == pytest.approx(8.0) and w["today"]["trades"] == 30 and w["today"]["green"] == 1
    assert w["today"]["r_per_setup"] == pytest.approx(4.0)
    assert w["week"]["r"] == pytest.approx(10.0) and w["week"]["sessions"] == 3 and w["week"]["green"] == 2  # Mon 11-30 ..
    assert w["week"]["best_day"] == "2026-12-02" and w["week"]["r_wo_best"] == pytest.approx(2.0)
    assert w["month"]["r"] == pytest.approx(11.0) and w["month"]["sessions"] == 2                            # 12-01 ..
    assert w["arena"]["r"] == pytest.approx(8.0) and w["arena"]["sessions"] == 1                             # 12-02 ..
    assert w["all"]["r"] == pytest.approx(30.0) and w["all"]["best_day"] == "2026-11-24"
    assert w["all"]["r_wo_best"] == pytest.approx(10.0) and w["all"]["one_day"] is True                      # 20 of 30R
    assert w["all"]["avg_r_wo_best"] == pytest.approx(10.0 / 45, abs=1e-3)
    a = next(x for x in doc["setups"] if x["setup"] == "A")
    assert a["accounts"] == [{"key": "primary", "label": "Testing H", "former": "Primary until 12-01"}]
    assert a["windows"]["week"] == {"r": pytest.approx(1.5), "trades": 15}


def test_rule_change_notes_by_window():
    led = [{"effective": "2026-12-02", "kind": "risk", "code": "ARENA-U2", "title": "ARENA-U2: one rulebook"},
           {"effective": "2026-12-02", "kind": "reporting", "title": "C20 board (display)"},        # not a rule change
           {"effective": "2026-12-02", "kind": "process", "code": "ARENA-RETIRE", "title": "names"},  # display rename
           {"effective": "2026-11-30", "kind": "setup", "code": "ETF-STOP50", "title": "half stop"},
           {"effective": "2026-11-25", "kind": "move", "title": "GYH moves (owner 11-19): 9 setups"},
           {"effective": "2026-12-04", "kind": "filter", "code": "NEXT", "title": "tomorrow"}]
    doc = PC.build(_trades(_even("A", 1.0)), _assign({"A": "testing2"}), "2026-12-02", ledger=led, now="t")
    n = doc["rule_notes"]
    assert n["today"]["count"] == 1 and n["today"]["text"] == "12-02: ARENA-U2"
    assert n["week"]["text"] == "12-02: ARENA-U2; 11-30: ETF-STOP50"
    assert n["arena"]["count"] == 1 and n["month"]["count"] == 1
    assert n["all"]["count"] == 3 and n["all"]["text"] == "12-02: ARENA-U2; +2 earlier dates (2 changes)"   # all-time: compact
    assert n["all"]["dates"][-1]["codes"] == ["GYH moves"]
    assert n["next"]["text"] == "12-04: NEXT"
    assert PC.rule_notes(led, "2026-11-01", "2026-12-31", max_dates=1)["text"].endswith("+3 earlier dates (3 changes)")


def test_membership_change_tracking():
    t = _trades({**_even("A", 2.0), **_even("B", 1.0)})
    asg = _assign({"A": "testing2", "B": "testing2"})
    d1 = PC.build(t, asg, "2026-12-03", ledger=[], now="d1")
    assert d1["membership"]["10"]["first_run"] and d1["membership"]["10"]["changed"] == "d1"
    d2 = PC.build(t, asg, "2026-12-03", ledger=[], prev=d1, now="d2")
    assert d2["membership"]["10"]["changed"] == "d1"                     # same members: unchanged
    d3 = PC.build(t, _assign({"A": "testing2"}), "2026-12-04", ledger=[], prev=d2, now="d3")
    m = d3["membership"]["10"]
    assert m["changed"] == "d3" and m["removed"] == ["B"] and m["added"] == [] and not m["first_run"]


def test_n_choices_and_config_default():
    doc = PC.build(_trades(_even("A", 1.0)), _assign({"A": "testing2"}), "2026-12-03", ledger=[], now="t", n_default=7)
    assert doc["choices"] == [5, 7, 8, 10, 12] and doc["n_default"] == 7
    assert PC.config_n() == 10    # config/default.yaml report.primary_candidates_n
    assert "Educational only" in doc["disclaimer"] and "≥ 20 live trades" in doc["definition"]


def test_dashboard_card_and_arena_labels():
    i = HTML.index('<div class="card" id="glance"')
    card = HTML[i:HTML.index("<!-- Total trades per day", i)]
    assert "<h2>Primary candidates" in card and "At a glance</h2>" not in card
    assert "../live/primary_candidates.json" in card and "Educational only — not financial advice" in card
    for k in ("Today", "This week", "This month", "Since ARENA", "All-time live"):
        assert k in card or k in json.dumps(PC.windows("2026-12-02", "2026-10-06")), k
    assert "W/o best day" in card and "Rule changes in window" in card and "1 day" in card
    assert "MCF Primary vs MarcoFlow" not in HTML and "Primary green-day streak" not in HTML
    assert "Today (On Deck)" not in HTML and "Testing G (On Deck until 12-01)" in HTML
    # the committed file carries every toggle choice
    d = json.loads((ROOT / "docs" / "live" / "primary_candidates.json").read_text())
    assert {str(n) for n in d["choices"]} <= set(d["groups"]) and "Educational only" in d["disclaimer"]


def test_progress_weekly_rows_and_walk_forward_top():
    """Owner 2026-12-03 Progress since MarcoFlow: weekly rows; the top N uses only lots before the week (no hindsight)."""
    import pandas as pd
    from mcf.report import primary_candidates as P
    rows = []
    for i, d in enumerate(pd.bdate_range("2026-11-02", "2026-11-13")):
        for k in range(4):                                                         # 20 "good" lots in week 1
            rows.append({"setup": "good", "date": d.strftime("%Y-%m-%d"), "ord": f"{k}", "r": 0.5 if k else -0.2, "account": "testing"})
            if k < 3:
                rows.append({"setup": "late", "date": d.strftime("%Y-%m-%d"), "ord": f"{k}", "r": 0.3, "account": "testing"})
    lots = pd.DataFrame(rows)
    lots = lots[~((lots.setup == "late") & (lots.date < "2026-11-09"))].reset_index(drop=True)
    out = P.progress(lots, n=10)
    assert [w["week"] for w in out] == ["2026-11-02", "2026-11-09"]
    assert out[0]["proven_at_start"] == 0 and out[0]["top"]["size"] == 0
    w2 = out[1]
    assert w2["proven_at_start"] == 1 and w2["top"]["size"] == 1                 # "late" had no history before 11-09
    assert w2["top"]["trades"] == 20 and w2["trades"] == 35
    assert w2["setups"] == 2 and w2["setups_positive"] == 2 and w2["green_sessions"] == 5


def test_account_sim_walk_forward_books_and_buying_power():
    """Owner 2026-12-04 $100,000 account test: tradeable books use walk-forward picks only, hindsight is flagged, risk
    compounds on the start-of-day balance and open positions are capped at SIM_BP x the balance."""
    rows = []
    for d in pd.bdate_range("2026-11-02", "2026-11-13"):
        ds = d.strftime("%Y-%m-%d")
        for k in range(4):
            rows.append({"account": "testing", "strategy": "good", "symbol": f"G{k}", "date": ds,
                         "entry_time": f"{ds} 14:{10 + k}", "exit_time": f"{ds} 14:{11 + k}",
                         "entry": 100.0, "stop": 99.0, "r": 0.5 if k else -0.2})
            rows.append({"account": "testing", "strategy": "late", "symbol": f"L{k}", "date": ds,
                         "entry_time": f"{ds} 15:{10 + k}", "exit_time": f"{ds} 15:{11 + k}",
                         "entry": 100.0, "stop": 99.0, "r": 1.0})
    t = pd.DataFrame(rows)
    t = t[~((t.strategy == "late") & (t.date < "2026-11-09"))].reset_index(drop=True)
    gy = t.iloc[:1].assign(account="graveyard", strategy="ghost", r=50.0)
    lots = PC.C20.lots_frame(t)
    spy = pd.Series([100.0, 101.0, 99.0, 102.0], index=["2026-11-06", "2026-11-09", "2026-11-11", "2026-11-13"])
    a = PC.account_sim(pd.concat([t, gy], ignore_index=True), lots, "2026-11-13", ["good", "late"], spy)
    assert a["start"] == "2026-11-09"                                             # first week with a walk-forward pick
    b = {x["key"]: x for x in a["books"]}
    assert b["top10"]["tradeable"] and not b["hindsight10"]["tradeable"]
    assert b["top10"]["trades"] == 20                                             # "late" had no history before 11-09
    assert b["all"]["trades"] == 40 and b["hindsight10"]["trades"] == 40          # Graveyard "ghost" never counts
    one = b["top10"]["by_risk"]["1"]                                              # 5 days x (+1.3R) at 1% compounding
    assert one["final"] == round(100_000 * 1.013 ** 5) and one["max_dd_pct"] == 0.0 and one["skipped"] == 0
    # 1% risk on a $1 stop of a $100 stock = $100k notional; 4x buying power fits all 4 one-at-a-time trades, but
    # 2% risk ($200k each) still fits one at a time - and a 5th concurrent trade would not
    assert b["top10"]["by_risk"]["2"]["taken"] == 20
    assert a["spy"]["final"] == round(100_000 * 102 / 100) and a["spy"]["max_dd_pct"] == round((99 / 101 - 1) * 100, 1)
    assert 'id="lv-sim"' in HTML and "hindsight — not a result" in HTML


def test_account_sim_buying_power_shrinks_concurrent_trades():
    rows = [{"account": "testing", "strategy": "good", "symbol": f"S{i}", "date": d.strftime("%Y-%m-%d"),
             "entry_time": f"{d:%Y-%m-%d} 14:30", "exit_time": f"{d:%Y-%m-%d} 15:30", "entry": 100.0, "stop": 99.0,
             "r": 1.0} for d in pd.bdate_range("2026-11-02", "2026-11-10") for i in range(5)]
    t = pd.DataFrame(rows)
    a = PC.account_sim(t, PC.C20.lots_frame(t), "2026-11-10", ["good"])
    day1 = PC._sim_book(t[t.date == "2026-11-09"].assign(
        et=pd.Timestamp("2026-11-09 14:30"), xt=pd.Timestamp("2026-11-09 15:30"), rps=1.0), 1.0)
    assert day1["taken"] == 4 and day1["skipped"] == 1                            # 4 x $100k fills 4x buying power
    assert day1["final"] == 104_000
    assert a["spy"] is None


# ------------------------------------------------------------------- Winning setups (owner 2026-12-04, four levels)
from mcf.report import winning_setups as WS  # noqa: E402


def _lots(spec):
    return pd.DataFrame([{"setup": s, "date": d, "r": r} for (s, d), rs in spec.items() for r in rs])


def test_winning_levels_one_big_day_and_green_rate():
    days = [f"2026-11-{d:02d}" for d in range(2, 18)]           # 16 sessions (Rated bar 30 trades / 15 sessions)
    spec = {}
    spec.update({("steady", d): [0.2, 0.1] for d in days})       # every session green, no big day -> Primary-grade
    spec.update({("bigday", d): [0.02, 0.0] for d in days[1:]})    # one huge day carries it -> Contender only
    spec[("bigday", days[0])] = [10.0, 0.0]
    spec.update({("loser", d): [-0.1, -0.1] for d in days})      # Rated only
    spec.update({("thin", d): [1.0] for d in days[:5]})           # 5 trades -> not Rated
    spec.update({("fewdays", d): [0.3] * 4 for d in days[:10]})  # 40 trades but 10 sessions -> not Rated (BAR-LEVELS)
    lv = WS.levels(WS.setup_stats(_lots(spec)))
    assert lv.loc["steady"].tolist() == [True, True, True, True]
    assert lv.loc["bigday"].tolist() == [True, True, False, False]
    assert lv.loc["loser"].tolist() == [True, False, False, False]
    assert not lv.loc["thin", "rated"]
    assert not lv.loc["fewdays"].any()
    b = WS.setup_stats(_lots(spec))
    assert any(m.startswith("1 day") for m in WS.misses(b.loc["bigday"]))


def test_winning_levels_use_only_trades_up_to_each_day_and_forward_check():
    w1 = ([f"2026-10-{d:02d}" for d in (26, 27, 28, 29, 30)]
          + [f"2026-11-{d:02d}" for d in (2, 3, 4, 5, 6, 9, 10, 11, 12, 13)])  # three weeks before the test week
    test_week = ["2026-11-16", "2026-11-17"]
    spec = {("a", d): [0.3, 0.2] for d in w1}
    spec.update({("a", d): [-1.0, -1.0] for d in test_week})               # a Primary-grade setup that then loses
    lots = _lots(spec)
    doc = WS.build(lots)
    last = doc["weekly"][-1]
    assert last["forward"]["primary"] == {"picked": 1, "traded": 1, "positive": 0, "trades": 4, "r": -4.0}
    before = [d for d in doc["daily"] if d["date"] == "2026-11-13"][0]
    assert before["primary"] == 1 and doc["daily"][0]["rated"] == 0        # 2 trades on day one: not Rated yet


def test_winning_rated_bar_is_30_trades_15_sessions():
    """Owner BAR-LEVELS = "30-15" (2026-12-17): Rated needs >= 30 live trades AND >= 15 sessions traded (config
    report.winning_levels; default = the vetted book's 30/15 bar)."""
    from mcf.report import vetted_book as VB
    assert (WS.MIN_TRADES, WS.MIN_SESSIONS) == (30, 15)
    assert (VB.BARS[VB.DEFAULT_BAR]["trades"], VB.BARS[VB.DEFAULT_BAR]["sessions"]) == (30, 15)
    days = [f"2026-11-{d:02d}" for d in range(1, 31)]
    spec = {("t29", d): [0.1] * 2 for d in days[:14]}            # 28 trades, 14 sessions
    spec[("t29", days[14])] = [0.1]                               # 29 trades, 15 sessions -> not Rated
    spec.update({("s14", d): [0.1] * 3 for d in days[:14]})       # 42 trades, 14 sessions -> not Rated
    spec.update({("ok", d): [0.1] * 2 for d in days[:15]})        # 30 trades, 15 sessions -> Rated
    lv = WS.levels(WS.setup_stats(_lots(spec)))
    assert not lv.loc["t29", "rated"] and not lv.loc["s14", "rated"] and lv.loc["ok", "rated"]


def test_winning_vs_spy_same_sessions_and_capped_risk():
    days = pd.bdate_range("2026-10-01", periods=30).strftime("%Y-%m-%d")
    book = pd.Series([1.0 if i % 2 else -0.5 for i in range(30)], index=days)
    spy = pd.Series([100 * (1.001 ** i) for i in range(30)], index=pd.to_datetime(days))
    v = WS.vs_spy(book, spy)
    assert v["sessions"] == 30 - 1 - WS.VOL_MIN and v["avg_risk_pct"] <= WS.MAX_RISK * 100
    assert v["spy"]["ret_pct"] > 0 and v["book"]["ret_pct"] is not None


def test_winning_card_wired():
    assert 'id="lv-win"' in HTML and "renderWin" in HTML and "Primary-grade" in HTML
    assert "winning" in json.loads((ROOT / "docs" / "live" / "primary_candidates.json").read_text())


def test_picked_before_has_no_hindsight():
    """Owner 2026-12-08: the card leads with the group picked the night before each session. A setup that only becomes a
    member because of today's results must not add today's R to the headline (it does to the hindsight column)."""
    early = DAYS[:-1]
    spec = {}
    spec.update(_even("OLD", 1.0, n_per_day=5, days=early))            # member going into the last day
    spec[("OLD", DAYS[-1])] = [-0.5] * 5                               # loses on the last day
    spec[("NEW", DAYS[-2])] = [0.2] * 5                                # 5 lots before the last day: low rep then
    spec[("NEW", DAYS[-1])] = [1.0] * 20                               # eligible only after the last day
    doc = PC.build(_trades(spec), _assign({"OLD": "testing2", "NEW": "testing2"}), DAYS[-1], ledger=[], now="t",
                   n_default=10)
    g = doc["groups"]["10"]
    assert "NEW" in g["members"]                                       # tonight's group includes NEW ...
    assert g["windows"]["today"]["r"] == pytest.approx(17.5)          # ... hindsight: -2.5 + 20
    assert g["picked_before"]["today"]["r"] == pytest.approx(-2.5)    # ... but last night's group was OLD only
    assert g["picked_before_basis"]["rebuilt"] >= 1
    assert doc["membership_log"][-1]["after"] == DAYS[-1]


def test_picked_before_uses_recorded_membership():
    spec = {}
    spec.update(_even("A", 1.0))
    spec.update(_even("B", 2.0))
    prev = {"asof": DAYS[-2], "groups": {"10": {"members": ["A"]}}}   # the file published after DAYS[-2] had only A
    doc = PC.build(_trades(spec), _assign({"A": "testing2", "B": "testing2"}), DAYS[-1], ledger=[], now="t",
                   n_default=10, prev=prev)
    g = doc["groups"]["10"]
    assert g["picked_before"]["today"]["r"] == pytest.approx(1.0)
    assert g["picked_before_basis"]["recorded"] == 1
    assert [e["after"] for e in doc["membership_log"]] == [DAYS[-2], DAYS[-1]]


def test_vs_spy_percent_side_by_side():
    from mcf.report.primary_candidates import vs_spy
    wk = lambda *e: [{"week": w, "eq": v} for w, v in e]
    books = [{"key": "top10", "label": "Top 10", "tradeable": True,
              "by_risk": {"1": {"final": 110000, "ret_pct": 10.0, "max_dd_pct": -3.0,
                                "weekly": wk(("2026-12-07", 105000), ("2026-12-14", 110000))}}},
             {"key": "hind", "label": "Hindsight", "tradeable": False, "by_risk": {"1": {"final": 1, "ret_pct": 1.0}}}]
    spy = {"final": 102000, "ret_pct": 2.0, "max_dd_pct": -1.0, "weekly": wk(("2026-12-07", 101000), ("2026-12-14", 102000))}
    v = vs_spy(books, spy, "2026-12-07", "2026-12-15")
    assert [b["key"] for b in v["books"]] == ["top10"]          # hindsight never compared with the market
    assert v["books"][0]["gap_pts"] == 8.0
    last = v["weekly"][-1]
    assert last["top10"]["week_pct"] == round((110000 / 105000 - 1) * 100, 1) and last["spy"]["since_pct"] == 2.0
    assert any("8.0 pts ahead of the S&P 500" in l for l in v["lines"])
    assert vs_spy(books, None, "2026-12-07", "2026-12-15")["spy"] is None


def test_failed_spy_fetch_keeps_previous_spy_side(tmp_path, monkeypatch, capsys):
    """Bug fix 2026-12-17: a failed SPY fetch in the scheduled build must not write null over the last good S&P 500
    side; it keeps the previous values, records spy_error and emits a GitHub Actions warning."""
    from mcf.report import solo_spy

    wk = [{"week": "2026-12-07", "eq": 101000}]
    spy = {"final": 102000, "ret_pct": 2.0, "max_dd_pct": -1.0, "weekly": wk}
    books = [{"key": "top10", "label": "Top 10", "tradeable": True,
              "by_risk": {"1": {"final": 110000, "ret_pct": 10.0, "max_dd_pct": -3.0, "weekly": []}}}]
    win_vs = {"start": "2026-12-02", "end": "2026-12-15", "book": {"ret_pct": 3.0}, "spy": {"ret_pct": 2.0}}
    prev = {"asof": "2026-12-15", "spy_asof": "2026-12-15",
            "account_sim": {"start": "2026-12-07", "end": "2026-12-15", "books": books, "spy": spy},
            "winning": {"vs_spy": win_vs}}
    out = tmp_path / "primary_candidates.json"
    out.write_text(json.dumps(prev))
    monkeypatch.setattr(PC, "OUT", out)
    monkeypatch.setattr(PC, "ROOT", tmp_path)
    monkeypatch.setattr(PC, "config_n", lambda: 10)

    def boom(*a, **k):
        raise ModuleNotFoundError("No module named 'requests'")

    monkeypatch.setattr(solo_spy, "spy_closes", boom)
    seen = {}

    def fake_build(trades, assign, day, prev=None, n_default=10, now=None, spy_close=None):
        seen["spy_close"] = spy_close
        a = {"start": "2026-12-07", "end": day, "books": books, "spy": None, "vs_spy": PC.vs_spy(books, None, "2026-12-07", day)}
        g = {"size": 10, "picked_before": {"today": {"r": 1.0, "trades": 3}}, "windows": {"today": {"r": 1.0}}}
        return {"asof": day, "n_default": 10, "groups": {"10": g}, "excluded": {"eligible": 12},
                "account_sim": a, "winning": {"vs_spy": None}}

    monkeypatch.setattr(PC, "build", fake_build)
    PC.main_from(pd.DataFrame(), "2026-12-16", assign={})
    doc = json.loads(out.read_text())
    assert seen["spy_close"] is None
    assert doc["account_sim"]["spy"] == spy                                  # previous S&P 500 side kept
    assert doc["account_sim"]["vs_spy"]["spy"] == {k: spy[k] for k in ("final", "ret_pct", "max_dd_pct")}
    assert doc["account_sim"]["vs_spy"]["books"][0]["gap_pts"] == 8.0
    assert doc["winning"]["vs_spy"] == win_vs
    assert doc["spy_error"].startswith("ModuleNotFoundError") and doc["spy_asof"] == "2026-12-15"
    assert "::warning::SPY daily closes not fetched" in capsys.readouterr().out

    # a good fetch clears the error and stamps spy_asof with the session
    ok = PC.keep_spy({"account_sim": {"spy": spy}}, prev, "2026-12-16", None)
    assert ok["spy_error"] is None and ok["spy_asof"] == "2026-12-16"
    # a different start (new walk-forward window) is never patched with an old SPY path
    other = PC.keep_spy({"account_sim": {"start": "2026-12-14", "end": "2026-12-16", "books": books, "spy": None}},
                        prev, "2026-12-16", "RuntimeError: x")
    assert other["account_sim"]["spy"] is None and other["spy_asof"] is None
