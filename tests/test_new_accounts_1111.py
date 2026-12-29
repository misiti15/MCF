"""Testing D / E / F paper accounts (owner 2026-11-11; ledger 2026-11-11-testing-def-accounts). Wired like Testing B / C
(explore1 / livelab): each overlay is exclusive and starts with NO setup enabled (trade.yml's Setup check skips it until the
after-close build assigns setups), ~$1,000 lots, 10 lots per setup, no -2R per-setup stop, full universe; each routes to its
own keys / order prefix / state branch / concurrency group, and - unlike every other account - its jobs can use its OWN keys
for market data (ALPACA_API_KEY / ALPACA_SECRET_KEY mapped per account, repo variable MCF_DEF_OWN_DATA_KEYS) once they have SIP.
Educational only - not financial advice."""
import json
from pathlib import Path

import pytest
import yaml

from tests.test_new_accounts_1103 import EXPECT, _cfg, _eval, _expr

ROOT = Path(__file__).resolve().parents[1]
DEF = {"testingd": ("Testing D", "mtd-", "TESTINGD"), "testinge": ("Testing E", "mte-", "TESTINGE"),
       "testingf": ("Testing F", "mtf-", "TESTINGF")}
ALL = {**EXPECT, **{k: (p, f"mcf-data-{k}", f"mcf-trade-{k}", s) for k, (_, p, s) in DEF.items()}}
# setups per account: 10 each from 11-12; from 11-16 RW3S leaves E (Graveyard) and RW7 joins F (owner 2026-11-13)
N_SETUPS = {"testingd": 21, "testinge": 25, "testingf": 19}   # GEN-EXTRA-1229 2026-12-29 (from 12-30; ledger 2026-12-30-gen-extra-1229): E +1 generator pick;   # GEN-EXTRA-1228 2026-12-28 (from 12-29; ledger 2026-12-29-gen-extra-1228): F +1 generator pick;   # GEN-WEEKLY-1227 2026-12-27 (from 12-28; ledger 2026-12-28-gen-weekly-1227): E +2 generator picks;   # ROT-B8 2026-12-24 (from 12-28; ledger 2026-12-28-rot-b8): D -1 (SR-R9F), F -1 (GEN-261022-03) to the Graveyard (GYH V1 floor);   # GEN-FILL-1221 2026-12-21 (from 12-21; ledger 2026-12-21-gen-fill-1221): D +2 generator picks;   # GEN-WEEKLY-1220 2026-12-20 (from 12-21; ledger 2026-12-21-gen-weekly-1220): D +1 generator pick;   # Friday review 2026-12-18 (from 12-21; ledger 2026-12-21-friday-review-1218): F -1 (GEN-261023-10) to the Graveyard;   # WBDEPLOY-1216 2026-12-16 (from 12-17; ledger 2026-12-17-wbdeploy-1216): D +2, F +1 Workbench copies (E fails the seat-fill audit);   # GEN-BATCH-10 2026-12-14 (from 12-15; ledger 2026-12-15-gen-batch-10): F +4 generator picks;   # ROT-B6 2026-12-14 (from 12-15; ledger 2026-12-15-rot-b6): E -1 (ULT-05-withgap-cont-short) to the Graveyard;   # SEATFILL-1209 2026-12-09 (from 12-10; ledger 2026-12-10-seatfill-1209): D +1 Gen graduate (GEN-261020-09);   # ROT-B5 2026-12-08 (from 12-09; ledger 2026-12-09-rot-b5): D -1 (RW1-FD-WB3), E -2 (NM-ETF-WB4, RW7-FD-WB3) to the Graveyard;   # SEATFILL-1206 2026-12-06 (from 12-07; ledger 2026-12-07-seatfill-1206): E +4 GENX picks;   # SEATFILL-1204 2026-12-04 (from 12-07; ledger 2026-12-07-seatfill-1204): E +5 Workbench copies (WB-TOP30-1204);   # Friday review 2026-12-04 (FOOTRACE-EXIT, from 12-07; ledger 2026-12-07-friday-review-1204): E -1 (GEN-261023-05), F -1 (GEN-261020-06) to the Graveyard;   # L3-COPIES 2026-12-04 (from 12-07; ledger 2026-12-07-l3-copies-gy): D -1 (fromopen RQa-1230), F -1 (lowdist-FD-WB4) to the Graveyard;   # ROT-B4 2026-12-02 (from 12-03; ledger 2026-12-03-rot-b4): D -1 to G (GEN-261029-06), E -1 (NS3) and F -1 (MF1) to the Graveyard;   # SR1202 2026-12-02: +1 D (SR-R9F, ledger 2026-12-02-sr-steady1201-live-test); ARENA-MAP 2026-12-02 (from 12-02; ledger 2026-12-02-arena-map): D -5 / +1, E -4, F -5 / +1;   # ROT-B3 2026-11-25 (from 11-27; ledger 2026-11-27-rot-b3): D -3 to the Graveyard (NM-RWR1, GEN-261027-02, GEN-261019-07), -1 to B (GEN-261028-05); E -1 to the Graveyard (GEN-261019-06), -3 to A (GEN-261028-01, GEN-261028-04, CWT04-vwaptest-a15), -1 to B (RW6G1); F +1 from C (GEN-261029-07);   # GYH V1 2026-11-25 (from 11-27): -2 D (GEN-261026-02, GEN-261027-03), -1 E (GEN-261027-07) to the Graveyard (ledger 2026-11-27-gyh-v1-v3);   # QA-EXIT2 2026-11-21 (from 11-23): -1 F (CWT05-flush-m05-v3-long to the Graveyard);   # Friday review 2026-11-20 (from 11-23): -1 E (GEN-261022-08), -3 F (GEN-261022-06 + intraday_momentum FOOTRACE-EXIT, exhaustion_short RETIRE-R3; ledger 2026-11-23-friday-review-1120);  # Remedy-Q (a) 2026-11-23: +1 F (L3-fromopen RQa-1230; ledger 2026-11-23-remedyq-testing-copies);   # beginner_1120 2026-11-23: +1 F (BEG-ORB; ledger 2026-11-23-beg1120-testing-admissions);   # ROT block 2 2026-11-19 (from 11-20): +3 D, +5 E, -3 F (ledger 2026-11-20-rot-arena-block2); ultimate_1119 2026-11-20 after the BATCH trim: +2 D, +2 E, +2 F (ledgers 2026-11-20-ult1119-testing-admissions, -batch-trim);   # C3-EXIT100 2026-11-18: -2 D, -3 E, -1 F to the Graveyard (ledger 2026-11-19-c3-exit100);   # ROT1 block 1 + Workbench copies 2026-11-17 (3 each; ledger 2026-11-16-wb-*) + ETFDIP WB4 in E (2026-11-17-wb-etfdip-wb4)
SPOTLIGHT_CAP = {}   # TSZ1 2026-11-17: every Testing A-F account runs per-setup cap 100 (ledger 2026-11-16-tsz1-testing-sizing); ROT1 spotlight 50 superseded
MATRIX = "account: [primary, testing, testing2, gen, graveyard, livelab, explore1, testingd, testinge, testingf]"
WF = ROOT / ".github/workflows"


