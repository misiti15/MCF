"""ARENA-1201 (owner 2026-12-01, MCF Board "Decisions made"; from session 2026-12-02): one rulebook (U2) based on Primary's
live-money rules in every non-Graveyard account, SHOCK-V everywhere, Primary -> Testing H / On Deck -> Testing G, the
27-move map, TOP30 first in line, and the T1X2 one-shot SOXX close. Educational only - not financial advice."""
import json
from types import SimpleNamespace

import pytest

from mcf.config import load_config
from mcf.execution import safety as S
from mcf.rotation import apply_priority, family_caps, priority_list
from tests.test_live_ready_lr import ROOT, Broker, _pos, _runner, at

ARENA = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen"]
U2_ACCOUNT = {"risk_per_trade_pct": 0.125, "min_shares": 3, "min_shares_notional_pct": 1.0, "slots": 400,
              "buying_power_multiple": 2.0, "max_concurrent_positions": 400, "max_positions_per_strategy": 100,
              "max_daily_loss_r": 20, "max_setup_daily_loss_r": 2.0, "max_trades_per_day": 1500}
U2_LIVE = {"max_stop_cost_r": 0.15, "block_twin_same_symbol": True, "scale_out_max_per_day": 0,
           "retry_after_release": True, "longs_first_on_ties": True}


def _cfg(monkeypatch, acct, asof="2026-12-02"):
    monkeypatch.setenv("MCF_ACCOUNT", acct)
    return load_config(asof=asof)


@pytest.mark.parametrize("acct", ARENA)
def test_one_rulebook_in_every_non_graveyard_account(monkeypatch, acct):
    c = _cfg(monkeypatch, acct)
    want = {**U2_ACCOUNT, **({} if acct == "gen" else {"max_daily_loss_r": None})}   # HALT-SCALE-1202: no -20R in A-H
    assert {k: c["account"].get(k) for k in U2_ACCOUNT} == want, acct
    assert {k: c["live"].get(k) for k in U2_LIVE} == U2_LIVE, acct
    assert S.cost_basis(c), acct                                   # LR3: cost-R stops + open marks in the halt
    sv = S.ShockV(c["risk"]["shock_v"], acct)
    assert sv.enabled and sv.thresholds(None) == (16.0, 24.0) and sv.v1_min == 2 and sv.v2_min == 10, acct
    assert S.gate_cost_basis(c, "SHOCK-V", sv.enabled) == (True, None)
    # HALT-SCALE-1202 (owner 2026-12-02; from session 2026-12-03): Testing A-H latch on closed + open R and use the 2.5R x N
    # backstop instead of the -20R halt; Gen keeps ARENA's closed latch, -20R halt and shock-only (tests/test_halt_scale_1202.py)
    hs = acct != "gen"
    assert S.latch_open_on(c) is hs
    assert S.ScaledHalt(c["risk"]["scaled_halt"], acct).enabled is hs
    assert c["live"]["burst_max_entries"] == 30 and c["live"]["max_spread_bps"] == 30   # kept as they are


def test_graveyard_keeps_its_own_rules(monkeypatch):
    c = _cfg(monkeypatch, "graveyard")
    a = c["account"]
    assert (a["risk_per_trade_pct"], a["max_daily_loss_r"], a["max_setup_daily_loss_r"], a["slots"]) == (0.25, 120, 2.0, 300)
    assert c["live"].get("max_stop_cost_r") is None and not S.cost_basis(c)
    assert not S.ShockV(c["risk"]["shock_v"], "graveyard").enabled
    assert priority_list(c, "2026-12-02") == []


def test_testing_h_overlay_only_when_named(monkeypatch):
    monkeypatch.delenv("MCF_ACCOUNT", raising=False)
    base = load_config(asof="2026-12-02")                          # neutral base for tests / tools
    assert base["account_name"] == "primary" and base["account"]["risk_per_trade_pct"] == 0.25
    assert (ROOT / "config/account_primary.yaml").exists()
    assert _cfg(monkeypatch, "primary")["account"]["risk_per_trade_pct"] == 0.125


def test_governance_retired_with_primary(monkeypatch):
    c = _cfg(monkeypatch, "primary")
    assert c["shadow_setups"] == [] and not c["baseline"]["enabled"]
    assert (c["baseline"]["epoch"], c["baseline"]["epoch_start"]) == (4, "2026-12-02")
    assert c["arena_rotation"]["accounts"] == ARENA
    for acct in ("testing", "testing2"):
        assert _cfg(monkeypatch, acct)["strategies_exclusive"] is True
    from mcf.report import footrace
    from mcf.rotation import ARENA_ACCOUNTS
    assert set(ARENA) == set(footrace.ARENA) == set(ARENA_ACCOUNTS)


