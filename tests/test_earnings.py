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
    assert r["symbols"] == {"JPM": ["2027-01-13"], "X": ["2027-01-07"]}
    assert r["source"] == "nasdaq-carried-2027-01-04+news" and r["complete"] is False   # a stand-in, never "complete"
    assert r["carried_from"] == "2027-01-04" and r["carried_age_days"] == 4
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
    saved = json.loads((tmp_path / E.CAL_DIR / "2027-01-08.json").read_text())
    assert saved["covers"] == "2027-01-14"          # window only: too short to stand in on a later day


def test_news_fallback_pages_through_the_real_client(monkeypatch):
    """Through alpaca-py's own NewsClient with only the HTTP layer (RESTClient.get) faked: 5 pages of 50 items, the
    earnings headline on page 3. With limit=50 (the old request) the library stops after page 1 and finds nothing."""
    pytest = __import__("pytest")
    pytest.importorskip("alpaca")
    from alpaca.common.rest import RESTClient

    calls = []

    def fake_get(self, path, data=None, **kw):
        calls.append(dict(data or {}))
        k = int(data.get("page_token") or 0)
        news = [{"id": k * 50 + j, "headline": "AAA reports third quarter results" if (k, j) == (2, 7) else f"item {j}",
                 "author": "a", "content": "", "summary": "", "url": "", "images": [], "source": "s",
                 "symbols": ["AAA"], "created_at": "2027-01-05T12:00:00Z", "updated_at": "2027-01-05T12:00:00Z"}
                for j in range(50)]
        return {"news": news, "next_page_token": str(k + 1) if k < 4 else None}

    monkeypatch.setattr(RESTClient, "get", fake_get)
    monkeypatch.setenv("ALPACA_API_KEY", "k")
    monkeypatch.setenv("ALPACA_SECRET_KEY", "s")
    calls.clear()
    assert E._alpaca_news(["AAA"], date(2027, 1, 1), date(2027, 1, 6), limit=50) == {}   # the pre-fix request
    assert len(calls) == 1
    calls.clear()
    assert E._alpaca_news(["AAA"], date(2027, 1, 1), date(2027, 1, 6)) == {"AAA": ["2027-01-05"]}
    assert len(calls) == 5 and all(c["limit"] <= 50 for c in calls)


class _Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def test_budget_caps_the_whole_fetch_then_falls_back(tmp_path, monkeypatch):
    monkeypatch.setattr(E, "_alpaca_news", lambda syms, a, b: {})
    clk, calls = _Clock(), []

    def slow(url):              # every date answers, but each takes 20 s of wall clock
        calls.append(url)
        clk.t += 20
        return {"data": {"rows": [{"symbol": "GH"}]}}

    r = E.blackout(date(2027, 1, 8), ["GH"], 4, tmp_path, get=slow, log=lambda *a: None, budget_s=90, clock=clk)
    assert r["source"] == "alpaca-news" and not r["complete"] and len(calls) == 5 and clk.t == 100


def test_http_get_respects_the_deadline(monkeypatch):
    import sys
    import types

    import pytest

    clk, seen, sleeps = _Clock(), [], []

    def fake_get(url, headers=None, timeout=None):
        seen.append(timeout)
        clk.t += timeout[1]
        raise OSError("read timed out")

    monkeypatch.setitem(sys.modules, "requests", types.SimpleNamespace(get=fake_get))
    with pytest.raises(OSError):
        E._http_get("u", sleep=lambda w: (sleeps.append(w), setattr(clk, "t", clk.t + w)), deadline=40, clock=clk)
    assert seen[0] == (5, 30) and seen[1][1] <= 7 and clk.t <= 40   # 2nd try shrunk to the time left, no 3rd try
    with pytest.raises(E.BudgetSpent):
        E._http_get("u", deadline=clk.t + 0.5, clock=clk)


def test_look_ahead_once_then_reused(tmp_path):
    calls = []

    def up(url):
        calls.append(url.rsplit("=", 1)[1])
        d = calls[-1]
        return {"data": {"rows": [{"symbol": "JPM"}] if d == "2027-01-20" else [{"symbol": "ZZZ"}]}}

    E.blackout(date(2027, 1, 4), ["ZZZ"], 4, tmp_path, get=up, log=lambda *a: None)
    assert len(calls) == 9 + E.HORIZON
    calls.clear()
    E.blackout(date(2027, 1, 5), ["ZZZ"], 4, tmp_path, get=up, log=lambda *a: None)   # yesterday's reaches far enough
    assert len(calls) == 9
    c = json.loads((tmp_path / E.CAL_DIR / "2027-01-05.json").read_text())
    assert c["covers"] == "2027-01-22" and c["symbols"]["JPM"] == ["2027-01-20"]       # forward part carried over
    calls.clear()
    E.blackout(date(2027, 1, 4), ["ZZZ"], 4, tmp_path / "b", get=up, log=lambda *a: None, budget_s=E.AHEAD_MIN_S - 1)
    assert len(calls) == 9                                                              # budget near: no look-ahead


def test_saved_calendars_are_pruned(tmp_path):
    d = tmp_path / E.CAL_DIR
    d.mkdir()
    for x in ("2026-12-01", "2026-12-20", "notes"):
        (d / f"{x}.json").write_text("{}")
    E._save_calendar(tmp_path, date(2027, 1, 4), {"A": ["2027-01-05"]}, date(2027, 1, 20))
    assert sorted(f.stem for f in d.glob("*.json")) == ["2026-12-20", "2027-01-04", "notes"]


def test_slow_but_working_day_keeps_the_full_nasdaq_list(tmp_path, monkeypatch):
    """Re-review: 12 s per request (pre-fault days took up to 83 s for the window) must still give the full Nasdaq list
    under the default budget; the look-ahead runs only while AHEAD_MIN_S is left after the window."""
    monkeypatch.setattr(E, "_alpaca_news", lambda syms, a, b: (_ for _ in ()).throw(AssertionError("no fallback")))
    clk, calls = _Clock(), []

    def slow(url):
        calls.append(url.rsplit("=", 1)[1])
        clk.t += 12
        return {"data": {"rows": [{"symbol": "GH"}] if calls[-1] == "2027-01-14" else [{"symbol": "ZZZ"}]}}

    r = E.blackout(date(2027, 1, 8), ["GH", "ZZZ"], 4, tmp_path, get=slow, log=lambda *a: None, clock=clk)
    assert r["source"] == "nasdaq" and r["complete"] and r["symbols"]["GH"] == ["2027-01-14"]
    assert len(r["symbols"]["ZZZ"]) == 8                                  # every window date answered
    # the window took 108 s; 102 s were left (>= AHEAD_MIN_S), so the look-ahead ran until the budget stopped it (the
    # fake request ignores the deadline; the real _http_get shrinks its timeout to the time left)
    assert len(calls) > 9 and clk.t <= E.BUDGET_S + 12
    assert (tmp_path / E.CAL_DIR / "2027-01-08.json").exists()


def test_look_ahead_is_skipped_when_the_window_used_most_of_the_budget(tmp_path):
    clk, calls = _Clock(), []

    def slow(url):
        calls.append(url)
        clk.t += 20
        return {"data": {"rows": [{"symbol": "GH"}]}}

    r = E.blackout(date(2027, 1, 8), ["GH"], 4, tmp_path, get=slow, log=lambda *a: None, clock=clk)  # 180 s window
    assert r["source"] == "nasdaq" and r["complete"] and len(calls) == 9   # 30 s left < AHEAD_MIN_S: no look-ahead
