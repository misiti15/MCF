"""WK-06 (2027-01-02): the Setup Generator tradability mask TRAD1 is OFF by default and report only; its rules match
the pre-registration (research/week_review_1231/wk06/PREREG.md); the seat-fill tags and the side-by-side note render.
Educational only - not financial advice."""
import json

import numpy as np
import pytest

from mcf.research.generator import __main__ as CLI
from mcf.research.generator import screen as S
from mcf.research.generator import tags as TG
from mcf.research.generator import tradability as T
from mcf.research.generator.spec import Spec

from test_generator_fast_identity import _P, _specs


@pytest.fixture(autouse=True)
def _no_recent(monkeypatch):
    monkeypatch.setattr(S, "recent_stats", lambda P, day: {})


def _panel(seed=0):
    P = _P(seed=seed)
    rng = np.random.default_rng(seed + 100)
    P.a["t_px"] = rng.choice(np.array([3.0, 8.0, 40.0, 250.0], np.float32), P.n)
    P.a["t_rvbps"] = rng.choice(np.array([20.0, 60.0, 150.0], np.float32), P.n)
    P.sym_names = np.array(["AAA", "BBB", "CCC"], dtype=object)
    P.sym_codes = (P.sd % 3).astype(np.int32)
    return P


def test_config_is_the_preregistered_one():
    c = T.CONFIG
    assert (c["id"], c["configs_tried"]) == ("TRAD1", 1)
    assert (c["min_price"], c["cost_filter_r"], c["max_spread_bps"], c["max_spread_risk_frac"]) == (5.0, 0.15, 30.0, 0.25)
    assert c["lr8_topup_bps"] == {"short": 1.4, "long": 0.2, "stop_fill": 3.0}
    assert T.STOPFRAC == {"t05s1": 1.0, "t1s1": 1.0, "t1s05": 0.5, "t05s05": 0.5, "hold": 1.0, "holdtr": 1.0}


def test_cost_filter_is_the_runner_formula():
    # $50, 1R = 100 bp -> stop distance $0.50: (2 x (0.01 + 0.005) + 0.02) / 0.50 = 0.10R -> passes; half stop -> 0.20R blocked
    adv, tod = np.array([5e9]), np.array([1200])
    assert not T.blocks([50.0], [100.0], adv, tod, "long", "t1s1")["cost"][0]
    assert T.blocks([50.0], [100.0], adv, tod, "long", "t1s05")["cost"][0]
    # exactly at the limit passes (live skips only when cost_r > limit): stop distance = 0.05 / 0.15
    px = 50.0
    rv = (0.05 / 0.15) / px * 1e4
    assert not T.blocks([px], [rv * 1.0001], adv, tod, "long", "hold")["cost"][0]
    assert T.blocks([px], [rv * 0.999], adv, tod, "long", "hold")["cost"][0]
    assert T.blocks([50.0], [np.nan], adv, tod, "long", "hold")["cost"][0]          # no ATR -> not tradable


def test_price_spread_and_borrow_rules():
    tod = np.array([1200])
    assert T.blocks([4.99], [300.0], [5e9], tod, "long", "hold")["price"][0]
    assert not T.blocks([5.0], [300.0], [5e9], tod, "long", "hold")["price"][0]
    # GW17 proxy: thin name -> wide predicted spread -> blocked; liquid name passes; tighter stop lowers the limit
    thin, liquid = T.spread_pred_bps([200.0], [2e7], tod)[0], T.spread_pred_bps([20.0], [5e9], tod)[0]
    assert thin > 30 > liquid > 0
    assert T.blocks([200.0], [300.0], [2e7], tod, "long", "hold")["spread"][0]
    assert not T.blocks([20.0], [300.0], [5e9], tod, "long", "hold")["spread"][0]
    assert T.blocks([20.0], [liquid * 3.9], [5e9], tod, "long", "hold")["spread"][0]      # > 25% of the stop distance
    assert T.spread_pred_bps([20.0], [5e9], [955])[0] > T.spread_pred_bps([20.0], [5e9], [1445])[0]   # wider early
    # borrow: shorts only
    assert T.blocks([20.0], [300.0], [5e9], tod, "short", "hold", etb=np.array([False]))["borrow"][0]
    assert not T.blocks([20.0], [300.0], [5e9], tod, "short", "hold", etb=np.array([True]))["borrow"][0]
    assert not T.blocks([20.0], [300.0], [5e9], tod, "long", "hold", etb=np.array([False]))["borrow"][0]
    assert not T.blocks([20.0], [300.0], [5e9], tod, "short", "hold", etb=None)["borrow"][0]


