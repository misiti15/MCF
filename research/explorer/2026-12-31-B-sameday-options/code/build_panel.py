"""B22 panel builder. python build_panel.py [selftest]
Reads scratch bars / daily bars / expiry lists, writes scratch panel/panel.parquet, panel/bars_1300_1555.npz, panel/drops.csv.
No outcome is scored here: the file only lays out morning moves (m) and afternoon moves (a) per symbol-day.
Raises if any date of the locked block 2024-11-01..2025-02-28 is present. Educational only - not financial advice."""
import glob, sys
import numpy as np, pandas as pd, lib
D = lib.D
J0950, J1300, J1305, J1405, J1555 = 4, 42, 43, 55, 77        # 5-minute bar index from 09:30
ETFS = lib.INDEX + lib.SECTOR + lib.CBLOCK


def selftest():
    """LR8 cost line against mcf.costs.lot_costs, and the guard."""
    sys.path.insert(0, lib.HERE + "/../../../.."); from mcf import costs; from mcf.config import load_config
    m = costs.live_model(load_config())
    for px in (19.0, 48.0, 180.0, 690.0):
        c = costs.lot_costs(1, px, 100, [(100, px, "flatten")], None, "2026-12-23", m)["total"] / (px * 100) * 1e4
        mine = float(lib.leg_cost_bp(px)); print("price", px, "mcf.costs", round(c, 4), "lib.leg_cost_bp", round(mine, 4)); assert abs(c - mine) < 0.02
    for bad in (("2024-11-01",), ("2025-02-28",), ("2024-10-01", "2025-03-05"), ("2024-12-15", "2024-12-16")):
        try: lib.guard(*bad); raise AssertionError("guard did not raise")
        except RuntimeError: pass
    try: lib.guard_dates(["2024-10-31", "2025-01-02"]); raise AssertionError("guard did not raise")
    except RuntimeError: pass
    lib.guard("2024-10-31"); lib.guard("2025-03-01", "2026-12-30"); print("selftest OK")


def load_bars():
    days, syms, X = [], [], []
    for f in sorted(glob.glob(D + "/bars/*.npz")):
        z = np.load(f); days.append(z["day"]); syms.append(z["sym"]); X.append(z["x"])
    days, syms, X = np.concatenate(days), np.concatenate(syms), np.concatenate(X); lib.guard_dates(days); return days, syms, X


def px_at(X, j):
    """Open of bar j; else the last close within the 15 minutes before it; else NaN."""
    p = X[:, 0, j].astype(float).copy()
    for k in (1, 2, 3):
        c = X[:, 3, j - k].astype(float); p = np.where(np.isfinite(p), p, c)
    return p


def daily_features():
    """Per symbol-day, from PRIOR sessions only; rolling memory restarts after the locked gap."""
    d = pd.read_parquet(D + "/daily/daily.parquet").sort_values(["sym", "day"]); lib.guard_dates(d.day); d["seg"] = (d.day >= "2025-03-01").astype(int); out = []
    spy = d[d.sym == "SPY"].set_index("day"); sr = (spy.c / spy.groupby("seg").c.shift() - 1)
    for s, g in d.groupby("sym"):
        for _, q in g.groupby("seg"):
            q = q.set_index("day"); pc = q.c.shift(); tr = np.fmax(q.h, pc) - np.fmin(q.l, pc)
            atr = tr.rolling(20, min_periods=20).mean().shift()                       # ATR20 of the prior 20 sessions, split-adjusted
            r = q.c / pc - 1; x = sr.reindex(q.index); ok = r.notna() & x.notna(); r, x = r.where(ok), x.where(ok)
            n = ok.astype(float).rolling(60, min_periods=1).sum(); mx, my = x.rolling(60, min_periods=20).mean(), r.rolling(60, min_periods=20).mean()
            cov = (x * r).rolling(60, min_periods=20).mean() - mx * my; var = (x * x).rolling(60, min_periods=20).mean() - mx * mx
            beta = (cov / var).shift(); beta = (2 / 3 * beta + 1 / 3).clip(0.2, 3)
            fac = q.rc / q.c                                                        # split factor of the day (raw / split-adjusted)
            out.append(pd.DataFrame(dict(symbol=s, date=q.index, prior_close_adj=(pc * fac).values, atr_pct=(atr / pc).values, beta=beta.values, beta_n=n.shift().values,
                                         dollar_vol_20d=(q.rc * q.rv).rolling(20, min_periods=20).mean().shift().values)))
    f = pd.concat(out, ignore_index=True); f["atr20"] = f.atr_pct * f.prior_close_adj; return f