@pytest.mark.parametrize("acct", sorted(DEF))
def test_overlay_loads_with_its_own_setups(monkeypatch, acct):
    """Started empty (11-11); the 2026-11-11 after-close build assigned 10 setups each (ledger 2026-11-12-testing-areas-fill)."""
    from mcf.backtest.engine import slot_notional
    from mcf.execution import session_guard as G
    from mcf.strategies.setups import build_strategies

    raw = yaml.safe_load((ROOT / f"config/account_{acct}.yaml").read_text())
    assert raw["strategies_exclusive"] is True
    own = {k for k, v in raw["strategies"].items() if v.get("enabled")}
    assert len(own) == N_SETUPS[acct] and sorted(raw["live"]["setup_order"]) == sorted(own)          # every setup has a priority
    cfg = _cfg(monkeypatch, acct)
    a, live = cfg["account"], cfg["live"]
    b = _cfg(monkeypatch, "explore1")                                             # Testing B: the base rules
    assert cfg["account_name"] == acct
    for k in ("slots", "max_concurrent_positions", "buying_power_multiple", "max_positions_per_strategy", "max_daily_loss_r",
              "max_setup_daily_loss_r", "max_trades_per_day", "risk_per_trade_pct"):
        if k == "max_positions_per_strategy" and acct in SPOTLIGHT_CAP:
            assert a[k] == SPOTLIGHT_CAP[acct], k
            continue
        assert a[k] == b["account"][k], k
    assert a["max_setup_daily_loss_r"] == 2.0                                     # ARENA-1201 U2: -2R closed stop everywhere
    for k in ("max_stop_cost_r", "block_twin_same_symbol", "scale_out_max_per_day"):
        assert live[k] == b["live"][k], k
    assert not (cfg.get("universe") or {}).get("top_n")                           # full universe (not Testing A's top-500)
    assert abs(slot_notional(a) - 500) < 1e-6                                     # ~$500 per lot (TSZ1 2026-11-17 (ledger 2026-11-16-tsz1-testing-sizing); was $1,000)
    monkeypatch.setenv("MCF_ACCOUNT", acct)
    away = set((cfg.get("rotation") or {}).get("away") or {})                     # GY-BENCH guests away 11-18..11-24
    assert {s.name for s in build_strategies(cfg)} == own - away                  # nothing from default.yaml leaks in
    assert G.has_setups(acct) is True                                             # the session guard now chases it


