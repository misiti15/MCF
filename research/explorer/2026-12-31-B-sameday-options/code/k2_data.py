"""B22 skeptic k2 - DATA checks (no outcome relating morning to afternoon is computed here).
Timestamps / DST, bar alignment, half days, panel prices vs raw bars, ATR / beta look-ahead, splits, locked block, expiry calendar, duplicates, flags."""
import numpy as np, pandas as pd, k2_common as K
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 300)
p = K.panel(); S = p[p.block == "S"]
print("== 1 locked block / duplicates"); print("panel rows in locked block:", int(((p.date >= K.LOCK[0]) & (p.date <= K.LOCK[1])).sum()), "| dup block-wave-symbol-date:", int(p.duplicated(["block", "wave", "symbol", "date"]).sum()), "| dup S symbol-date:", int(S.duplicated(["symbol", "date"]).sum()))
import glob, os
fs = sorted(glob.glob(K.D + "/bars/*.npz")); alld = np.unique(np.concatenate([np.load(f)["day"].astype(str) for f in fs])); print("bar files days", len(alld), min(alld), max(alld), "locked:", int(((alld >= K.LOCK[0]) & (alld <= K.LOCK[1])).sum()))
dl = pd.read_parquet(K.D + "/daily/daily.parquet"); print("daily locked rows:", int(((dl.day >= K.LOCK[0]) & (dl.day <= K.LOCK[1])).sum()), "| last day before / first after:", dl.day[dl.day < K.LOCK[0]].max(), dl.day[dl.day > K.LOCK[1]].min())
for f in glob.glob(K.D + "/lists/*.parquet") + glob.glob(K.D + "/options/*.csv") + glob.glob(K.D + "/lists/*.csv"):
    q = pd.read_parquet(f) if f.endswith("parquet") else pd.read_csv(f); cols = [c for c in q.columns if c in ("date", "day", "first_mon_wed", "expiry", "prev_expiry", "d")]
    bad = sum(int(((q[c].astype(str).str[:10] >= K.LOCK[0]) & (q[c].astype(str).str[:10] <= K.LOCK[1])).sum()) for c in cols); print("  ", os.path.basename(f), "date cols", cols, "locked rows", bad)

print("== 2 timestamps: SPY volume share by bar index, days around the DST switches and in winter / summer")
day, sym, X = K.raw_bars("2016-04-01", "2024-10-31", ["SPY"]); d2, s2, X2 = K.raw_bars("2025-03-01", "2026-12-30", ["SPY"]); day = np.concatenate([day, d2]); X = np.concatenate([X, X2])
v = np.nan_to_num(X[:, 4, :].astype(float)); sh = v / v.sum(1, keepdims=True); mon = pd.Series(day).str[5:7].astype(int).values
for nm, k in (("winter (Dec-Feb)", np.isin(mon, [12, 1, 2])), ("summer (Jun-Aug)", np.isin(mon, [6, 7, 8]))):
    print("  %s: days %d, share bar0 (09:30) %.3f, bar1 %.3f, bar 42 (13:00) %.4f, bar 76 %.3f, bar 77 (15:55) %.3f; bars missing %.4f" % (nm, k.sum(), sh[k, 0].mean(), sh[k, 1].mean(), sh[k, 42].mean(), sh[k, 76].mean(), sh[k, 77].mean(), np.isnan(X[k, 0, :]).mean()))
print("  argmax-volume bar is 0 or 77 on share of days:", round(float(np.isin(sh.argmax(1), [0, 77]).mean()), 4), "| days where bar 77 is empty:", int(np.isnan(X[:, 0, 77]).sum()), "| bar 0 empty:", int(np.isnan(X[:, 0, 0]).sum()))
# open of 09:30 bar vs daily open (alignment proof), and close of 15:55 bar vs daily close
spyd = dl[dl.sym == "SPY"].set_index("day"); fac = (spyd.rc / spyd.c)
o = pd.Series(X[:, 0, 0].astype(float), index=day); c = pd.Series(X[:, 3, 77].astype(float), index=day); do = (spyd.o * fac).reindex(day); dc = spyd.rc.reindex(day)
print("  SPY: |09:30 bar open / daily open - 1| median %.5f, 99th pct %.5f ; |15:55 bar close / daily close - 1| median %.5f, 99th %.5f" % ((o / do - 1).abs().median(), (o / do - 1).abs().quantile(.99), (c / dc - 1).abs().median(), (c / dc - 1).abs().quantile(.99)))
late = pd.Series(v[:, 43:].sum(1) / v.sum(1), index=day); print("  days with < 26% of SPY volume after 13:05 (half days seen in bars):", sorted(late.index[late < 0.26]))
print("  half days still in panel:", sorted(set(p.date) & set(late.index[late < 0.26])))

