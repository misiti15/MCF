"""B22 Analyst 3 - does the fade pay after LR8 costs (PREREG C23-C40). Source label: "10-year bars event study".
Each of the 18 cells is scored once. Reads the panel and the 13:00-15:55 bars from scratch; no network.
Educational only - not financial advice.

Trade: decision 13:00 from p0950, p1300 (m_h, m_star). Short if m_h > 0, long if m_h < 0. Entry = 13:05 bar open.
Exit = 15:55 bar open, or 14:05 bar open (60 min). No stop. 1R = 0.25 x ATR20 (r_unit_bp).
Cost = cost_bp (or cost_bp_60) + cost_hedge_bp when the SPY hedge leg is used.
Usage: python a3_trades.py [selftest]"""
import math, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, HERE + "/../../../..")
import lib
from mcf.analytics import robust

OUT = HERE + "/../results/a3"; os.makedirs(OUT, exist_ok=True)
BAR18, BAR40 = math.sqrt(2 * math.log(18)), math.sqrt(2 * math.log(40))
I1305, I1310, I1405, I1410, I1555 = 1, 2, 13, 14, 35

GRID = []  # (config, universe, threshold, exit, hedged)
n = 23
for uni, ex, hd in (("stocks", "1555", 1), ("stocks", "60m", 1), ("stocks", "1555", 0), ("stocks", "60m", 0), ("ETFs", "1555", 0), ("ETFs", "60m", 0)):
    for thr in (0.5, 0.75, 1.0): GRID.append((f"C{n}", uni, thr, ex, hd)); n += 1


def load():
    p = pd.read_parquet(lib.D + "/panel/panel.parquet"); lib.guard_dates(p.date)
    z = np.load(lib.D + "/panel/bars_1300_1555.npz", allow_pickle=True); lib.guard_dates(z["day"])
    assert list(z["times"][[I1305, I1310, I1405, I1410, I1555]]) == ["13:05", "13:10", "14:05", "14:10", "15:55"]
    o = pd.DataFrame(z["x"][:, 0, :][:, [I1305, I1310, I1405, I1410, I1555]].astype("float64"), columns=["o1305", "o1310", "o1405", "o1410", "o1555"])
    o["date"] = z["day"].astype(str); o["symbol"] = z["sym"].astype(str)
    o.loc[:, ["o1305", "o1310", "o1405", "o1410", "o1555"]] = o[["o1305", "o1310", "o1405", "o1410", "o1555"]].where(lambda v: v > 0)
    spy = o[o.symbol == "SPY"].drop(columns="symbol").rename(columns=lambda c: c.replace("o1", "s1"))
    p = p.merge(o, on=["date", "symbol"], how="left").merge(spy, on="date", how="left")
    return p[p.news_day == 0].copy()


def trades(rows, thr, ex, hd):
    """One row per trade from panel rows that the rule may trade. Entry / exit from the PANEL prices (bar open, else
    last close in the 15 minutes before); the SPY hedge leg and the later entry from the bar file."""
    t = rows[(rows.m_star.abs() >= thr) & (rows.m_h != 0)].copy()
    s = -np.sign(t.m_h.values)
    px_out, s_out, cost = (t.p1555, t.s1555, t.cost_bp) if ex == "1555" else (t.p1405, t.s1405, t.cost_bp_60)
    g = s * (px_out.values / t.p1305.values - 1) * 1e4
    late_out, late_s = (t.o1555, t.s1555) if ex == "1555" else (t.o1410, t.s1410)
    gl = s * (late_out.values / t.o1310.values - 1) * 1e4
    c = cost.values.copy()
    if hd:
        g = g - s * t.beta.values * (s_out.values / t.s1305.values - 1) * 1e4
        gl = gl - s * t.beta.values * (late_s.values / t.s1310.values - 1) * 1e4
        c = c + 2.0 * t.beta.values
    t["side"] = s; t["gross_bp"] = g; t["cost_total_bp"] = c; t["net_bp"] = g - c
    t["gross_R"] = g / t.r_unit_bp.values; t["R"] = t.net_bp / t.r_unit_bp.values
    t["late_net_bp"] = gl - c; t["late_R"] = t.late_net_bp / t.r_unit_bp.values
    t["spy_up"] = (t.spy_m > 0).astype(int)
    return t


