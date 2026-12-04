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