def test_map_moves_and_assignments_labels(monkeypatch):
    import csv
    moves = [r for r in csv.DictReader(open(ROOT / "research/arena_1130/out/account_map.csv")) if r["moved"] == "True"
             and r["setup"] != "CWT04-backside-vwaptest-a15-short"]   # kept beside no twin: stays in Testing A
    assert len(moves) == 26
    on = {a: {k for k, v in _cfg(monkeypatch, a)["strategies"].items() if isinstance(v, dict) and v.get("enabled")}
          for a in ARENA + ["graveyard"]}
    led = [json.loads(x) for x in (ROOT / "research/ledger.jsonl").read_text().splitlines() if x.strip()]
    later = {m.split(":")[0] for e in led if e.get("code") == "ROT-B4" for m in e.get("moves", [])}   # re-homed again 12-03
    l3 = {m.split(":")[0] for e in led if e.get("code") == "L3-COPIES" for m in e.get("moves", [])}   # to the Graveyard 12-04
    later |= l3
    fri1204 = {m.split(":")[0] for e in led if e.get("code") == "FRIDAY-1204"
               for m in e.get("moves", []) + e.get("retired", [])}   # Friday review 12-04 (from 12-07)
    rotb5 = {m.split(":")[0] for e in led if e.get("code") == "ROT-B5" for m in e.get("moves", [])}   # to the Graveyard 12-09
    later |= rotb5
    rotb6 = {m.split(":")[0] for e in led if e.get("code") == "ROT-B6" for m in e.get("moves", [])}   # to the Graveyard 12-15
    later |= rotb6
    fri1211 = {m.split(":")[0] for e in led if e.get("code") == "FRIDAY-1211"
               for m in e.get("moves", []) + e.get("retired", [])}   # Friday review 12-11 (from 12-14)
    later |= fri1211
    fri1218 = {m.split(":")[0] for e in led if e.get("code") == "FRIDAY-1218"
               for m in e.get("moves", []) + e.get("retired", [])}   # Friday review 12-18 (from 12-21)
    later |= fri1218
    rotb7 = {m.split(":")[0] for e in led if e.get("code") == "ROT-B7" for m in e.get("moves", [])}   # to the Graveyard 12-21
    later |= rotb7
    rotb8 = {m.split(":")[0] for e in led if e.get("code") == "ROT-B8" for m in e.get("moves", [])}   # to the Graveyard 12-28
    later |= rotb8
    gym1228 = {m.split(":")[0] for e in led if e.get("code") == "GY-MOVE-1228" for m in e.get("moves", [])}   # owner GY-MOVE-1228 to the Graveyard 12-29
    later |= gym1228
    gym1228_all = gym1228 | {m.split(":")[0].split(" (")[0] for e in led if e.get("code") == "GY-MOVE-1228"
                             for m in e.get("retired", []) + e.get("archived", [])}   # GY-MOVE-1228 also retires 2 / archives 1
    seatfill = {p.split(" -> ")[0] for e in led if str(e.get("code", "")).startswith(("SEATFILL-", "GENMOVE-", "GEN-BATCH-", "WBDEPLOY-", "ORIGVAR-", "GEN-WEEKLY-", "GEN-FILL-", "GEN-EXTRA-"))
                for p in e.get("placements", [])}   # daily seat fills (owner 2026-12-04), from 12-07; owner Gen moves (GENMOVE-*), from 12-15; owner GEN-BATCH-10 (2026-12-14, one-time), from 12-15; Workbench copies WBDEPLOY-* (rule 5), from 12-17; original-research variants ORIGVAR-* (owner 2026-12-18), from 12-21; weekly generator batches GEN-WEEKLY-* (owner GEN2), from 12-21
    seatfill_off = {r.split(" (")[0] for e in led if str(e.get("code", "")).startswith("SEATFILL-")
                    for r in e.get("removed", [])}   # SEATFILL-*-FIX: switched off again before trading
    gya1206 = {m.split(":")[0] for e in led if e.get("code") == "GY-ARCHIVE-1206"
               for m in e.get("archived", [])}   # GY-ARCHIVE-1206 (owner 2026-12-06): 3 Graveyard archives, from 12-07
    for r in moves:
        if r["setup"] in later:
            assert r["setup"] not in on[r["from_key"]], r["setup"]
            continue
        assert r["setup"] in on[r["to_key"]] and r["setup"] not in on[r["from_key"]], r["setup"]
    seen = {}
    for a, ks in on.items():
        for k in ks:
            assert k not in seen, f"{k} live in {seen.get(k)} and {a}"   # promotion = move: never in two accounts
            seen[k] = a
    asg = json.loads((ROOT / "docs/live/assignments.json").read_text())
    assert asg["labels"]["primary"] == "Testing H" and asg["labels"]["testing"] == "Testing G"
    # 26 = the ARENA-MAP moves; SR1202 (2026-12-02 pre-open, 3 new SR- setups) is the latest change list since
    # ROT-B4 (rotation block 4, from session 2026-12-03) is the latest change list after those
    assert (asg["asof_session"] == "2026-12-02" and (len(asg["last_change"]["changes"]) == 26
                                                     or {c["setup"] for c in asg["last_change"]["changes"]}
                                                     == {"SR-R10F-inplay-momentum-1100", "SR-R9D-inplay-sectorstrength-1130",
                                                         "SR-R9F-inplay-momentum-vote"})) \
        or (asg["asof_session"] == "2026-12-03" and {c["setup"] for c in asg["last_change"]["changes"]} == later) \
        or (asg["asof_session"] >= "2026-12-07" and l3 <= {c["setup"] for c in asg["last_change"]["changes"]}) \
        or (asg["asof_session"] >= "2026-12-07" and {c["setup"] for c in asg["last_change"]["changes"]} <= fri1204) \
        or (asg["asof_session"] >= "2026-12-09" and {c["setup"] for c in asg["last_change"]["changes"]} <= rotb5) \
        or (asg["asof_session"] >= "2026-12-15" and {c["setup"] for c in asg["last_change"]["changes"]} <= rotb6) \
        or (asg["asof_session"] >= "2026-12-14" and {c["setup"] for c in asg["last_change"]["changes"]} <= fri1211) \
        or (asg["asof_session"] >= "2026-12-21" and {c["setup"] for c in asg["last_change"]["changes"]} <= fri1218) \
        or (asg["asof_session"] >= "2026-12-21" and {c["setup"] for c in asg["last_change"]["changes"]} <= rotb7) \
        or (asg["asof_session"] >= "2026-12-28" and {c["setup"] for c in asg["last_change"]["changes"]} <= rotb8) \
        or (asg["asof_session"] >= "2026-12-29" and {c["setup"] for c in asg["last_change"]["changes"]} <= gym1228_all) \
        or (asg["asof_session"] >= "2026-12-07" and asg["last_change"]["changes"]    # a Graveyard archive (GY-ARCHIVE-1206)
            and all(c["setup"] in gya1206 and c["from"] == ["graveyard"] and c["to"] == []
                    for c in asg["last_change"]["changes"])) \
        or (asg["asof_session"] >= "2026-12-07" and asg["last_change"]["changes"]    # a seat-fill fix (SEATFILL-*-FIX): switched off again
            and all(c["setup"] in seatfill_off and c["to"] == [] for c in asg["last_change"]["changes"])) \
        or (asg["asof_session"] >= "2026-12-07" and asg["last_change"]["changes"]    # a seat fill (SEATFILL-*): new setups or Gen graduates
            and {c["setup"] for c in asg["last_change"]["changes"]} <= seatfill
            and all(c["from"] in ([], ["gen"]) for c in asg["last_change"]["changes"])) \
        or (asg["asof_session"] >= "2026-12-17" and asg["last_change"]["changes"]    # an owner revival out of the Graveyard (ST1-REVIVE)
            and all(c["from"] == ["graveyard"] and c["to"] and "graveyard" not in c["to"]
                    for c in asg["last_change"]["changes"])) \
        or (asg["asof_session"] >= "2026-12-03" and asg["last_change"]["changes"]    # a later weekly GEN batch (GEN2)
            and all(c["setup"].startswith("GEN-") and c["from"] == [] and c["to"] == ["gen"]
                    for c in asg["last_change"]["changes"]))