def stats(t, col="R"):
    """n, days, equal-trade and equal-day average, w/o best day, w/o top 2 days, best-day share, day-clustered t."""
    t = t[np.isfinite(t[col])]
    if not len(t): return dict(n=0, days=0)
    d = t.groupby("date")[col].agg(["size", "sum", "mean"])
    days = {k: [int(v["size"]), float(v["sum"])] for k, v in d.iterrows()}
    tot = d["sum"].sum(); best = d["sum"].max(); m = t[col].mean()
    res = (d["sum"] - m * d["size"]).values; G = len(d)
    se = math.sqrt((res ** 2).sum() * G / max(G - 1, 1)) / len(t) if G > 1 else float("nan")
    return dict(n=len(t), days=G, avg=m, se_cl=se, t_cl=m / se if se and se > 0 else float("nan"), avg_eqday=d["mean"].mean(),
                day_t=robust.day_t(d["mean"].values), wo_best=robust.wo_top_days(days, 1), wo_top2=robust.wo_top_days(days, 2),
                best_share=best / tot if tot > 0 else float("nan"), win=float((t[col] > 0).mean()))


def universe(p, uni, period):
    g = p[(p.grid == 1) & (p.block == ("S" if uni == "stocks" else "E"))]
    return g if period == "ALL" else g[g.fit_confirm == period]


def baseline(p, uni, period):
    """Rows for the baselines (same rule, before costs). Stocks: (a) pool names on the same calendar days the treated
    names trade, (b) treated names on Tuesdays / Thursdays of the same period. ETFs: the period BEFORE they had
    Tuesday / Thursday expiries (SPY, QQQ 2021-11-01..2022-11-14; IWM 2021-11-01..2024-04-22), every weekday."""
    if uni == "ETFs":
        e = p[(p.block == "E") & (p.wave == 1)]
        return {"before": e[(e.symbol == "IWM") | (e.period == "BEFORE")]}
    s = p[p.block == "S"]; g = universe(p, "stocks", period); days = set(g.date)
    lo, hi = g.date.min(), g.date.max()
    w = [1] if period == "FIT" else [1, 2]
    tt = s[(s.treated == 1) & (s.post == 1) & s.wave.isin(w) & s.weekday.isin([1, 3]) & (s.date >= lo) & (s.date <= hi)]
    if period != "FIT": tt = tt[(tt.wave == 1) | (tt.date >= lib.EV2)]
    return {"control": s[(s.wave == 0) & s.date.isin(days)], "tue_thu": tt}


