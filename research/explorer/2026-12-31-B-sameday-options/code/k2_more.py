"""B22 skeptic k2 - second pass, from the panel with own code: the other verdict inputs (C03, C07, C08, C10, C19, C20), the ETF trade cell C35,
the 'fade got bigger in 2026' salvage claim with a 5-minute gap and after costs, and the market-wide 2026 change itself.
Source label: 10-year bars event study. Not Live. Educational only - not financial advice."""
import math, sys
import numpy as np, pandas as pd, k2_common as K
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
N = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2))); p = K.panel(); p = p[p.news_day == 0].copy(); S = p[p.block == "S"]; R = []
def rec(k, what, d, theirs, x="m_star", y="a_star"):
    e, s, bs = K.did(d, x, y); R.append(dict(k=k, what=what, rows=len(d), days=d.date.nunique(), names=d.symbol.nunique(), est=e, se=s, t=e / s, lo90=e - 1.645 * s, hi90=e + 1.645 * s, p_one_sided=N(e / s), analyst=theirs, **{"b_" + c: v for c, v in bs.items()}))
c01 = S[S.wave.isin([0, 1]) & S.period.isin(["BEFORE", "AFTER"])].assign(g=lambda x: x.treated, after=lambda x: (x.period == "AFTER").astype(int))
rec("K14", "C03 wave 2 vs pool", S[S.wave.isin([0, 2]) & (S.date >= "2026-02-02")].assign(g=lambda x: x.treated, after=lambda x: (x.date >= "2026-07-13").astype(int)), "+0.028 (0.066)")
tt = p.weekday.isin([1, 3]) & (p.month_end == 0) & (p.holiday_week == 0); E = p[(p.block == "E") & tt]
rec("K15", "C07 SPY+QQQ vs IWM Tue/Thu around 2022-11-15", E[E.wave == 1].assign(g=lambda x: x.symbol.isin(["SPY", "QQQ"]).astype(int), after=lambda x: (x.date >= "2022-11-15").astype(int)), "-0.058 (0.078)")
e2 = E[E.wave == 2].assign(g=lambda x: (x.symbol == "IWM").astype(int), after=lambda x: (x.date >= "2024-04-23").astype(int)); rec("K16", "C08 IWM vs SPY+QQQ Tue/Thu around 2024-04-23", e2, "+0.143 (0.080)")
# C08 with a 5-minute gap (afternoon from the 13:05 open); ETFs are not hedged
e2g = e2.assign(a_gap=lambda x: (np.log(x.p1555 / x.p1305) / x.atr_pct).clip(-3, 3)); rec("K17", "C08, afternoon starts at the 13:05 open", e2g, None, y="a_gap")
W = p[(p.block == "W") & (p.pair_active == 1) & (p.third_friday == 0) & (p.holiday_week == 0)]; rec("K18", "C10 Block W Friday contrast", W.assign(g=lambda x: x.treated, after=lambda x: (x.weekday == 4).astype(int)), "-0.021 (0.027)")
b4 = c01[c01.after == 0]; rec("K19", "C19 placebo date 2025-09-08", b4.assign(after=(b4.date >= "2025-09-08").astype(int)), "-0.003 (0.044)")
cs = pd.read_csv(K.RES + "/controls_S.csv"); top8 = list(cs[cs.kept == 1].sort_values("median_dollar_vol", ascending=False).symbol[:8]); pl = c01[c01.g == 0]; rec("K20", "C20 placebo group: 8 most liquid pool names vs other 22", pl.assign(g=pl.symbol.isin(top8).astype(int)), "-0.023 (0.033)")
# the market-wide 2026 change itself: all 38 names pooled, slope after minus before (this is what the write-up will lean on)
x, y = c01.m_star.values, c01.a_star.values; cell = np.where(c01.after.values == 1, "a", "b").astype(object); e, s, bs = K.slope_contrast(x, y, cell, {"a": 1, "b": -1}, c01.date.values)
R.append(dict(k="K21", what="All 38 names pooled: slope AFTER (2026-02-02..12-30) minus BEFORE (2025-05-01..2026-01-15)", rows=len(c01), days=c01.date.nunique(), names=38, est=e, se=s, t=e / s, lo90=e - 1.645 * s, hi90=e + 1.645 * s, p_one_sided=N(e / s), analyst="treated -0.059, control -0.055 (no SE given)", b_t0=bs["b"], b_t1=bs["a"]))
# K22: the same, leaving out the 2 days whose removal moves it most toward zero (greedy)
cur = c01; 
for _ in range(2):
    best = None
    for d_ in cur.date.unique():
        q = cur[cur.date != d_]; v = K.slope_contrast(q.m_star.values, q.a_star.values, np.where(q.after.values == 1, "a", "b").astype(object), {"a": 1, "b": -1}, q.date.values)[0]
        if best is None or v > best[0]: best = (v, d_)
    cur = cur[cur.date != best[1]]; last = best