print("== 3 panel prices against raw bars (Block S, all rows)")
syms = sorted(S.symbol.unique()); day, sym, X = K.raw_bars("2025-05-01", "2026-12-30", syms + ["SPY"]); r = pd.DataFrame(dict(date=day, symbol=sym, o0950=X[:, 0, 4], o1255=X[:, 0, 41], o1300=X[:, 0, 42], c1255=X[:, 3, 41], o1305=X[:, 0, 43], o1555=X[:, 0, 77], c1555=X[:, 3, 77])).astype({k: float for k in ("o0950", "o1255", "o1300", "c1255", "o1305", "o1555", "c1555")})
q = S.merge(r, on=["date", "symbol"], how="left"); print("  rows", len(q), "missing raw", int(q.o0950.isna().sum()), "| max abs diff p0950 %.6f p1300 %.6f p1305 %.6f p1555 %.6f" % ((q.p0950 - q.o0950).abs().max(), (q.p1300 - q.o1300).abs().max(), (q.p1305 - q.o1305).abs().max(), (q.p1555 - q.o1555).abs().max()))
print("  13:00 open vs 12:55 close: median |gap| bp %.2f, 95th %.2f ; treated %.2f, control %.2f (median)" % ((1e4 * np.log(q.o1300 / q.c1255)).abs().median(), (1e4 * np.log(q.o1300 / q.c1255)).abs().quantile(.95), (1e4 * np.log(q.o1300 / q.c1255)).abs()[q.treated == 1].median(), (1e4 * np.log(q.o1300 / q.c1255)).abs()[q.treated == 0].median()))

print("== 4 ATR20 / beta / prior close re-derived from the daily file (prior sessions only)")
out = []
for s_, g in dl[dl.sym.isin(syms + ["SPY"]) & (dl.day >= "2025-03-01")].sort_values("day").groupby("sym"):
    g = g.set_index("day"); pc = g.c.shift(1); tr = np.maximum(g.h, pc) - np.minimum(g.l, pc); atr = tr.rolling(20).mean().shift(1); out.append(pd.DataFrame(dict(symbol=s_, date=g.index, k_atr_pct=(atr / pc).values, k_pc_raw=(pc * g.rc / g.c).values, ret=(g.c / pc - 1).values, k_fac=(g.rc / g.c).values)))
f = pd.concat(out); spy = f[f.symbol == "SPY"].set_index("date").ret
bl = []
for s_, g in f.groupby("symbol"):
    g = g.set_index("date"); x = spy.reindex(g.index); b = (g.ret.rolling(60, min_periods=20).cov(x) / x.rolling(60, min_periods=20).var()).shift(1); bl.append(pd.DataFrame(dict(symbol=s_, date=g.index, k_beta=(2 / 3 * b + 1 / 3).clip(0.2, 3).values)))
