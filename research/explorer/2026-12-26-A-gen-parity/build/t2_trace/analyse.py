"""Validate the tracer, trace the MISSED days hit by hit, arena-wide share of trigger moments never evaluated. Educational only - not financial advice."""
from tracer import *; import re; sys.path.insert(0, str(S)); from pop import d as POP
out = {}; X = pd.concat([pd.read_parquet(f) for f in sorted(T.glob("traced_*.parquet"))], ignore_index=True); X["thin"] = ~X.own_last_minute
J = pd.read_csv(SIG, keep_default_na=False); J = J[J.date >= "2026-12-02"]; J["sec"] = [sec(x[11:19]) for x in J.ts]; lab = POP[POP.type == "lab"][K]; L = J.merge(lab, on=K)
rows = {k: sorted(zip(g.sec, g.reason)) for k, g in L.groupby(K + ["symbol"])}
key = list(map(tuple, X[K + ["symbol"]].to_numpy())); X["key"] = key
# V1: every journaled lab row -> the recomputed emitted hit whose bucket closed last before it
em = X[X.emit].sort_values("cm"); byk = {k: g for k, g in em.groupby("key")}; v = []
for r in L.itertuples():
    k = (r.date, r.account, r.setup, r.symbol); g = byk.get(k); g = None if g is None else g[(g.cm * 60 <= r.sec + 60) & (g.cm * 60 > r.sec - 1800)]
    if g is None or not len(g): v.append((r.date, r.account, "no recomputed hit", np.nan, False)); continue
    m = g[(g.poll - r.sec).abs() <= 1]
    if len(m): v.append((r.date, r.account, "same poll second", 0, bool(m.iloc[-1].thin))); continue
    h = g.iloc[-1]; v.append((r.date, r.account, ("evaluated, other poll" if h.ok else "tracer said impossible: " + h.cause), h.poll - r.sec if h.ok else np.nan, bool(h.thin)))
V = pd.DataFrame(v, columns=["date", "account", "res", "dt", "thin"]); n = len(V); hit = V[V.res != "no recomputed hit"]
out["validate_journaled_rows"] = dict(rows=n, counts=V.res.value_counts().to_dict(), with_a_recomputed_hit=len(hit), impossible=int(hit.res.str.startswith("tracer said").sum()), impossible_by_account=hit[hit.res.str.startswith("tracer said")].groupby("account").size().to_dict(), thin_rows=int(hit.thin.sum()), thin_impossible=int((hit.thin & hit.res.str.startswith("tracer said")).sum()))
V[V.res.str.startswith("tracer") | V.res.str.startswith("evaluated,")].to_csv(T / "v1_odd.csv")
# V2: hit level: evaluated -> row within the poll's minute(s)?
first_etb = {k: min((s for s, w in v if w == "not shortable/ETB"), default=None) for k, v in rows.items()}
def jr(r):
    v = rows.get(r.key)
    if v is None: return "no row for the name that day"
    if r.ok and any(abs(s - r.poll) <= 1 for s, _ in v): return "row at that poll"
    if any(r.cm * 60 - 1 <= s < r.cm * 60 + 300 for s, _ in v): return "row within 5 minutes of the close"
    e = first_etb.get(r.key)
    if e is not None and e < r.cm * 60: return "quiet by rule: not-shortable already journaled today"
    return "rows at other times only"
E = X[X.emit].copy(); E["row"] = [jr(r) for r in E.itertuples()]; out["hit_level"] = {str(k): v.to_dict() for k, v in pd.crosstab(E.cause, E.row).iterrows()}
E["journaled"] = E.row.str.startswith("row "); Q = E.row.str.startswith("quiet")
ev = E[E.ok & ~Q]; ne = E[~E.ok]; ff = lambda x: [int(x.journaled.sum()), len(x), round(float(x.journaled.mean()), 5)]
out["evaluated_hits_journaled"] = dict(all=ff(ev), thin=ff(ev[ev.thin]), not_thin=ff(ev[~ev.thin])); out["not_evaluated_hits_journaled"] = ff(ne)
bad = ev[~ev.journaled]; bad.drop(columns="key").to_csv(HERE / "evaluated_not_journaled.csv", index=False); out["evaluated_not_journaled"] = len(bad); out["evaluated_not_journaled_names"] = int(bad.key.nunique())
# reverse check at name level
nm = E.groupby("key").agg(j=("journaled", "any"), ok=("ok", "any"), nosig=("nosig", "first")); a = nm[~nm.nosig]; hasrow = a.index.map(lambda k: k in rows); u = a[~hasrow]; fc = E[E.key.isin(u.index)].groupby("key").apply(lambda g: "evaluated, no row" if g.ok.any() else g.sort_values("cm").cause.iloc[0]); out["active_days_names_without_row"] = dict(names_with_emit=len(a), without_row=len(u), cause=fc.value_counts().to_dict())
fc[fc == "evaluated, no row"].reset_index().to_csv(T / "eval_norow_names.csv")
# MISSED days: every mask-true bar needs a cause
C = pd.read_parquet(S / "classes.parquet"); C = C[C.cls.str[0] == "1"]; M = X.merge(C[K + ["refire", "geom", "module"]], on=K).sort_values(["date", "account", "setup", "cm"])
def cz(r):
    if not r.ok: return r.cause
    if not r.emit: return ("M4 quiet by rule: refire chain is rebuilt from the bars, this bar sits in the cooldown of the lost hit (setups.py refire_select)" if r.refire else "M4 quiet by rule: refire off, only the day's first hit is returned (setups.py:589) and it is no longer the latest bar (runner.py:1404-1405)") if r.geom_ok else "M4 stop price unusable (setups.py _signal)"
    return "M5 unexplained"
