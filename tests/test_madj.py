import numpy as np
import pandas as pd

from mcf.analytics.madj import (ETF_BETA, adjusted_r, day_stats, detectable_edge, lot_betas, market_r, point_in_time_beta,
                               prior_beta, sessions_needed, z_multiplier)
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
    assert abs(s["avg_day_mean"] - 0.2) < 1e-12
    # 80% power by default: (2.8016 x 0.25 / 0.05)^2 = 196.2 -> 197; power 0.5 is the plain 1.96 rule
    assert abs(z_multiplier() - 2.8016) < 1e-3 and abs(z_multiplier(0.5) - 1.96) < 1e-12
    assert sessions_needed(0.25, 0.05) == 197
    assert sessions_needed(0.25, 0.05, power=0.5) == 97           # (1.96 x 5)^2 = 96.04
    assert sessions_needed(0.25, 0.05, active_rate=0.5) == 393
    assert sessions_needed(0.25, 0.0) is None and sessions_needed(0.0, 0.05) is None
    assert abs(detectable_edge(0.25, 100) - 2.8016 * 0.025) < 1e-4
    assert abs(detectable_edge(0.25, 100, power=0.5) - 0.049) < 1e-12
    assert detectable_edge(0.25, 0) is None


def test_units_edge_is_per_lot_per_day_mean():
    # flat +0.05R per lot, 1 lot on some days and 9 on others: the per-day mean is still 0.05 per lot, and the
    # sd of day means shrinks with lots per day on its own (no conversion by lots per day)
    rng = np.random.default_rng(0)
    rows = [(d, 0.05 + rng.normal(0, 1.0)) for d in range(4000) for _ in range(1 if d % 2 else 9)]
    s = day_stats(pd.DataFrame(rows, columns=["date", "r"]))
    assert abs(s["avg_day_mean"] - 0.05) < 0.04
    expected_sd = np.sqrt(0.5 * 1.0 + 0.5 * 1.0 / 9)              # mix of sd 1 and 1/3 day means
    assert abs(s["sd_day_mean"] - expected_sd) < 0.03


def test_power_is_about_80_percent():
    # simulate records of the advised length: the day t clears 1.96 in ~80% of them
    rng = np.random.default_rng(1)
    sd, edge = 0.3, 0.06
    n = sessions_needed(sd, edge)
    hits = 0
    for _ in range(2000):
        m = rng.normal(edge, sd, n)
        hits += m.mean() / (m.std(ddof=1) / np.sqrt(n)) > 1.96
    assert 0.75 < hits / 2000 < 0.85


def test_beta_prior_map_and_sign():
    assert prior_beta("TQQQ") == 3.0 and prior_beta("SQQQ") == -3.0 and prior_beta("SH") == -1.0
    assert prior_beta("AAPL") == 1.0 and prior_beta(None) == 1.0 and prior_beta("spxl") == 3.0
    assert all(abs(v) <= 3 and v != 0 for v in ETF_BETA.values())
    t = pd.DataFrame({"side": [1, 1, -1], "entry": [50.0] * 3, "stop": [49.5] * 3, "symbol": ["AAPL", "SQQQ", "TQQQ"]})
    # SPY +1%, 1R = 1% of price: a long SQQQ loses ~3R to the market, a short TQQQ loses ~3R
    assert np.allclose(market_r(t, [1.0, 1.0, 1.0]), [1.0, -3.0, -3.0])
    # explicit per-lot betas win; NaN falls back to the symbol's prior, not 1.0
    assert np.allclose(market_r(t, [1.0] * 3, beta=pd.Series([0.5, np.nan, 2.0])), [0.5, -3.0, -2.0])
    assert np.allclose(market_r(t, [1.0] * 3, beta=1.0), [1.0, 1.0, -1.0])
    assert list(lot_betas(["SQQQ", "XYZ", "NVDA"], {"NVDA": 1.8, "XYZ": float("nan")})) == [-3.0, 1.0, 1.8]


def test_point_in_time_beta_uses_prior_sessions_only():
    rng = np.random.default_rng(2)
    days = [f"2026-12-{d:02d}" for d in range(1, 9)]
    rb = {}
    for i, d in enumerate(days):
        m = rng.normal(0, 0.001, 78)
        inv = -3.0 * m + rng.normal(0, 0.0003, 78)
        # on the last day the "stock" flips sign: a leak of the same day would show it
        stock = (2.0 if d < days[-1] else -5.0) * m + rng.normal(0, 0.0005, 78)
        rb[d] = pd.DataFrame({"SPY": m, "SQQQ": inv, "ABC": stock})
    assert point_in_time_beta(rb, days[2]) == {}                # only 2 prior sessions
    b = point_in_time_beta(rb, days[-1])
    assert b["SQQQ"] < -2.8                                       # negative, near -3: not clipped to 0
    assert abs(b["ABC"] - (0.5 * 1.0 + 0.5 * 2.0)) < 0.1          # shrunk halfway to 1.0, same-day flip unseen
    assert "SPY" not in b
    wild = {d: pd.DataFrame({"SPY": f["SPY"], "WILD": f["SPY"] * 20}) for d, f in rb.items()}
    assert point_in_time_beta(wild, days[-1])["WILD"] == 4.0      # bounded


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