def calendar():
    c = pd.DataFrame(dict(date=pd.read_csv(D + "/lists/cal.csv").date)); c = c[(c.date >= "2016-01-04") & (c.date <= lib.LAST)]; lib.guard_dates(c.date); t = pd.to_datetime(c.date)
    c["weekday"] = t.dt.dayofweek; c["half"] = c.date.isin(lib.HALF).astype(int); full = set(c.date[c.half == 0])
    wd = pd.bdate_range("2016-01-04", lib.LAST).strftime("%Y-%m-%d"); wd = pd.DataFrame(dict(d=wd)); wd = wd[(wd.d < lib.LOCK[0]) | (wd.d > lib.LOCK[1])]
    wd["wk"] = pd.to_datetime(wd.d).dt.to_period("W").astype(str); wd["closed"] = ~wd.d.isin(full); hw = wd.groupby("wk").closed.any()
    c["holiday_week"] = t.dt.to_period("W").astype(str).map(hw).astype(int).values            # a weekday of that week was a holiday or a half day
    ym = c.date.str[:7]; c["month_end"] = (c.date == c.groupby(ym).date.transform("max")).astype(int)
    tf = lib.third_fridays(); sess = list(c.date); mo = set()
    for x in sorted(tf):
        if (lib.LOCK[0] <= x <= lib.LOCK[1]) or x > lib.LAST: continue
        mo.add(x if x in set(sess) else max(d for d in sess if d < x))                        # holiday on the third Friday: the session before
    c["third_friday"] = c.date.isin(mo).astype(int); nxt = dict(zip(sess[:-1], sess[1:]))
    c["week_last"] = [int(d not in nxt or pd.Timestamp(nxt[d]).to_period("W") != pd.Timestamp(d).to_period("W")) for d in sess]
    return c


RULE = dict(SPY={0: "2018-02-26", 1: "2022-11-15", 2: "2016-08-31", 3: "2022-11-17"}, QQQ={0: "2021-05-03", 1: "2022-11-15", 2: "2021-05-05", 3: "2022-11-17"}, IWM={0: "2021-10-25", 2: "2021-10-20"},
            GLD={2: "2023-11-29"}, SLV={2: "2023-11-29"}, TLT={2: "2023-11-29"}, USO={2: "2023-11-29"}, UNG={2: "2023-11-29"})


def rule_expiry(sym, c):
    """Expiry-day flag from the weekday and the listing dates of results/expiry_dates.csv (ETFs, used before 2024-01-12)."""
    e = ((c.weekday == 4) | ((c.week_last == 1) & (c.weekday == 3))).values                  # Fridays; Thursday when Friday is a holiday
    for w, a in RULE.get(sym, {}).items(): e = e | ((c.weekday == w) & (c.date >= a)).values
    if sym in lib.INDEX: e = e | (c.month_end == 1).values                                   # month-end / quarter-end expiries
    return e.astype(int)


