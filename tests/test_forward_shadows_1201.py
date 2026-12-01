"""Forward shadows frozen 2026-12-01 (TP1 guard, B8 net beta, house-money lock-in log, TAGS2, PAIRED-CARD): frozen
rule logic on synthetic lots, and the sha256 freeze files. Offline. Educational only - not financial advice."""
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

FWD = Path(__file__).resolve().parents[1] / "research" / "forward"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


F = _load("fwdlib_t", FWD / "fwdlib.py")
TP = _load("tp1_guard_t", FWD / "tp1_guard" / "shadow.py")
B8 = _load("b8_netbeta_t", FWD / "b8_netbeta" / "shadow.py")
LK = _load("lockin_t", FWD / "lockin" / "shadow.py")
T2 = _load("tags2_t", FWD / "tags2" / "tags2.py")
PC = _load("paired_card_t", FWD / "paired_card" / "card.py")


def test_freeze_hashes_match():
    for folder, files in (("tp1_guard", ["RULE.md"]), ("b8_netbeta", ["RULE.md"]), ("lockin", ["RULE.md"]),
                          ("tags2", ["RULES.md", "rules.json"])):
        lines = (FWD / folder / ("RULES.sha256" if folder == "tags2" else "RULE.sha256")).read_text().split("\n")
        want = {ln.split()[1]: ln.split()[0] for ln in lines if ln.strip()}
        for f in files:
            assert hashlib.sha256((FWD / folder / f).read_bytes()).hexdigest() == want[f], f"{folder}/{f} edited after freeze"


def test_tp1_masks_match_the_prereg():
    x = pd.DataFrame({"gP": [-2.0, -2.0, -0.5, -3.0, np.nan], "gV": [-1.9, 0.3, -0.4, -1.5, -1.0],
                      "v930": [10, 10, 10, 100, 10], "vmed20": [100, 100, 100, 100, 100]})
    x["d"] = x.gP - x.gV
    tp1, tp1t = TP.masks(x)
    assert tp1.tolist() == [False, True, False, True, False]          # sign flip; |d| 1.5 > 1; missing kept
    assert tp1t.tolist() == [False, True, False, False, False]        # thin volume only


def _lots(rows):
    t = pd.DataFrame(rows, columns=["id", "symbol", "side", "entry", "stop", "em", "xm", "R"])
    t["strategy"] = "S"
    return t


def test_b8_sequential_cap():
    # each short: b = -1 x 1.0 x 0.01 x 100 / 0.25 = -4 R per 1% SPY; the 3rd short sees NB = -8 -> blocked
    t = _lots([(i, f"S{i}", -1, 100.0, 100.25, 600 + i, 900, -0.1) for i in range(4)])
    out = B8.replay(t, {})
    assert out.would_block.tolist() == [0, 0, 1, 1] and out.nb_before.tolist() == [0.0, -4.0, -8.0, -8.0]
    t2 = _lots([(0, "A", -1, 100.0, 100.25, 600, 605, 0.5), (1, "B", -1, 100.0, 100.25, 601, 900, 0.1),
                (2, "C", -1, 100.0, 100.25, 610, 900, 0.1)])
    o2 = B8.replay(t2, {"A": 2.0})                                     # beta 2: A alone is -8 R per 1% SPY
    assert o2.would_block.tolist() == [0, 1, 0]                        # B blocked; C: A closed, B never in the book
    assert o2.nb_before.tolist() == [0.0, -8.0, 0.0]