def score(p):
    rows, alltr = [], []
    for cfg, uni, thr, ex, hd in GRID:
        for period in ("FIT", "CONFIRM", "ALL"):
            t = trades(universe(p, uni, period), thr, ex, hd)
            r = dict(config=cfg, universe=uni, thr=thr, exit=ex, hedged=hd, period=period, d0=t.date.min(), d1=t.date.max(), symbols=t.symbol.nunique())
            sR = stats(t); r.update({k: sR.get(k) for k in ("n", "days")})
            if sR["n"]:
                r.update(gross_bp=t.gross_bp.mean(), cost_bp=t.cost_total_bp.mean(), net_bp=t.net_bp.mean(), gross_R=t.gross_R.mean(), cost_R=(t.cost_total_bp / t.r_unit_bp).mean(),
                         avg_R=sR["avg"], se_R=sR["se_cl"], t_trade_cl=sR["t_cl"], avg_R_eqday=sR["avg_eqday"], day_t=sR["day_t"], wo_best_R=sR["wo_best"], wo_top2_R=sR["wo_top2"],
                         best_share=sR["best_share"], win=sR["win"])
                sb = stats(t, "net_bp"); r.update(net_bp_eqday=sb["avg_eqday"], net_bp_wo_best=sb["wo_best"], net_bp_wo_top2=sb["wo_top2"], day_t_bp=sb["day_t"])
                sg = stats(t, "gross_R"); r.update(gross_R_eqday=sg["avg_eqday"], gross_day_t=sg["day_t"], gross_bp_day_t=stats(t, "gross_bp")["day_t"])
                for k, u in (("spyup", 1), ("spydn", 0)):
                    x = stats(t[t.spy_up == u]); r.update({f"{k}_n": x["n"], f"{k}_R": x.get("avg"), f"{k}_day_t": x.get("day_t")})
                x = stats(t, "late_R"); r.update(late_n=x["n"], late_R=x.get("avg"), late_day_t=x.get("day_t"))
                for nm, b in baseline(p, uni, period).items():
                    bt = trades(b, thr, ex, hd); x = stats(bt, "gross_R")
                    r.update({f"base_{nm}_n": x["n"], f"base_{nm}_days": x["days"], f"base_{nm}_gross_R": x.get("avg"), f"base_{nm}_day_t": x.get("day_t"),
                              f"base_{nm}_gross_bp": bt.gross_bp.mean() if len(bt) else None})
                # break-even: the round-trip cost (bp) at which the equal-trade average is zero, and the same in R
                r.update(breakeven_cost_bp=t.gross_bp.mean(), breakeven_cost_R=t.gross_R.mean())
            rows.append(r)
            if period != "ALL": alltr.append(t.assign(config=cfg, period=period)[["config", "period", "date", "symbol", "side", "m_star", "beta", "p1305", "gross_bp", "cost_total_bp", "net_bp", "r_unit_bp", "gross_R", "R", "late_R", "spy_up"]])
    return pd.DataFrame(rows), pd.concat(alltr)


def verdict(res):
    out = []
    for cfg, uni, thr, ex, hd in GRID:
        f = res[(res.config == cfg) & (res.period == "FIT")].iloc[0]; c = res[(res.config == cfg) & (res.period == "CONFIRM")].iloc[0]
        base = c.get("base_control_gross_R") if uni == "stocks" else c.get("base_before_gross_R")
        ok = lambda v: v is not None and np.isfinite(v)
        ch = {"moved_on_from_FIT": bool(f.n and f.avg_R > 0 and f.day_t >= 1.0),
              "confirm_avg_R>0": bool(c.avg_R > 0), "wo_best>0": bool(ok(c.wo_best_R) and c.wo_best_R > 0),
              "best_share<50%": bool(ok(c.best_share) and c.best_share < 0.5), "day_t>=2.40": bool(c.day_t >= BAR18),
              "FIT_and_CONFIRM>0": bool(f.avg_R > 0 and c.avg_R > 0), "n>=30_days>=15": bool(c.n >= 30 and c.days >= 15),
              "SPY_up_and_down>0": bool(ok(c.spyup_R) and ok(c.spydn_R) and c.spyup_R > 0 and c.spydn_R > 0),
              "beats_baseline_gross": bool(ok(base) and c.gross_R > base), "later_entry>0": bool(ok(c.late_R) and c.late_R > 0)}
        passed = all(ch.values())
        promising_trade = ch["moved_on_from_FIT"] and ch["confirm_avg_R>0"] and ch["wo_best>0"] and c.day_t >= 1.5
        out.append(dict(config=cfg, universe=uni, thr=thr, exit=ex, hedged=hd, **ch, n_checks_met=sum(ch.values()), all_bars=passed, promising_trade_leg=bool(promising_trade),
                        label="PASS" if passed else "FAIL", shrunk_R=(c.n / (c.n + 150) * c.avg_R + 150 / (c.n + 150) * -0.10)))
    return pd.DataFrame(out)


