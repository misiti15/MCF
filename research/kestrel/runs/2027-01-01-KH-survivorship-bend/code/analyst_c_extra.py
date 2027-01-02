"""KH-20 analyst C: small additions to D1 / D3 / D5 (same looks, no new configuration): entity-level robustness
of the pooled dropped-vs-kept rates, ATR% of the dropped names against the universe, and the one session behind L6.
Educational only - not financial advice."""
import json, os
import numpy as np, pandas as pd
S = "/home/user/kh20-scratch/build"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "analyst_c")
R = {}
U = pd.read_parquet(f"{S}/universe_live.parquet", columns=["session", "symbol", "entity", "in_slist", "atr_pct", "adv20", "prev_close", "gap", "or20", "y_t", "rep5_t",
                                                           "top50_score_t", "top50_gap_t", "top50_or_t", "atr_pct_pr_t", "ladv_pr_t", "or20_pr_t", "gap_pr_t", "mv_up", "mv_dn", "rank_up_t", "rank_dn_t"])
d = U[~U.in_slist]
R["live_dropped_vs_universe"] = {"dropped_median_atr_pct": float(100 * d.atr_pct.median()), "universe_median_atr_pct": float(100 * U.atr_pct.median()),
                                 "dropped_mean_atr_percentile": float(d.atr_pct_pr_t.mean()), "dropped_mean_adv_percentile": float(d.ladv_pr_t.mean()),
                                 "dropped_median_adv_musd": float(d.adv20.median() / 1e6), "universe_median_adv_musd": float(U.adv20.median() / 1e6),
                                 "dropped_mean_or20_percentile": float(d.or20_pr_t.mean()), "dropped_mean_gap_percentile": float(d.gap_pr_t.mean())}
ev = d[d.y_t.astype(bool) | d.top50_score_t.astype(bool) | d.top50_gap_t.astype(bool) | d.top50_or_t.astype(bool)]
R["live_dropped_events"] = ev[["session", "symbol", "y_t", "rep5_t", "top50_score_t", "top50_gap_t", "top50_or_t", "gap", "or20", "mv_up", "mv_dn", "rank_up_t", "rank_dn_t", "atr_pct"]].round(3).astype(object).to_dict("records")
# last eligible sessions of each dropped name: ATR%% path (is it being pinned?)
R["live_dropped_atr_path"] = {e: [round(100 * v, 2) for v in g.sort_values("session").atr_pct.iloc[[0, len(g) // 2, -1]]] for e, g in d.groupby("entity")}
# 2-year tier: leave one entity out, pooled mover and repeat rate of P-GONE removed names
Y = pd.read_parquet(f"{S}/universe_2y.parquet", columns=["session", "entity", "in_pgone", "y_p", "rep5_p"])
g = Y[~Y.in_pgone.astype(bool)]
y, r = g.y_p.astype(bool), g.rep5_p.astype(bool)
loo = []
for e in sorted(g.entity.unique()):
    m = g.entity != e
    loo.append(dict(left_out=e, rows=int(m.sum()), mover_rate_pct=100 * y[m].mean(), repeat_rate_pct=100 * (y & r)[m].sum() / r[m].sum(), ratio=((y & r)[m].sum() / r[m].sum()) / y[m].mean()))
L = pd.DataFrame(loo)
pe = g.assign(y=y, r=r, yr=y & r).groupby("entity").agg(rows=("y", "size"), mover_rate_pct=("y", lambda v: 100 * v.mean()), rep_rows=("r", "sum"), rep_movers=("yr", "sum"))
k = Y[Y.in_pgone.astype(bool)]
kept_m = 100 * k.y_p.astype(bool).mean()
R["pgone_leave_one_entity_out"] = {"mover_rate_range": [float(L.mover_rate_pct.min()), float(L.mover_rate_pct.max())], "repeat_rate_range": [float(L.repeat_rate_pct.min()), float(L.repeat_rate_pct.max())],
                                   "ratio_range": [float(L.ratio.min()), float(L.ratio.max())], "kept_mover_rate_pct": float(kept_m),
                                   "entities_above_kept_mover_rate": int((pe.mover_rate_pct > kept_m).sum()), "entities": int(len(pe)),
                                   "entity_mean_mover_rate_pct": float(pe.mover_rate_pct.mean()), "entity_t_vs_kept": float((pe.mover_rate_pct.mean() - kept_m) / (pe.mover_rate_pct.std(ddof=1) / np.sqrt(len(pe)))),
                                   "rows": L.round(3).to_dict("records")}
json.dump(R, open(f"{OUT}/extra.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print(json.dumps(R, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