def test_lockin_triggers_and_house_money():
    mtm = np.array([0.0, 1.0, 3.2, 5.0, 2.4, 1.0])
    tm = np.arange(600.0, 606.0)
    arm, fire, peak = LK.triggers(mtm, tm)
    assert arm == 602.0 and fire == 604.0 and peak == 5.0               # 2.4 <= 0.5 x 5.0
    lots = pd.DataFrame({"id": range(4), "symbol": list("ABCD"), "strategy": "S", "side": -1, "entry": 10.0,
                         "stop": 10.1, "stop_bps": 100.0, "em": [590.0, 595.0, 610.0, 620.0],
                         "xm": [600.0, 605.0, 640.0, 650.0], "R": [1.5, 0.2, -1.0, 0.5]})
    D = LK.Day(lots, pd.DataFrame({"tm": tm, "rr": mtm, "ur": 0.0}), pd.DataFrame(
        columns=["tm", "symbol", "strategy", "side", "entry", "last", "ur"]))
    skip = D.h1(602.0)
    assert skip.tolist() == [False, False, False, True]                # banked 1.7: 1st post lot 0+1 <= 1.7, 2nd 1+1 > 1.7
    R, act = D.flatten(604.0)
    assert act.tolist() == [0, 0, 2, 2] and R[2] == 0.0                # entries after the fire are blocked


def test_tags2_rules_frozen_and_tagging():
    rules = json.loads((FWD / "tags2" / "rules.json").read_text())
    assert set(rules["rules"]) == {"BASKET5X", "GAPU_GD25", "GAPU_GD50", "PLOCK25", "LONGF1"}
    assert set(rules["dropped"]) == {"SIDE20", "BS30"} and rules["first_session"] == "2026-12-02"
    n = 8
    t = pd.DataFrame({"id": range(n), "acct": "primary", "strategy": ["RW3-gapdn-x"] * 7 + ["CWT14-long"],
                      "symbol": [f"S{i}" for i in range(n)], "side": [-1] * 7 + [1], "em": np.arange(600.0, 600 + n),
                      "xm": np.arange(601.0, 601 + n) + 0.5, "R": [3.0] + [0.1] * 7, "stop_spreads": 20.0})
    pri = pd.DataFrame({"pday": [2.0] * n}, index=[f"S{i}" for i in range(n)])
    T2.F.is_half_day = lambda d: False
    out = T2.tag("2026-12-02", t, pri, 0.3, {"primary": 4.0})
    assert out.BASKET5X.tolist() == [False] * 5 + [True, True, False]
    assert out.GAPU_GD25.sum() == 7 and out.GAPU_GD50.sum() == 0
    assert out.PLOCK25.tolist() == [False, False] + [True] * 6     # lot 0 closes 601.5: closed 3.0 >= 0.25 x 4
    assert out.LONGF1.tolist() == [False] * 7 + [True]


def test_paired_card_latches():
    g = pd.DataFrame({"id": range(4), "strategy": "S", "em": [600.0, 601, 620, 630], "xm": [610.0, 611, 640, 650],
                      "R": [-1.2, -1.0, 0.5, 0.5]}).astype({"R": float})
    assert PC.closed_latch_mask(g).tolist() == [False, False, True, True]      # closed -2.2 by 611
    P = pd.DataFrame({"tm": [605.0, 612.0, 625.0]})
    L = pd.DataFrame({"tm": [605.0, 605.0], "strategy": "S", "ur": [-1.0, -1.1]})
    assert PC.latch_open_mask(g, P, L).tolist() == [False, False, True, True]  # open -2.1 at 605


def test_fwdlib_costs_and_controls():
    assert F.livel_cost_r(150.0, 50.0, "market") > F.livel_cost_r(150.0, 200.0, "market") > 0
    lots = pd.DataFrame({"acct": "a", "date": ["d1"] * 4 + ["d2"] * 2, "R": [1.0, -1.0, 0.0, 0.0, 2.0, -2.0]})
    k = np.array([True, False, False, False, True, False])
    sims = F.random_skip(lots, k, draws=200)
    assert set(np.round(sims, 6)) <= {-1.0, 1.0, 0.0, -2.0, 2.0, -3.0, 3.0} and len(sims) == 200
    assert F.constant_cut(lots, k) == 0.0
    assert F.one_big_day(pd.Series({"d1": 3.0, "d2": 1.0}))["best_share"] == 0.75