f = f.merge(pd.concat(bl), on=["symbol", "date"]); q = S.merge(f, on=["symbol", "date"], how="left")
print("  max |atr_pct - mine| %.2e ; max |prior_close_adj - mine| %.2e ; beta: max |diff| %.4f, corr %.5f, rows with |diff|>0.02: %d" % ((q.atr_pct - q.k_atr_pct).abs().max(), (q.prior_close_adj - q.k_pc_raw).abs().max(), (q.beta - q.k_beta).abs().max(), np.corrcoef(q.beta, q.k_beta.fillna(q.beta))[0, 1], int(((q.beta - q.k_beta).abs() > 0.02).sum())))
print("  split factors in window (raw / adjusted != 1 at any date):"); sp = f[(f.k_fac - 1).abs() > 1e-6].groupby("symbol").agg(first=("date", "min"), last=("date", "max"), fac_first=("k_fac", "first"), fac_last=("k_fac", "last")); print(sp.to_string() if len(sp) else "   none")
print("  largest atr_pct rows:"); print(S.sort_values("atr_pct", ascending=False)[["date", "symbol", "atr_pct", "p0950", "prior_close_adj", "m", "a", "m_star", "a_star", "news_day"]].head(8).to_string())
print("  atr_pct by symbol (top 8 medians):"); print(S.groupby("symbol").atr_pct.median().sort_values(ascending=False).head(8).round(4).to_string())
# daily raw close vs last intraday close (catches a wrong split factor)
q2 = S.merge(r[["date", "symbol", "c1555"]], on=["date", "symbol"]).merge(dl.rename(columns=dict(sym="symbol", day="date"))[["symbol", "date", "rc", "c"]], on=["symbol", "date"]); print("  |15:55 close / daily raw close - 1| > 3%:", int(((q2.c1555 / q2.rc - 1).abs() > 0.03).sum()), "| gap to 09:50 > 30% rows:", int((np.abs(np.log(q2.p0950 / q2.prior_close_adj)) > 0.3).sum()))

print("== 5 flags against the sourced dates")
print(S.groupby(["wave", "treated", "post", "period", "period_w2"]).agg(n=("m", "size"), first=("date", "min"), last=("date", "max"), ev=("event_date", lambda x: ",".join(sorted(set(x))))).to_string())
print("  INTC last row:", S[S.symbol == "INTC"].date.max(), "| pool names:", S[S.wave == 0].symbol.nunique(), "| GOOG in pool:", "GOOG" in set(S.symbol), "| wave-2 names in pool:", set(["AMD", "MU", "INTC"]) & set(S[S.wave == 0].symbol))
print("== 6 expiry calendar, treated names, 2026 (Alpaca by exact date)")
T = S[(S.treated == 1) & (S.date >= "2026-01-01")]; print(T.assign(after=T.post).groupby(["wave", "after", "weekday"]).expiry_day.agg(["mean", "sum", "size"]).round(3).to_string())
print("  Tue / Thu expiry days of treated names (holiday shifts):"); print(T[(T.expiry_day == 1) & T.weekday.isin([1, 3])].groupby("date").symbol.agg(lambda x: " ".join(sorted(x))).to_string())
print("  Fridays without an expiry flag:", sorted(set(T[(T.expiry_day == 0) & (T.weekday == 4)].date)))
print("  pool names with any Mon-Thu expiry day after 2026-02-02 (should be holiday shifts / month-end only):"); P = S[(S.wave == 0) & (S.date >= "2026-02-02") & (S.expiry_day == 1) & (S.weekday < 4)]; print(P.groupby("date").symbol.nunique().to_string())
cal = pd.read_csv(K.D + "/lists/cal.csv"); c26 = set(cal.date[cal.date.str[:4] == "2026"]); bd = set(pd.bdate_range("2026-01-01", "2026-12-30").strftime("%Y-%m-%d")); print("  2026 weekday closures in the calendar:", sorted(bd - c26))
print("  holiday_week dates 2026 (weeks):", sorted(set(pd.to_datetime(S[(S.holiday_week == 1) & (S.date >= "2026-01-01")].date).dt.strftime("%G-W%V"))))
E = p[p.block == "E"]; print("== 7 Block E flags"); print(E.groupby(["wave", "symbol", "post"]).agg(n=("m", "size"), first=("date", "min"), last=("date", "max"), tue_thu_exp=("expiry_day", lambda x: 0)).to_string())
e = E.drop_duplicates(["symbol", "date"]); e = e[e.weekday.isin([1, 3]) & (e.month_end == 0) & (e.holiday_week == 0)]; e["yq"] = e.date.str[:4]; print("  share of Tue / Thu flagged as expiry day, by symbol and year:"); print(e.groupby(["symbol", "yq"]).expiry_day.mean().unstack().round(2).to_string())