def test_lr8_topup():
    r = np.array([0.5, -1.02, -0.5])
    got = T.lr8_r(r, [100.0, 100.0, 100.0], "short", "t1s1")
    assert np.allclose(got, [0.5 - 0.014, -1.02 - 0.044, -0.5 - 0.014])
    got = T.lr8_r(r, [100.0] * 3, "long", "t1s05")                 # stop at -0.5R in screen units
    assert np.allclose(got, [0.5 - 0.002, -1.02 - 0.032, -0.5 - 0.032])
    assert np.allclose(T.lr8_r(r, [100.0] * 3, "long", "holdtr"), r - 0.032)    # A10: every holdtr trade = stop fill
    assert (T.lr8_r(r, [100.0] * 3, "long", "hold") <= r).all()                 # never raises R


def test_default_off_is_unchanged_and_mask_is_a_subset(monkeypatch):
    P = _panel()
    T.prepare(P, {"AAA", "BBB"}, "test")
    n_masked = 0
    for sp in _specs(P, k=120):
        base = S.evaluate(P, sp, keep_keys=True)
        calls = []
        monkeypatch.setattr(T, "apply", lambda *a, **k: calls.append(1))
        again = S.evaluate(P, sp, keep_keys=True)                 # default: the mask code is never reached
        monkeypatch.undo()
        monkeypatch.setattr(S, "recent_stats", lambda P, day: {})
        assert not calls and "trad" not in base
        assert json.dumps({k: v for k, v in base.items() if k != "_keys"}) == json.dumps({k: v for k, v in again.items() if k != "_keys"})
        m = S.evaluate(P, sp, keep_keys=True, trad=True)
        assert np.array_equal(m["_keys"], base["_keys"])           # overlap rule stays on the unmasked signals
        assert m["all"]["n"] <= base["all"]["n"] and m["trad"]["signals"] == base["all"]["n"]
        assert m["trad"]["kept"] == m["all"]["n"]
        if base["all"]["n"]:
            assert m["trad"]["by_rule"]["price"] > 0 or base["all"]["n"] < 20   # the $3 rows are always dropped
        n_masked += m["all"]["n"] < base["all"]["n"]
    assert n_masked > 50


def test_masked_trades_match_a_direct_recomputation():
    P = _panel(seed=3)
    T.prepare(P, {"AAA"}, "test")
    sp = next(s for s in _specs(P, k=200, seed=5) if s.side == "short" and S.evaluate(P, s)["all"]["n"] > 200)
    idx = S.spec_first_idx(P, sp)
    r = P.a[f"r_short_{sp.geom}"][idx].astype(np.float64)
    ok = np.isfinite(r)
    idx, r = idx[ok], r[ok]
    px, rv = P.a["t_px"][idx].astype(float), P.a["t_rvbps"][idx].astype(float)
    cost = (2 * (0.01 + px * 1e-4) + 0.02) / (px * rv / 1e4)
    sprd = T.spread_pred_bps(px, P.a["adv20"][idx], P.a["tod"][idx])
    keep = (px >= 5) & (cost <= 0.15) & (sprd <= np.minimum(30, 0.25 * rv)) & (P.sym_names[P.sym_codes[idx]] == "AAA")
    r8 = r - (1.4 + 3.0 * (np.ones(len(r), bool) if sp.geom == "holdtr" else r <= -1.0)) / rv
    m = S.evaluate(P, sp, trad=True)
    assert m["all"]["n"] == int(keep.sum()) and 0 < m["all"]["n"] < len(idx)
    assert m["all"]["exp_r"] == round(float(r8[keep].mean()), 4)
    assert m["trad"]["blocked_share"] == round(float((~keep).mean()), 3)
    rb = S.robust_stats(P, sp, trad=True)
    assert rb["n"] == m["all"]["n"] and "TRAD1" in rb["source"]
    assert S.robust_stats(P, sp)["n"] == len(idx)                  # default: unmasked, as before


