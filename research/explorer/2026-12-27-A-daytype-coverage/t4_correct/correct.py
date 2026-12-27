"""A15 T4/B4 + D4. Educational only - not financial advice. Live (paper, LR8 costs in). python correct.py -> results.json"""
import json, os, sys
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); X = f"{H}/../.."
sys.path.insert(0, f"{X}/2026-12-25-A-verdict-clock/t2_forecast"); import forecast
SEED, DRAWS = 20261227, 10000

g = forecast.load("2026-12-24").sort_values(["setup", "date"])
cal = pd.read_csv(f"{H}/../build/spy_tags.csv"); assert not cal.date.between("2024-11-01", "2025-02-28").any()
cal["move"] = cal.tag.str.split(" / ").str[1]; HALF = set(cal.date[cal.session_bars < 390])
g["cd"] = g.groupby("setup").seated.cumsum(); g["ct"] = g.groupby("setup").trades.cumsum()
clock = g[(g.cd >= 15) & (g.ct >= 30)].groupby("setup").date.first(); fam = g.groupby("setup").family.first()
sess = sorted(g.date.unique()); assert set(sess) <= set(cal.date)

t = pd.read_csv(f"{X}/2026-12-24-A-seat-use/data/trades.csv.gz", usecols=["account", "setup", "side", "date", "symbol", "entry_time", "r"])
n0 = len(t); assert t.r.notna().all()
t["ts"] = pd.to_datetime(t.entry_time).astype("datetime64[s]").astype("int64"); t = t.sort_values(["ts", "account"], kind="stable").reset_index(drop=True)
keep = np.ones(n0, bool); acc, ts = t.account.to_numpy(), t.ts.to_numpy()
for ix in t.groupby(["setup", "date", "symbol", "side"]).indices.values():
    kept = []
    for i in np.sort(ix):
        if any(acc[j] != acc[i] and ts[i] - ts[j] <= 120 for j in kept): keep[i] = False
        else: kept.append(i)
day = t[keep].groupby(["setup", "date"]).r.mean().unstack().reindex(columns=sess)          # daily mean R, doubles removed
cnt = g.pivot(index="setup", columns="date", values="trades").reindex(columns=sess).fillna(0)
mism = int(((day.reindex(cnt.index).notna()) != (cnt > 0)).sum().sum())

def table(tagcol="tag", nohalf=False, no1030=False):
    c = cal[~cal.date.isin(HALF)] if nohalf else cal
    tag = c.set_index("date")[tagcol]; S = np.array([s for s in sess if s in tag.index]); rows, Y = [], []
    for s, d0 in clock.items():
        if no1030 and d0 == "2026-10-30": continue
        lt = cnt.loc[s, S[S > d0]]
        if (lt > 0).sum() < 5 or lt.sum() < 15: continue
        rec = day.loc[s, S[S <= d0]].dropna(); lab = tag[rec.index]; m = rec.mean()
        w = tag[tag.index <= d0].value_counts(normalize=True)
        a = rec.groupby(lab.to_numpy()).agg(["mean", "size"])
        b = m + sum(w.get(k, 0) * n / (n + 5) * (mu - m) for k, mu, n in a.itertuples())
        full = c.tag.value_counts(normalize=True); vis = c.set_index("date").tag[rec.index].value_counts()
        rows.append(dict(setup=s, family=fam[s], clock=d0, days=len(rec), a=m, b=b, y=day.loc[s, S[S > d0]].mean(),
                         coverage=round(float(full.reindex(vis.index[vis >= 2]).fillna(0).sum()), 9), later_days=int((lt > 0).sum())))
        Y.append(day.loc[s, S].where(S > d0).to_numpy())
    return pd.DataFrame(rows), np.array(Y, float)

def upper(d, Y, p, q):
    """97.5 pct of MSE(p)-MSE(q), four bootstraps with fixed predictions."""
    r = np.random.default_rng(SEED); p, q, y = d[p].to_numpy(), d[q].to_numpy(), d.y.to_numpy(); x = (p - y) ** 2 - (q - y) ** 2; n = len(d)
    use = ~np.isnan(Y).all(0); M = (~np.isnan(Y[:, use])).astype(float); V = np.nan_to_num(Y[:, use]); L = use.sum()
    W = r.multinomial(L, np.ones(L) / L, DRAWS); den = W @ M.T
    with np.errstate(invalid="ignore"): yy = (W @ V.T) / den
    o = {"sessions": np.nanmean((p - yy) ** 2 - (q - yy) ** 2, axis=1), "setups": r.multinomial(n, np.ones(n) / n, DRAWS) @ x / n}
    for nm, col in (("clock_dates", "clock"), ("families", "family")):
        k = d[col].astype("category").cat.codes.to_numpy(); C = k.max() + 1
        w = r.multinomial(C, np.ones(C) / C, DRAWS)[:, k]; o[nm] = (w @ x) / w.sum(1)
    ci = {k: np.quantile(v, [.025, .975]).tolist() for k, v in o.items()}
    return dict(diff=x.mean(), ci95=ci, n_later_sessions=int(L), n_families=int(d.family.nunique()), n_clock_dates=int(d.clock.nunique()),
                upper95_worst=max(v[1] for v in ci.values()), worst=max(ci, key=lambda k: ci[k][1]))

