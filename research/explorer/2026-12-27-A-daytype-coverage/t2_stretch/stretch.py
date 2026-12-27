"""A15 T2: stretch share. Educational only - not financial advice. Research only, reads files, no network.
python stretch.py -> stretch.csv (one row per setup), results.json"""
import json, os, sys, zlib
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); X = os.path.join(H, "../..")
sys.path.insert(0, f"{X}/2026-12-25-A-verdict-clock/t2_forecast")
from forecast import load, DATA
SEED, DRAWS, W = 20261227, 1000, 5
HALF = ["2026-11-27", "2026-12-24"]
g = load("2026-12-24").sort_values(["setup", "date"])
tags = pd.read_csv(f"{H}/../build/spy_tags.csv"); S = [d for d in tags.date if "2026-10-06" <= d <= "2026-12-24"]
assert len(S) == 57 and set(g.date) <= set(S), (len(S), set(g.date) - set(S))
g["ds"], g["ts"] = g.groupby("setup").seated.cumsum(), g.groupby("setup").trades.cumsum()
clock = g[(g.ds >= 15) & (g.ts >= 30)].groupby("setup").date.min()
assert len(clock) == 194 and (clock == "2026-10-30").sum() == 43
rec = g[g.date <= g.setup.map(clock).fillna("")].copy()
now = set(g[(g.date == S[-1]) & (g.testing == 1)].setup); READY = sorted(now & set(clock.index)); assert len(READY) == 68, len(READY)
t = pd.read_csv(f"{DATA}/trades.csv.gz"); t = t[t.setup.isin(clock.index)]; t = t[t.date <= t.setup.map(clock)]
src_gap = int(rec.trades.sum()) - len(t); nan_r = int(t.r.isna().sum())
pos = t[t.r > 0].groupby(["setup", "date"]).r.sum()

def best(m):
    """m (..., sessions) -> largest W-session total and its first session index"""
    c = np.concatenate([np.zeros(m.shape[:-1] + (1,)), np.cumsum(m, -1)], -1); s = c[..., W:] - c[..., :-W]
    s = np.round(s, 9); return s.max(-1), s.argmax(-1)

def run(drop=()):
    """One session order per draw is shared by all setups, so each setup's own shuffle is uniform AND setups keep moving together."""
    ses = [d for d in S if d not in drop]; ix = {d: i for i, d in enumerate(ses)}; N = len(ses)
    key = np.random.default_rng(SEED).random((DRAWS, N)); rows, nul = [], []
    for s, q in rec[rec.date.isin(ses)].groupby("setup"):
        q = q[(q.seated == 1) | (q.trades > 0)]; at = q.date.map(ix).to_numpy(); n = q.trades.to_numpy(float); T = n.sum(); own = np.zeros(N); own[at] = n
        if T == 0: continue          # every trade of the record fell on a dropped half day (counted in results.json)
        b, a = best(own); sh = np.zeros((DRAWS, N)); sh[:, at] = n[np.argsort(key[:, at], 1)]
        z = best(sh)[0] / T; p95 = np.quantile(z, .95, method="inverted_cdf"); tr = at[n > 0]
        o = dict(setup=s, family=q.family.iloc[0], clock_day=clock[s], ready_1224=int(s in now), record_days=len(q), traded_days=len(tr), traded_span=int(tr[-1] - tr[0] + 1),
                 trades=int(T), stretch_share=b / T, run_start=ses[a], run_end=ses[a + W - 1], traded_days_in_run=int((own[a:a + W] > 0).sum()), top_day_share=n.max() / T, days_only_share=best((own > 0).astype(float))[0] / len(tr),
                 shuffle_mean=z.mean(), shuffle_p95=p95, p_shuffle_ge50=(z >= .5 - 1e-12).mean(), above_own_p95=int(b / T > p95 + 1e-12), luck_above_p95=(z > p95 + 1e-12).mean())
        r = np.zeros(N)
        if s in pos.index:
            u = pos[s]; u = u[u.index.isin(ses)]; r[u.index.map(ix)] = u.to_numpy()
        o["posR_share"] = best(r)[0] / r.sum() if r.sum() > 0 else np.nan
        rows.append(o); nul.append(np.r_[z >= .5 - 1e-12, z > p95 + 1e-12, z])
    return pd.DataFrame(rows), np.array(nul)          # setups x draws*2 (>=50%, above p95)

def summ(d, nul):
    m = d.index.to_numpy(); n = len(d); f = d.stretch_share >= .5 - 1e-12; a = d.above_own_p95 == 1; w = nul[m]; c50, c95 = w[:, :DRAWS].sum(0), w[:, DRAWS:2 * DRAWS].sum(0); mz = w[:, 2 * DRAWS:].mean(0)
    pr = d.posR_share.dropna()
    return dict(added_config_14_mean_share=dict(actual=d.stretch_share.mean(), shuffled=mz.mean(), shuffled_95range=np.quantile(mz, [.025, .975]).tolist(), p=float((1 + (mz >= d.stretch_share.mean() - 1e-12).sum()) / (1 + DRAWS))),
        n=n, ge50=int(f.sum()), ge50_pct=100 * f.mean(), B2_met=bool(f.mean() <= .10), median_share=d.stretch_share.median(), q10_q90=d.stretch_share.quantile([.1, .9]).tolist(),
        above_own_p95=int(a.sum()), above_own_p95_pct=100 * a.mean(), one_market_stretch_wording=bool(a.mean() > .10), luck_above_p95_pct=100 * d.luck_above_p95.mean(),
        ge50_and_above_p95=int((f & a).sum()), ge50_but_not_above_p95=int((f & ~a).sum()),
        shuffle_expected_ge50=float(c50.mean()), shuffle_ge50_95range=np.quantile(c50, [.025, .975]).tolist(), p_ge50_count=float((1 + (c50 >= f.sum()).sum()) / (1 + DRAWS)),
        shuffle_above_p95_95range=np.quantile(c95, [.025, .975]).tolist(), p_above_p95_count=float((1 + (c95 >= a.sum()).sum()) / (1 + DRAWS)),
        posR=dict(n=len(pr), left_out=n - len(pr), ge50=int((pr >= .5 - 1e-12).sum()), ge50_pct=100 * (pr >= .5 - 1e-12).mean(), median=pr.median()))