def test_top30_first_in_line(monkeypatch):
    top = json.loads((ROOT / "research/arena_1201/top30.json").read_text())
    c = _cfg(monkeypatch, "primary")
    assert c["arena_priority"]["setups"] == top["setups"] and len(top["setups"]) == 30
    assert priority_list(c, "2026-12-01") == []                      # not before the effective session
    mine = [k for k in top["setups"] if (c["strategies"].get(k) or {}).get("enabled")]
    before = list(c["live"]["setup_order"])
    log = apply_priority(c, "2026-12-02")
    assert log["first"] == mine and c["live"]["setup_order"][:len(mine)] == mine
    assert [k for k in c["live"]["setup_order"] if k not in mine] == [k for k in before if k not in mine]
    assert c["rotation"]["priority"]["rank"] == "C20"


def test_top30_take_family_cap_seats_first(tmp_path):
    top = [f"GEN-T{i}" for i in range(3)]
    st = {**{k: {"enabled": True} for k in top}, **{f"GEN-X{i}": {"enabled": True} for i in range(8)}}
    cfg = {"account_name": "gen", "strategies": st,
           "arena_rotation": {"enabled": True, "from": "2026-11-19", "accounts": ["gen"], "caps": {"GEN": {"prefix": "GEN-", "cap": 6}}},
           "arena_priority": {"enabled": True, "from": "2026-12-02", "accounts": ["gen"], "setups": top}}
    out = family_caps(cfg, "2026-12-02", root=tmp_path)
    play = set(out["GEN"]["playing"])
    assert set(top) <= play and len(play) == 6 and len(out["GEN"]["benched"]) == 5


