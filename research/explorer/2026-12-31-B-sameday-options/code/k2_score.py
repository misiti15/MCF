"""B22 skeptic k2 - independent re-derivation of the headline numbers from RAW bars and the daily file (own code).
K01 C01 re-derived; K02-K05 bar-alignment variants (shared 13:00 price); K06 own few-names check; K07 C11; K08 C12;
K09 / K10 the same two with a 5-minute gap; K11 / K12 the C23 / C29 trades on CONFIRM with costs straight from mcf.costs;
K05 C01 without the +-3 clip and without BMNR; K13 C01 with one vote per name (name-level view).
Source label: 10-year bars event study. Not Live. Educational only - not financial advice."""
import math, sys
import numpy as np, pandas as pd, k2_common as K
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
WAVE1 = ["NVDA", "TSLA", "AAPL", "AMZN", "META", "MSFT", "GOOGL", "AVGO"]; WAVE2 = ["AMD", "MU", "INTC"]
cs = pd.read_csv(K.RES + "/controls_S.csv"); POOL = list(cs.symbol[cs.kept == 1]); assert len(POOL) == 30 and not set(POOL) & set(WAVE1 + WAVE2)
N = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2))); R = []

# ---- own build from raw bars
day, sym, X = K.raw_bars("2025-03-01", "2026-12-30", WAVE1 + WAVE2 + POOL + ["SPY"]); X = X.astype(float)
def px(j):
    p = X[:, 0, j].copy()
    for k in (1, 2, 3): p = np.where(np.isfinite(p), p, X[:, 3, j - k])
    return p
b = pd.DataFrame(dict(date=day, symbol=sym, p0950=px(4), p1255=px(41), p1300=px(42), p1305=px(43), p1310=px(44), p1405=px(55), p1555=px(77)))
v = np.nan_to_num(X[sym == "SPY"][:, 4, :]); half = set(day[sym == "SPY"][v[:, 43:].sum(1) / v.sum(1) < 0.26]); b = b[~b.date.isin(half)]
dl = pd.read_parquet(K.D + "/daily/daily.parquet"); K.guard(dl.day); dl = dl[(dl.day >= "2025-03-01") & dl.sym.isin(set(b.symbol))].sort_values(["sym", "day"]); F = []
spyr = dl[dl.sym == "SPY"].set_index("day").c.pct_change()
for s, g in dl.groupby("sym"):
    g = g.set_index("day"); pc = g.c.shift(1); tr = np.maximum(g.h, pc) - np.minimum(g.l, pc); r = g.c / pc - 1; x = spyr.reindex(g.index)
    beta = (r.rolling(60, min_periods=20).cov(x) / x.rolling(60, min_periods=20).var()).shift(1)
    F.append(pd.DataFrame(dict(symbol=s, date=g.index, atr_pct=(tr.rolling(20).mean().shift(1) / pc).values, pc_raw=(pc * g.rc / g.c).values, beta=(2 / 3 * beta + 1 / 3).clip(0.2, 3).values)))
b = b.merge(pd.concat(F), on=["symbol", "date"], how="left"); sp = b[b.symbol == "SPY"].set_index("date")
for k in ("p0950", "p1255", "p1300", "p1305", "p1310", "p1405", "p1555", "pc_raw"): b["s_" + k] = b.date.map(sp[k])
b = b[b.symbol != "SPY"].dropna(subset=["p0950", "p1300", "p1555", "atr_pct", "beta", "s_p0950"]).copy(); L = lambda a, c: np.log(a / c)
def hed(a, c): return (L(b[a], b[c]) - b.beta * L(b["s_" + a], b["s_" + c]))
b["news"] = (hed("p0950", "pc_raw").abs() >= b.atr_pct)
for nm, (m1, a0) in dict(base=("p1300", "p1300"), gapA=("p1300", "p1305"), gapM=("p1255", "p1300"), gap10=("p1255", "p1305")).items():
    b["m_" + nm] = (hed(m1, "p0950") / b.atr_pct).clip(-3, 3); b["a_" + nm] = (hed("p1555", a0) / b.atr_pct).clip(-3, 3)