def test_prepare_needs_the_tradability_columns():
    with pytest.raises(ValueError):
        T.prepare(_P(), None)


def test_etb_symbols_reads_the_universe_file(tmp_path):
    f = tmp_path / "universe.csv"
    f.write_text("symbol,shortable,easy_to_borrow,built_at\nAAA,True,True,2026-12-30T00:00:00\nBBB,True,False,x\nCCC,False,True,x\n")
    ok, note = T.etb_symbols(f)
    assert ok == {"AAA"} and "1 of 3" in note and "2026-12-30" in note
    ok, note = T.etb_symbols(tmp_path / "missing.csv")
    assert ok is None and "NOT applied" in note


def test_cli_flag_defaults_off():
    import inspect

    from mcf.research.generator import apply as A
    from mcf.research.generator import data as D

    assert inspect.signature(A.run).parameters["tradability"].default is False
    assert inspect.signature(D.load).parameters["tradability"].default is False
    assert inspect.signature(D.build_month).parameters["tradability"].default is False
    assert inspect.signature(S.evaluate).parameters["trad"].default is False
    assert inspect.signature(S.pick).parameters["trad"].default is False
    src = inspect.getsource(CLI.main)
    assert '"--tradability", action="store_true"' in src
    assert inspect.signature(A.run).parameters["min_long"].default == 5       # owner 2026-10-27 default untouched


# ------------------------------------------------------------------------------------------------------------- tags
def _pick(name, side, conds, blocked=None, both=False):
    st = {"n": 100, "exp_r": 0.05, "t": 1.5}
    p = {"name": name, "spec": {"side": side, "window": "AM", "geom": "hold", "min_adv": 5e7, "conds": conds},
         "screen": {"train": st, "valid": st, "per_day": 3.2,
                    "robust": {"avg_r_wo_best_day": 0.03, "best_day_share": 0.2, "day_t": 1.1, "avg_r_wo_top2_days": 0.02}}}
    if blocked is not None:
        p["masked_view"] = {"train": st, "valid": {**st, "exp_r": -0.01}, "tier1": False, "trad": {"blocked_share": blocked}}
        p["also_masked"] = both
    return p


def test_prot17_tag_only_on_orb_fail_triggers():
    assert TG.prot17({"conds": [["orb_fail_up", "==", 1.0], ["qqq_fo", ">", 0.0]]})
    assert TG.prot17({"conds": [["spy_fo", "<", 0.0], ["orb_fail_dn", "==", 1.0]]})
    assert not TG.prot17({"conds": [["rsi5", "<=", 20.0], ["qqq_fo", ">", 0.0]]})
    assert TG.prot17(None, "GEN-261229-12-ORBfailUp-Ret15mlem0p35-LAM-QQQup-t1s1-long")
    assert not TG.prot17(None, "GEN-261229-03-RSI5le25-OPEN-hold-long")
    tags = TG.pick_tags(_pick("GEN-x-long", "long", [["orb_fail_up", "==", 1.0]]), replay=False)
    assert tags == "long · PROT-17 family (ORB-fail trigger)"
    assert TG.pick_tags(_pick("GEN-y-short", "short", [["rsi5", ">=", 80.0]]), replay=False) == "short"