def test_workflows_route_every_account():
    tr, wd, eod = ((WF / f).read_text() for f in ("trade.yml", "watchdog.yml", "eod.yml"))
    for wf in (tr, wd, eod):
        assert MATRIX in wf
    for acct, (pre, br, grp, sec) in ALL.items():
        for wf in (tr, wd):
            assert _eval(_expr(wf, "MCF_COID_PREFIX"), acct) == pre, acct
        for wf in (tr, wd, eod):
            assert _eval(_expr(wf, "ALPACA_TRADE_API_KEY"), acct) == (f"<ALPACA_{sec}_API_KEY>" if sec else ""), acct
            assert _eval(_expr(wf, "ALPACA_TRADE_SECRET_KEY"), acct) == (f"<ALPACA_{sec}_SECRET_KEY>" if sec else ""), acct
            assert _eval(_expr(wf, "STATE_BRANCH"), acct) == br, acct
            # market data: with repo variable MCF_DEF_OWN_DATA_KEYS == 'true', Testing D / E / F use their own keys; unset
            # (default: their keys had no SIP plan on 11-11), everyone uses the shared SIP keys; other accounts always do
            for on in (True, False):
                own = on and acct in DEF
                for kind in ("API", "SECRET"):
                    ex = _expr(wf, f"ALPACA_{kind}_KEY").replace("vars.MCF_DEF_OWN_DATA_KEYS == 'true'", repr(on))
                    want = f"<ALPACA_{sec}_{kind}_KEY>" if own else f"<ALPACA_{kind}_KEY>"
                    assert _eval(ex, acct) == want, (acct, kind, on)
        assert _eval(_expr(tr, "group"), acct) == grp, acct
    for acct in DEF:                                                              # skipped until BOTH secrets are set
        assert f'[ "$MCF_ACCOUNT" = "{acct}" ]' in tr
    assert "steps.setups.outputs.run == 'true'" in tr.split("- name: Trade")[1]