b["m_raw"] = hed("p1300", "p0950") / b.atr_pct; b["a_raw"] = hed("p1555", "p1300") / b.atr_pct; b["mh_bp"] = 1e4 * hed("p1300", "p0950")
b["wd"] = pd.to_datetime(b.date).dt.dayofweek
ex = pd.read_parquet(K.D + "/lists/expiries.parquet"); K.guard(ex.date); b = b.merge(ex.rename(columns=dict(sym="symbol"))[["symbol", "date", "n_calls"]], on=["symbol", "date"], how="left"); b["exp"] = b.n_calls.notna().astype(int)
b = b[(b.date >= "2025-05-01") & ~b.news].copy(); b["g"] = b.symbol.isin(WAVE1).astype(int)
b = b[~((b.symbol == "INTC") & (b.date > "2026-10-26"))]
c01 = b[b.symbol.isin(WAVE1 + POOL) & ((b.date <= "2026-01-15") | (b.date >= "2026-02-02"))].copy(); c01["after"] = (c01.date >= "2026-02-02").astype(int)

def rec(k, what, d, x, y, theirs=None):
    e, s, bs = K.did(d, x, y); R.append(dict(k=k, what=what, rows=len(d), days=d.date.nunique(), names=d.symbol.nunique(), est=e, se=s, t=e / s, lo90=e - 1.645 * s, hi90=e + 1.645 * s, p_one_sided=N(e / s),
                                             b_t_before=bs.get("t0"), b_t_after=bs.get("t1"), b_c_before=bs.get("c0"), b_c_after=bs.get("c1"), analyst_value=theirs)); return e, s
rec("K01", "C01 re-derived from raw bars (analyst: -0.003, SE 0.030)", c01, "m_base", "a_base", -0.003)
rec("K02", "C01, afternoon starts at the 13:05 open (5-min gap after the morning)", c01, "m_gapA", "a_gapA")
rec("K03", "C01, morning ends at the 12:55 open (5-min gap before the afternoon)", c01, "m_gapM", "a_gapM")
rec("K04", "C01, morning ends 12:55, afternoon starts 13:05 (10-min gap)", c01, "m_gap10", "a_gap10")
rec("K05", "C01 without the +-3 clip and without BMNR", c01[c01.symbol != "BMNR"], "m_raw", "a_raw")
# ---- K06 own few-names check: 'treated' label on 8 random names of the 38, 5,000 draws (own seed 2222)
names = sorted(c01.symbol.unique()); ni = c01.symbol.map({s: i for i, s in enumerate(names)}).values; x = c01.m_base.values; y = c01.a_base.values; T = np.zeros((2, len(names), 5))
for a in (0, 1):
    k = c01.after.values == a
    for j, vv in enumerate((np.ones(k.sum()), x[k], y[k], x[k] ** 2, x[k] * y[k])): T[a, :, j] = np.bincount(ni[k], vv, len(names))
def lab(z):
    o = 0
    for a, sa in ((1, 1), (0, -1)):
        for zz, sg in ((z, 1), (~z, -1)): t = T[a, zz].sum(0); o += sa * sg * (t[4] - t[1] * t[2] / t[0]) / (t[3] - t[1] ** 2 / t[0])
    return o
