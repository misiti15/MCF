"""SPY day-type columns (owner 2026-12-22): bucketing, the 'down-day only' flag, the cache and the card wiring.
Educational only - not financial advice."""
import json

import pandas as pd

from mcf.report import daytype as D
from mcf.report import expected as EXP


def test_bucket_edges():
    assert D.bucket(0.31) == "up"
    assert D.bucket(0.3) == "flat"      # strictly > +0.3%
    assert D.bucket(-0.3) == "flat"     # strictly < -0.3%
    assert D.bucket(-0.31) == "down"
    assert D.bucket(0.0) == "flat"
    assert D.bucket(None) is None and D.bucket(float("nan")) is None


def _bars(day, ref, close, extra=True):
    """SPY 5-minute bars in UTC (EST: 09:45 ET = 14:45 UTC)."""
    rows = [(f"{day}T14:40:00Z", ref - 1), (f"{day}T14:45:00Z", ref), (f"{day}T20:55:00Z", close)]
    if extra:
        rows.append((f"{day}T20:50:00Z", close + 5))
    return pd.DataFrame({"ts": pd.to_datetime([r[0] for r in rows], utc=True), "close": [r[1] for r in rows]})


def test_from_5m_uses_0945_and_1555_bar_closes():
    b = pd.concat([_bars("2026-12-14", 600.0, 603.0), _bars("2026-12-15", 600.0, 597.0),
                   _bars("2026-12-16", 600.0, 600.6)])
    got = D.from_5m(b)
    assert got["2026-12-14"] == {"spy950c": 0.5, "bucket": "up"}
    assert got["2026-12-15"] == {"spy950c": -0.5, "bucket": "down"}
    assert got["2026-12-16"]["bucket"] == "flat"
    # a running session without the 15:55 bar is left unknown
    part = pd.DataFrame({"ts": pd.to_datetime(["2026-12-17T14:45:00Z"], utc=True), "close": [600.0]})
    assert "2026-12-17" not in D.from_5m(part)


def _lots(setup, r_up, n_up, r_down, n_down, r_flat=0.0, n_flat=0):
    rows = [(setup, "2026-12-14", r_up)] * n_up + [(setup, "2026-12-15", r_down)] * n_down + \
           [(setup, "2026-12-16", r_flat)] * n_flat + [(setup, "2026-12-18", 1.0)]   # 12-18: no day type
    return pd.DataFrame(rows, columns=["setup", "date", "r"])


BK = {"2026-12-14": "up", "2026-12-15": "down", "2026-12-16": "flat"}


def test_split_and_down_day_only_flag():
    lots = pd.concat([_lots("RW5", -0.24, 12, 0.40, 8, 0.1, 3), _lots("ok", 0.05, 12, 0.10, 5),
                      _lots("few", -0.5, 9, 0.5, 5), _lots("downbad", -0.3, 12, -0.01, 5)])
    s = D.split(lots, BK)
    rw = s["RW5"]
    assert rw["up"] == {"avg_r": -0.24, "trades": 12}
    assert rw["down"] == {"avg_r": 0.4, "trades": 8}
    assert rw["flat"] == {"avg_r": 0.1, "trades": 3}
    assert rw["unknown"] == 1
    assert rw["down_day_only"] is True
    assert rw["text"] == "Up -0.24 (12) / Flat +0.10 (3) / Down +0.40 (8)"
    assert s["ok"]["down_day_only"] is False          # positive on up days
    assert s["few"]["down_day_only"] is False         # < 10 up-day trades
    assert s["downbad"]["down_day_only"] is False     # down-day avg R not > 0
    assert s["ok"]["flat"] == {"avg_r": None, "trades": 0}
    assert set(D.split(lots, BK, only=["ok"])) == {"ok"}


def test_flag_boundary():
    assert D.down_day_only({"up": {"avg_r": -0.10, "trades": 10}, "down": {"avg_r": 0.001, "trades": 1}})
    assert not D.down_day_only({"up": {"avg_r": -0.099, "trades": 10}, "down": {"avg_r": 0.5, "trades": 9}})
    assert not D.down_day_only({"up": {"avg_r": -0.5, "trades": 10}, "down": {"avg_r": None, "trades": 0}})


def test_load_uses_cache_then_fetches_missing(tmp_path):
    p = tmp_path / "spy_daytypes.json"
    p.write_text(json.dumps({"days": {"2026-12-14": {"spy950c": 0.5, "bucket": "up"}}}))
    asked = []

    def fetcher(miss):
        asked.append(list(miss))
        return {"2026-12-15": {"spy950c": -0.4, "bucket": "down"}}

    b, err = D.load(["2026-12-14", "2026-12-15", "2026-12-22"], day="2026-12-21", path=p, fetcher=fetcher)
    assert asked == [["2026-12-15"]]                  # 12-22 is after the last closed session: never fetched
    assert b == {"2026-12-14": "up", "2026-12-15": "down"} and err is None
    assert json.loads(p.read_text())["days"]["2026-12-15"]["bucket"] == "down"
    b2, err2 = D.load(["2026-12-14", "2026-12-15"], path=p, fetcher=lambda m: (_ for _ in ()).throw(AssertionError))
    assert b2 == b and err2 is None                    # all cached: no fetch

    def boom(_):
        raise RuntimeError("no keys")

    b3, err3 = D.load(["2026-12-14", "2026-12-16"], path=p, fetcher=boom)
    assert b3 == {"2026-12-14": "up"} and "not fetched" in err3


def test_simple_view_carries_daytype():
    rows = {"RW5": {"pool": "arena", "sessions": 20, "trades": 40, "live_avg_r": 0.05, "live_wo_best_r": 0.02,
                    "expected_avg_r": 0.0, "total_r": 2.0, "accounts": ["Testing H"]},
            "gy": {"pool": "graveyard", "sessions": 20, "trades": 40, "live_avg_r": 0.05, "live_wo_best_r": 0.02}}
    t = _lots("RW5", -0.24, 12, 0.40, 8).rename(columns={"setup": "strategy"})
    sv = EXP.simple_view(rows, daytype=EXP._daytype_split(t, rows, BK))
    row = [x for g in sv["groups"] for x in g["rows"]][0]
    assert row["setup"] == "RW5" and row["daytype"]["down_day_only"] is True
    assert EXP._daytype_split(t, rows, {}) == {}       # no day types: no columns, nothing else changes


def test_primary_candidates_rows_get_daytype():
    from mcf.report import primary_candidates as PC

    t = pd.DataFrame({"strategy": ["RW5"] * 21 + ["RW5"], "date": ["2026-12-14"] * 12 + ["2026-12-15"] * 9 + ["2026-12-15"],
                      "entry_time": [f"2026-12-14T10:{i:02d}" for i in range(22)], "r": [-0.24] * 12 + [0.4] * 9 + [9.0],
                      "account": ["primary"] * 21 + ["graveyard"]})
    doc = {"setups": [{"setup": "RW5"}, {"setup": "none"}]}
    PC.add_daytypes(doc, t, "2026-12-21", buckets=BK)
    rw = doc["setups"][0]["daytype"]
    assert rw["up"] == {"avg_r": -0.24, "trades": 12}
    assert rw["down"] == {"avg_r": 0.4, "trades": 9}          # the Graveyard lot is left out, as on the card
    assert rw["down_day_only"] and doc["daytype"]["down_day_only"] == ["RW5"]
    assert doc["setups"][1]["daytype"] is None
    assert doc["daytype"]["sessions"] == {"up": 1, "flat": 0, "down": 1}