def main():
    days, syms, X = load_bars(); c = calendar(); cs = c.set_index("date")
    b = pd.DataFrame(dict(date=days, symbol=syms, p0950=px_at(X, J0950), p1300=px_at(X, J1300), p1305=px_at(X, J1305), p1405=px_at(X, J1405), p1555=px_at(X, J1555),
                          n_bars=np.isfinite(X[:, 0, :]).sum(1), fb=(~np.isfinite(X[:, 0, [J0950, J1300, J1555]])).sum(1)))
    # half days: the hard-coded list must match what SPY's bars show
    k = syms == "SPY"; v = np.nan_to_num(X[k, 4, :].astype(float)); late = pd.Series(v[:, J1305:].sum(1) / v.sum(1), index=days[k])                 # SPY volume share after 13:05 (after-hours prints on half days)
    spyb = b[b.symbol == "SPY"].set_index("date"); seen = set(late.index[late < 0.26]); assert seen == lib.HALF & set(spyb.index), (sorted(seen ^ (lib.HALF & set(spyb.index))))
    b = b.merge(c, on="date", how="left"); assert b.weekday.notna().all()
    f = daily_features(); b = b.merge(f, on=["symbol", "date"], how="left")
    for k in ("p0950", "p1300", "p1555", "prior_close_adj"): b["spy_" + k] = b.date.map(spyb[k] if k != "prior_close_adj" else f[f.symbol == "SPY"].set_index("date")[k])
    L = lambda x, y: 1e4 * np.log(x / y)
    b["m"], b["a"], b["spy_m"], b["spy_a"] = L(b.p1300, b.p0950), L(b.p1555, b.p1300), L(b.spy_p1300, b.spy_p0950), L(b.spy_p1555, b.spy_p1300)
    b["gap"], b["spy_gap"] = L(b.p0950, b.prior_close_adj), L(b.spy_p0950, b.spy_prior_close_adj)
    # expiry days
    e = pd.read_parquet(D + "/lists/expiries.parquet"); lib.guard_dates(e.date); b = b.merge(e.rename(columns=dict(sym="symbol", n_calls="expiry_n_calls"))[["symbol", "date", "expiry_n_calls"]], on=["symbol", "date"], how="left")
    rule = pd.concat([pd.DataFrame(dict(symbol=s, date=c.date.values, rule=rule_expiry(s, c))) for s in ETFS]); b = b.merge(rule, on=["symbol", "date"], how="left")
    alp = b.date >= "2024-01-12"; b["expiry_day"] = np.where(alp, b.expiry_n_calls.notna(), b.rule.fillna(0) == 1).astype(int); b["expiry_source"] = np.where(alp, "alpaca", "rule"); b["expiry_n_calls"] = b.expiry_n_calls.fillna(0).astype(int)
    chk = b[alp & b.symbol.isin(ETFS) & (b.half == 0)]; agree = (chk.rule == chk.expiry_day).groupby(chk.symbol).mean()
    # measured half-spreads (trade-grid symbols only) and the LR8 round trip
    q = pd.read_csv(D + "/lists/quotes.csv"); q = q[q.n > 0]; hs = q.groupby(["sym", "c"]).half_bp.median().unstack()
    b["spread_half_bp"], b["spread_half_bp_1405"], b["spread_half_bp_1555"] = b.symbol.map(hs[785]), b.symbol.map(hs[845]), b.symbol.map(hs[955])
    b["cost_bp"] = lib.leg_cost_bp(b.p1305, b.spread_half_bp.fillna(0), b.spread_half_bp_1555.fillna(0)); b["cost_bp_60"] = lib.leg_cost_bp(b.p1305, b.spread_half_bp.fillna(0), b.spread_half_bp_1405.fillna(0))
    b["cost_hedge_bp"] = 2.0 * b.beta; b["r_unit_bp"] = 0.25 * b.atr_pct * 1e4

    cs_ = pd.read_csv(lib.RES + "/controls_S.csv"); pool = list(cs_.symbol[cs_.kept == 1]); pw = pd.read_csv(lib.RES + "/pairs_W.csv", keep_default_na=False); ec = pd.read_csv(lib.RES + "/expiry_check.csv", keep_default_na=False)
    ec = ec[ec.wave.astype(str).isin(["1", "2"])].set_index("symbol"); assert (ec.stays_in_wave.astype(int) == 1).all(); sess = list(c.date); R = []; drops = []

    def block(name, d, hedged, **k):
        d = d.copy(); d["block"] = name; d["hedged"] = hedged
        for a, v in k.items(): d[a] = v
        R.append(d)

    # ---- Block S
    s = b[b.symbol.isin(lib.WAVE1 + lib.WAVE2 + pool) & (b.date >= "2025-05-01")].copy()
    s["wave"] = np.select([s.symbol.isin(lib.WAVE1), s.symbol.isin(lib.WAVE2)], [1, 2], 0); s["treated"] = (s.wave > 0).astype(int)
    s["event_date"] = np.where(s.wave == 2, s.symbol.map(ec.event_date).fillna(lib.EV2), lib.EV1); s.loc[s.wave == 1, "event_date"] = s.symbol.map(ec.event_date)[s.wave == 1]
    s["post"] = (s.date >= s.event_date).astype(int)
    s["period"] = np.select([s.date <= "2026-01-15", s.date < lib.EV1], ["BEFORE", "GAP"], "AFTER"); s["period_w2"] = np.select([s.date < lib.EV1, s.date < lib.EV2], ["UNUSED", "BEFORE"], "AFTER")
    for sym, r in ec.iterrows():                                                              # a name that lost the programme: days after its last weekday expiry + 5 sessions leave
        if r.last_mon_wed_expiry and r.last_mon_wed_expiry < "2026-12-21":
            cut = sess[sess.index(r.last_mon_wed_expiry) + 5]; k = (s.symbol == sym) & (s.date > cut); drops.append(dict(block="S", reason=f"{sym} lost its weekday expiries (last {r.last_mon_wed_expiry}); rows after {cut}", rows=int(k.sum()))); s = s[~k]
    s["match_id"] = np.where(s.treated == 1, "S-" + s.symbol, "")
    s["fit_confirm"] = np.select([(s.date >= lib.EV1) & (s.date < lib.EV2), s.date >= lib.EV2], ["FIT", "CONFIRM"], "")
    s.loc[(s.wave == 2) & (s.fit_confirm == "FIT"), "fit_confirm"] = ""
    s["grid"] = ((s.treated == 1) & (s.post == 1) & (s.expiry_day == 1) & s.weekday.isin([0, 2, 4])).astype(int); block("S", s, 1)
    # ---- Block E (wave 1 = E1, wave 2 = E2; 2022-11-15..2024-04-22 appears in both)
    e_ = b[b.symbol.isin(lib.INDEX)]
    e1 = e_[(e_.date >= "2021-11-01") & (e_.date <= "2024-04-22")].copy(); e1["treated"] = e1.symbol.isin(["SPY", "QQQ"]).astype(int); e1["post"] = (e1.date >= "2022-11-15").astype(int)
    block("E", e1, 0, wave=1, event_date="2022-11-15", period=np.where(e1.post == 1, "AFTER", "BEFORE"), period_w2="", match_id="", fit_confirm="", grid=0)
    e2 = e_[e_.date >= "2022-11-15"].copy(); e2["treated"] = (e2.symbol == "IWM").astype(int); e2["post"] = (e2.date >= "2024-04-23").astype(int)
    e2["fit_confirm"] = np.where(e2.date <= "2024-10-31", "FIT", "CONFIRM"); g = np.where(e2.symbol == "IWM", e2.date >= "2024-04-25", e2.date >= "2022-11-17"); e2.loc[~g, "fit_confirm"] = ""
    block("E", e2, 0, wave=2, event_date="2024-04-23", period=np.where(e2.post == 1, "AFTER", "BEFORE"), period_w2="", match_id="", grid=g.astype(int))
    # ---- Block C
    cc = b[b.symbol.isin(lib.CBLOCK) & (b.date >= "2021-01-04")].copy(); cc["post"] = (cc.date >= "2023-11-29").astype(int)
    block("C", cc, 0, wave=0, treated=1, event_date="2023-11-29", period=np.select([cc.date < "2023-11-29", cc.date <= "2026-08-19"], ["BEFORE", "AFTER"], "LATE"), period_w2="", match_id="", fit_confirm="", grid=0)
    # ---- Block W
    mid = {**dict(zip(pw.monthly, pw.match_id)), **dict(zip(pw.weekly, pw.match_id))}; dq = dict(zip(pw.match_id, pw.dropped_from_q))
    w = b[b.symbol.isin(mid) & (b.date >= "2024-01-16")].copy(); w["treated"] = w.symbol.isin(set(pw.weekly)).astype(int); w["match_id"] = w.symbol.map(mid)
    qn = pd.PeriodIndex(pd.to_datetime(w.date), freq="Q").astype(str); dq_ = w.match_id.map(dq); w["pair_active"] = ((dq_ == "") | (qn < dq_)).astype(int)
    block("W", w, 1, wave=0, post=0, event_date="", period="NA", period_w2="", fit_confirm="", grid=0)
    # ---- bridge (C22): SPY, QQQ, IWM and the 11 sector ETFs, every year; hedged with SPY except SPY itself
    br = b[b.symbol.isin(lib.INDEX + lib.SECTOR) & (b.date >= "2016-04-01")].copy()
    block("bridge", br, (br.symbol != "SPY").astype(int), wave=0, treated=0, post=0, event_date="", period=br.date.str[:4], period_w2="", match_id="", fit_confirm="", grid=0)

    p = pd.concat(R, ignore_index=True); assert not (p.block.isin(["S", "W"]) & (p.expiry_source == "rule")).any(), "a stock row without Alpaca expiry dates"
    p["pair_active"] = p.pair_active.fillna(1).astype(int) if "pair_active" in p else 1
    h = p.hedged.values; beta = np.where(h == 1, p.beta, 0.0)
    p["m_h"], p["a_h"], p["gap_to_0950_h"] = p.m - beta * p.spy_m, p.a - beta * p.spy_a, p.gap - beta * p.spy_gap
    p["m_star"] = (p.m_h / 1e4 / p.atr_pct).clip(-3, 3); p["a_star"] = (p.a_h / 1e4 / p.atr_pct).clip(-3, 3)
    p["news_day"] = (p.gap_to_0950_h.abs() / 1e4 >= p.atr_pct).astype(int); p.loc[p.hedged == 0, "cost_hedge_bp"] = 0.0
    # drops, counted by reason (first reason that applies)
    why = np.select([p.half == 1, p.p0950.isna() | p.p1300.isna() | p.p1555.isna(), p.atr_pct.isna() | p.prior_close_adj.isna(), (p.hedged == 1) & p.beta.isna(), p.spy_m.isna() | p.spy_a.isna()],
                    ["half day", "price bar missing at 09:50, 13:00 or 15:55 (no trade in the 15 minutes before either)", "warm-up: fewer than 20 prior sessions for ATR20", "warm-up: fewer than 20 prior returns for beta", "SPY bar missing"], "")
    for (bl, r), n in p[why != ""].groupby(["block", why[why != ""]]).size().items(): drops.append(dict(block=bl, reason=r, rows=int(n)))
    p = p[why == ""].copy(); assert p[["m", "a", "m_h", "a_h", "m_star", "a_star", "atr_pct"]].notna().all().all()
    lib.guard_dates(p.date); assert not ((p.date >= lib.LOCK[0]) & (p.date <= lib.LOCK[1])).any(); assert not p.duplicated(["block", "wave", "symbol", "date"]).any()
    cols = ["date", "symbol", "block", "wave", "treated", "post", "event_date", "period", "period_w2", "expiry_day", "expiry_source", "expiry_n_calls", "weekday", "holiday_week", "month_end", "third_friday",
            "p0950", "p1300", "p1305", "p1405", "p1555", "m", "a", "spy_m", "spy_a", "beta", "hedged", "m_h", "a_h", "atr20", "atr_pct", "r_unit_bp", "m_star", "a_star", "prior_close_adj", "gap_to_0950_h", "news_day",
            "dollar_vol_20d", "spread_half_bp", "spread_half_bp_1405", "spread_half_bp_1555", "cost_bp", "cost_bp_60", "cost_hedge_bp", "match_id", "pair_active", "fit_confirm", "grid", "n_bars", "fb"]
    p = p[cols].rename(columns=dict(fb="n_fallback_prices")).sort_values(["block", "wave", "symbol", "date"]).reset_index(drop=True)
    for k in ("wave", "treated", "post", "hedged", "grid", "weekday", "holiday_week", "month_end", "third_friday"): p[k] = p[k].astype("int8")
    p.to_parquet(D + "/panel/panel.parquet", index=False); pd.DataFrame(drops).to_csv(D + "/panel/drops.csv", index=False); agree.round(4).to_csv(D + "/panel/expiry_rule_agreement.csv")
    # 13:00-15:55 bars for the trade-grid symbols
    tg = set(lib.WAVE1 + lib.WAVE2 + pool + lib.INDEX); k = np.isin(syms, list(tg)) & ~np.isin(days, list(lib.HALF)); lib.guard_dates(days[k])
    np.savez_compressed(D + "/panel/bars_1300_1555.npz", day=days[k], sym=syms[k], x=X[k][:, :, J1300:], fields=np.array(list("ohlcv")), times=np.array([f"{(780 + 5 * i) // 60:02d}:{(780 + 5 * i) % 60:02d}" for i in range(78 - J1300)]))
    print(len(p), "rows"); print(p.groupby(["block", "wave"]).agg(rows=("m", "size"), symbols=("symbol", "nunique"), first=("date", "min"), last=("date", "max"), news=("news_day", "sum")).to_string())
    print(pd.DataFrame(drops).to_string()); print("rule vs Alpaca expiry flag, share of ETF days that agree from 2024-01-12:"); print(agree.round(3).to_string()); print("bars file", int(k.sum()), "symbol-days")


if __name__ == "__main__": selftest() if sys.argv[1:] == ["selftest"] else main()