M["why"] = [cz(r) for r in M.itertuples()]
q = {}
def quotes(a, d):
    if (a, d) not in q: q[(a, d)] = [json.loads(l) for f in glob.glob(str(T / f"quotes/{a}/quotes/{d}/*.gz")) for l in gzip.open(f, "rt") if l.strip()]
    return q[(a, d)]
M["quote_rows_setup_name"] = [sum(z["sym"] == r.symbol and z["strat"] == r.setup for z in quotes(r.account, r.date)) for r in M.itertuples()]; M["quote_rows_setup"] = [sum(z["strat"] == r.setup for z in quotes(r.account, r.date)) for r in M.itertuples()]
P = {d: pd.read_parquet(S / f"pri/{d}.parquet", columns=["adv"]).adv for d in M.date.unique()}; M["adv_musd"] = [round(float(P[r.date].get(r.symbol, np.nan)) / 1e6, 1) for r in M.itertuples()]
M["bar_close"] = [fmt(c) for c in M.cm]; M["deciding_minute"] = [fmt(int(x)) if x == x else "" for x in M.D]
cols = K + ["symbol", "adv_musd", "bar_close", "emit", "own_last_minute", "poll_on_4th", "deciding_minute", "poll_on_D", "prev_poll", "next_poll", "why", "quote_rows_setup_name", "quote_rows_setup"]; M[cols].to_csv(HERE / "missed_lab_hits.csv", index=False)
dd = M.groupby(K).agg(symbol=("symbol", "first"), hits=("cm", "size"), first_hit=("bar_close", "first"), cause=("why", "first"), m5=("why", lambda x: x.str.startswith("M5").any()), others=("why", lambda x: "; ".join(sorted({y[:2] for y in x.iloc[1:]})))).reset_index(); dd["code"] = np.where(dd.m5, "M5", dd.cause.str[:3].str.strip()); dd.to_csv(HERE / "missed_lab_days.csv", index=False); out["missed_lab_days"] = dd.code.value_counts().to_dict()
# amendment 15, all 153 account-days: quote log rows without a journal row
jk = set(zip(J.account, J.date, J.symbol, J.setup, J.sec)); jm = {}; tot = lost = 0; lostr = []
for a in sorted(POP.account.unique()):
    for d in sorted(POP.date.unique()):
        for z in quotes(a, d):
            s = sec(z["t"][11:19]); tot += 1
            if (a, d, z["sym"], z["strat"], s) not in jk: lost += 1; lostr.append((a, d, z["t"], z["sym"], z["strat"], z["status"], z["why"]))
out["quote_log"] = dict(rows=tot, without_journal_row=lost, journal_rows=len(J)); pd.DataFrame(lostr, columns=["account", "date", "t", "symbol", "setup", "status", "why"]).to_csv(T / "quotes_no_journal.csv", index=False)
# arena-wide share never evaluated
def share(Z):
    g = Z.groupby("account"); r = pd.DataFrame(dict(moments=g.size(), never_evaluated=g.ok.apply(lambda x: int((~x).sum())), before_first_poll=g.cause.apply(lambda x: int(x.str.startswith("M2a").sum())), thin_name=g.cause.apply(lambda x: int(x.str.startswith("M2b").sum())), no_poll_on_last_minute=g.cause.apply(lambda x: int(x.str.startswith("M2c").sum())), bar_late_or_absent=g.cause.apply(lambda x: int(x.str.startswith("M1").sum())), stale=g.cause.apply(lambda x: int(x.str.startswith("M4").sum())))); r.loc["ALL"] = r.sum(); r["pct"] = (100 * r.never_evaluated / r.moments).round(2); return r
def ci(Z, n=10000):
    g = Z.assign(y=~Z.ok).groupby("date").y.agg(["sum", "size"]).to_numpy(float); i = np.random.default_rng(1).integers(0, len(g), (n, len(g))); s = g[i].sum(1); return [round(float(x), 2) for x in np.percentile(100 * s[:, 0] / s[:, 1], [2.5, 97.5])]