real = lab(np.isin(names, WAVE1)); rng = np.random.default_rng(2222); dr = []
for _ in range(5000): z = np.zeros(len(names), bool); z[rng.choice(len(names), 8, replace=False)] = True; dr.append(lab(z))
dr = np.array(dr); R.append(dict(k="K06", what="C01 few-names check, own draws (analyst p 0.466; A2 spread 0.032)", rows=len(c01), names=len(names), est=real, se=dr.std(ddof=1), p_one_sided=(dr <= real + 1e-12).mean(), lo90=real - (np.quantile(dr, .95) - dr.mean()), hi90=real - (np.quantile(dr, .05) - dr.mean())))
# ---- K13 one slope per name and period, then (mean change treated) - (mean change control); SE from the spread across names
pn = []
for (s, a), q in c01.groupby(["symbol", "after"]): xx = q.m_base - q.m_base.mean(); pn.append(dict(symbol=s, after=a, b=(xx * (q.a_base - q.a_base.mean())).sum() / (xx ** 2).sum()))
pn = pd.DataFrame(pn).pivot(index="symbol", columns="after", values="b"); ch = pn[1] - pn[0]; t_, c_ = ch[ch.index.isin(WAVE1)], ch[~ch.index.isin(WAVE1)]; se = math.sqrt(t_.var(ddof=1) / len(t_) + c_.var(ddof=1) / len(c_))
R.append(dict(k="K13", what="C01 by name: mean change in each name's own slope, treated minus control (Welch SE across names)", rows=len(c01), names=len(ch), est=t_.mean() - c_.mean(), se=se, t=(t_.mean() - c_.mean()) / se, lo90=t_.mean() - c_.mean() - 1.645 * se, hi90=t_.mean() - c_.mean() + 1.645 * se, b_t_before=pn[0][pn.index.isin(WAVE1)].mean(), b_t_after=pn[1][pn.index.isin(WAVE1)].mean(), b_c_before=pn[0][~pn.index.isin(WAVE1)].mean(), b_c_after=pn[1][~pn.index.isin(WAVE1)].mean()))
ch.rename("slope_change").to_frame().assign(treated=ch.index.isin(WAVE1).astype(int), before=pn[0], after=pn[1]).round(4).to_csv(K.OUT + "/k2_c01_by_name.csv")

# ---- C11 / C12 own: Mon/Wed (expiry days after listing) minus Tue/Thu, after minus before
def wk(d, mx, ay):
    d = d[d.wd < 4].copy(); mw = d.wd.isin([0, 2]); d = d[~(mw & (d.after == 1) & (d.g == 1) & (d.exp == 0)) & ~(~mw & (d.exp == 1))]; mw = d.wd.isin([0, 2]).values
    cell = (np.where(d.g.values == 1, "T", "C") + np.where(mw, "mw", "tt") + d.after.astype(str).values).astype(object); return d, cell
W11 = {"Tmw1": 1, "Tmw0": -1, "Ttt1": -1, "Ttt0": 1}; W12 = {**W11, "Cmw1": -1, "Cmw0": 1, "Ctt1": 1, "Ctt0": -1}
for k11, k12, nm in (("K07", "K08", "base"), ("K09", "K10", "gapA")):
    d, cell = wk(c01, "m_" + nm, "a_" + nm)
    for kk, W, sub, th, lbl in ((k11, W11, d.g.values == 1, -0.049, "C11"), (k12, W12, np.ones(len(d), bool), -0.083, "C12")):
        e, s, bs = K.slope_contrast(d["m_" + nm].values[sub], d["a_" + nm].values[sub], cell[sub], W, d.date.values[sub])
        R.append(dict(k=kk, what=f"{lbl} re-derived" + ("" if nm == "base" else ", afternoon starts 13:05"), rows=int(sub.sum()), days=d.date[sub].nunique(), names=d.symbol[sub].nunique(), est=e, se=s, t=e / s, lo90=e - 1.645 * s, hi90=e + 1.645 * s, p_one_sided=N(e / s),
                      b_t_before=bs["Tmw0"], b_t_after=bs["Tmw1"], b_c_before=bs["Ttt0"], b_c_after=bs["Ttt1"], analyst_value=th if nm == "base" else None))
out = pd.DataFrame(R); out.to_csv(K.OUT + "/k2_slopes.csv", index=False, float_format="%.5f"); print(out.round(4).to_string())
print("few-names draws: sd %.4f, 5%% %.4f, 95%% %.4f" % (dr.std(ddof=1), np.quantile(dr, .05), np.quantile(dr, .95)))

