"""P2-A2 scorer: base vs rule per setup and pooled over affected setups, one source/split at a time.
Rows: setup, date, r_base, r_rule (NaN = trade removed by a gate). Educational only - not financial advice."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/dd1209/scout/code")
from mcf.analytics.robust import day_t


def stats(d, r):
    g = d.assign(r=r).dropna(subset=["r"])
    if not len(g):
        return dict(n=0)
    day = g.groupby("date").r.sum(); n = len(g); tot = g.r.sum(); b = day.idxmax()
    wob = g.loc[g.date != b, "r"].mean() if day.size > 1 else np.nan
    t2 = day.nlargest(2).index; wo2 = g.loc[~g.date.isin(t2), "r"].mean() if day.size >= 3 else np.nan
    dt = day_t(g.groupby("date").r.mean().to_numpy()) if day.size > 2 else np.nan
    return dict(n=n, sessions=int(day.size), total_r=round(tot, 2), avg_r=round(tot / n, 4), wo_best=round(wob, 4),
                best_share=round(day.max() / tot, 3) if tot > 0 else np.nan, wo_top2=round(wo2, 4), day_t=round(dt, 2) if dt == dt else np.nan)


def evaluate(X, min_rows=30, gate=True, boot=False, seed=7):
    """X: setup, date, r_base, r_rule. returns (per-setup df, pooled dict)."""
    rows = []
    for s, g in X.groupby("setup"):
        ch = g.r_rule.isna() if gate else (g.r_rule - g.r_base).abs() > 1e-9
        if len(g) < min_rows or ch.mean() < 0.05:
            continue
        b = g.r_base.mean(); q = g.r_rule.mean()
        rows.append(dict(setup=s, n=len(g), changed_share=round(ch.mean(), 3), base_avg=round(b, 4), rule_avg=round(q, 4),
                         d_avg=round(q - b, 4), d_total=round(g.r_rule.sum() - g.r_base.sum(), 2)))
    P = pd.DataFrame(rows)
    if not len(P):
        return P, dict(affected=0)
    A = X[X.setup.isin(P.setup)]
    sb, sr = stats(A, A.r_base), stats(A, A.r_rule)
    pooled = dict(affected=len(P), improved=int((P.d_avg > 0).sum()), worse=int((P.d_avg < 0).sum()),
                  worst_d=round(P.d_avg.min(), 4), eqw_d=round(P.d_avg.mean(), 4),
                  sum_d_improved=round(P.loc[P.d_total > 0, "d_total"].sum(), 1), sum_d_worse=round(P.loc[P.d_total < 0, "d_total"].sum(), 1),
                  kept_share=round(A.r_rule.notna().mean(), 3),
                  **{f"base_{k}": v for k, v in sb.items()}, **{f"rule_{k}": v for k, v in sr.items()})
    pooled["d_avg"] = round(sr["avg_r"] - sb["avg_r"], 4)
    pooled["d_wo_best"] = round(sr["wo_best"] - sb["wo_best"], 4)
    if boot:
        rng = np.random.default_rng(seed); ds = A.date.unique()
        by = {d: (g.r_base.to_numpy(), g.r_rule.to_numpy()) for d, g in A.groupby("date")}
        out = []
        for _ in range(2000):
            pick = rng.choice(ds, len(ds))
            bb = np.concatenate([by[d][0] for d in pick]); rr = np.concatenate([by[d][1] for d in pick])
            out.append(np.nanmean(rr) - bb.mean())
        pooled["boot_lo"], pooled["boot_hi"] = [round(x, 4) for x in np.percentile(out, [2.5, 97.5])]
    return P, pooled


def fit_eligible(p, gate=True):
    if not p.get("affected"):
        return False
    ok = p["rule_avg_r"] > p["base_avg_r"] and p["rule_wo_best"] > p["base_wo_best"] and p["improved"] >= 0.5 * p["affected"]
    return ok and (p["kept_share"] >= 0.5 if gate else True)


def passes(pv, pl):
    c1 = pv.get("affected", 0) > 0 and pv["rule_avg_r"] > pv["base_avg_r"] and pv["rule_wo_best"] > pv["base_wo_best"]
    c2 = pv.get("affected", 0) > 0 and pv["improved"] >= 0.6 * pv["affected"] and pv["worst_d"] >= -0.05
    contra = pl.get("affected", 0) > 0 and pl["rule_avg_r"] < pl["base_avg_r"] and pl.get("boot_hi", 1) < 0
    return dict(c1=bool(c1), c2=bool(c2), live_not_contradicted=not contra, PASS=bool(c1 and c2 and not contra))