def score(d, Y):
    e = lambda c: float(((d[c] - d.y) ** 2).mean()); u = upper(d, Y, "b", "a"); s = d.b - d.a
    return dict(n=len(d), mse_raw=e("a"), mse_reweighted=e("b"), **u, setups_where_reweighted_is_closer=int(((d.b - d.y).abs() < (d.a - d.y).abs()).sum()),
                mean_raw=d.a.mean(), mean_reweighted=d.b.mean(), mean_later=d.y.mean(), mean_abs_correction=s.abs().mean(), median_abs_correction=s.abs().median(),
                max_abs_correction=s.abs().max(), mean_signed_correction=s.mean(), median_abs_error_raw=(d.a - d.y).abs().median(),
                corr_raw_later=d.a.corr(d.y), corr_reweighted_later=d.b.corr(d.y), bar_shape_met=bool(e("b") < e("a") and u["upper95_worst"] < 0))

def split(d, col):
    d = d.assign(ch=d.y - d.a, lo=d[col] < d[col].median()); o = {"median": float(d[col].median())}
    for k, x in d.groupby("lo"):
        o["below" if k else "at_or_above"] = dict(n=len(x), clock_dates=int(x.clock.nunique()), median_days=float(x.days.median()), median_coverage=x.coverage.median(), mean_abs_change=x.ch.abs().mean(),
                                                  median_abs_change=x.ch.abs().median(), mean_signed_change=x.ch.mean(), mse_raw=(x.ch ** 2).mean())
    r = np.random.default_rng(SEED); k = d.clock.astype("category").cat.codes.to_numpy(); C = k.max() + 1; w = r.multinomial(C, np.ones(C) / C, DRAWS)[:, k]
    a, lo = d.ch.abs().to_numpy(), d.lo.to_numpy()
    with np.errstate(invalid="ignore"): z = (w[:, lo] @ a[lo]) / w[:, lo].sum(1) - (w[:, ~lo] @ a[~lo]) / w[:, ~lo].sum(1)
    o["below_minus_above_mean_abs"] = a[lo].mean() - a[~lo].mean(); o["ci95_clock_dates"] = np.nanquantile(z, [.025, .975]).tolist(); return o

d, Y = table(); assert len(clock) == 194 and (clock == "2026-10-30").sum() == 43 and len(d) == 144, (len(clock), len(d))
R = dict(label="Educational only - not financial advice. Live (paper, LR8 costs in), survivors only", trades=n0, doubles_removed=int((~keep).sum()), day_mismatch=mism)
R["main_9tags"] = score(d, Y)
R["early_move_only"] = score(*table("move"))
for nm, kw in (("without_half_days", dict(nohalf=True)), ("without_1030_cluster", dict(no1030=True))):
    dd, yy = table(**kw); R[nm] = score(dd, yy) | dict(D4=split(dd, "coverage"))
z = d.assign(zero=0.0); R["added_zero_forecast"] = dict(mse=float((d.y ** 2).mean()), zero_minus_raw=upper(z, Y, "zero", "a"))
R["D4_coverage"] = split(d, "coverage"); R["D4_days"] = split(d, "days"); R["corr_coverage_days_spearman"] = d.coverage.corr(d.days, method="spearman")
R["B4_met"] = all(R[k]["bar_shape_met"] for k in ("main_9tags", "without_half_days", "without_1030_cluster")); R["configs"] = dict(planned=2, added=1)
f = lambda v: round(v, 5) if isinstance(v, float) else {k: f(x) for k, x in v.items()} if isinstance(v, dict) else [f(x) for x in v] if isinstance(v, list) else v.item() if hasattr(v, "item") else v
json.dump(f(f(R)), open(f"{H}/results.json", "w"), indent=1); print(json.dumps(f(f(R)), indent=1))