q = cur; e, s, bs = K.slope_contrast(q.m_star.values, q.a_star.values, np.where(q.after.values == 1, "a", "b").astype(object), {"a": 1, "b": -1}, q.date.values)
R.append(dict(k="K22", what="K21 without its 2 most influential days", rows=len(q), days=q.date.nunique(), names=38, est=e, se=s, t=e / s, lo90=e - 1.645 * s, hi90=e + 1.645 * s, p_one_sided=N(e / s)))
# K23: last quarter only (2026-10-01..12-30) against BEFORE: has the 2026 pull-back already gone?
q = c01[(c01.after == 0) | (c01.date >= "2026-10-01")]; e, s, bs = K.slope_contrast(q.m_star.values, q.a_star.values, np.where(q.after.values == 1, "a", "b").astype(object), {"a": 1, "b": -1}, q.date.values)
R.append(dict(k="K23", what="All 38 names: slope 2026-10-01..12-30 minus BEFORE", rows=len(q), days=q.date.nunique(), names=38, est=e, se=s, t=e / s, lo90=e - 1.645 * s, hi90=e + 1.645 * s, p_one_sided=N(e / s), b_t0=bs["b"], b_t1=bs["a"]))
out = pd.DataFrame(R); out.to_csv(K.OUT + "/k2_more_slopes.csv", index=False, float_format="%.5f"); print(out.round(4).to_string())

# ---- trades / fades
sys.path.insert(0, K.HERE + "/../../../.."); from mcf import costs; from mcf.config import load_config
model = costs.live_model(load_config()); qt = pd.read_csv(K.D + "/lists/quotes.csv"); qt = qt[qt.n > 0]; qt["half_bp"] = 1e4 * qt.spread / qt.mid / 2; hs = qt.groupby(["sym", "c"]).half_bp.median().unstack()
def lr8(side, pin, pout, d, sym):
    c = costs.lot_costs(int(side), pin, 100, [(100, pout, "flatten")], None, d, model); n = pin * 100 / 1e4; hin, hout = (hs.loc[sym, 785], hs.loc[sym, 955]) if sym in hs.index else (0, 0)
    return c["total"] / n + max(0.0, hin - c["entry"] / n) + max(0.0, hout - c["market"] / n)
T = []
def line(k, what, t, col, theirs=None, **kw): s = K.trade_line(t, col); T.append(dict(k=k, what=what, **s, avg_bp=kw.get("bp"), analyst=theirs))
# K24: C35 ETFs 0.5 / 15:55 on CONFIRM
e = p[(p.block == "E") & (p.wave == 2) & (p.grid == 1) & (p.date >= "2025-03-03") & (p.m_star.abs() >= 0.5)].copy(); e["side"] = -np.sign(e.m); e["g"] = e.side * (e.p1555 / e.p1305 - 1) * 1e4
e["c"] = [lr8(s, a, c, d, y) for s, a, c, d, y in zip(e.side, e.p1305, e.p1555, e.date, e.symbol)]; e["R"] = (e.g - e.c) / (0.25 * e.atr_pct * 1e4); line("K24", "C35 re-derived (ETFs 0.5, 15:55, CONFIRM, after LR8)", e, "R", "239 / 132, -2.2 / -4.4 bp, -0.086R, Day t -0.50", bp=(e.g - e.c).mean())
print("C35: gross %.2f bp cost %.2f bp first %s last %s by symbol %s" % (e.g.mean(), e.c.mean(), e.date.min(), e.date.max(), e.symbol.value_counts().to_dict()))
# K25-K28: the 'fade got bigger in 2026 in both groups' salvage claim (C02 cells, before cost, measured from the shared 13:00 price):
#          the same rows entered at the 13:05 open, hedged, before and after LR8 (stock leg + full hedge leg)
f = c01[(c01.m_star.abs() >= 0.5) & (c01.after == 1)].copy(); f["side"] = -np.sign(f.m_h); f["f0"] = f.side * f.a_h / f.r_unit_bp
# SPY prices from the unfiltered panel (SPY news days must stay)
sp = K.panel(); sp = sp[(sp.block == "bridge") & (sp.symbol == "SPY")].drop_duplicates("date").set_index("date"); f["s1305"] = f.date.map(sp.p1305); f["s1555"] = f.date.map(sp.p1555)
f["g5"] = f.side * ((f.p1555 / f.p1305 - 1) - f.beta * (f.s1555 / f.s1305 - 1)) * 1e4
f["c5"] = [lr8(s, a, c, d, y) + bt * lr8(-s, sa, sc, d, "SPY") for s, a, c, d, y, bt, sa, sc in zip(f.side, f.p1305, f.p1555, f.date, f.symbol, f.beta, f.s1305, f.s1555)]
assert f.g5.notna().all() and f.c5.notna().all(); f["R5g"] = f.g5 / f.r_unit_bp; f["R5n"] = (f.g5 - f.c5) / f.r_unit_bp
for g_, nm, th in ((0, "control", "770 / +14.9 bp / +0.147R / w/o best +0.121 / day t 3.37"), (1, "treated", "189 / +15.0 bp / +0.163R / w/o best +0.141 / day t 1.33")):
    q = f[f.g == g_]; line("K25" if g_ == 0 else "K26", f"C02 {nm}-after fade from the shared 13:00 price, before cost (analyst's cell)", q, "f0", th, bp=(q.side * q.a_h).mean())
    line("K27" if g_ == 0 else "K28", f"same {nm} rows, entry at the 13:05 open, hedged: BEFORE cost", q, "R5g", bp=q.g5.mean()); T[-1]["k"] += "a"
    line("K27" if g_ == 0 else "K28", f"same {nm} rows, entry at the 13:05 open, hedged: AFTER LR8 (both legs + hedge)", q, "R5n", bp=(q.g5 - q.c5).mean()); T[-1]["k"] += "b"
