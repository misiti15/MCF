"""Tests of the frozen B20 helpers. Synthetic data only (plus the calendar, the symbol list and the cost model): no market return is read.
Run: python test_lib.py        Educational only - not financial advice."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
from mcf import costs
from mcf.analytics import robust

MISMATCH = ("2024-10-28 2024-10-29 2024-10-30 2024-10-31 " + " ".join(f"2025-03-{d:02d}" for d in (10, 11, 12, 13, 14, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28))
            + " 2025-10-27 2025-10-28 2025-10-29 2025-10-30 2025-10-31 " + " ".join(f"2026-03-{d:02d}" for d in (9, 10, 11, 12, 13, 16, 17, 18, 19, 20, 23, 24, 25, 26, 27))
            + " 2026-10-26 2026-10-27 2026-10-28 2026-10-29 2026-10-30").split()


def test_clock():
    assert lib.bs("09:50") == 4 and lib.be("11:30") == 23 and lib.bs("11:35") == 25 and lib.be("12:30") == 35 and lib.bs("12:35") == 37 and lib.bs("15:55") == 77
    assert lib.col("09:50") == 0 and lib.col("11:30") == 20 and lib.col("12:30") == 32 and lib.col("15:55") == 73
    assert lib.be("12:25") == 34 and lib.be("13:30") == 47 and lib.be("10:30") == 11 and lib.bs("10:35") == 13 and lib.col("10:50") == 12
    try: lib.bs("09:52"); raise SystemExit("off-grid time accepted")
    except AssertionError: pass


def test_calendar():
    s = lib.sessions(); assert len(s) == 491 and s.day.is_unique and not s.day.map(lib.locked).any()
    assert sorted(s.day[s.mismatch]) == sorted(MISMATCH), "clock-change sessions differ from the pre-registered 44"
    assert lib.t_close("2025-03-12") == "12:30" and lib.t_close("2025-03-31") == "11:30" and lib.t_close("2025-11-03") == "11:30"
    assert list(s.day[s.half == 1]) == ["2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"]
    assert list(s.day[s.trunc == 1]) == ["2026-12-02", "2026-12-15"]
    r = s.set_index("day")
    assert not r.scored["2024-09-19"] and r.scored["2024-09-20"] and not r.scored["2025-03-07"] and r.scored["2025-03-10"]      # >= 4 prior sessions
    assert r.n_prior["2025-03-04"] == 0, "priors must not reach across the locked block"
    assert not r.scored["2025-07-03"] and not r.scored["2026-12-02"]
    for d, p in zip(s.day, s.priors): assert all(s.day[j] < d and s.half[j] == 0 and s.trunc[j] == 0 for j in p) and len(p) <= 20
    assert lib.period("2025-12-31") == "FIT" and lib.period("2026-01-02") == "CHECK"
    for d in ("2024-11-01", "2025-01-15", "2025-02-28"):
        assert lib.locked(d)
        try: lib.load_panel(d); raise SystemExit("locked day loaded")
        except AssertionError: pass


def test_homes():
    S = lib.symbols(); g = S.group.value_counts().to_dict()
    assert g == {"EU": 45, "ASIA": 39, "US_PRIMARY": 16, "EU_EARLY": 3, "EU_WEAK": 1}, g
    assert not set(S.symbol) & {"ORAN", "TEF", "WIT"} and set(S.us_sector_etf) <= set(lib.SECTOR)
    assert (S[S.group == "EU"].cal != "").all() and (S[S.group == "ASIA"].cal == "").all()
    h = lib.home_status
    assert h("BP", "2025-05-05") == "shut" and h("SAP", "2025-05-05") == "open" and h("SHEL", "2025-05-05") == "partial"       # UK-only bank holiday
    assert h("BP", "2025-05-01") == "open" and h("SAP", "2025-05-01") == "shut" and h("NVS", "2025-05-01") == "shut"            # 1 May: London open
    assert h("NVS", "2026-01-02") == "shut" and h("ERIC", "2025-10-31") == "shut" and h("NOK", "2026-01-06") == "partial"
    assert h("E", "2025-08-15") == "shut" and h("STLA", "2025-08-15") == "partial" and h("ASML", "2025-08-15") == "open"
    assert all(h(s, "2025-04-21") == "shut" and h(s, "2025-12-31") == "shut" for s in S.symbol[S.group == "EU"])
    assert h("TSM", "2025-04-21") == "" and h("ARM", "2025-04-21") == "" and h("CRH", "2025-08-25") == "shut" and h("BP", "2025-06-17") == "open"


def synth(D=30, seed=1, true_beta=1.3, miss=None):
    """Random-walk cube: ETF 'XLK', names A (beta true_beta), B (beta 0.6), THIN (prints rarely). Weekdays from 2025-06-02."""
    rng = np.random.default_rng(seed); days = [str(d)[:10] for d in np.arange("2025-06-02", "2025-09-01", dtype="datetime64[D]") if np.is_busday(d)][:D]
    syms = ["A", "B", "THIN", "XLK"]; P = {}
    for day in days:
        e = rng.normal(0, .0010, 79); ra = true_beta * e + rng.normal(0, .0012, 79); rb = .6 * e + rng.normal(0, .0012, 79); rt = rng.normal(0, .001, 79)
        o = np.full((4, 78), np.nan); c = o.copy()
        for i, r in enumerate((ra, rb, rt, e)):
            p = 50 * (i + 1) * np.cumprod(1 + r); o[i], c[i] = p[:-1], p[1:]                       # bar k: open p[k], close p[k + 1]
        o[2, 10:60] = c[2, 10:60] = np.nan                                                          # THIN: no prints 10:20-14:30
        if miss and day in miss:
            for (i, k) in miss[day]: o[i, k] = c[i, k] = np.nan
        P[day] = dict(sym=np.array(syms), o=o, h=np.fmax(o, c), l=np.fmin(o, c), c=c, v=np.where(np.isfinite(c), 1e4, np.nan), adv=np.full(4, 5e8), atr=np.full(4, 1.), pc=o[:, 0].copy())
    grp = dict(A="EU", B="EU", THIN="ASIA", XLK="ETF"); etf = dict(A="XLK", B="XLK", THIN="XLK", XLK="XLK")
    return lib.make_cube(days, syms, P, grp=grp, etf=etf), P


def test_beta_scale_signal():
    cu, P = synth(); d = 25; b, raw, n = lib.beta(cu, d)
    assert n[0] == 20 * 12 and abs(raw[0] - 1.3) < .12 and abs(raw[1] - .6) < .12, raw
    w = 240 / 320; assert abs(b[0] - (w * raw[0] + (1 - w) * np.median(raw[:2]))) < 1e-12 and 0 <= b[1] <= 2.5       # shrink toward the EU-family median
    assert np.isnan(lib.beta(cu, 3)[0]).all() and np.isfinite(lib.beta(cu, 4)[0][:2]).all()                           # needs >= 4 prior sessions
    b2 = lib.beta(cu, d)[0].copy()
    P2 = {k: v for k, v in P.items()}; day = cu["days"][d]; q = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in P[day].items()}
    q["c"][:, 5:] *= 1.5; q["o"][:, 6:] *= 1.5; P2[day] = q                                                              # change the session itself (and later ones stay)
    cu2 = lib.make_cube(cu["days"], cu["sym"], P2, grp=dict(A="EU", B="EU", THIN="ASIA", XLK="ETF"), etf=dict(A="XLK", B="XLK", THIN="XLK", XLK="XLK"))
    assert np.allclose(lib.beta(cu2, d)[0], b2, equal_nan=True) and np.allclose(lib.scale(cu2, d, 0, 20), lib.scale(cu, d, 0, 20), equal_nan=True), "look-ahead in beta / scale"
    s = lib.scale(cu, d, 0, 20); assert abs(s[0] / (.0012 * np.sqrt(20)) - 1) < .15, s                                # sqrt(20 bars) x 5-minute residual sd
    assert abs(lib.scale(cu, d, 21, 73)[0] / (.0012 * np.sqrt(52)) - 1) < .15
    zs = []
    for dd in range(5, 30):
        g = lib.signal(cu, dd, 0, 20); zs += [g["z"][0], g["z"][1]]
        o, c = cu["o"][dd].astype(float), cu["c"][dd].astype(float); bb = lib.beta(cu, dd)[0]
        want = c[0, 23] / o[0, 4] - 1 - bb[0] * (c[3, 23] / o[3, 4] - 1); assert abs(g["gap"][0] - want) < 1e-12
        assert np.isnan(g["gap"][2]) and np.isnan(g["z"][2]), "THIN has no 11:30 print: no stale-price signal"
    assert .7 < np.std(zs) < 1.4, np.std(zs)
    g = lib.signal(cu, d, 12, 20); o, c = cu["o"][d].astype(float), cu["c"][d].astype(float)                           # 10:50 -> 11:30 uses the close of bar 15
    assert abs(g["name_ret"][0] - (c[0, 23] / c[0, 15] - 1)) < 1e-12


def test_outcome_and_guards():
    day_miss = {}; cu, P = synth()
    dname = cu["days"][26]; day_miss[dname] = [(0, 77), (1, 77), (1, 76), (1, 75), (1, 74), (0, 24)]
    cu, P = synth(miss=day_miss); d = 26; o, c = cu["o"][d].astype(float), cu["c"][d].astype(float); b = lib.beta(cu, d)[0]
    r = lib.outcome(cu, d, 25, ("x", 77))
    want = c[0, 76] / o[0, 25] - 1 - b[0] * (c[3, 76] / o[3, 25] - 1); assert abs(r["ret"][0] - want) < 1e-12, "exit fallback must use the same bar for the ETF"
    assert np.isnan(r["ret"][1]), "no print in the last 20 minutes: dropped"
    ok = lib.entry_ok(cu, d, 23); assert not ok[0] and ok[1] and not ok[2], ok                                       # A lacks the 11:30-11:35 bar; THIN prints nothing
    r2 = lib.outcome(cu, 20, 25, ("c", 34)); o, c = cu["o"][20].astype(float), cu["c"][20].astype(float); b = lib.beta(cu, 20)[0]
    assert abs(r2["ret"][0] - (c[0, 34] / o[0, 25] - 1 - b[0] * (c[3, 34] / o[3, 25] - 1))) < 1e-12
    assert abs(lib.outcome(cu, 20, 25, ("c", 34), hedged=False)["ret"][0] - (c[0, 34] / o[0, 25] - 1)) < 1e-12
    a = lib.outcome(cu, 20, 25, ("x", 77), blind_seed=7)["ret"][0]; assert abs(abs(a) - abs(lib.outcome(cu, 20, 25, ("x", 77))["ret"][0])) < 1e-15
    assert {lib.session_sign(x, 7) for x in cu["days"]} == {1.0, -1.0} and lib.session_sign("2026-01-05", 7) == lib.session_sign("2026-01-05", 7)
    cu["days"][20] = "2026-03-02"                                                                                      # pretend a CHECK session
    if not lib.check_is_open():
        try: lib.outcome(cu, 20, 25, ("x", 77)); raise SystemExit("CHECK outcome returned before frozen.json")
        except AssertionError: pass
    assert np.isfinite(lib.outcome(cu, 20, 25, ("x", 77), blind_seed=1)["ret"][0])
    e = lib.eligible(cu, 26); assert e[0] and e[1] and not lib.eligible(cu, 2).any()
    assert abs(lib.fm_slope([1, -2, 3, -1, .5, 9], [.5, -1, 1.5, -.5, .25, 1.5]) - .5) < 1e-12 and np.isnan(lib.fm_slope([1, 2], [1, 2]))


def test_costs():
    m = lib._model()
    for day in ("2024-10-01", "2025-03-12", "2025-08-01", "2026-06-01"):
        for px in (6.0, 19.0, 45.0, 180.0, 690.0):
            for why, stop in (("flatten", False), ("stop", True)):
                c = costs.lot_costs(-1, px, 100, [(100, px, why)], None, day, m)["total"] / (px * 100) * 1e4
                mine = float(lib.leg_cost_bp(px, day, 1e9, stop_exit=stop) - lib.spread_bp(px, 1e9) - lib._old_fee_gap_bp(px, day))
                assert abs(c - mine) < 1e-6, (day, px, why, c, mine)
                u = lib.lot_cost_usd(-1, px, 100, px, why, day, 1e9) / (px * 100) * 1e4; assert abs(u - float(lib.leg_cost_bp(px, day, 1e9, stop_exit=stop))) < 1e-6
    assert float(lib.spread_bp(20., 1e9)) == 5.0 and float(lib.spread_bp(700., 1e9)) == 2.0 and float(lib.spread_bp(20., 2e7)) == 10.0 and float(lib.spread_bp(700., 2e7)) == 4.0
    k1 = float(lib.K_bp(50., 200., 1.0, "2026-06-01", 1e9)); k0 = float(lib.K_bp(50., 200., 1.0, "2026-06-01", 1e9, hedged=False)); k2 = float(lib.K_bp(50., 200., 1.0, "2026-06-01", 1e9, stress=2.0))
    assert k1 > k0 > 5 and k2 > k1 and abs((k1 - k0) - float(lib.leg_cost_bp(200., "2026-06-01", 1e9))) < 1e-9
    assert float(lib.fees_bp(50., "2024-10-01")) > float(lib.fees_bp(50., "2025-08-01"))
    print("   example K (bp): $50 name, $200 ETF, beta 1, adv >= $50M, 2026-06-01: hedged %.2f, unhedged %.2f, 2x stress %.2f" % (k1, k0, k2))


def test_stats():
    rng = np.random.default_rng(3); day = np.repeat([f"d{i:02d}" for i in range(40)], 3); v = rng.normal(.05, 1, 120)
    s = lib.day_stats(day, v); means = v.reshape(40, 3).mean(1)
    assert s["n"] == 120 and s["sessions"] == 40 and abs(s["t"] - robust.day_t(means)) < 1e-12 and abs(s["mean_day"] - means.mean()) < 1e-12
    tot = v.reshape(40, 3).sum(1); o = np.argsort(-tot)
    assert abs(s["wo_best"] - np.delete(tot, o[:1]).sum() / 117) < 1e-12 and abs(s["wo_top2"] - np.delete(tot, o[:2]).sum() / 114) < 1e-12
    assert (s["best_share"] is None) == (tot.sum() <= 0) and 0 < s["perm_p"] <= 1
    big = lib.day_stats(day, v + 2.0); assert big["perm_p"] < .002 and big["t"] > 8
    ps = [lib.series_stats(np.random.default_rng(k).normal(0, 1, 30), n_perm=400)["perm_p"] for k in range(300)]; assert .02 < np.mean(np.array(ps) < .05) < .09
    x = np.array([1., -2, 3, .5]); assert abs(lib.blind_se(x) - np.sqrt((x ** 2).mean() / 4)) < 1e-12 and lib.blind_se(x) == lib.blind_se(-x) == lib.blind_se(x * [1, -1, 1, -1])
    assert lib.blind_se(x) >= x.std(ddof=0) / 2 and abs(lib.mde(2.0) - 5.6) < 1e-12
    assert abs(lib.shrunk(150, .10)) < 1e-12 and lib.shrunk(30, .10) < 0
    assert np.allclose(lib.holm([.01, .04, .03, .5]), [.04, .09, .09, .5])


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"): fn(); print("PASS", name)
    print("all tests passed")