d, nul = run(); h, hn = run(HALF); ge = d.stretch_share >= .5 - 1e-12
o = dict(label="Live (paper) trade counts; Educational only - not financial advice", seed=SEED, draws=DRAWS, trades_table_minus_trades_file=src_gap, trades_with_no_r=nan_r,
    main=summ(d, nul), setups_with_no_trades_left_without_half_days=sorted(set(d.setup) - set(h.setup)), checks=dict(without_half_days=summ(h, hn), without_1030_cluster=summ(d[d.clock_day != "2026-10-30"], nul)), ready=summ(d[d.ready_1224 == 1], nul),
    forced=dict(span_le10=int((d.traded_span <= 10).sum()), ge50_with_span_le10=int((ge & (d.traded_span <= 10)).sum())))
b = pd.cut(d.traded_days, [0, 5, 10, 14, 99], labels=["1-5", "6-10", "11-14", "15+"])
o["by_traded_days"] = {k: dict(n=len(x), ge50=int((x.stretch_share >= .5 - 1e-12).sum()), above_own_p95=int(x.above_own_p95.sum()), shuffle_expected_ge50=x.p_shuffle_ge50.sum(), median_share=x.stretch_share.median()) for k, x in d.groupby(b, observed=False)}
o["by_clock_month"] = {k: dict(n=len(x), ge50=int((x.stretch_share >= .5 - 1e-12).sum()), above_own_p95=int(x.above_own_p95.sum()), median_share=x.stretch_share.median()) for k, x in d.groupby(d.clock_day.str[:7])}
wk = lambda x: (pd.to_datetime(x) - pd.to_timedelta(pd.to_datetime(x).dt.dayofweek, "D")).dt.strftime("%Y-%m-%d")
rec["wk"] = wk(rec.date); k = rec[(rec.seated == 1) | (rec.trades > 0)]; fs = set(d.setup[ge]); as_ = set(d.setup[d.above_own_p95 == 1])
T = k.groupby("setup").trades.sum(); sw = k.groupby(["setup", "wk"]).trades.sum(); top = sw.reset_index().sort_values(["trades", "wk"], ascending=[False, True]).drop_duplicates("setup").set_index("setup").wk
o["by_week"] = {w: dict(sessions=sum(1 for q in set(k.date[k.wk == w])), setup_days=len(x), trades_all_clock_records=int(x.trades.sum()), trades_per_setup_day=x.trades.mean(), setups_whose_busiest_week=int((top == w).sum()),
    busiest_week_of_ge50=int((top[top.index.isin(fs)] == w).sum()), busiest_week_of_above_p95=int((top[top.index.isin(as_)] == w).sum()), trades_from_ge50=int(x.trades[x.setup.isin(fs)].sum())) for w, x in k.groupby("wk")}
o["run_start_counts_ge50"] = d.run_start[ge].value_counts().sort_index().to_dict(); o["run_start_counts_above_p95"] = d.run_start[d.above_own_p95 == 1].value_counts().sort_index().to_dict()
o["family_counts"] = {n: d.family[m].value_counts().head(8).to_dict() for n, m in (("all", ge | True), ("ge50", ge), ("above_p95", d.above_own_p95 == 1))}
o["ready_ge50_names"] = d[ge & (d.ready_1224 == 1)].sort_values("stretch_share", ascending=False)[["setup", "stretch_share", "traded_days", "run_start", "run_end", "above_own_p95"]].round(3).to_dict("records")
o["added_15_run_contains_clock_day"] = {n: [int(((x.run_start <= x.clock_day) & (x.clock_day <= x.run_end)).sum()), len(x)] for n, x in (("ge50", d[ge]), ("not_ge50", d[~ge]))}
gate = rec.groupby("setup").apply(lambda q: q.ds.iloc[-2] < 15 if len(q) > 1 else True, include_groups=False); gb = d.setup.map(gate)   # True = the 15th day finished the clock, False = days were there, trades came last
o["added_15_clock_finished_by"] = {n: dict(n=int(m.sum()), ge50=int((ge & m).sum())) for n, m in (("the_15th_day", gb), ("the_30th_trade", ~gb))}
wd = k[k.wk.isin(["2026-10-12", "2026-11-23"])].groupby(["wk", "setup"]).trades.sum(); o["heavy_weeks_top5_share"] = {w: x.nlargest(5).sum() / x.sum() for w, x in wd.groupby("wk")}
top1 = d.traded_days == 1; o["one_day_records"] = d.setup[top1].tolist(); o["top_day_ge50"] = int((d.top_day_share >= .5).sum())
e = d.days_only_share >= .5 - 1e-12
o["added_16_same_days_equal_trades"] = dict(ge50=int(e.sum()), ge50_in_both=int((e & ge).sum()), only_because_of_uneven_days=int((ge & ~e).sum()), median_share=d.days_only_share.median())
o["exactly_50pct"] = int((abs(d.stretch_share - .5) < 1e-9).sum())
json.dump(o, open(f"{H}/results.json", "w"), indent=1, default=lambda v: v.item()); d.sort_values("stretch_share", ascending=False).round(4).to_csv(f"{H}/stretch.csv", index=False)
print(json.dumps(o, indent=1, default=lambda v: v.item()))
