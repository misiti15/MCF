"""Options WATCH alerts (owner 2026-12-02): rule, liquidity gate, dedupe / cap, email text, read-only data, outcomes.
Synthetic data only (no network). Educational only - not financial advice."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from mcf.options import data as D
from mcf.options import outcomes as O
from mcf.options import watch as W

EARNINGS_EXCLUDED = W.earnings_excluded                      # the real one (the autouse fixture stubs it)

NY = "America/New_York"
DAY = "2026-12-01"                       # a Tuesday
NOW = pd.Timestamp(f"{DAY} 10:30:20", tz=NY)


@pytest.fixture(autouse=True)
def _paused(monkeypatch):
    """Emails stay paused in tests whatever config/default.yaml says (no SMTP call can happen)."""
    from mcf.report import brief
    monkeypatch.setattr(brief, "emails_paused", lambda: True)
    monkeypatch.delenv("MCF_SMTP_USER", raising=False)
    monkeypatch.delenv("MCF_SMTP_PASSWORD", raising=False)
    monkeypatch.setattr(W, "earnings_excluded", lambda *a, **k: {})   # no calendar calls in tests


def cfg(**over):
    c = W.load_config()
    c = json.loads(json.dumps(c))
    c["core"] = ["NVDA", "SPY"]
    c["inplay"]["enabled"] = False
    for k, v in over.items():
        c[k].update(v) if isinstance(v, dict) else c.__setitem__(k, v)
    return c


# ---------------------------------------------------------------- synthetic market
def _minutes(sym: str, n: int) -> pd.DataFrame:
    rng = np.random.default_rng(sum(map(ord, sym)))
    t = np.arange(n)
    drift = {"NVDA": 0.0003, "SPY": 0.0, "XLK": 0.00002}.get(sym, 0.0)
    px = 100 * (1 + drift * t) * np.exp(np.cumsum(rng.normal(0, 0.0002, n)))
    idx = pd.date_range(f"{DAY} 09:30", periods=n, freq="1min", tz=NY)
    return pd.DataFrame({"open": px, "high": px * 1.0003, "low": px * 0.9997, "close": px, "volume": 1000.0}, index=idx)


def _bars_json(df: pd.DataFrame) -> list[dict]:
    return [{"t": t.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ"), "o": r.open, "h": r.high, "l": r.low,
             "c": r.close, "v": r.volume} for t, r in df.iterrows()]


def _daily(n=30) -> pd.DataFrame:
    idx = pd.bdate_range(end=pd.Timestamp(DAY) - pd.Timedelta(days=1), periods=n, tz=NY)
    return pd.DataFrame({"open": 100.0, "high": 101.0, "low": 99.0, "close": 100.0, "volume": 1e6}, index=idx)


def _chain_json(today: dt.date) -> dict:
    exp7, exp0 = today + dt.timedelta(days=7), today
    db = {"t": f"{today}T05:00:00Z", "v": 500}

    def snap(bid, ask, delta, vol=db):
        return {"latestQuote": {"bp": bid, "ap": ask}, "greeks": {"delta": delta, "gamma": 0.05},
                "impliedVolatility": 0.45, "dailyBar": vol, "prevDailyBar": {"v": 900}}
    return {"snapshots": {
        D.occ_symbol("NVDA", exp7, True, 100): snap(3.00, 3.08, 0.66),      # the pick
        D.occ_symbol("NVDA", exp0, True, 100): snap(2.00, 2.02, 0.65),      # 0 DTE: excluded
        D.occ_symbol("NVDA", exp7, True, 102): snap(1.90, 1.96, 0.52),      # delta out of range
        D.occ_symbol("NVDA", exp7, True, 99): snap(3.50, 4.00, 0.70),       # spread too wide
    }}


class FakeHTTP:
    def __init__(self, n=60):
        self.calls, self.n = [], n

    def __call__(self, path, params):
        D._check(path)                          # the real allow-list
        self.calls.append(path)
        if path == "/v2/stocks/bars":
            syms = params["symbols"].split(",")
            if params["timeframe"] == "1Day":
                return {"bars": {s: _bars_json(_daily()) for s in syms}}
            return {"bars": {s: _bars_json(_minutes(s, self.n)) for s in syms}}
        if path.startswith("/v1beta1/options/snapshots/NVDA"):
            return _chain_json(dt.date.fromisoformat(DAY))
        if path.startswith("/v1beta1/options/snapshots/"):
            return {"snapshots": {}}
        raise AssertionError(path)


# ---------------------------------------------------------------- rule evaluation
def _f(**k):
    f = {"sym": "NVDA", "g": 60, "sig": 0.001, "z_ret": 2.0, "z_rs": 1.5, "rs_spy": 0.01, "rs_sec": 0.01,
         "vwap": 1.5, "orb": 1.0, "ret_o": 0.015, "sector": "XLK", "gap": 0.01}
    f.update(k)
    return f


def test_score_long_short_and_failures():
    c = cfg()
    assert W.score(_f(), c, False)["side"] == 1
    s = W.score(_f(z_ret=-2.0, z_rs=-1.5, vwap=-1.5, orb=-1.0, rs_spy=-0.01), c, False)
    assert s["side"] == -1 and s["S"] < -0.5
    assert W.score(_f(orb=0.0), c, False)["fail"] == "inside the opening range"
    assert W.score(_f(vwap=-0.5), c, False)["fail"] == "inputs disagree"
    weak = W.score(_f(z_ret=0.6, z_rs=0.6, vwap=0.6), c, False)
    assert weak["side"] == 0 and "theta" in weak["fail"]
    # theta comes from the config file (swappable without code changes)
    assert W.score(_f(z_ret=1.2, z_rs=0.6, vwap=0.6), cfg(signal={"theta": 0.3, "min_abs_z_ret": 0}), False)["side"] == 1
    # ETFs measure strength vs SPY; SPY itself uses its own return
    etf = W.score(_f(sym="QQQ", rs_spy=-0.001, z_rs=5.0), c, True)
    assert etf["vs"] == "SPY" and etf["side"] == 0
    assert W.score(_f(sym="SPY"), c, True)["vs"].startswith("own")


# ---------------------------------------------------------------- liquidity gate / contract
def _row(**k):
    r = {"symbol": "X", "type": "C", "dte": 7, "delta": 0.65, "bid": 2.0, "ask": 2.08, "mid": 2.04, "spr_pct": 3.9,
         "day_vol": 100, "prev_vol": 0, "strike": 100.0}
    r.update(k)
    return r


def test_liquidity_gate():
    c = cfg()
    assert W.liquidity_fail(_row(), c, is_etf=False) is None
    assert "spread" in W.liquidity_fail(_row(), c, is_etf=True)            # ETFs: <= 3 %
    assert "spread" in W.liquidity_fail(_row(spr_pct=5.5), c, is_etf=False)
    assert "volume" in W.liquidity_fail(_row(day_vol=10, prev_vol=50), c, is_etf=False)
    assert W.liquidity_fail(_row(day_vol=10, prev_vol=500), c, is_etf=False) is None
    assert "quote" in W.liquidity_fail(_row(bid=0.0, mid=float("nan")), c, is_etf=False)


def test_select_contract_delta_dte_and_side():
    c = cfg()
    ch = pd.DataFrame([_row(symbol="A0", dte=0, delta=0.65, spr_pct=1.0), _row(symbol="A7", dte=7, delta=0.62),
                       _row(symbol="B7", dte=7, delta=0.66, spr_pct=2.0), _row(symbol="C20", dte=20, delta=0.65),
                       _row(symbol="P7", type="P", dte=7, delta=-0.64), _row(symbol="D7", dte=7, delta=0.55)])
    con, _ = W.select_contract(ch, 1, c, False)
    assert con["symbol"] == "B7"                           # 0 DTE and 20 DTE excluded; closest to 0.65
    assert W.select_contract(ch, -1, c, False)[0]["symbol"] == "P7"
    con0, _ = W.select_contract(ch, 1, cfg(contract={"allow_0dte": True, "dte_min": 0}), False)
    assert con0["symbol"] == "A0"
    none, why = W.select_contract(ch[ch.symbol == "B7"].assign(spr_pct=9.0), 1, c, False)
    assert none is None and "liquidity gate" in why


# ---------------------------------------------------------------- dedupe / cap
def test_dedupe_and_cap():
    c = cfg(alerts={"max_emails_per_day": 3, "max_names_per_email": 2})
    fired = [{"symbol": s, "S": v} for s, v in (("A", 0.6), ("B", -0.9), ("C", 0.7), ("A", 0.8))]
    em, lo = W.dedupe_and_cap(fired, {"C"}, 0, c)
    assert [a["symbol"] for a in em] == ["B", "A"] and lo == []          # C already alerted; A once
    em, lo = W.dedupe_and_cap(fired, set(), 0, c)
    assert [a["symbol"] for a in em] == ["B", "A"] and [a["symbol"] for a in lo] == ["C"]
    em, lo = W.dedupe_and_cap(fired, set(), 3, c)                         # 3 emails already: log only
    assert em == [] and len(lo) == 3


def test_run_watch_end_to_end_dedupes_caps_and_uses_market_data_only(tmp_path, monkeypatch):
    http = FakeHTTP()
    monkeypatch.setattr(W.D, "http_get", http)
    out = W.run_watch(tmp_path, cfg(email_enabled=False), now_et=NOW, getter=http)
    assert out["fired"] == ["NVDA"] and out["emailed"] == ["NVDA"]
    assert out["email_status"] == "paused"          # options switch off: report.email_enabled: false is honoured
    a = json.loads((tmp_path / "alerts" / f"{DAY}.jsonl").read_text())
    assert a["contract"]["symbol"] == D.occ_symbol("NVDA", dt.date(2026, 12, 8), True, 100)
    assert a["side"] == 1 and a["plan"]["stop"] < a["spot"] < a["plan"]["target"]
    assert all(p.startswith(D.ALLOWED_PATHS) for p in http.calls)
    # second run the same day: no second alert for NVDA, no second email
    out2 = W.run_watch(tmp_path, cfg(), now_et=NOW + pd.Timedelta(minutes=15), getter=FakeHTTP(75))
    assert out2["emailed"] == [] and len((tmp_path / "emails" / f"{DAY}.jsonl").read_text().splitlines()) == 1
    # cap: with 3 emails already sent a new name is logged only
    (tmp_path / "alerts" / f"{DAY}.jsonl").unlink()
    (tmp_path / "emails" / f"{DAY}.jsonl").write_text('{"n":1}\n{"n":2}\n{"n":3}\n')
    out3 = W.run_watch(tmp_path, cfg(), now_et=NOW, getter=FakeHTTP())
    assert out3["emailed"] == [] and out3["logged_only"] == ["NVDA"]


def test_dry_run_prints_and_writes_nothing(tmp_path, capsys):
    out = W.run_watch(tmp_path, cfg(), now_et=NOW, getter=FakeHTTP(), dry_run=True)
    assert out["email_status"] == "dry_run" and not any(tmp_path.iterdir())
    printed = capsys.readouterr().out
    assert W.DISCLAIMER in printed and "Suggested plan, unvalidated" in printed


def test_outside_window_does_nothing(tmp_path):
    assert W.run_watch(tmp_path, cfg(), now_et=pd.Timestamp(f"{DAY} 13:00", tz=NY), getter=FakeHTTP())["status"] \
        == "outside_window"
    assert W.run_watch(tmp_path, cfg(), now_et=pd.Timestamp("2026-12-25 10:00", tz=NY))["status"] == "outside_window"


# ---------------------------------------------------------------- email text
def test_email_text_has_disclaimer_and_plan_label():
    a = {"symbol": "NVDA", "side": -1, "spot": 100.0, "time_et": "10:15", "reasons": ["r1", "r2"], "inplay": True,
         "contract": {"symbol": "NVDA261208P00102000", "type": "P", "strike": 102.0, "expiry": "2026-12-08", "dte": 7,
                      "bid": 3.0, "ask": 3.1, "mid": 3.05, "spr_pct": 3.3, "delta": -0.65, "iv": 0.4, "day_vol": 10,
                      "prev_vol": 300},
         "plan": {"stop": 101.0, "target": 98.0, "atr": 2.0, "time_exit": "15:30", "breakeven_expiry": 98.9,
                  "breakeven_move_pct": -1.1, "spread_underlying_move": 0.15, "opt_at_stop": 2.4, "opt_at_target": 4.4},
         "cfg_plan": {"stop_atr": 0.5, "target_atr": 1.0}}
    subj, text, html = W.build_email([a], DAY, NOW, "interim-test")
    assert "Unvalidated research watch alert — not a trade signal. Educational only — not financial advice." in text
    assert text.count(W.DISCLAIMER) == 2 and W.DISCLAIMER in html
    assert "Suggested plan, unvalidated" in text and "NVDA261208P00102000" in text and "Break-even" in text
    assert "15:30" in text and "IV 40.0%" in text and "unvalidated" in subj


# ---------------------------------------------------------------- no trading endpoints
def test_no_trading_endpoint():
    for bad in ("/v2/orders", "/v2/positions", "/v2/account", "/v2/stocks/bars/../../orders"):
        with pytest.raises(ValueError):
            D._check(bad)
    assert D.BASE == "https://data.alpaca.markets"
    src = "".join(p.read_text() for p in (Path(W.__file__).parent).glob("*.py"))
    for needle in ("api.alpaca.markets/v2", "paper-api", "TradingClient", "submit_order", "/v2/orders", "trading_client"):
        assert needle not in src.replace("data.alpaca.markets", ""), needle
    wf = (Path(W.__file__).resolve().parents[2] / ".github" / "workflows" / "options_watch.yml").read_text()
    assert "ALPACA_TRADE" not in wf and "LONGHOLD" not in wf and "/v2/orders" not in wf


# ---------------------------------------------------------------- outcome filler
def _alert(side=1, ts="10:00"):
    return {"id": f"{DAY}-NVDA", "day": DAY, "time_et": ts, "ts": f"{DAY}T{ts}:20-05:00", "symbol": "NVDA",
            "side": side, "spot": 100.0, "S": 0.7, "emailed": True, "rule_version": "t",
            "contract": {"symbol": "NVDA261208C00100000", "bid": 2.9, "ask": 3.0, "delta": 0.65},
            "plan": {"stop": 100 - side * 1.0, "target": 100 + side * 2.0, "atr": 2.0, "time_exit": "15:30"}}


def _path(prices, start="10:00"):
    idx = pd.date_range(f"{DAY} {start}", periods=len(prices), freq="1min", tz=NY)
    p = np.asarray(prices, float)
    return pd.DataFrame({"open": p, "high": p + 0.05, "low": p - 0.05, "close": p, "volume": 1.0}, index=idx)


def test_outcome_target_first_and_stop_first():
    texit = pd.Timestamp(f"{DAY} 15:30", tz=NY)
    up = _path([100, 100.5, 101.2, 102.1, 101.0, 98.5])
    o = O.underlying_outcome(_alert(), up, texit)
    assert o["first_hit"] == "target" and o["first_hit_time"] == "10:03" and o["plan_r"] == pytest.approx(2.0)
    assert o["mfe_pct_close"] == pytest.approx(2.15) and o["mae_pct_close"] == pytest.approx(1.55)
    down = _path([100, 99.5, 97.9, 103])
    assert O.underlying_outcome(_alert(), down, texit)["first_hit"] == "stop"
    # short side mirrors: price falling is favourable
    s = O.underlying_outcome(_alert(side=-1), down, texit)
    assert s["mfe_pct_close"] == pytest.approx(2.15) and s["first_hit"] == "target"
    flat = _path([100, 100.2, 100.1, 99.9])
    f = O.underlying_outcome(_alert(), flat, texit)
    assert f["first_hit"] == "time_exit" and f["plan_r"] == pytest.approx(-0.1)


def test_outcome_option_path_and_time_exit():
    texit = pd.Timestamp(f"{DAY} 15:30", tz=NY)
    ob = pd.concat([_path([3.1, 3.3, 3.6], "10:01"), _path([4.2], "15:29"), _path([9.9], "15:45")])
    o = O.option_outcome(_alert(), ob, texit, "10:02")
    assert o["o_last_at_exit"] == pytest.approx(4.2) and o["o_last_trade_time"] == "15:29"   # 15:45 is after the exit
    assert o["o_ret_vs_ask_pct"] == pytest.approx(40.0)
    assert o["o_ret_after_spread_pct"] == pytest.approx((4.15 / 3.0 - 1) * 100, abs=0.01)
    assert o["o_at_plan_exit"] == pytest.approx(3.3) and o["o_high"] == pytest.approx(4.25)
    assert O.option_outcome(_alert(), None, texit, None)["o_status"].startswith("no option trades")


def test_run_eod_fills_outcomes_csv(tmp_path, monkeypatch):
    (tmp_path / "alerts").mkdir()
    (tmp_path / "alerts" / f"{DAY}.jsonl").write_text(json.dumps(_alert()) + "\n")

    def getter(path, params):
        D._check(path)
        if path == "/v2/stocks/bars":
            return {"bars": {"NVDA": _bars_json(_path([100, 101, 102.5, 101]))}}
        return {"bars": {"NVDA261208C00100000": _bars_json(_path([3.0, 3.5, 4.0], "10:01"))}}
    early = O.run_eod(tmp_path, cfg(), now_et=pd.Timestamp(f"{DAY} 15:00", tz=NY), getter=getter)
    assert early == []                                     # only after 16:00 ET
    rows = O.run_eod(tmp_path, cfg(email_enabled=False), now_et=pd.Timestamp(f"{DAY} 16:20", tz=NY), getter=getter)
    assert rows[0]["first_hit"] == "target" and rows[0]["o_last_at_exit"] == pytest.approx(4.0)
    csv = pd.read_csv(tmp_path / "outcomes.csv")
    assert list(csv["id"]) == [f"{DAY}-NVDA"] and (tmp_path / "emails" / f"{DAY}.recap").read_text().strip() == "paused"
    O.run_eod(tmp_path, cfg(), now_et=pd.Timestamp(f"{DAY} 16:20", tz=NY), getter=getter)   # idempotent
    assert len(pd.read_csv(tmp_path / "outcomes.csv")) == 1


def test_half_day_time_exit():
    assert W.time_exit("2026-12-24", cfg()).strftime("%H:%M") == "12:30"
    assert W.time_exit(DAY, cfg()).strftime("%H:%M") == "15:30"


# ---------------------------------------------------------------- options-only email switch (owner 2026-12-02)
class FakeSMTP:
    """Stands in for smtplib.SMTP_SSL: records messages, never touches the network."""
    sent: list = []

    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def login(self, user, pwd):
        pass

    def send_message(self, msg):
        FakeSMTP.sent.append(msg)


@pytest.fixture
def smtp(monkeypatch):
    from mcf.report import brief
    FakeSMTP.sent = []
    monkeypatch.setattr(brief.smtplib, "SMTP_SSL", FakeSMTP)
    monkeypatch.setenv("MCF_SMTP_USER", "u@example.com")
    monkeypatch.setenv("MCF_SMTP_PASSWORD", "x")
    monkeypatch.setenv("MCF_EMAIL_TO", "to@example.com")
    return FakeSMTP


def _body(msg) -> str:
    return msg.get_body(preferencelist=("plain",)).get_content()


def test_options_switch_is_on_in_the_shipped_config():
    assert W.load_config()["email_enabled"] is True


def test_switch_on_sends_alerts_despite_global_pause_and_keeps_dedupe_and_cap(tmp_path, monkeypatch, smtp):
    from mcf.report import brief
    assert brief.emails_paused() is True                                 # the global pause is on (autouse fixture)
    assert W.email_gate(cfg())[0] is True and W.email_gate(cfg(email_enabled=False))[0] is False
    monkeypatch.setattr(W.D, "http_get", FakeHTTP())
    out = W.run_watch(tmp_path, cfg(), now_et=NOW, getter=FakeHTTP())
    assert out["emailed"] == ["NVDA"] and out["email_status"] == "sent" and len(smtp.sent) == 1
    body = _body(smtp.sent[0])
    assert body.startswith(W.DISCLAIMER) and body.rstrip().endswith(W.DISCLAIMER)
    assert smtp.sent[0]["To"] == "to@example.com"
    # dedupe: the same name later the same day sends nothing
    out2 = W.run_watch(tmp_path, cfg(), now_et=NOW + pd.Timedelta(minutes=15), getter=FakeHTTP(75))
    assert out2["emailed"] == [] and len(smtp.sent) == 1
    # cap: 3 emails already today -> logged only, nothing sent
    (tmp_path / "alerts" / f"{DAY}.jsonl").unlink()
    (tmp_path / "emails" / f"{DAY}.jsonl").write_text('{"n":1}\n{"n":2}\n{"n":3}\n')
    out3 = W.run_watch(tmp_path, cfg(), now_et=NOW, getter=FakeHTTP())
    assert out3["emailed"] == [] and out3["logged_only"] == ["NVDA"] and len(smtp.sent) == 1


def test_switch_off_sends_nothing(tmp_path, monkeypatch, smtp):
    monkeypatch.setattr(W.D, "http_get", FakeHTTP())
    out = W.run_watch(tmp_path, cfg(email_enabled=False), now_et=NOW, getter=FakeHTTP())
    assert out["email_status"] == "paused" and smtp.sent == []
    c = cfg()
    c.pop("email_enabled")                                               # absent = the global pause applies
    assert W.deliver("s", "t", None, False, c) == "paused" and smtp.sent == []


def test_switch_on_sends_eod_recap_despite_global_pause(tmp_path, smtp):
    (tmp_path / "alerts").mkdir()
    (tmp_path / "alerts" / f"{DAY}.jsonl").write_text(json.dumps(_alert()) + "\n")

    def getter(path, params):
        D._check(path)
        if path == "/v2/stocks/bars":
            return {"bars": {"NVDA": _bars_json(_path([100, 101, 102.5, 101]))}}
        return {"bars": {"NVDA261208C00100000": _bars_json(_path([3.0, 3.5, 4.0], "10:01"))}}
    O.run_eod(tmp_path, cfg(), now_et=pd.Timestamp(f"{DAY} 16:20", tz=NY), getter=getter)
    assert (tmp_path / "emails" / f"{DAY}.recap").read_text().strip() == "sent" and len(smtp.sent) == 1
    assert "recap" in smtp.sent[0]["Subject"] and W.DISCLAIMER in _body(smtp.sent[0])
    O.run_eod(tmp_path, cfg(), now_et=pd.Timestamp(f"{DAY} 16:20", tz=NY), getter=getter)   # one recap per day
    assert len(smtp.sent) == 1


def test_dry_run_says_would_send_and_sends_nothing(tmp_path, capsys, smtp):
    W.run_watch(tmp_path, cfg(), now_et=NOW, getter=FakeHTTP(), dry_run=True)
    printed = capsys.readouterr().out
    assert "email gate: open for the options watch only" in printed and "WOULD SEND" in printed
    assert smtp.sent == [] and not any(tmp_path.iterdir())
    W.run_watch(tmp_path, cfg(email_enabled=False), now_et=NOW, getter=FakeHTTP(), dry_run=True)
    assert "would NOT send (paused)" in capsys.readouterr().out


# ---------------------------------------------------------------- earnings window (owner 2026-12-03)
def _cal(rows):
    """Fake Nasdaq calendar: {iso date: [symbols]}."""
    def get(url):
        d = url.rsplit("=", 1)[1]
        return {"data": {"rows": [{"symbol": s} for s in rows.get(d, [])]}}
    return get


def test_earnings_window_next5_and_after2():
    c = cfg()
    day = dt.date(2026, 12, 1)                                   # Tuesday
    rows = {"2026-12-08": ["AAA"],                               # +5 trading days: blocked
            "2026-12-09": ["BBB"],                               # +6: allowed
            "2026-11-30": ["CCC"],                               # yesterday: blocked (needs 2 days after)
            "2026-11-27": ["DDD"],                               # 2 trading days ago: allowed
            "2026-12-01": ["EEE"],                               # today: blocked
            "2026-12-02": ["SPY"]}                               # ETFs exempt
    out = EARNINGS_EXCLUDED(c, day, ["AAA", "BBB", "CCC", "DDD", "EEE", "SPY"], get=_cal(rows), log=lambda *_: None)
    assert set(out) == {"AAA", "CCC", "EEE"}


def test_earnings_calendar_down_blocks_stocks_not_etfs(monkeypatch):
    from mcf.data import earnings as E
    monkeypatch.setattr(E, "_alpaca_news", lambda *a, **k: {})
    def down(url):
        raise RuntimeError("down")
    out = EARNINGS_EXCLUDED(cfg(), dt.date(2026, 12, 1), ["NVDA", "SPY"], get=down, log=lambda *_: None)
    assert out == {"NVDA": "earnings calendar unavailable"}


def test_scan_skips_earnings_names(tmp_path):
    fired, diag = W.scan(cfg(), NOW, getter=FakeHTTP(), inplay=[], earnings={"NVDA": "earnings 2026-12-03"})
    assert not fired and {"symbol": "NVDA", "fail": "earnings 2026-12-03"} in diag