def selftest(p):
    """1. cost line against mcf.costs; 2. one trade computed by hand from the raw bar file; 3. a planted effect."""
    from mcf.config import load_config
    from mcf import costs
    model = costs.live_model(load_config())
    for px in (25.0, 140.0, 600.0):
        qty = 100; c = costs.lot_costs(-1, px, qty, [(qty, px, "flatten")], None, "2026-12-01", model)["total"] / (px * qty) * 1e4
        assert abs(c - float(lib.leg_cost_bp(px))) < 0.02, (px, c, float(lib.leg_cost_bp(px)))
    print("selftest 1 ok: lib.leg_cost_bp equals mcf.costs.lot_costs (short side, market exit) at $25, $140, $600")
    # 2. hand-computed trade: first hedged stock trade at threshold 0.5 in CONFIRM
    t = trades(universe(p, "stocks", "CONFIRM"), 0.5, "1555", 1).sort_values(["date", "symbol"]).iloc[0]
    z = np.load(lib.D + "/panel/bars_1300_1555.npz", allow_pickle=True); day = z["day"].astype(str); sym = z["sym"].astype(str)
    a = z["x"][(day == t.date) & (sym == t.symbol)][0, 0]; b = z["x"][(day == t.date) & (sym == "SPY")][0, 0]
    side = -1.0 if t.m_h > 0 else 1.0
    hand = side * ((a[35] / a[1] - 1) - t.beta * (b[35] / b[1] - 1)) * 1e4
    hc = float(lib.leg_cost_bp(a[1], t.spread_half_bp, t.spread_half_bp_1555)) + 2 * t.beta
    print(f"selftest 2: {t.symbol} {t.date} side {side:+.0f} m_star {t.m_star:.3f} hand gross {hand:.3f} bp code {t.gross_bp:.3f}; hand cost {hc:.3f} code {t.cost_total_bp:.3f}; R {(hand - hc) / (0.25 * t.atr_pct * 1e4):.4f} code {t.R:.4f}")
    assert abs(hand - t.gross_bp) < 0.02 and abs(hc - t.cost_total_bp) < 0.02 and abs((hand - hc) / (0.25 * t.atr_pct * 1e4) - t.R) < 1e-3
    # 3. planted effect: ETF CONFIRM rows, exits moved to other dates as whole days (seed 22), then +10 bp added to the fade
    e = universe(p, "ETFs", "CONFIRM").copy(); rng = np.random.default_rng(22); days = np.array(sorted(e.date.unique())); perm = dict(zip(days, rng.permutation(days)))
    src = e.set_index(["date", "symbol"])[["p1305", "p1555"]]; ratio = (src.p1555 / src.p1305)
    e["ratio"] = [ratio.get((perm[d], s), np.nan) for d, s in zip(e.date, e.symbol)]; e = e[np.isfinite(e.ratio)].copy()
    e["p1555"] = e.p1305 * e.ratio; base = trades(e, 0.5, "1555", 0)
    e["p1555"] = e.p1305 * e.ratio * np.exp(-np.sign(e.m_h) * 10e-4); pl = trades(e, 0.5, "1555", 0)
    d = pl.gross_bp.mean() - base.gross_bp.mean()
    print(f"selftest 3: moved days gross {base.gross_bp.mean():+.2f} bp (n {len(base)}), with +10 bp planted {pl.gross_bp.mean():+.2f} bp, recovered {d:.2f} bp; net falls by cost {(pl.gross_bp - pl.net_bp).mean():.2f} bp")
    assert abs(d - 10.0) < 0.1
    print("selftest ok")


if __name__ == "__main__":
    p = load()
    if len(sys.argv) > 1 and sys.argv[1] == "selftest": selftest(p); sys.exit()
    res, tr = score(p); v = verdict(res)
    res.to_csv(OUT + "/a3_grid.csv", index=False, float_format="%.5f"); tr.to_csv(OUT + "/a3_trades.csv", index=False, float_format="%.5f"); v.to_csv(OUT + "/a3_verdict.csv", index=False, float_format="%.5f")
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 200)
    print(res[["config", "universe", "thr", "exit", "hedged", "period", "n", "days", "gross_bp", "cost_bp", "net_bp", "avg_R", "se_R", "avg_R_eqday", "day_t", "wo_best_R", "wo_top2_R", "best_share"]].round(3).to_string())
    print(v.to_string()); print("bars", round(BAR18, 3), round(BAR40, 3), "max day_t CONFIRM", res[res.period == "CONFIRM"].day_t.max())