def test_guard_longhold_account_check_know_the_accounts():
    from mcf.execution import session_guard as G
    from mcf.longhold.broker import KEY_ENVS_FORBIDDEN

    sg, lh, ac = ((WF / f).read_text() for f in ("session-guard.yml", "longhold.yml", "account-check.yml"))
    for acct, (_, _, s) in DEF.items():
        assert acct in G.ACCOUNTS                                                 # handover.py staggers by this list
        assert f"secrets.ALPACA_{s}_API_KEY != '' && secrets.ALPACA_{s}_SECRET_KEY != ''" in sg
        assert f'accts="$accts,{acct}"' in sg
        assert f"ALPACA_{s}_API_KEY" in KEY_ENVS_FORBIDDEN and f"secrets.ALPACA_{s}_API_KEY" in lh
        assert _eval(_expr(ac, "ALPACA_TRADE_API_KEY").replace("inputs.account", "matrix.account"), acct) == f"<ALPACA_{s}_API_KEY>"
        assert acct in ac.split("options:")[1].split("\n")[0]
    assert "/orders" not in ac and "-X POST" not in ac and "DELETE" not in ac       # the account check stays read-only


def test_prefixes_unique():
    from mcf.execution.outage import MCF_PREFIXES, check_prefix

    for _, pre, _ in DEF.values():
        assert pre in MCF_PREFIXES
        check_prefix(pre)
    assert len(set(MCF_PREFIXES)) == len(MCF_PREFIXES) and "mcl-" not in MCF_PREFIXES
    assert not any(a != b and a.startswith(b) for a in MCF_PREFIXES for b in MCF_PREFIXES)
    assert len({p for p, *_ in ALL.values()}) == len(ALL)


def test_labels_reports_and_dashboard():
    from mcf.replay import export, harness
    from mcf.report import assignments as A
    from mcf.report import daily_post as P
    from mcf.report import inactive, intraday, reconcile_pl, team
    from mcf.research import allocate

    html = (ROOT / "docs/live/index.html").read_text()
    rep = (ROOT / "docs/live/report.html").read_text()
    d = json.loads(A.OUT.read_text())
    post = {k: br for k, _, br, _ in P.ACCOUNTS}
    for acct, (label, _, s) in DEF.items():
        br = f"mcf-data-{acct}"
        raw = (yaml.safe_load((ROOT / f"config/account_{acct}.yaml").read_text()).get("strategies") or {})
        away = {k for k, v in A._strategies(d.get("asof_session"))[acct].items() if isinstance(v, dict) and not v.get("enabled")
                and (v.get("benched") or {}).get("away") and (raw.get(k) or {}).get("enabled")}   # GY-BENCH guests away (moved-out blocks excluded)
        assert A.ACCOUNTS[acct] == label and d["labels"][acct] == label and len(d["accounts"][acct]) + len(away) == N_SETUPS[acct]
        assert post[acct] == br and acct in P.LB_ACCOUNTS and acct in P.COLORS and acct in P.TOTALS_EXCLUDED
        assert team.ACCOUNT_TAG[acct] == label and team.ACCOUNT_BRANCH[acct] == br and allocate.LABEL[acct] == label
        assert br in inactive.BRANCHES and intraday.BRANCH[acct] == br
        assert reconcile_pl.BRANCH[acct] == br and reconcile_pl.KEYS[acct] == f"ALPACA_{s}"
        assert acct in export.ACCOUNTS and harness.data_branch(acct) == f"origin/{br}"
        assert f'k: "{acct}", name: "{label}"' in html
        assert f'{acct}: ["{label}", "{br}", "?account={acct}"]' in html
        assert f'["{acct}", "{label}", "{br}", "?account={acct}"]' in html
        assert f'{acct}: "{br}"' in rep and f'?account={acct}">{label}</a>' in html


def test_ledger_entry():
    rows = [json.loads(x) for x in (ROOT / "research/ledger.jsonl").read_text().splitlines() if x.strip()]
    e = [r for r in rows if r["id"] == "2026-11-11-testing-def-accounts"]
    assert len(e) == 1 and e[0]["effective"] == "2026-11-12" and e[0]["kind"] == "process"
