"""B23 scorer self-test on a SYNTHETIC world (no real bar is read, no request is made). Builds fake IPOs with daily and minute bars in a
temp folder, runs s3_match (inputs, match) and score (costs, power, fit, check) end to end, and checks that a planted lock-up effect is
found and a world without one is not. Also unit-checks the per-day rules, the tests and the LR8 cost line.
Educational only - not financial advice."""
import json, os, shutil, sys, tempfile, warnings
import numpy as np, pandas as pd, lib

warnings.filterwarnings("ignore")


def world(tmp, eff, seed, n=330):
    """n fake IPOs 2019-2025 on a business-day calendar WITH the locked-block hole (2024-11-01..2025-02-28 absent, as in the real
    calendar file); on D0..D3 the stock drifts down by `eff` bp a day against SPY."""
    g = np.random.default_rng(seed); lib.D = tmp; lib.RES = tmp + "/results"; lib.LAST = "2026-12-30"; os.makedirs(tmp + "/m1"); os.makedirs(tmp + "/m1x"); os.makedirs(tmp + "/idx"); os.makedirs(lib.RES)
    days = [d for d in (str(d.date()) for d in pd.bdate_range("2019-01-02", "2026-12-30")) if not lib.LOCK[0] <= d <= lib.LOCK[1]]; nc = len(days)
    pd.DataFrame(dict(date=days, half=[d in ("2019-07-03", "2021-11-26", "2022-11-25", "2025-11-28") for d in days], b=[int(d > lib.LOCK[1]) for d in days])).to_parquet(tmp + "/sessions.parquet"); cal = lib.Cal()
    sr = g.normal(0, 2e-4, (nc, 390)); sr[:, 0] += g.normal(0, 5e-3, nc); sp = 300 * np.exp(np.cumsum(sr.ravel())).reshape(nc, 390)
    mk = lambda p, v: np.stack([p, p, p, p, v, np.ones_like(p), p]).astype(np.float32)
    for i, d in enumerate(days): np.savez_compressed(f"{tmp}/idx/{d}.npz", days=np.array([d]), sym=np.array(["SPY"]), x=mk(sp[i], np.full(390, 1e5))[None])
    D = [pd.DataFrame(dict(sym="SPY", seg=-1, day=days, o=sp[:, 0], h=sp.max(1), l=sp.min(1), c=sp[:, -1], v=1e8, ro=sp[:, 0], rh=sp.max(1), rl=sp.min(1), rc=sp[:, -1], rv=1e8, n=1, vw=sp[:, -1]))]
    E = []; P = {}
    for j in range(n):
        sym = "".join(chr(65 + (j // 26 ** k) % 26) for k in (2, 1, 0)) + "Q"; f = int(j * (nc - 262) / n); S = 261; fd = days[f]; lk, _ = lib.lockup_day(fd, cal)
        beta = g.uniform(0.6, 1.8); r = g.normal(0, 6e-4, (S, 390)) + beta * sr[f:f + S]; r[:, 0] += g.normal(0, 8e-3, S)
        if lk and cal.ix[lk] - f + 3 < S: r[cal.ix[lk] - f:cal.ix[lk] - f + 4] -= eff / 390 / 1e4
        if lk and j == 20: r[cal.ix[lk] - f + 1, 300:] = np.nan                         # one event halted from 14:30 on D1: exit at the next session's first bar
        p = g.uniform(12, 60) * np.exp(np.cumsum(np.nan_to_num(r).ravel())).reshape(S, 390); p[np.isnan(r)] = np.nan; vol = np.full((S, 390), g.uniform(1500, 12000)); vol[0] *= 8; P[sym] = (f, p, vol)
        raw = np.ones(S)
        if j == 7: raw[:cal.ix[lk] - f - 20] = 2.0                                   # a 1-for-2 reverse split 20 sessions before D0: the event must be dropped
        d = pd.DataFrame(dict(sym=sym, seg=0, day=days[f:f + S], o=p[:, 0], h=np.nanmax(p, 1), l=np.nanmin(p, 1), c=pd.DataFrame(p).ffill(axis=1).iloc[:, -1].to_numpy(), v=vol.sum(1))); d["ro"], d["rh"], d["rl"], d["rc"] = d.o / raw, d.h / raw, d.l / raw, d.c / raw; d["rv"] = d.v * raw; d["n"] = 1; d["vw"] = d.rc
        D.append(d); w = cal.window(lk, -25, 8) if lk else None; drop = "" if w and cal.window(lk, -32, 8) else "window"
        E.append(dict(sym=sym, seg=0, first_day=fd, m0=fd[:7], cls="ipo" if j % 13 else "direct", lock_day=lk, drop=drop, etb_today=bool(j % 3), gone=not j % 5, adr=not j % 11, name=f"Name{j} Holdings Inc", main=bool(j % 13)))
        if not drop: np.savez_compressed(f"{tmp}/m1/{sym}_0_{lk}.npz", days=np.array(w), half=np.array([x in cal.half for x in w]), x=np.stack([mk(p[cal.ix[x] - f], vol[cal.ix[x] - f]) for x in w]))
    pd.concat(D, ignore_index=True).to_parquet(tmp + "/daily.parquet"); E = pd.DataFrame(E); E.to_parquet(tmp + "/events.parquet"); E.to_parquet(tmp + "/ipo_list.parquet"); return cal, P


def run(eff, seed, quiet=True):
    import s3_match as s3, score
    tmp = tempfile.mkdtemp(prefix="b23_selftest_", dir=os.path.dirname(os.path.abspath(lib.D))); keep = (lib.D, lib.RES, lib.LAST); out = sys.stdout
    try:
        cal, P = world(tmp, eff, seed)
        score.NFLIP, score.NBOOT, score.HFLIP = 4000, 1000, 2000                      # fewer draws: the self-test checks plumbing, not the third decimal
        if quiet: sys.stdout = open(os.devnull, "w")
        I = s3.inputs(); s3.match(); X = pd.read_parquet(tmp + "/extra.parquet")
        mk = lambda p, v: np.stack([p, p, p, p, v, np.ones_like(p), p]).astype(np.float32)
        for r in X.itertuples():
            f, p, vol = P[r.sym]; w = list(cal.d[cal.ix[r.d0]:cal.ix[r.d1] + 1]); np.savez_compressed(f"{tmp}/m1x/{r.sym}_{r.seg}_{r.d0}_{r.d1}.npz", days=np.array(w), half=np.array([x in cal.half for x in w]), x=np.stack([mk(p[cal.ix[x] - f], vol[cal.ix[x] - f]) for x in w]))
        g = np.random.default_rng(1); Q = pd.DataFrame([dict(sym="X", seg=0, day="2019-01-02", which=w, hs=float(np.exp(g.normal(1.8, 0.6))) if g.random() > 0.05 else np.nan, nq=5, period=p, dvg=d, px11=g.uniform(8, 40))
                                                         for p in ("FIT", "CHECK") for d in ("10-30M", "30-100M", "100M+") for w in ("in", "out") for _ in range(60 if d != "100M+" else 12)])
        Q.loc[3, "hs"] = 950.0; Q.to_parquet(tmp + "/quotes.parquet"); cells = score.cost_cells(verbose=True)
        score.power(); score.fit(); score.check(); sys.stdout = out
        res = dict(verdict=json.load(open(lib.RES + "/verdict.json")), frozen=json.load(open(lib.RES + "/frozen.json")), power=json.load(open(lib.RES + "/power.json")), check=pd.read_csv(lib.RES + "/check.csv").set_index("config"),
                   inputs=I, cells=cells, why=pd.read_csv(lib.RES + "/score_log.csv"), meta=json.load(open(lib.RES + "/controls_meta.json")), sessions=pd.read_csv(lib.RES + "/power_sessions.csv"))
        try: score.check(); raise SystemExit("a second CHECK run was not refused")
        except AssertionError: pass
        return res
    finally:
        sys.stdout = out; lib.D, lib.RES, lib.LAST = keep; score.NFLIP, score.NBOOT, score.HFLIP = 100000, 10000, 20000; shutil.rmtree(tmp, ignore_errors=True)


def units():
    import score
    assert abs(score.flip_p(np.ones(5), np.arange(5)) - 1 / 32) < 1e-9 and score.flip_p(np.r_[np.ones(40), -np.ones(40)], np.arange(80)) > 0.4
    assert score.keys("2021-01-01")[0] == "2020-W53" and score.keys("2021-01-04")[:2] == ("2021-W01", "2021-01") and score.keys("2021-01-04")[2] == score.keys("2021-01-08")[2]
    g = np.random.default_rng(5); null = np.mean([score.flip_p(g.normal(0, 1, 60), np.repeat(np.arange(30), 2), 5000) < 0.05 for _ in range(200)]); alt = np.mean([score.flip_p(g.normal(0.6, 1, 60), np.repeat(np.arange(30), 2), 5000) < 0.05 for _ in range(200)])
    assert null <= 0.10 and alt >= 0.9, (null, alt)
    x = np.full((7, 390), np.nan, np.float32); sx = np.full((7, 390), 100.0, np.float32); x[:3, 20] = 10.0; x[:3, 385] = 9.9
    t = score.day_trade(x, sx, 10.0, 100.0, 1.0, 0.05); assert abs(t["g"] - 100) < 0.01 and not t["news"] and not t["late_bar"] and not t["halt"] and np.isnan(t["g_late"])     # short gains 100 bp
    x2 = x.copy(); x2[:3, 20] = np.nan; x2[:3, 25] = 10.0; t = score.day_trade(x2, sx, 10.0, 100.0, 1.0, 0.05); assert t["late_bar"] and abs(t["g"] - 100) < 0.01
    x3 = x.copy(); x3[:3, 20:60] = np.nan; assert "why" in score.day_trade(x3, sx, 10.0, 100.0, 1.0, 0.05)                                     # no bar 09:50-10:20: not traded
    t = score.day_trade(x, sx, 9.0, 100.0, 1.0, 0.05); assert t["news"] and abs(t["ov"] + 1111.1) < 1                                          # +11% hedged gap >= 1 ATR%: news day
    x4 = x.copy(); x4[2, 5] = 8.9; assert score.day_trade(x4, sx, 10.0, 100.0, 1.0, 0.5)["upt_am"]                                             # low <= 0.90 x prior close before 09:50
    x5 = x.copy(); x5[:3, 385] = np.nan; x5[:3, 370] = 9.95; t = score.day_trade(x5, sx, 10.0, 100.0, 1.0, 0.05, None, 9.8, 100.0); assert t["close_exit"] and abs(t["g"] - 200) < 0.01
    x6 = x.copy(); x6[:3, 385] = np.nan; nx = np.full((7, 390), np.nan, np.float32); nx[:3, 3] = 9.0; t = score.day_trade(x6, sx, 10.0, 100.0, 1.0, 0.05, lambda: (nx, sx)); assert t["halt"] and abs(t["g"] - 1000) < 0.01
    assert "why" in score.day_trade(x6, sx, 10.0, 100.0, 1.0, 0.05)                                                                             # halted and no next session: not traded
    t = score.day_trade(x, sx * np.linspace(1, 1.01, 390, dtype=np.float32), 10.0, 100.0, 2.0, 0.05); assert t["g"] > 100                       # hedge: SPY up, short stock + long 2x SPY gains more
    import s2_bars
    assert s2_bars.grid([], ["2021-03-12"]).shape == (1, 7, 390)
    try:
        sys.path.insert(0, lib.HERE + "/../../../.."); from mcf import costs; from mcf.config import load_config
        m = costs.live_model(load_config())
        for px in (6.0, 19.0, 48.0, 180.0):
            c = costs.lot_costs(1, px, 100, [(100, px, "flatten")], None, "2026-12-23", m)["total"] / (px * 100) * 1e4; assert abs(c - float(lib.leg_cost_bp(px))) < 0.02, (px, c, float(lib.leg_cost_bp(px)))
        print("LR8 cost line = mcf.costs.lot_costs at $6 / $19 / $48 / $180 (within 0.02 bp); e.g. $19:", round(float(lib.leg_cost_bp(19.0)), 2), "bp per leg round trip")
    except ImportError as e: print("mcf.costs not importable here (cost line not cross-checked):", repr(e)[:80])


def main():
    units(); print("unit checks ok (sign-flip test, cluster keys, per-day rules: late bar, halt, news day, uptick flag, close exit, hedge)")
    a = run(120.0, 11); c = a["check"]; v = a["verdict"]; P = a["power"]
    print("planted world (-120 bp a day on D0..D3):", v["verdict"], "|", v["mechanism"], "| C01 net", round(c.loc["C01", "net_avg"], 1), "bp, d_own", round(c.loc["C01", "d_own_avg"], 1), "d_match", round(c.loc["C01", "d_match_avg"], 1),
          "| placebo C07 gross", round(c.loc["C07", "gross_avg"], 1), "| lines", v["lines"]["PASS"], "| power", {k: round(x, 2) if isinstance(x, float) else x for k, x in P.items() if k != "source"})
    assert v["verdict"] == "PASS", v
    assert "halted" not in str(a["why"].detail.tolist()) and P["planted_ok"] and c.loc["C01", "d_own_avg"] > 60 and c.loc["C01", "d_match_avg"] > 60 and abs(c.loc["C07", "gross_avg"]) < 40 and v["mechanism"].startswith("SUPPORTED") and v["verdict"].startswith(("PASS", "PROMISING")), v
    assert c.loc["C12", "net_avg"] < 0 and abs(c.loc["C11", "gross_avg"]) < 40 and c.loc["C02", "gross_avg"] > 60
    I = a["inputs"]; assert (I["drop"].str.startswith("corporate action")).sum() >= 1 and a["meta"]["events"] > 100 and a["sessions"].shape[0] > 100
    b = run(0.0, 12); v2 = b["verdict"]; c2 = b["check"]
    print("null world (no effect):", v2["verdict"], "|", v2["mechanism"], "| C01 net", round(c2.loc["C01", "net_avg"], 1), "bp, d_own", round(c2.loc["C01", "d_own_avg"], 1), "| qualifiers on FIT:", b["frozen"]["qualifiers"])
    assert v2["verdict"].startswith("FAIL") and not v2["mechanism"].startswith("SUPPORTED")
    print("selftest ok: synthetic world end to end (inputs, matching, costs, power, planted-effect check, FIT freeze, CHECK once, verdicts)")


if __name__ == "__main__": main()
