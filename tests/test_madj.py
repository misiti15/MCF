import numpy as np
import pandas as pd

from mcf.analytics.madj import adjusted_r, day_stats, detectable_edge, market_r, sessions_needed
from mcf.research.meta import entry_meta, exit_tokens, split_meta


def _spy(day="2026-12-10", start=100.0, step=0.1, n=60):
    idx = pd.date_range(f"{day} 09:30", periods=n, freq="1min", tz="America/New_York")
    return pd.DataFrame({"close": start + step * np.arange(n)}, index=idx)


def _lots():
    return pd.DataFrame({
        "side": [1, -1], "entry": [50.0, 50.0], "stop": [49.5, 50.5], "r": [0.40, -0.40],
        "entry_time": pd.to_datetime(["2026-12-10 09:40:10", "2026-12-10 09:40:10"]).tz_localize("America/New_York"),
        "exit_time": pd.to_datetime(["2026-12-10 10:00:30", "2026-12-10 10:00:30"]).tz_localize("America/New_York"),
        "date": ["2026-12-10", "2026-12-10"]})


def test_market_r_sign_and_size():
    t = _lots()
    m = market_r(t, pd.Series([1.0, 1.0]))            # SPY +1% over both windows; 1R = 1% of price -> 1R of market
    assert np.allclose(m, [1.0, -1.0])
    assert np.allclose(market_r(t, pd.Series([1.0, 1.0]), beta=pd.Series([2.0, np.nan])), [2.0, -1.0])


def test_adjusted_r_removes_the_market_from_both_sides():
    out = adjusted_r(_lots(), _spy())
    spy_pct = (103.0 / 101.0 - 1) * 100                # 09:40 close 101.0 -> 10:00 close 103.0
    assert np.allclose(out["spy_pct"], spy_pct)
    assert np.allclose(out["mkt_r"], [spy_pct, -spy_pct])
    assert np.allclose(out["r_adj"], [0.40 - spy_pct, -0.40 + spy_pct])
    # the long made money only because the market rose; the short lost only because of it
    assert out["r_adj"].iloc[0] < 0 < out["r_adj"].iloc[1]


def test_adjusted_r_no_spy_is_nan_not_zero():
    out = adjusted_r(_lots(), None)
    assert out["r_adj"].isna().all() and out["mkt_r"].isna().all()
    t = _lots()
    t.loc[0, "stop"] = t.loc[0, "entry"]              # no risk -> no leverage -> NaN, never inf
    assert np.isnan(adjusted_r(t, _spy())["mkt_r"].iloc[0])


def test_day_stats_and_power():
    lots = pd.DataFrame({"date": ["a", "a", "b", "b", "c", "c"], "r": [0.1, 0.3, -0.1, 0.1, 0.2, 0.6]})
    s = day_stats(lots)
    assert s["n"] == 6 and s["days"] == 3 and abs(s["avg"] - 0.2) < 1e-12
    assert abs(s["sd_day_mean"] - 0.2) < 1e-12 and abs(s["day_t"] - 0.2 / (0.2 / 3 ** 0.5)) < 1e-9
    assert day_stats(lots.iloc[:0])["n"] == 0
    assert sessions_needed(0.25, 0.05) == 100          # (2 x 0.25 / 0.05)^2
    assert sessions_needed(0.25, 0.05, active_rate=0.5) == 200
    assert sessions_needed(0.25, 0.0) is None and sessions_needed(0.0, 0.05) is None
    assert abs(detectable_edge(0.25, 100) - 0.05) < 1e-12
    assert detectable_edge(0.25, 0) is None


META = '{"bid": 10.0, "ask": 10.02, "spread_bps": 20.0, "spreadfloor_shadow": {"quote": true, "note": "a;b"}, "coid": "x-1"}'


def test_entry_meta_survives_every_exit_token():
    for tail in ("", ";costs=lr8", ";touch_fill", ";touch_fill;costs=lr8", ";touch_fill;costs=lr8;exit_parts=target:10@12,flatten:8@10.5", ";SPYEXIT;costs=lr8"):
        m = entry_meta(META + tail)
        assert m["spread_bps"] == 20.0 and m["spreadfloor_shadow"]["note"] == "a;b", tail
    assert entry_meta(None) == {} and entry_meta("") == {} and entry_meta("status=skipped;why=spread") == {}
    assert entry_meta("{broken") == {}


def test_the_one_suffix_cut_is_the_trap_this_module_replaces():
    import json
    target_row = META + ";touch_fill;costs=lr8"
    try:
        json.loads(target_row.split(";costs=")[0])
        parsed = True
    except ValueError:
        parsed = False
    assert not parsed                                   # "missing" on exactly the target fills
    assert entry_meta(target_row)["bid"] == 10.0


def test_exit_tokens():
    tok = exit_tokens(META + ";touch_fill;costs=lr8;exit_parts=target:10@12,flatten:8@10.5")
    assert tok == {"touch_fill": True, "costs": "lr8", "exit_parts": "target:10@12,flatten:8@10.5"}
    assert exit_tokens(META) == {} and split_meta(META)[1] == ""
    assert exit_tokens("status=skipped;why=spread") == {"status": "skipped", "why": "spread"}
