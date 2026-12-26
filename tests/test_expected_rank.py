"""Expected avg R + MCF rank (owner 2026-12-20): gate logic, the blend, docs/live/expected.json schema and the dashboard's
default view. Display only. Educational only — not financial advice."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from mcf.report import expected as E

ROOT = Path(__file__).resolve().parents[1]
GATES = [[5, 18], [10, 10], [15, 5]]


def _items(spec):
    return [{"setup": s, "expected": x, "sessions": n} for s, x, n in spec]


def test_gate_of_bands():
    assert [E.gate_of(p, GATES) for p in (1, 5, 6, 10, 11, 15, 16, 40)] == [18, 18, 10, 10, 5, 5, 0, 0]


def test_gated_rank_drops_to_first_qualifying_position():
    # 20 setups; the best one has 4 sessions -> first position it qualifies for is 16
    spec = [("rookie", 0.30, 4)] + [(f"s{i:02d}", 0.20 - i * 0.01, 30) for i in range(19)]
    out = {x["setup"]: x for x in E.gated_rank(_items(spec), GATES)}
    assert out["rookie"]["rank"] == 16 and out["rookie"]["rank_raw"] == 1
    assert out["rookie"]["gate_band"] == "16+ (any)"
    assert [out[f"s{i:02d}"]["rank"] for i in range(5)] == [1, 2, 3, 4, 5]
    assert out["s00"]["gate_band"] == "top 5 (18+ sessions)"


def test_gated_rank_each_band():
    spec = [("a9", 0.50, 9), ("a12", 0.40, 12), ("a17", 0.30, 17), ("a18", 0.10, 18)] + \
           [(f"v{i}", 0.05 - i * 0.001, 40) for i in range(12)]
    out = {x["setup"]: x for x in E.gated_rank(_items(spec), GATES)}
    assert out["a18"]["rank"] == 1                        # the only 18+ setup above the veterans
    assert out["a12"]["rank"] == 6 and out["a17"]["rank"] == 7   # top 10 band (>= 10 sessions), best first
    assert out["a9"]["rank"] == 11                         # 9 sessions: first position in the top-15 band
    for x in out.values():                                 # no position breaks its gate
        assert x["sessions"] >= E.gate_of(x["rank"], GATES) or x["gate_min_sessions"] < E.gate_of(x["rank"], GATES)
    ranks = sorted(x["rank"] for x in out.values())
    assert ranks == list(range(1, len(spec) + 1))


def test_gated_rank_relaxes_when_nobody_qualifies():
    out = E.gated_rank(_items([("x", 0.1, 3), ("y", 0.0, 2)]), GATES)
    assert [x["setup"] for x in out] == ["x", "y"] and [x["rank"] for x in out] == [1, 2]
    assert out[0]["gate_min_sessions"] == 0


def test_bt_map_and_weights():
    assert E.bt_map(0.0) == pytest.approx(-0.096)
    assert E.bt_map(0.10) == pytest.approx(-0.044)
    assert E.bt_map(1.0) == 0.05                           # capped
    # composite_1219: 2% at 5 days, 4% at 10, 6% at 15, 11% at 30
    assert [round(E.live_weight(d), 2) for d in (5, 10, 15, 30)] == [0.02, 0.04, 0.06, 0.11]
    assert E.live_weight(0) == 0.0


def test_blend_prior_only_and_replay_haircut():
    assert E.blend(-0.1, None, 0)["expected"] == -0.1
    b = E.blend(-0.1, 0.2, 10)
    assert b["expected"] == pytest.approx(E.live_weight(10) * 0.2 + (1 - E.live_weight(10)) * -0.1)
    r = E.blend(-0.1, 0.2, 10, rp_avg=0.25, rp_days=10)   # replay at half weight, minus 0.05
    obs = (10 * 0.2 + 5 * (0.25 - E.RP_HAIRCUT)) / 15
    assert r["observed"] == pytest.approx(obs) and r["days_eff"] == 15
    assert r["w_live"] + r["w_replay"] == pytest.approx(r["w"])


def _lots():
    rows = []
    for i in range(30):   # 30 days x 2 lots, short with a backtest
        rows += [("S1", f"2026-11-{(i % 28) + 1:02d}" if i < 28 else f"2026-12-0{i - 27}", 0.1, -1)] * 2
    rows += [("L1", "2026-12-01", -0.2, 1)] * 60 + [("L2", "2026-12-02", 0.0, 1)] * 60 + [("G1", "2026-12-03", 0.5, -1)] * 5
    return pd.DataFrame(rows, columns=["strategy", "date", "r", "side"])


def test_build_schema_pools_and_priors():
    asg = {"accounts": {"testing2": ["S1", "L1"], "graveyard": ["G1"], "livelab": ["NEW-long", "OFFB-short"]},
           "labels": {"testing2": "Testing A", "graveyard": "Graveyard", "livelab": "Testing C"},
           "setups": {"OFFB-short": {"accounts": ["livelab"], "no_leaderboard": True}}}
    bt = {"setups": {"S1": {"side": "short", "bt_avg": 0.1, "bt_n": 500}, "L1": {"side": "long", "bt_avg": 0.5, "bt_n": 9}}}
    rp = {"window": "w", "setups": {"S1": {"trades": 10, "sessions": 6, "avg_r": 0.05}}}
    d = E.build(_lots(), asg, rp, bt, {}, "2026-12-18", GATES)
    S = d["setups"]
    assert set(d) >= {"note", "asof", "generated", "method", "gates", "counts", "top", "setups"}
    assert "Educational only — not financial advice." in d["note"]
    assert S["S1"]["pool"] == "arena" and S["G1"]["pool"] == "graveyard" and S["L2"]["pool"] == "off"
    assert S["G1"]["rank"] is None and S["L2"]["rank"] is None
    assert S["OFFB-short"]["pool"] == "arena-off-board" and S["OFFB-short"]["rank"] is None   # kept off the leaderboard
    assert S["S1"]["prior"]["kind"] == "2-year backtest (short)" and S["S1"]["prior"]["avg_r"] == pytest.approx(-0.044)
    assert S["L1"]["prior"]["kind"] == "long side average"        # a long's backtest is never a prior
    assert S["L1"]["prior"]["avg_r"] == pytest.approx(0.0)         # leave-one-out: L2's lots only
    assert S["NEW-long"]["sessions"] == 0 and S["NEW-long"]["sources"] == ["side average"]
    assert S["S1"]["sources"] == ["2-year backtest", "Session replay", "Live"] and S["S1"]["replay"]["after_haircut"] == 0.0
    assert S["S1"]["sessions"] == 30 and S["S1"]["rank"] == 1 and S["S1"]["gate"] == "top 5 (18+ sessions)"
    assert d["counts"]["ranked"] == 3 and d["counts"]["with_backtest"] == 1 and d["counts"]["with_replay"] == 1
    for r in S.values():
        assert {"expected_avg_r", "sessions", "trades", "live_avg_r", "live_wo_best_r", "prior", "replay", "w_live",
                "w_replay", "sources", "rank", "rank_raw", "gate", "pool"} <= set(r)


def test_committed_expected_json_schema_and_gates():
    d = json.loads((ROOT / "docs/live/expected.json").read_text())
    assert d["gates"] == GATES and "Educational only — not financial advice." in d["note"]
    ranked = sorted((r["rank"], s, r) for s, r in d["setups"].items() if r["rank"] is not None)
    assert [k for k, _, _ in ranked] == list(range(1, len(ranked) + 1))
    for k, _, r in ranked:
        assert r["pool"] == "arena"
        assert r["sessions"] >= E.gate_of(k, d["gates"]) or r["gate_min_sessions"] < E.gate_of(k, d["gates"])
    assert all(r["rank"] is None for r in d["setups"].values() if r["pool"] != "arena")
    bt = json.loads((ROOT / "docs/live/bt_prior.json").read_text())
    assert bt["source"] and "locked block" in bt["source"] and len(bt["setups"]) >= 100


def test_config_gates_display_only():
    from mcf.config import load_config
    assert load_config()["report"]["leaderboard_gates"] == GATES
    txt = (ROOT / "config/default.yaml").read_text()
    assert "re-evaluate ~2027-01-05" in txt


def test_dashboard_default_view():
    html = (ROOT / "docs/live/index.html").read_text()
    lb = html[html.index("// Setup leaderboard (owner 2026-10-12)."):]
    lb = lb[:lb.index("</script>")]
    # owner 2026-12-26 (LEAN1): First 20 / session (C20) is the default again; the MCF rank is the "Power" button
    assert '"../live/expected.json' in lb and 'rank: "c20"' in lb and "function label(r)" in lb
    assert 'data-v="mcf"' in html and "Power <small>(MCF rank: live + backtest for shorts)</small>" in html
    for k in ("standout", "steady", "fading", "oneday", "early", "losing"):
        assert f"{k}: [" in lb, k
    assert 'const CORE = new Set(["rank", "name", "sessions_traded", "trades", "t_day", "total_r", "avg_r", "exbest_r", "exbest2_r", "flag"]);' in lb
    assert 'id="lb-all"' in lb and 'id="lb-gy"' in lb and "?lbcols=all" in lb
    assert "#lb-card:not(.all) #lb-tab [data-x]" in html
    # C20 / classic ranks and their columns stay available (display only; seat priority reads C20 elsewhere)
    assert 'rankBy("score", "rank_all"); rankBy("c20_rk", "rank_c20");' in lb and '<option value="c20">' in lb


# Simple leaderboard view (owner 2026-12-21): five plain groups + "what to watch", display only.
def _row(sessions, trades, avg, wo, pool="arena", total=None, exp=-0.1, **k):
    return {"name": k.get("name", ""), "pool": pool, "accounts": ["Testing A"], "side": "short", "sessions": sessions,
            "trades": trades, "live_avg_r": avg, "live_wo_best_r": wo, "t_day": k.get("t"), "best_share": k.get("bs"),
            "total_r": total if total is not None else (avg or 0) * trades, "expected_avg_r": exp, "rank": None}


def test_simple_group_edges():
    g = E.simple_group
    assert g(_row(15, 30, 0.05, 0.01)) == "proven"            # exactly 15 sessions / 30 trades
    assert g(_row(14, 30, 0.05, 0.01)) == "rising"
    assert g(_row(15, 29, 0.05, 0.01)) == "rising"            # not yet 30 trades
    assert g(_row(5, 10, 0.05, 0.01)) == "rising"             # exactly 5 sessions / 10 trades
    assert g(_row(15, 30, 0.05, 0.0)) == "oneday"             # avg R w/o best day = 0 -> not positive without it
    assert g(_row(5, 10, 0.05, -0.2)) == "oneday"
    assert g(_row(15, 30, 0.0, 0.1)) == "failing"             # avg R = 0 -> failing
    assert g(_row(4, 50, 0.3, 0.2)) == "early" and g(_row(9, 9, 0.3, 0.2)) == "early"
    assert g(_row(0, 0, None, None)) == "early"


def test_simple_view_excludes_graveyard_off_and_labels():
    rows = {"P": _row(20, 60, 0.10, 0.05, exp=0.01, name="Proven one", t=2.1),
            "P2": _row(16, 40, 0.20, 0.02, exp=0.00),
            "R": _row(6, 12, 0.20, 0.10, pool="gen"),
            "F": _row(15, 30, -0.05, -0.08),
            "S": _row(6, 12, -0.30, -0.40, exp=-0.2),
            "RET": _row(25, 200, -0.15, -0.12, exp=-0.12),
            "GY": _row(40, 400, -0.5, -0.5, pool="graveyard"), "OFF": _row(40, 400, 0.5, 0.4, pool="off"),
            "OB": _row(40, 400, 0.5, 0.4, pool="arena-off-board"), "E": _row(2, 3, 0.5, 0.1)}
    v = E.simple_view(rows)
    G = {g["key"]: g for g in v["groups"]}
    assert [g["key"] for g in v["groups"]] == ["proven", "rising", "oneday", "failing", "early"]
    allrows = {x["setup"] for g in v["groups"] for x in g["rows"]}
    assert not allrows & {"GY", "OFF", "OB"} and v["counts"]["live"] == 7 and v["counts"]["left_out"] == 3
    assert [x["setup"] for x in G["proven"]["rows"]] == ["P", "P2"]          # expected avg R, highest first
    assert G["proven"]["count"] == 2 and G["proven"]["rows"][0]["verdict"] == "strong, steady winner"
    assert G["rising"]["rows"][0]["setup"] == "R" and "needs more" in G["rising"]["rows"][0]["verdict"]
    lab = {x["setup"]: x for x in G["failing"]["rows"]}
    assert lab["F"]["label"] == "Failing" and lab["S"]["label"] == "Struggling" and lab["RET"]["label"] == "Failing"
    assert lab["RET"]["near_retire"] and lab["RET"]["verdict"] == "losing, close to retirement" and not lab["F"]["near_retire"]
    assert G["failing"]["rows"][0]["setup"] == "S"                         # failing: worst expected first
    assert [w["kind"] for w in v["watch"]] == ["proven", "rising", "failing"]
    assert v["watch"][0]["setup"] == "P" and v["watch"][1]["setup"] == "R"
    assert v["watch"][2]["setup"] == "RET" and "close to retirement" in v["watch"][2]["text"]   # RETIRE-R3 first
    assert v["thresholds"]["proven_sessions"] == 15 and "Educational only — not financial advice." in v["note"]


def test_simple_view_watch_fallbacks():
    v = E.simple_view({"F": _row(8, 20, -0.2, -0.3, total=-4.0), "F2": _row(8, 20, -0.1, -0.2, total=-2.0)})
    w = {x["kind"]: x for x in v["watch"]}
    assert w["proven"]["setup"] is None and "No proven winner yet" in w["proven"]["text"]
    assert w["rising"]["setup"] is None
    assert w["failing"]["setup"] == "F" and "Biggest failure:" in w["failing"]["text"]   # worst by total R


def test_committed_expected_json_simple_block():
    d = json.loads((ROOT / "docs/live/expected.json").read_text())
    s = d["simple"]
    assert [g["key"] for g in s["groups"]] == ["proven", "rising", "oneday", "failing", "early"]
    assert len(s["watch"]) == 3 and all(w["text"] for w in s["watch"])
    for g in s["groups"]:
        assert g["count"] == len(g["rows"])
        for x in g["rows"]:
            assert d["setups"][x["setup"]]["pool"] in ("arena", "gen") and x["verdict"]
            assert E.simple_group(d["setups"][x["setup"]], s["thresholds"]) == g["key"]


def test_dashboard_simple_view_default():
    html = (ROOT / "docs/live/index.html").read_text()
    lb = html[html.index("// Setup leaderboard (owner 2026-10-12)."):]
    lb = lb[:lb.index("</script>")]
    # owner 2026-12-26 (LEAN1): the table (First 20 / session) by default; Simple groups is one of the coloured view buttons
    assert 'let VIEW = "table";' in lb and "function drawSimple()" in lb and "EX && EX.simple" in lb
    assert 'id="lb-view"' in html and 'id="lb-simple"' in html
    for v in ("c20", "all", "mcf", "simple"):
        assert f'data-v="{v}"' in html, v
    assert "#lb-card.simple .lb-full { display: none !important; }" in html
    assert "avg R w/o best day" in lb and "Day t" in lb and "Educational only — not financial advice." in lb