# ------------------------------------------------------------------ T1X2: date-keyed one-shot close of SOXX +12
class UBroker(Broker):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.unowned = []

    def orders_today_with_prefix(self, prefix, after):
        return []                                  # SOXX was never an MCF order: not adopted as an orphan

    def close_unowned(self, symbol, qty, coid):
        self.unowned.append((symbol, qty, coid))
        return SimpleNamespace(id="u1", status="accepted")


def _t1x2(tmp_path, monkeypatch, held):
    b = UBroker(held=held)
    r, _ = _runner(tmp_path, monkeypatch, b, account="testing")
    r.cfg["account"]["close_unowned_once"] = {"date": "2026-12-02", "after": "09:35", "symbol": "SOXX", "qty": 12}
    r.restore(at("2026-12-02 08:50").date())
    return r, b


def test_t1x2_block_removed_after_it_ran(monkeypatch):
    # T1X2 done (2026-12-02: order owner-t1x-SOXX-20261202 sent 09:35 ET, Testing G held no SOXX at the 14:19 re-check);
    # the one-shot block is deleted from account_testing.yaml (ledger 2026-12-03-t1x2-cleanup). No account carries one.
    for acct in ARENA + ["graveyard"]:
        assert _cfg(monkeypatch, acct)["account"].get("close_unowned_once") is None, acct


def test_t1x2_sells_once_after_0935_on_the_date(tmp_path, monkeypatch):
    r, b = _t1x2(tmp_path, monkeypatch, {"SOXX": _pos(12)})
    r._close_unowned_once(at("2026-12-02 09:34"))                       # before 09:35: nothing
    r.cfg["account"]["close_unowned_once"] = {**r.cfg["account"]["close_unowned_once"], "date": "2026-12-03"}
    r._close_unowned_once(at("2026-12-02 09:36"))                       # another date: nothing
    assert not b.unowned
    r.cfg["account"]["close_unowned_once"]["date"] = "2026-12-02"
    r._close_unowned_once(at("2026-12-02 09:35"))
    r._close_unowned_once(at("2026-12-02 09:36"))                       # once
    assert b.unowned == [("SOXX", 12, "owner-t1x-SOXX-20261202")]
    assert r.health["unowned_close"]["ok"] and r.health["unowned_close"]["order_id"] == "u1"
    assert [a["kind"] for a in r.health["alerts"]].count("unowned_close") == 1
    assert r.journal.trades(run_id=r.run_id).empty                     # never in setup stats


@pytest.mark.parametrize("held,lot", [({"SOXX": _pos(11)}, False), ({"SOXX": _pos(-12, side="short")}, False),
                                      ({}, False), ({"SOXX": _pos(12)}, True)])
def test_t1x2_refuses_when_a_check_fails(tmp_path, monkeypatch, held, lot):
    r, b = _t1x2(tmp_path, monkeypatch, held)
    if lot:
        r.lots["SOXX"] = {"c1": {"strategy": "S1", "side": 1, "qty": 3, "order_id": "o1", "coid": "c1"}}
    r._close_unowned_once(at("2026-12-02 09:40"))
    r._close_unowned_once(at("2026-12-02 09:41"))
    assert not b.unowned and r.health["unowned_close"]["ok"] is False


def test_t1x2_retries_a_broker_error(tmp_path, monkeypatch):
    r, b = _t1x2(tmp_path, monkeypatch, {"SOXX": _pos(12)})
    calls = []

    def flaky(symbol, qty, coid):
        calls.append(1)
        if len(calls) == 1:
            raise RuntimeError("503")
        return SimpleNamespace(id="u2", status="accepted")

    b.close_unowned = flaky
    r._close_unowned_once(at("2026-12-02 09:35"))
    assert "unowned_close" not in r.health
    r._close_unowned_once(at("2026-12-02 09:36"))
    assert len(calls) == 2 and r.health["unowned_close"]["order_id"] == "u2"