T = pd.DataFrame(T); T.to_csv(K.OUT + "/k2_more_trades.csv", index=False, float_format="%.4f"); print(T.round(4).to_string())
print("cost of control fade bp: %.2f ; in R %.3f | treated %.2f / %.3f" % (f.c5[f.g == 0].mean(), (f.c5 / f.r_unit_bp)[f.g == 0].mean(), f.c5[f.g == 1].mean(), (f.c5 / f.r_unit_bp)[f.g == 1].mean()))
print("control fade (13:05 entry, net R) by period:"); q = f[f.g == 0].assign(per=np.where(f[f.g == 0].date < "2026-07-13", "Feb-Jul10", "Jul13-Dec")); print(q.groupby("per").R5n.agg(["size", "mean"]).round(3).to_string())
# expiry-day flag quality: thin 'stub' expiries on treated names
t = S[(S.treated == 1) & (S.expiry_day == 1) & (S.date >= "2026-02-02")]; print("treated expiry days by number of call contracts listed: <10: %d, 10-30: %d, >30: %d ; smallest:" % ((t.expiry_n_calls < 10).sum(), ((t.expiry_n_calls >= 10) & (t.expiry_n_calls <= 30)).sum(), (t.expiry_n_calls > 30).sum())); print(t.nsmallest(5, "expiry_n_calls")[["date", "symbol", "weekday", "expiry_n_calls"]].to_string())
print("Tuesdays after a Monday holiday (2026-02-17, 2026-05-26, 2026-09-08), wave-1 expiry flags:"); print(S[(S.wave == 1) & S.date.isin(["2026-02-17", "2026-05-26", "2026-09-08"])].groupby("date").expiry_day.agg(["sum", "size"]).to_string())

# ---- K29-K31: is the general stock fade 'gone' in July-December (Analyst 3, X3: -0.049R on 182 control trades, Mon / Wed / Fri only)?
q = f[(f.g == 0) & (f.date >= "2026-07-13")]; T2 = []
for k, what, qq in (("K29", "control names, 2026-07-13..12-30, ALL weekdays, 13:05 entry, hedged, after LR8", q), ("K30", "same, Mon / Wed / Fri only (Analyst 3's X3 days: -0.049R, 182 trades)", q[q.weekday.isin([0, 2, 4])]), ("K31", "same, Tue / Thu only", q[q.weekday.isin([1, 3])])):
    T2.append(dict(k=k, what=what, **K.trade_line(qq, "R5n"), avg_bp=(qq.g5 - qq.c5).mean()))
T2 = pd.DataFrame(T2); T2.to_csv(K.OUT + "/k2_more_trades2.csv", index=False, float_format="%.4f"); print(T2.round(4).to_string())
