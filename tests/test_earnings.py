import json
from datetime import date

from mcf.data import earnings as E


def test_window_is_four_trading_days_each_side():
    w = E.window(date(2026, 10, 7), 4)
    assert w[0] == date(2026, 10, 1) and w[-1] == date(2026, 10, 13) and len(w) == 9


def test_blackout_from_calendar_and_cache(tmp_path):
    calls = []

    def get(url):
        calls.append(url)
        d = url.rsplit("=", 1)[1]
        return {"data": {"rows": [{"symbol": "GH"}] if d == "2026-10-09" else [{"symbol": "ZZZ"}]}}

    r = E.blackout(date(2026, 10, 7), ["GH", "TWLO"], 4, tmp_path, get=get, log=lambda *a: None)
    assert set(r["symbols"]) == {"GH"} and r["complete"] and r["source"] == "nasdaq"
    n = len(calls)
    E.blackout(date(2026, 10, 7), ["GH", "TWLO"], 4, tmp_path, get=get, log=lambda *a: None)
    assert len(calls) == n                       # second job of the day reuses the cached list


def test_blackout_falls_back_when_calendar_down(tmp_path, monkeypatch):
    monkeypatch.setattr(E, "_alpaca_news", lambda syms, a, b: {"GH": ["2026-10-05"]})

    def down(url):
        raise OSError("blocked")

    r = E.blackout(date(2026, 10, 7), ["GH"], 4, tmp_path, get=down, log=lambda *a: None)
    assert r["source"] == "alpaca-news" and not r["complete"] and "GH" in r["symbols"]


# EARNFIX (2027-01-02): retries, carried calendar, news paging


def test_http_get_retries_then_succeeds(monkeypatch):
    import types

    calls, sleeps = [], []

    class Resp:
        def raise_for_status(self):
            pass

        def json(self):
            return {"data": {"rows": []}}

    def fake_get(url, headers=None, timeout=None):
        calls.append(timeout)
        if len(calls) < 3:
            raise OSError("read timed out")
        return Resp()

    monkeypatch.setitem(__import__("sys").modules, "requests", types.SimpleNamespace(get=fake_get))
    assert E._http_get("u", sleep=sleeps.append) == {"data": {"rows": []}}
    assert len(calls) == 3 and calls[0] == E.TIMEOUT and sleeps == [E.BACKOFF, 2 * E.BACKOFF]


def test_http_get_raises_after_last_try(monkeypatch):
    import types

    import pytest

    def fake_get(url, headers=None, timeout=None):
        raise OSError("read timed out")

    monkeypatch.setitem(__import__("sys").modules, "requests", types.SimpleNamespace(get=fake_get))
    with pytest.raises(OSError):
        E._http_get("u", tries=2, sleep=lambda s: None)


def test_carried_calendar_covers_a_later_outage(tmp_path, monkeypatch):
    monkeypatch.setattr(E, "_alpaca_news", lambda syms, a, b: {"X": ["2027-01-07"]})

    def up(url):
        d = url.rsplit("=", 1)[1]
        return {"data": {"rows": [{"symbol": "JPM"}] if d == "2027-01-13" else [{"symbol": "ZZZ"}]}}

    def down(url):
        raise OSError("read timed out")

    r = E.blackout(date(2027, 1, 4), ["ZZZ"], 4, tmp_path, get=up, log=lambda *a: None)   # JPM not in today's universe
    assert r["source"] == "nasdaq" and set(r["symbols"]) == {"ZZZ"}
    saved = json.loads((tmp_path / E.CAL_DIR / "2027-01-04.json").read_text())
    assert saved["symbols"]["JPM"] == ["2027-01-13"] and saved["covers"] >= "2027-01-20"   # 01-13 only in the HORIZON
    r = E.blackout(date(2027, 1, 8), ["JPM", "X", "Y"], 4, tmp_path, get=down, log=lambda *a: None)
    assert r["symbols"] == {"JPM": ["2027-01-13"], "X": ["2027-01-07"]} and r["complete"]
    assert r["source"] == "nasdaq-carried-2027-01-04+news"
    r = E.blackout(date(2027, 1, 25), ["JPM"], 4, tmp_path, get=down, log=lambda *a: None)   # too old: news only
    assert r["source"] == "alpaca-news" and not r["complete"]


def test_carried_calendar_must_reach_window_end(tmp_path, monkeypatch):
    monkeypatch.setattr(E, "_alpaca_news", lambda syms, a, b: {})
    (tmp_path / E.CAL_DIR).mkdir()
    (tmp_path / E.CAL_DIR / "2027-01-04.json").write_text(json.dumps({"covers": "2027-01-11", "symbols": {"JPM": ["2027-01-08"]}}))

    def down(url):
        raise OSError("read timed out")

    r = E.blackout(date(2027, 1, 8), ["JPM"], 4, tmp_path, get=down, log=lambda *a: None)   # window ends 01-14
    assert r["source"] == "alpaca-news" and not r["complete"] and r["symbols"] == {}


def test_forward_fetch_failure_keeps_todays_list(tmp_path):
    seen = []

    def flaky(url):
        d = url.rsplit("=", 1)[1]
        seen.append(d)
        if d > "2027-01-14":
            raise OSError("timed out")
        return {"data": {"rows": [{"symbol": "GH"}]}}

    r = E.blackout(date(2027, 1, 8), ["GH"], 4, tmp_path, get=flaky, log=lambda *a: None)
    assert r["source"] == "nasdaq" and r["complete"] and "GH" in r["symbols"]
    assert not (tmp_path / E.CAL_DIR).exists()


def test_news_fallback_pages(monkeypatch):
    import sys
    import types

    class Item:
        def __init__(self, h, s, t):
            self.headline, self.symbols, self.created_at = h, s, t

    pages = [types.SimpleNamespace(data={"news": [Item("AAA reports Q3 results", ["AAA"], "2027-01-05T12:00")]},
                                   next_page_token="p2"),
             types.SimpleNamespace(data={"news": [Item("BBB quarterly results", ["BBB"], "2027-01-04T12:00"),
                                                  Item("CCC new CEO", ["CCC"], "2027-01-04T12:00")]},
                                   next_page_token=None)]
    reqs = []

    class Client:
        def __init__(self, *a):
            pass

        def get_news(self, req):
            reqs.append(getattr(req, "page_token", None))
            return pages[len(reqs) - 1]

    class Req:
        def __init__(self, **kw):
            self.__dict__.update(kw)
            self.page_token = None

    monkeypatch.setitem(sys.modules, "alpaca.data.historical.news", types.SimpleNamespace(NewsClient=Client))
    monkeypatch.setitem(sys.modules, "alpaca.data.requests", types.SimpleNamespace(NewsRequest=Req))
    monkeypatch.setenv("ALPACA_API_KEY", "k")
    monkeypatch.setenv("ALPACA_SECRET_KEY", "s")
    out = E._alpaca_news(["AAA", "BBB", "CCC"], date(2027, 1, 1), date(2027, 1, 6))
    assert out == {"AAA": ["2027-01-05"], "BBB": ["2027-01-04"]} and reqs == [None, "p2"]