# ---- K11 / K12: the C23 (hedged) and C29 (unhedged) trades on CONFIRM, costs straight from mcf.costs.lot_costs per trade
sys.path.insert(0, K.HERE + "/../../../.."); from mcf import costs; from mcf.config import load_config
model = costs.live_model(load_config()); q = pd.read_csv(K.D + "/lists/quotes.csv"); q = q[q.n > 0]; q["half_bp"] = 1e4 * q.spread / q.mid / 2; hs = q.groupby(["sym", "c"]).half_bp.median().unstack()
t = b[b.symbol.isin(WAVE1 + WAVE2) & (b.date >= "2026-07-13") & (b.exp == 1) & b.wd.isin([0, 2, 4]) & (b.m_base.abs() >= 0.5)].dropna(subset=["p1305"]).copy(); t["side"] = -np.sign(t.mh_bp)
def lr8(side, pin, pout, d, hin=0.0, hout=0.0):
    c = costs.lot_costs(int(side), pin, 100, [(100, pout, "flatten")], None, d, model); base = c["total"] / (pin * 100) * 1e4
    return base + max(0.0, hin - c["entry"] / (pin * 100) * 1e4) + max(0.0, hout - c["market"] / (pin * 100) * 1e4)
t["gross_u"] = t.side * (t.p1555 / t.p1305 - 1) * 1e4; t["hedge_ret"] = -t.side * t.beta * (t.s_p1555 / t.s_p1305 - 1) * 1e4; t["gross_h"] = t.gross_u + t.hedge_ret
t["cost_u"] = [lr8(s, a, c, d, hs.loc[y, 785] if y in hs.index else 0, hs.loc[y, 955] if y in hs.index else 0) for s, a, c, d, y in zip(t.side, t.p1305, t.p1555, t.date, t.symbol)]
t["cost_hedge_full"] = [bt * lr8(-s, a, c, d, hs.loc["SPY", 785], hs.loc["SPY", 955]) for s, a, c, d, bt in zip(t.side, t.s_p1305, t.s_p1555, t.date, t.beta)]
t["r_unit"] = 0.25 * t.atr_pct * 1e4; t["R_u"] = (t.gross_u - t.cost_u) / t.r_unit; t["R_h"] = (t.gross_h - t.cost_u - t.cost_hedge_full) / t.r_unit; t["R_h_gross"] = t.gross_h / t.r_unit; t["R_u_gross"] = t.gross_u / t.r_unit
TR = []
for k, what, g, c, r, th in (("K11", "C23 re-derived (hedged; hedge leg charged the full LR8 line incl. fees)", "gross_h", t.cost_u + t.cost_hedge_full, "R_h", "74 / 45, +13.5 / +7.6 bp, +0.048R, Day t +0.37, w/o best +0.022, w/o top2 -0.004, share 55%"),
                             ("K12", "C29 re-derived (no hedge)", "gross_u", t.cost_u, "R_u", "74 / 45, +17.7 / +15.0 bp, +0.130R, Day t +1.15, w/o best +0.076, w/o top2 +0.046, share 45%")):
    s = K.trade_line(t, r); TR.append(dict(k=k, what=what, n=s["n"], days=s["days"], gross_bp=t[g].mean(), cost_bp=c.mean(), net_bp=(t[g] - c).mean(), avg_R=s["avg"], wo_best_R=s["wo_best"], wo_top2_R=s["wo_top2"], best_day_share=s["best_share"], day_t=s["day_t"], analyst=th))
TR = pd.DataFrame(TR); TR.to_csv(K.OUT + "/k2_trades.csv", index=False, float_format="%.4f"); print(TR.round(4).to_string())
print("hedge leg cost bp: mine %.2f vs analyst 2.0 x beta %.2f ; SEC fee dates: trades before 2026-04-04: %d" % (t.cost_hedge_full.mean(), (2 * t.beta).mean(), int((t.date < "2026-04-04").sum())))
a3 = pd.read_csv(K.RES + "/a3/a3_trades.csv"); a = a3[(a3.config == "C23") & (a3.period == "CONFIRM")].merge(t[["date", "symbol", "gross_h", "R_h", "cost_u", "cost_hedge_full"]], on=["date", "symbol"], how="outer", indicator=True)
print("trade list match with a3 C23 CONFIRM:", a._merge.value_counts().to_dict(), "| max |gross diff| bp %.3f | max |R diff| %.4f" % ((a.gross_bp - a.gross_h).abs().max(), (a.R - a.R_h).abs().max()))
print("trades per symbol:", t.symbol.value_counts().to_dict()); print("dup symbol-days in trades:", int(t.duplicated(["symbol", "date"]).sum()))
