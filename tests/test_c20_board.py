"""MCF Board 2026-12-01: C20 leaderboard rank + pile-up columns (PILEUP), Solo vs SPY card (SOLO-SHADOW), TOP30 missed-signal
what-if log. Report / dashboard only. Educational only - not financial advice."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from mcf.report import c20 as C
from mcf.report import missed_whatif as MW
from mcf.report import solo_spy as SS

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "docs" / "live" / "index.html").read_text()


def _trades(spec):
    """spec: {(setup, date): [r, ...]} -> live lots frame (entry minutes in order)."""
    rows = []
    for (s, d), rs in spec.items():
        for i, r in enumerate(rs):
            rows.append({"account": "testing", "strategy": s, "symbol": f"S{i}", "date": d,
                         "entry_time": f"{d} 10:{i // 60:02d}:{i % 60:02d}", "r": r})
    return pd.DataFrame(rows)


def test_c20_caps_each_setup_day_at_20_lots_by_entry_time():
    # day 1: 30 lots, the first 20 win +1, the last 10 lose -1; day 2: 5 lots of +0.5
    t = _trades({("A", "2026-11-02"): [1.0] * 20 + [-1.0] * 10, ("A", "2026-11-03"): [0.5] * 5})
    b = C.board(C.lots_frame(t.sample(frac=1.0, random_state=1)))   # input order must not matter
    a = b.loc["A"]
    assert a.n == 35 and a.c20_n == 25 and a.c20_r == pytest.approx(22.5)
    assert a.c20 == pytest.approx(22.5 / 45) and a.score_all == pytest.approx(12.5 / 55)


def test_pile_up_day_needs_more_than_20_lots_and_3x_the_median():
    spec = {("P", f"2026-11-{d:02d}"): [0.1] * 2 for d in range(2, 9)}      # 7 quiet days of 2 lots (median 2)
    spec[("P", "2026-11-10")] = [1.0] * 25                                   # 25 > 20 and > 6: pile-up
    spec[("Q", "2026-11-02")] = [0.1] * 25                                   # 25 lots every day: median 25, never a pile-up
    spec[("Q", "2026-11-03")] = [0.1] * 25
    spec[("R", "2026-11-02")] = [0.1] * 1
    spec[("R", "2026-11-03")] = [0.1] * 18                                   # 18 > 3 x median but not > 20: no pile-up
    b = C.board(C.lots_frame(_trades(spec)))
    p = b.loc["P"]
    assert p.pile_days == 1 and p.pile_lots == 25 and p.pile_r == pytest.approx(25.0)
    assert p.r_ex_pile == pytest.approx(1.4) and p.pile_lot_share == pytest.approx(25 / 39)
    assert bool(p.piles_up)                                                  # lot share >= 50%
    assert b.loc["Q"].pile_days == 0 and not bool(b.loc["Q"].piles_up)
    assert b.loc["R"].pile_days == 0


def test_two_pile_up_days_tag_even_with_a_small_lot_share():
    spec = {("T", f"2026-10-{d:02d}"): [0.0] * 3 for d in range(1, 31)}   # 90 quiet lots
    spec[("T", "2026-11-02")] = [0.0] * 21
    spec[("T", "2026-11-03")] = [0.0] * 21
    a = C.board(C.lots_frame(_trades(spec))).loc["T"]
    assert a.pile_days == 2 and a.pile_lot_share < 0.5 and bool(a.piles_up)


def test_board_matches_the_research_definition():
    """Same pile-up flags / every-trade score as research/pileup_1130/wf.py (the owner-approved definition)."""
    sys.path.insert(0, str(ROOT / "research" / "pileup_1130"))
    import wf
    rng = np.random.default_rng(7)
    spec = {}
    for s in ("A", "B", "C"):
        for d in range(1, 15):
            n = int(rng.choice([1, 2, 4, 30, 60], p=[0.3, 0.3, 0.2, 0.1, 0.1]))
            spec[(s, f"2026-11-{d:02d}")] = list(rng.normal(0.05, 1.0, n))
    lots = C.lots_frame(_trades(spec))
    mine = C.board(lots)
    ref = wf.scores(lots[["setup", "date", "ord", "r"]])
    for s in ("A", "B", "C"):
        assert mine.at[s, "pile_days"] == ref.at[s, "pile_days"] and mine.at[s, "pile_lots"] == ref.at[s, "pile_lots"]
        assert mine.at[s, "pile_r"] == pytest.approx(ref.at[s, "pile_R"])
        assert mine.at[s, "score_all"] == pytest.approx(ref.at[s, "A"])
        c = wf.capk(lots, 20)
        assert mine.at[s, "c20"] == pytest.approx(c[c.setup == s].r.sum() / ((c.setup == s).sum() + 20))


def test_build_ranks_non_graveyard_live_setups_only():
    t = _trades({("A", "2026-11-02"): [1.0] * 25, ("B", "2026-11-02"): [0.5] * 25, ("G", "2026-11-02"): [2.0] * 25,
                 ("Few", "2026-11-02"): [3.0] * 5})
    t.loc[t.strategy == "G", "account"] = "graveyard"
    asg = {"accounts": {"testing": ["A", "B", "Few"], "graveyard": ["G"]}}
    d = C.build(t, asg, "2026-11-02")
    assert d["top_c20"] == ["A", "B"]                 # G: Graveyard lots only; Few: < 20 lots
    assert d["setups"]["G"]["c20"] is not None        # the board itself still carries every account's record
    assert "Educational only" in d["note"]


# ------------------------------------------------------------------------------------------------- Solo vs SPY
def _spy(days, rets):
    c = 100.0 * np.cumprod(1 + np.asarray(rets))
    return pd.Series(c, index=days)


def test_solo_risk_matches_spy_volatility_with_no_look_ahead():
    days = [str(d.date()) for d in pd.bdate_range("2026-11-02", "2026-12-04")]
    rng = np.random.default_rng(3)
    spy = _spy(days, rng.normal(0, 0.01, len(days)))
    rows = [{"account": "testing", "strategy": "A", "date": d, "r": float(x)} for d, x in zip(days, rng.normal(0.1, 2.0, len(days)))]
    t = pd.DataFrame(rows)
    day_r = t.groupby("date").r.sum()
    sret = spy.pct_change().dropna()
    k = SS.risk_pct(day_r, sret, days, "2026-12-02")
    win = [d for d in days if d < "2026-12-02"][-SS.WINDOW:]
    assert k == pytest.approx(min(SS.MAX_RISK_PCT, sret.reindex(win).std() * 100 / day_r.reindex(win).std()))
    # changing the day's own result does not change its sizing
    day_r2 = day_r.copy()
    day_r2["2026-12-02"] = 50.0
    assert SS.risk_pct(day_r2, sret, days, "2026-12-02") == pytest.approx(k)


def test_solo_book_starts_on_the_start_date_and_reports_vs_spy():
    days = [str(d.date()) for d in pd.bdate_range("2026-11-02", "2026-12-08")]
    spy = _spy(days, [0.01 if i % 2 else -0.01 for i in range(len(days))])
    rows = [{"account": "testing", "strategy": "A", "date": d, "r": 1.0 if i % 2 else -1.0} for i, d in enumerate(days)]
    rows += [{"account": "graveyard", "strategy": "A", "date": "2026-12-03", "r": 99.0}]   # Graveyard lots never count
    c20 = {"top_c20": ["A"], "setups": {"A": {"c20": 0.1, "piles_up": False}}}
    d = SS.build(pd.DataFrame(rows), c20, spy, "2026-12-08", expile=["X"])
    assert d["start"] == "2026-12-02" and d["sessions"] == 5
    a = [b for b in d["books"] if b["setup"] == "A"][0]
    # SPY moves +-1% a day and A +-1R a day in step: risk ~1% per R, the book tracks SPY
    assert a["risk_pct_last"] == pytest.approx(1.0, rel=0.05)
    assert a["since_pct"] == pytest.approx(d["spy"]["since_pct"], abs=0.1)
    assert a["max_dd_pct"] <= 0 and a["worst_week_pct"] is not None and a["trades"] == 5
    assert [b["group"] for b in d["books"]] == ["C20 top 10", "ex-pile-up leader"]
    x = d["books"][1]
    assert x["trades"] == 0 and x["since_pct"] == 0.0 and x["risk_pct_next"] is None


def test_solo_before_start_shows_no_returns():
    days = [str(d.date()) for d in pd.bdate_range("2026-11-02", "2026-12-01")]
    spy = _spy(days, [0.005] * len(days))
    d = SS.build(pd.DataFrame(columns=["account", "strategy", "date", "r"]), {"top_c20": []}, spy, "2026-12-01", expile=[])
    assert d["sessions"] == 0 and d["spy"]["since_pct"] is None and d["books"] == []


def test_expile_leaders_file_has_the_17_setups():
    assert len(SS.expile_leaders()) == 17


# ------------------------------------------------------------------------------------------------- TOP30 missed log
def _whatif(rows):
    return pd.DataFrame([{"account": "testing", "strategy": s, "symbol": sym, "side": side, "date": "2026-12-01",
                          "signal_time": f"2026-12-01 {tm}:00-05:00", "entry_time": f"2026-12-01 {tm}:00-05:00",
                          "entry": e, "stop": st, "target": None, "exit": x, "exit_reason": why, "r_multiple": r,
                          "meta": f"status={status};why={reason}"}
                         for s, sym, side, tm, e, st, x, why, r, status, reason in rows])


def test_livel_r_adds_only_the_extras_over_backtest_costs():
    w = _whatif([("A", "AAA", 1, "11:00", 50.0, 49.0, 51.0, "target", 1.0, "skipped", "lot cap"),          # no extra
                 ("A", "BBB", -1, "09:40", 50.0, 51.0, 51.0, "stop", -1.0, "skipped", "lot cap"),         # tod + borrow
                 ("A", "CCC", 1, "11:00", 4.0, 3.9, 3.8, "stop", -2.0, "skipped", "lot cap")])            # x3 under $5
    r = MW.livel_r(w).to_numpy()
    assert r[0] == pytest.approx(1.0)
    assert r[1] == pytest.approx(-1.0 - ((0.01 + 50e-4) * (2.1 - 1) + 1.2e-4 * 50) / 1.0)
    base_e, base_x = 0.01 + 4e-4, 0.01 + 3.8e-4 + 0.02
    assert r[2] == pytest.approx(-2.0 - (base_e * 2 + base_x * 2) / 0.1)


def test_missed_log_keeps_skipped_top30_signals_apart_from_live(tmp_path):
    sk = pd.DataFrame([{"account": "testing", "day": "2026-12-01", "ts": "2026-12-01T10:05", "symbol": "AAA", "strategy": "A",
                        "side": 1, "reason": "lot cap", "status": "skipped"},
                       {"account": "testing", "day": "2026-12-01", "ts": "2026-12-01T10:06", "symbol": "ZZZ", "strategy": "A",
                        "side": 1, "reason": "max concurrent positions", "status": "skipped"},          # no what-if row
                       {"account": "testing", "day": "2026-12-01", "ts": "2026-12-01T10:07", "symbol": "AAA", "strategy": "OUT",
                        "side": 1, "reason": "lot cap", "status": "skipped"}])                            # not top 30
    w = _whatif([("A", "AAA", 1, "11:00", 50.0, 49.0, 51.0, "target", 1.0, "skipped", "lot cap"),
                 ("A", "AAA", 1, "11:00", 50.0, 49.0, 51.0, "target", 1.0, "shadow", "")])               # shadow: not logged
    rows = MW.log_rows(sk, w, ["A"], "2026-12-01")
    assert list(rows.setup) == ["A", "A"] and rows.c20_rank.tolist() == [1, 1]
    assert rows.whatif_r.tolist()[0] == pytest.approx(1.0) and np.isnan(rows.whatif_r.tolist()[1])
    assert set(rows.bucket) == {"held_by_other", "slots_full"}
    doc = MW.write(rows, "2026-12-01", log_dir=tmp_path / "log", out=tmp_path / "m.json")
    assert doc["label"] == "Missed (what-if)" and "SIMULATED" in doc["note"] and "not live" in doc["note"]
    assert doc["last_session"]["signals"] == 2 and doc["last_session"]["priced"] == 1
    assert doc["last_session"]["whatif_r"] == pytest.approx(1.0) and doc["since_start"]["signals"] == 2
    assert (tmp_path / "log" / "2026-12-01.csv").read_text().startswith("# Missed (what-if): SIMULATED")


def test_missed_whatif_never_feeds_live_figures():
    """The log lives in its own files; nothing that builds live results reads them."""
    for p in list((ROOT / "mcf").rglob("*.py")):
        if p.name in ("missed_whatif.py", "c20.py", "dash_refresh.py"):   # dash_refresh only re-runs the log's own writer
            continue
        txt = p.read_text()
        assert "missed_top30" not in txt and "missed_whatif" not in txt, p
    assert HTML.count("../live/missed_whatif.json") == 1                 # only the labelled "Missed (what-if)" line reads it


# ------------------------------------------------------------------------------------------------- dashboard
def test_leaderboard_defaults_to_c20_with_every_trade_toggle():
    # owner 2026-12-26 (LEAN1): C20 ("First 20 / session") is the default again; every trade and the MCF rank ("Power") are
    # one-tap coloured buttons; the select stays (hidden) for the same three bases
    assert 'const st = { acct: "all", show: "live", min: 0, rank: "c20", lab: null, gy: false, cols: false };' in HTML
    assert ('<option value="mcf">Rank: MCF (expected avg R + session limits)</option><option value="c20">Rank: first 20 '
            'lots/day (C20)</option><option value="all">Rank: every trade</option>') in HTML
    # owner 2026-12-04: a setup missing from c20.json ranks on its every-trade score ("new" tag), never silently last
    assert 'rankBy("score", "rank_all"); rankBy("c20_rk", "rank_c20");' in HTML and "m.c20_rk = m.c20 != null ? m.c20 : m.score;" in HTML
    assert '["rank_c20", "C20 #"], ["rank_all", "Classic #"]' in HTML   # classic view back (owner 2026-12-04)
    assert '["exbest_r", "Avg R w/o best day"]' in HTML and ">1 day</span>" in HTML   # owner 2026-10-25 column kept
    assert ">piles up</span>" in HTML and "../live/c20.json" in HTML


def test_solo_card_is_one_compact_card():
    assert HTML.count('id="solo-card"') == 1 and "../live/solo_spy.json" in HTML
    assert "Educational only — not financial advice." in HTML.split('id="solo-card"')[1].split("</div>\n<script>")[0]


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_pile_up_js_matches_python(tmp_path):
    m = re.search(r"  const pileUp = \(daily, n, totR\) => \{.*?\n  \};\n", HTML, re.S)
    assert m
    daily = [[f"2026-11-{d:02d}", 2, 0.1, 0] for d in range(2, 9)] + [["2026-11-10", 25, 25.0, 0]]
    js = m.group(0) + f"console.log(JSON.stringify(pileUp({json.dumps(daily)}, 39, 25.7)));"
    f = tmp_path / "p.js"
    f.write_text(js)
    out = json.loads(subprocess.run(["node", str(f)], capture_output=True, text=True, check=True).stdout)
    assert out["pile_days"] == 1 and out["pile_share"] == pytest.approx(25 / 39) and out["piles_up"] is True
    assert out["r_ex_pile"] == pytest.approx(0.7)
