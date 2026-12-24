"""SR- setups (steady_1201 research near-misses, owner 2026-12-02): rules, labels, placement. Educational only - not
financial advice."""
import json
from datetime import date, time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from mcf.backtest.engine import rank_contexts
from mcf.strategies import steady_research as SR
from mcf.strategies.base import DayContext
from mcf.strategies.setups import REGISTRY

ROOT = Path(__file__).resolve().parents[1]
DAY = date(2026, 12, 2)
SR_SETUPS = {"SR-R10F-inplay-momentum-1100": ("sr_r10f", "explore1"),
             "SR-R9D-inplay-sectorstrength-1130": ("sr_r9d", "livelab"),
             "SR-R9F-inplay-momentum-vote": ("sr_r9f", "graveyard")}   # ROT-B8 2026-12-24 (GYH V1 Graveyard floor, from 12-28): Testing D -> Graveyard
TESTING = ("testing2", "explore1", "livelab", "testingd", "testinge", "testingf")


def _bars(o: float, drift: float, seed: int, n: int = 390, noise: float = 0.0008) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    idx = pd.date_range(pd.Timestamp(f"{DAY} 09:30", tz="America/New_York"), periods=n, freq="1min")
    c = o * np.exp(np.cumsum(drift + noise * rng.standard_normal(n)))
    op = np.r_[o, c[:-1]]
    return pd.DataFrame({"open": op, "high": np.maximum(op, c) * 1.0005, "low": np.minimum(op, c) * 0.9995,
                         "close": c, "volume": np.full(n, 10000.0)}, index=idx)


def _day(n_names: int = 25, upto: str | None = None):
    """n_names stocks: gap i% (name S00 the biggest gap), the first 3 trend up hard, the next 3 down hard."""
    peers = {"SPY": _bars(600, 0.0, 1), "XLK": _bars(200, 0.0, 2)}
    ctxs = []
    for i in range(n_names):
        gap = 0.30 - 0.01 * i
        drift = 0.0006 if i < 3 else (-0.0006 if i < 6 else 0.0)
        pc = 50.0
        b = _bars(pc * (1 + gap), drift, 100 + i)
        peers[f"S{i:02d}"] = b
    if upto:
        cut = pd.Timestamp(f"{DAY} {upto}", tz="America/New_York")
        peers = {k: v[v.index <= cut] for k, v in peers.items()}
    for i in range(n_names):
        s = f"S{i:02d}"
        ctxs.append(DayContext(symbol=s, date=DAY, bars=peers[s], prev_close=50.0, prev_high=51, prev_low=49, atr=2.0,
                               avg_dollar_volume=50e6, peers=peers))
    rank_contexts(ctxs)
    return ctxs


def _signals(cls, ctxs, **params):
    st = cls(**params)
    out = []
    for c in ctxs:
        if st.eligible(c):
            out += st.signals(c)
    return out


def test_registry_and_top_gap():
    for cls in ("sr_r10f", "sr_r9d", "sr_r9f"):
        assert cls in REGISTRY
    ctxs = _day()
    assert SR.top_gap(ctxs[0].universe, 10) == [f"S{i:02d}" for i in range(10)]
    st = SR.SRR10F()
    assert st.eligible(ctxs[9]) and not st.eligible(ctxs[10])       # top 10 by |gap| only
    assert {"SPY", "XLK"} <= set(st.context_symbols)


def test_r10f_one_name_at_1100_hold_to_1555():
    sig = _signals(SR.SRR10F, _day())
    assert len(sig) == 1
    s = sig[0]
    bars = _day()[int(s.symbol[1:])].bars
    assert bars.index[s.bar_index].time() == time(10, 59)           # decided at the 11:00 bar close, market entry next bar
    assert s.entry_type == "market" and s.exit_by == time(15, 55) and s.target is None
    assert s.side == 1 and s.symbol in {"S00", "S01", "S02"}          # the rank score leans to the strongest uptrend
    px = bars["close"].iloc[s.bar_index]
    assert s.stop < px and abs((px - s.stop) / px - s.meta["sigma30"] * np.sqrt(385 - 90)) < 1e-9
    assert s.meta["source"] == "steady_1201 research"


def test_r9d_and_r9f_sides_and_times():
    d = _signals(SR.SRR9D, _day())
    assert 1 <= len(d) <= 5
    for s in d:
        assert _day()[int(s.symbol[1:])].bars.index[s.bar_index].time() == time(11, 29)
        assert (s.side == 1) == (s.symbol in {"S00", "S01", "S02"}) or s.symbol not in {f"S0{i}" for i in range(6)}
    f = _signals(SR.SRR9F, _day())
    assert f, "trending in-play names must vote 6 of 6"
    for s in f:
        t = _day()[int(s.symbol[1:])].bars.index[s.bar_index].time()
        assert time(10, 29) <= t <= time(13, 29) and (t.minute + 1) % 15 == 0
        if int(s.symbol[1:]) < 3:
            assert s.side == 1
    traded = {s.symbol for s in f}
    assert {"S00", "S01", "S02"} <= traded
    assert not traded & {"S03", "S04", "S05"}       # gap up but trending down: the gap vote disagrees (5 of 6 at most)


def test_causal_no_signal_before_decision_and_live_bar_matches():
    early = _signals(SR.SRR10F, _day(upto="10:58"))
    assert early == []
    live = _day(upto="10:59")                                        # the poll right after 11:00: last bar 10:59
    sig = _signals(SR.SRR10F, live)
    full = _signals(SR.SRR10F, _day())
    assert [(s.symbol, s.side) for s in sig] == [(s.symbol, s.side) for s in full]
    c = next(c for c in live if c.symbol == sig[0].symbol)
    assert sig[0].bar_index == len(c.bars) - 1                       # the runner enters only on the latest bar


def test_no_universe_no_signal():
    c = _day()[0]
    c.universe = None
    assert SR.SRR9F().signals(c) == [] and not SR.SRR9F().eligible(c)


def _acct(a):
    return yaml.safe_load((ROOT / f"config/account_{a}.yaml").read_text())


def test_each_sr_setup_in_exactly_one_testing_account_last_in_order():
    for code, (cls, home) in SR_SETUPS.items():
        where = [a for a in TESTING + ("primary", "gen", "graveyard")
                 if (ROOT / f"config/account_{a}.yaml").exists()
                 and ((_acct(a).get("strategies") or {}).get(code) or {}).get("enabled")]
        assert where == [home], (code, where)
        cfg = _acct(home)
        assert cfg["strategies"][code]["class"] == cls
        assert code in cfg["live"]["setup_order"]
        assert "steady_1201" in cfg["strategies"][code]["tags"] and "RESEARCH" in cfg["strategies"][code]["tags"]
    asg = json.loads((ROOT / "docs/live/assignments.json").read_text())
    for code, (_, home) in SR_SETUPS.items():
        assert asg["setups"][code]["accounts"] == [home]


def test_research_labels_everywhere():
    names = yaml.safe_load((ROOT / "config/setup_names.yaml").read_text())
    page = json.loads((ROOT / "docs/live/setup_names.json").read_text())
    for code in SR_SETUPS:
        assert code.startswith("SR-")
        for src in (names, page):
            n = src[code]
            assert n["name"].startswith("Research: ")
            assert n["tag"] == "RESEARCH" and "steady_1201" in n["source"]
            assert "did NOT pass the research bar" in n["what"] and "owner-directed live paper test 2026-12-02" in n["what"]
    html = (ROOT / "docs/live/index.html").read_text()
    assert "research-sourced" in html                                   # leaderboard / streak chip
