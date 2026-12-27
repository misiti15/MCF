"""A15 T3 / B3: share of between-session variance explained by the kind of day. Run after power.py. Educational only - not financial advice."""
import json, os
import numpy as np, pandas as pd
from panel import *
pw = json.load(open(f"{HERE}/power.json")); T, dd = trades(); day = daily(T); B = 10000
base, div = tags(), tags(True); part = lambda i: base.str.split(" / ").str[i]
g = load("2026-12-24").sort_values("date"); g["cd"] = g.groupby("setup").seated.cumsum(); g["ct"] = g.groupby("setup").trades.cumsum()
ck = g[(g.cd >= 15) & (g.ct >= 30)].groupby("setup").date.min(); assert len(ck) == 194 and (ck == "2026-10-30").sum() == 43
def test(tg, **k):
    rng = np.random.default_rng(SEED); ses, Y, info, _ = panel(day, **k); c = pd.factorize(tg[ses])[0]
    Po, Ps, Pc = nulls(c, B, rng); o = S(Po, Y)[0, 0]; s, r = S(Ps, Y)[0], S(Pc, Y)[0]; m = s.mean()
    p1, p2 = (1 + (s >= o - 1e-6).sum()) / (1 + B), (1 + (r >= o - 1e-6).sum()) / (1 + len(r))
    adj = lambda y: (lambda a, b: float((a - b) / (1 - b)))(S(Po, y[None])[0, 0], S(Ps, y[None])[0].mean())
    C = Y - Y.mean(1, keepdims=True)
    return dict(kinds=int(c.max() + 1), kinds_seen_once=int((np.bincount(c) == 1).sum()), S=float(o), S_expected_by_luck=float(m), adjusted_share=float((o - m) / (1 - m)),
                p_shuffle=float(p1), p_shift=float(p2), p_larger=float(max(p1, p2)), adjusted_long=adj(Y[0]), adjusted_short=adj(Y[1]),
                side_share_of_total_variance_long=float((C[0] ** 2).sum() / (C ** 2).sum()), long_short_correlation=float(np.corrcoef(Y)[0, 1]),
                session_sd_R=dict(long=float(Y[0].std(ddof=1)), short=float(Y[1].std(ddof=1))), **info)
R = {"1 nine tags (decides B3)": test(base), "2 gap only": test(part(0)), "3 early move only": test(part(1)),
     "4 [added] own mean split at 12-02": test(base, split="2026-12-02"), "5b [added, config 14] series with 20+ traded days": test(base, min_days=20),
     "check: dividend-adjusted tags [added, config 13]": test(div), "check: without half days": test(base, drop_dates=("2026-11-27", "2026-12-24")),
     "check: without the 10-30 clock cluster": test(base, drop_setups=set(ck.index[ck == "2026-10-30"]))}
n30 = day.groupby(["setup", "side"]).size(); n30 = n30[n30 >= 30].groupby("side").size()
cannot = {"5 [added] series with 30+ traded days": f"cannot run: {n30[1]} long and {n30[-1]} short series, so no session has 10 on both sides (amendment 11); 5b used instead, picked on counts before any result"}
main = R["1 nine tags (decides B3)"]; chk = {k: v["p_larger"] < .05 for k, v in R.items() if k.startswith("check")}
met = main["p_larger"] < .05 and all(chk.values())
out = dict(label="Live (paper), LR8 costs in, 2026-10-06..12-24", configs_here=dict(planned=3, added=2, further_added_14=1, shared_added_13=1, prereg_sensitivities_not_counted=2), doubles=dd,
           B3_met=bool(met), nine_tag_alone=bool(main["p_larger"] < .05), checks_met=chk, power=dict(one_side=pw["one_side"]["true_share_seen_80pct"],
           independent_sides=pw["two_independent_sides"]["true_share_seen_80pct"], own_mean=pw["own_mean_removal_keeps_share_of_tag_variance"]), tests=R, cannot_run=cannot)
json.dump(out, open(f"{HERE}/results.json", "w"), indent=1)
print(pd.DataFrame(R).T.drop(columns=["session_sd_R", "median_series_per_session"]).T.to_string()); print(main["session_sd_R"], met, chk)
