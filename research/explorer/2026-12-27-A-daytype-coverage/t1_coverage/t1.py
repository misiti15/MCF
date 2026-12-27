"""A15 T1/B1, D1, D2 (coverage part), D3. Educational only - not financial advice.
Live trade counts + seat-days (A8 forecast.load) x SPY 09:50 tags (build/spy_tags.csv, never recomputed). No results by tag are computed here."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../2026-12-25-A-verdict-clock/t2_forecast"))
from forecast import load
END, PRE, BAR_A, BAR_B, FLAG = "2026-12-24", 33, .20, .50, .10
HALF = ["2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"]
FLIP = {"2024-09-20": 1, "2026-03-20": 1, "2026-12-18": 1, "2025-06-20": 2}  # item 20: new gap word
cal0 = pd.read_csv(f"{HERE}/../build/spy_tags.csv")
g = load(END)

def clocks(g):
    g = g.sort_values(["setup", "date"]); k = g.groupby("setup")
    ok = g[(k.seated.cumsum() >= 15) & (k.trades.cumsum() >= 30)]
    return ok.groupby("setup").date.min()
CLOCK = clocks(g); GONE = []

class Cal:
    def __init__(s, c):
        s.d = c.date.to_numpy(); s.ix = {d: i for i, d in enumerate(s.d)}; s.names, s.t = np.unique(c.tag, return_inverse=True)
        s.n = len(s.t); s.pre = int((s.d < "2024-11-01").sum()); s.w = np.bincount(s.t) / s.n; s.hot = np.eye(len(s.names), dtype=np.int16)[s.t]
    def cov(s, pos, need):  # pos: starts x traded days
        return np.round((s.hot[pos].sum(-2) >= need) @ s.w, 9)
    def starts(s, span):
        a = np.arange(s.n); return a[(a + span < s.pre) | ((a >= s.pre) & (a + span < s.n))]

def quiet_share(p): return cal0.tag.str.endswith('0950 flat').to_numpy()[p].mean()

def flag_p(null, x):
    return (null[None] < np.atleast_1d(x)[:, None]).mean(1) + .5 * (null[None] == np.atleast_1d(x)[:, None]).mean(1)

def score(cal, need, clock, upto=None, drop=(), keep=False, col="trades"):
    rows, nulls = [], {}
    for s, x in g[g.setup.isin(clock.index)].groupby("setup"):
        x = x[(x.date <= (upto or clock[s])) & ~x.date.isin(drop)]; tr = np.sort(x.date[x[col] > 0].map(cal.ix).to_numpy()); se = np.sort(x.date[x.seated > 0].map(cal.ix).to_numpy())
        if not len(tr): GONE.append(s); continue  # traded only on a dropped day
        off = tr - tr[0]; st = cal.starts(off[-1]); assert tr[0] in st
        N = cal.cov(st[:, None] + off, need); c = float(cal.cov(tr[None], need)[0]); p = float(flag_p(N, c)[0])
        rows.append(dict(setup=s, family=x.family.iloc[0], clock_day=clock[s], traded_days=len(tr), seated_days=len(se), trades=int(x.trades.sum()), span=int(off[-1]) + 1, coverage=c,
                         coverage_seated=float(cal.cov(se[None], need)[0]), null_median=float(np.median(N)), null_p=p, flagged=p < FLAG, testable=.5 * (N == 0).mean() < FLAG, n_starts=len(st),
                         tags_seen=int((cal.hot[tr].sum(0) >= need).sum()), key=",".join(map(str, tr))))
        if keep: nulls[s] = (tr, st, N)
    return pd.DataFrame(rows), nulls

def summ(d):
    u = d.drop_duplicates("key"); assert d.groupby("key").flagged.nunique().max() == 1
    f = {"all": d.flagged.mean(), "testable_only": d.flagged[d.testable].mean(), "distinct_date_sets": u.flagged.mean()}
    return dict(n=len(d), n_testable=int(d.testable.sum()), n_distinct=len(u), flagged_n={"all": int(d.flagged.sum()), "testable_only": int(d.flagged[d.testable].sum()), "distinct_date_sets": int(u.flagged.sum())},
                flagged_share=f, worst=max(f.values()), a_met=max(f.values()) <= BAR_A, median_coverage=d.coverage.median(), q25_q75=d.coverage.quantile([.25, .75]).tolist(), median_seated_coverage=d.coverage_seated.median(),
                median_of_own_null_medians=d.null_median.median(), share_cov_ge50=(d.coverage >= BAR_B).mean(), n_cov_ge50=int((d.coverage >= BAR_B).sum()), b_met=(d.coverage >= BAR_B).mean() >= .5,
                n_cov_zero=int((d.coverage == 0).sum()), median_traded_days=d.traded_days.median(), B1=bool(max(f.values()) <= BAR_A and (d.coverage >= BAR_B).mean() >= .5))

def panel(cal, nulls, need, live0):  # item 6: the whole Live window slides together
    st = np.arange(cal.pre, cal.n - 57 + 1); F = []; C = []
    for tr, _, N in nulls.values():
        c = cal.cov(st[:, None] + (tr - live0), need); u, i = np.unique(c, return_inverse=True); F.append((flag_p(N, u) < FLAG)[i]); C.append(c)
    sh = np.mean(F, 0); ge = (np.array(C) >= BAR_B).mean(0)
    return dict(starts=len(st), median_flagged=np.median(sh), mean_flagged=sh.mean(), share_of_starts_above_20pct=(sh > BAR_A).mean(), q90=np.quantile(sh, .9), max=sh.max(), observed_all194=sh[-1],
                share_of_starts_flagged_ge_observed=(sh >= sh[-1]).mean(), share_of_starts_half_reach_cov50=(ge >= .5).mean(), median_share_cov_ge50=np.median(ge), observed_share_cov_ge50=ge[-1], share_of_starts_with_fewer_broad_setups_than_ours=(ge < ge[-1]).mean())

base = Cal(cal0); live = g.date.unique(); L0 = base.ix[min(live)]
counts = dict(clock_setups=len(CLOCK), on_1030=int((CLOCK == "2026-10-30").sum()), clock_dates=CLOCK.nunique(), live_sessions=len(live), calendar=base.n, pre_lock=base.pre)
assert counts == dict(clock_setups=194, on_1030=43, clock_dates=38, live_sessions=57, calendar=490, pre_lock=PRE), counts
assert L0 == base.n - 57 and set(live) == set(base.d[L0:])
R = dict(label="Educational only - not financial advice", source="Live trade counts; SPY SIP bars for tags", counts=counts)
d2, n2 = score(base, 2, CLOCK, keep=True); d1, n1 = score(base, 1, CLOCK, keep=True)
R["B1_main_ge2"] = summ(d2); R["ge1_day_version"] = summ(d1)
R["panel_slide_added10"] = panel(base, n2, 2, L0)
cf = cal0.copy()
for d, k in FLIP.items():
    i = cf.date == d; assert i.sum() == 1; old = cf.loc[i, "tag"].iloc[0]; new = ("flat-open" if k == 1 else "gap-up") + " / " + old.split(" / ")[1]; assert new != old, d; cf.loc[i, "tag"] = new
hf = Cal(cal0[~cal0.date.isin(HALF)])
chk = {"without_half_days": score(hf, 2, CLOCK, drop=HALF)[0], "without_1030_cluster": d2[d2.clock_day != "2026-10-30"], "dividend_flips_added13": score(Cal(cf), 2, CLOCK)[0]}
R["checks"] = {k: summ(v) for k, v in chk.items()}
R["checks"]["without_half_days"]["left_out_no_traded_day"] = len(GONE)
# where the misses sit
R["flagged_by_clock_month"] = d2.groupby(d2.clock_day.str[:7]).flagged.agg(["sum", "size"]).to_dict("index")
R["by_traded_days"] = [dict(traded_days=k, n=len(v), median_cov=v.coverage.median(), n_ge50=int((v.coverage >= .5).sum()), flagged=int(v.flagged.sum())) for k, v in d2.groupby(pd.cut(d2.traded_days, [0, 5, 10, 15, 60], labels=["1-5", "6-10", "11-15", "16+"]), observed=True)]
# [added, config 15] same null on SEATED days: weeks alone, free of the setup's own trigger days
ds, _ = score(base, 2, CLOCK, col="seated"); R["seated_days_added15"] = summ(ds) | dict(flagged_by_month=ds.groupby(ds.clock_day.str[:7]).flagged.agg(["sum", "size"]).to_dict("index"))
gate = d2.setup.str.contains(r"SPY|QQQ|BRop|BRvw|gapdn|gapup|qqqdn|qqqup|spyup|spydn|breadth", case=False, regex=True)
R["market_condition_in_name"] = {str(k): dict(n=len(v), flagged=int(v.flagged.sum()), median_cov=v.coverage.median(), median_traded_over_seated=(v.traded_days / v.seated_days).median()) for k, v in d2.groupby(gate)}
R["flagged_both_traded_and_seated"] = int((d2.flagged & ds.flagged).sum())
R["early_move_days_seen"] = {k: dict(median_share_of_traded_days_quiet=float(v)) for k, v in pd.Series([quiet_share(n2[s][0]) for s in d2.setup], index=d2.index).groupby(d2.clock_day.str[:7]).median().items()}
# D1
lm = base.t[L0:]; quiet = cal0.tag.str.endswith("0950 flat").to_numpy()
def win(q):
    s = np.r_[np.arange(0, PRE - 15), np.arange(PRE, len(q) - 15)]; w = np.array([q[a:a + 16].all() for a in s]); runs = []
    for a, b in ((0, PRE), (PRE, len(q))):
        i = a
        while i < b:
            if q[i]:
                j = i
                while j < b and q[j]: j += 1
                runs.append((i, j - i)); i = j
            else: i += 1
    before = w[s + 15 < L0]
    return dict(windows=len(s), all_quiet=int(w.sum()), windows_before_live=len(before), all_quiet_before_live=int(before.sum()), runs_ge16=[dict(start=base.d[i], length=n) for i, n in runs if n >= 16], longest5=sorted([n for _, n in runs], reverse=True)[:5])
R["D1"] = dict(tag_mix=[dict(tag=n, live_days=int((lm == i).sum()), live_pct=(lm == i).mean() * 100, calendar_days=int((base.t == i).sum()), calendar_pct=base.w[i] * 100) for i, n in enumerate(base.names)],
    quiet_share_calendar=quiet.mean(), quiet_share_live=quiet[L0:].mean(), quiet_live_first16=int(quiet[L0:L0 + 16].sum()), quiet_live_after=float(quiet[L0 + 16:].mean()), run16=win(quiet),
    luck_16_in_a_row_if_independent=float(quiet[:L0].mean() ** 16), live_first16_max_abs_move=float(cal0.drift_pct[L0:L0 + 16].abs().max()),
    tags_live_ge2=int((np.bincount(lm, minlength=9) >= 2).sum()), coverage_of_whole_window_ge2=float(base.cov(np.arange(L0, base.n)[None], 2)[0]),
    coverage_of_first16=float(base.cov(np.arange(L0, L0 + 16)[None], 2)[0]), first16_mix={str(base.names[k]): int(v) for k, v in zip(*np.unique(base.t[L0:L0 + 16], return_counts=True))},
    run16_by_cut_description={str(c): int((cal0.drift_pct[L0:L0 + 16].abs() < c).sum()) for c in (.15, .18, .2)})
# D2 READY today
tot = g.groupby("setup").agg(d=("seated", "sum"), t=("trades", "sum")); on = g[(g.date == END) & (g.testing == 1)].setup
ready = [s for s in on if tot.d[s] >= 15 and tot.t[s] >= 30]; assert len(ready) == 68
now, _ = score(base, 2, CLOCK[ready], upto=END); r = d2[d2.setup.isin(ready)]
R["D2"] = dict(ready=68, thin_at_clock_n=int((r.coverage < .5).sum()), median_cov_at_clock=r.coverage.median(), flagged_at_clock=int(r.flagged.sum()), added_config14_through_1224=dict(thin_n=int((now.coverage < .5).sum()), median_cov=now.coverage.median(), median_traded_days=now.traded_days.median(), thin_setups=now.setup[now.coverage < .5].tolist()), thin_at_clock=sorted(r.setup[r.coverage < .5]))
# D3
m = d2.clock_day.str[:7]
R["D3"] = {k: dict(n=len(v), median_cov=v.coverage.median(), q25=v.coverage.quantile(.25), q75=v.coverage.quantile(.75), n_ge50=int((v.coverage >= .5).sum()), median_cov_1day=d1.coverage[v.index].median(), median_cov_seated=v.coverage_seated.median(), median_traded_days=v.traded_days.median(), median_tags_2days=v.tags_seen.median()) for k, v in d2.groupby(m)}
R["D3"]["2026-10 without 10-30"] = dict(n=int(((m == "2026-10") & (d2.clock_day != "2026-10-30")).sum()))
R["n_configs"] = "T1 planned 2 + added items 10, 13 (critic) + 14 (READY coverage through 12-24) + 15 (seated-day null), both added by this track = 6"
# independent slow re-count, 12 setups
for s in d2.setup[::17]:
    tr, st, N = n2[s]; T = cal0.tag.tolist(); fr = cal0.tag.value_counts() / 490; v = []
    for a in st:
        c = pd.Series([T[a + k] for k in tr - tr[0]]).value_counts(); v.append(round(sum(fr[t] for t, n in c.items() if n >= 2), 9))
    x = v[list(st).index(tr[0])]; p = (sum(y < x for y in v) + .5 * sum(y == x for y in v)) / len(v); q = d2[d2.setup == s].iloc[0]
    assert abs(p - q.null_p) < 1e-9 and abs(x - q.coverage) < 1e-9 and pd.Series(v).median() - q.null_median < 1e-9, s
o = d2.drop(columns="key").merge(d1[["setup", "coverage", "coverage_seated", "null_p", "flagged"]], on="setup", suffixes=("", "_1day")); o["ready_1224"] = o.setup.isin(ready)
o = o.merge(now[["setup", "coverage"]].rename(columns=dict(coverage="coverage_to_1224")), on="setup", how="left"); o.round(4).to_csv(f"{HERE}/coverage.csv", index=False)
rnd = lambda v: {k: rnd(x) for k, x in v.items()} if isinstance(v, dict) else [rnd(x) for x in v] if isinstance(v, (list, tuple)) else bool(v) if isinstance(v, np.bool_) else round(float(v), 4) if isinstance(v, (float, np.floating)) else int(v) if isinstance(v, np.integer) else v
json.dump(rnd(R), open(f"{HERE}/results.json", "w"), indent=1); print(json.dumps(rnd(R)))