sh = share(E); sh.to_csv(HERE / "never_evaluated_by_account.csv"); out["never_evaluated_emitted"] = sh.reset_index().to_dict("records"); out["never_evaluated_ci"] = ci(E); out["never_evaluated_without_1203_1217_1218"] = share(E[~E.date.isin(["2026-12-03", "2026-12-17", "2026-12-18"])]).loc["ALL"].to_dict()
for lbl, Z in (("all_mask_true_bars", X), ("distinct_account_name_bars", E.drop_duplicates(["date", "account", "symbol", "cm"])), ("silent_days", E[E.nosig]), ("active_days", E[~E.nosig]), ("to_1222", E[E.date <= "2026-12-22"]), ("without_1224", E[E.date != "2026-12-24"])): out["never_evaluated_" + lbl] = {k: float(v) for k, v in share(Z).loc["ALL"].items()}
out["never_evaluated_by_day"] = {d: [int((~g.ok).sum()), len(g), round(100 * float((~g.ok).mean()), 1)] for d, g in E.groupby("date")}
t_ = E[E.thin & ~E.cause.str.startswith("M2a")]; out["thin_moments"] = dict(n=len(t_), share_of_all=round(len(t_) / len(E), 4), lost=int((~t_.ok).sum()), lost_pct=round(100 * float((~t_.ok).mean()), 1), by_account={a: [int((~g.ok).sum()), len(g), round(100 * float((~g.ok).mean()), 1)] for a, g in t_.groupby("account")}, by_gap={str(k): [int((~g.ok).sum()), len(g)] for k, g in t_.groupby((t_.D - t_.cm + 1).clip(upper=6))})
nt = E[~E.thin & ~E.cause.str.startswith("M2a")]; out["not_thin_moments"] = [int((~nt.ok).sum()), len(nt), round(100 * float((~nt.ok).mean()), 2)]
adv = pd.concat([pd.read_parquet(S / f"pri/{d}.parquet", columns=["adv"]).adv.rename("adv").rename_axis("symbol").reset_index().assign(date=d) for d in sorted(E.date.unique())]); adv["symbol"] = adv.symbol.astype(object); Z = E.merge(adv, on=["date", "symbol"], how="left"); Z["b"] = pd.cut(Z.adv / 1e6, [0, 5, 20, 50, 200, 1e9], labels=["<5M", "5-20M", "20-50M", "50-200M", ">200M"]).astype(str); out["by_adv"] = {b: [int((~g.ok).sum()), len(g), round(100 * float((~g.ok).mean()), 1)] for b, g in Z.groupby("b")}
# polls: which minute of the 5-minute clock is skipped; steps
sk = {}; acc = []
for a in sorted(POP.account.unique()):
    s = np.zeros((5, 2), int); st = []; first = []
    for d in sorted(POP.date.unique()):
        p = polls(a, d); lm = {x[1] for x in p}; hi = min(max(lm), 899); lo = max(590, min(lm)); first.append((d, clk(p[0][0]), fmt(p[0][1]))); st.append(sum(x[4] for x in p))
        for m in range(lo, hi + 1): s[m % 5] += (m not in lm, 1)
    sk[a] = {f":x{i}": round(100 * s[i][0] / s[i][1], 1) for i in range(5)}; acc.append(dict(account=a, stale_polls=sum(st), late_first_polls={d: t for d, t, l in first if hm(l) > 589}))
out["minute_skipped_pct"] = sk; out["account_checks"] = acc
# amendment 14: silent stretch? evaluated emitted hits without any row, longest run per account-day
g = ev.groupby(["account", "date"]).journaled.mean(); out["lowest_account_days_evaluated_journaled"] = {str(k): round(float(v), 4) for k, v in g.nsmallest(5).items()}
# measured input error: Live's own last price vs the recorded close of the same minute
R = L[L.reason.ne("")].copy(); px = []
for d, g in R.groupby("date"):
    m1 = minutes(d)
    for r in g.itertuples():
        w = m1.get(r.symbol); h = byk.get((r.date, r.account, r.setup, r.symbol)); h = None if h is None else h[(h.poll - r.sec).abs() <= 1]
        if w is None or h is None or not len(h): continue
        i = np.searchsorted(w[0], h.iloc[-1].D); px.append((float(r.ref_price) / w[1][i] - 1) * 1e4)
px = np.abs(np.array(px)); out["price_error_bps"] = dict(n=len(px), exact_share=round(float((px < 0.5).mean()), 4), p95=round(float(np.percentile(px, 95)), 3), p99=round(float(np.percentile(px, 99)), 3), max=round(float(px.max()), 1))
json.dump(out, open(T / "analysis.json", "w"), indent=1, default=str); print(json.dumps(out, indent=1, default=str)); print(dd.to_string()); print(M[cols].to_string())