def test_signal_days_by_day_type():
    buckets = {"2026-12-01": "up", "2026-12-02": "down", "2026-12-03": "up", "2026-12-04": "flat"}
    win = ["2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04", "2026-12-07"]
    sp = TG.day_type_split(["2026-12-01", "2026-12-03", "2026-12-07"], win, buckets)
    assert sp == {"up": [2, 2], "flat": [0, 1], "down": [0, 1], "unknown": [1, 1]}
    assert "unknown" not in TG.day_type_split([], win[:4], buckets)
    rec = {"signal_days": ["2026-12-01"], "window_days": win[:4], "sessions_traded": 1, "sessions": 4}
    assert TG.replay_tag(rec, buckets).endswith("(weight 0, record only): up 1/2, flat 0/1, down 0/1")
    assert "no record yet" in TG.replay_tag(None)
    old = TG.replay_tag({"sessions_traded": 11, "sessions": 20})
    assert "11/20" in old and "predates WK-06" in old


def test_side_by_side_note():
    cur = [_pick("GEN-270104-01-ORBfailUp-AM-hold-long", "long", [["orb_fail_up", "==", 1.0]], blocked=0.62),
           _pick("GEN-270104-02-RSI5ge80-AM-hold-short", "short", [["rsi5", ">=", 80.0]], blocked=0.1, both=True)]
    m = _pick(None, "short", [["rsi5", ">=", 80.0]])
    m.update({"key": "k2", "display": "RSI5 high AM short", "also_current": True})
    m["screen"]["trad"] = {"blocked_share": 0.1}
    rep = {"date": "2027-01-04", "n_tried": 3000, "picks": cur,
           "tradability": {"config": T.CONFIG, "caveat": T.CAVEAT, "etb_note": "universe.csv built 2026-12-30", "picks": [m],
                           "summary": {"tier1_current": 14, "tier1_masked": 6, "tier1_current_kept": 5, "picks_on_both": 1,
                                       "sides_current": {"long": 1, "short": 1}, "sides_masked": {"long": 0, "short": 1},
                                       "prot17_current": 1, "prot17_masked": 0}}}
    recs = {"GEN-270104-01-ORBfailUp-AM-hold-long": {"signal_days_by_day_type": {"up": [3, 8], "flat": [1, 5], "down": [0, 7]}}}
    note = TG.side_by_side(rep, records=recs)
    assert note.startswith("Educational only — not financial advice")
    assert "### Current basis (seated)" in note and "### Masked basis TRAD1 (report only, NOT seated" in note
    assert "up 3/8, flat 1/5, down 0/7" in note and "PROT-17 family (ORB-fail trigger)" in note
    assert "62%" in note and "by construction" in note and "Seating uses the CURRENT basis only" in note
    assert "current 1L / 1S, masked 0L / 1S" in note and "15 points lower" in note
    for line in note.splitlines():                                  # every table row has its header's column count
        if line.startswith("| 1 |") or line.startswith("| 2 |"):
            assert line.count("|") in (14, 12)
    off = TG.side_by_side({**rep, "tradability": None})
    assert "not built" in off and "Masked basis" not in off


def test_prelive_replay_record_carries_signal_days_by_day_type():
    import importlib.util
    import sys
    from pathlib import Path

    import pandas as pd

    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location("replay_prelive_run", root / "research" / "replay_prelive" / "run.py")
    mod = importlib.util.module_from_spec(spec)
    path = list(sys.path)
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path[:] = path
    L = pd.DataFrame({"setup": ["a"] * 3, "day": ["2026-12-01", "2026-12-01", "2026-12-03"], "r": [0.1, -0.2, 0.3]})
    win = ["2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04"]
    buckets = {"2026-12-01": "up", "2026-12-02": "down", "2026-12-03": "flat"}
    f = mod.signal_day_fields(L, win, buckets)
    assert f["signal_days"] == ["2026-12-01", "2026-12-03"] and f["window_days"] == win
    assert f["signal_days_by_day_type"] == {"up": [1, 1], "flat": [1, 1], "down": [0, 1], "unknown": [0, 1]}
    empty = mod.signal_day_fields(L.iloc[:0], win, buckets)
    assert empty["signal_days"] == [] and empty["signal_days_by_day_type"]["up"] == [0, 1]
    assert TG.replay_tag(f).endswith("up 1/1, flat 1/1, down 0/1, unknown 0/1")
