"""KQ-02 analyst C - the leaderboard null (prereg section 5). Educational only - not financial advice.
Usage: python code/c_select.py
Source: Live closed lots, R after LR8 costs; nulls are "Live, resampled sessions" (whole sessions redrawn or
sign-flipped; no setup has edge by construction). Statistic per setup: day t (mean of per-session mean R / its SE).
Nulls, B = 9,999, seeds 2026122831..35: N1 joint day bootstrap (null-centred per setup), N2 the same with a separate
date draw per setup, N3 joint whole-day sign flip; arena W-POST: N3 + independent sign flip (descriptive only);
N1 with stationary blocks L = 3 on arena W-ALL; Romano-Wolf step-down adjusted p on |t| from N1 (arena W-ALL).
Writes results/c_sel_seeds.csv, c_sel_summary.csv, c_sel_inflation.csv, c_romano_wolf_arena_ALL.csv.
"""
import time
import numpy as np
import pandas as pd
import c_common as cc

B, SEEDS, MIN_DIST = 9999, [2026122831 + i for i in range(5)], 8
SUMS = ["max_t", "min_t", "n_t_gt_2", "n_t_gt_1.5", "n_t_lt_-2", "n_t_lt_-1.5"]
UPPER = {"max_t": True, "min_t": False, "n_t_gt_2": True, "n_t_gt_1.5": True, "n_t_lt_-2": True, "n_t_lt_-1.5": True}


def setup_mats(pop, win, min_lots, min_days):
    L = cc.load_lots(pop, win)
    dates = sorted(L.date.unique())
    g = L.groupby("setup").agg(n=("r", "size"), d=("date", "nunique"))
    names = sorted(g.index[(g.n >= min_lots) & (g.d >= min_days)])
    L = L[L.setup.isin(names)]
    di = L.date.map({d: i for i, d in enumerate(dates)}).values
    si = L.setup.map({s: i for i, s in enumerate(names)}).values
    n = np.zeros((len(dates), len(names)))
    T = np.zeros_like(n)
    np.add.at(n, (di, si), 1.0)
    np.add.at(T, (di, si), L.r.values)
    a = (n > 0).astype(float)
    return names, np.where(n > 0, T / np.where(n > 0, n, 1), 0.0), a


def tstat(sm, sq, Dn):
    with np.errstate(divide="ignore", invalid="ignore"):
        mean = sm / Dn
        return mean / np.sqrt((sq - Dn * mean ** 2) / (Dn - 1) / Dn)


def summ(t):
    """t (B, S) with nan = setup not counted in the draw -> (B, 6)."""
    with np.errstate(invalid="ignore"):
        return np.column_stack([np.nanmax(t, 1), np.nanmin(t, 1), (t > 2).sum(1), (t > 1.5).sum(1),
                                (t < -2).sum(1), (t < -1.5).sum(1)]).astype(float)


def joint_boot(rng, m, a, L=1):
    D = m.shape[0]
    x = (m - (m.sum(0) / a.sum(0))[None, :]) * a
    C = cc.multinomial_counts(rng, B, D) if L == 1 else cc.counts_from_idx(cc.stationary_idx(rng, B, D, L), D)
    t = tstat(C @ x, C @ (x * x), C @ a)
    t[((C > 0).astype(float) @ a) < MIN_DIST] = np.nan
    t[~np.isfinite(t)] = np.nan
    return t


def indep_boot(rng, m, a):
    D, S = m.shape
    x = (m - (m.sum(0) / a.sum(0))[None, :]) * a
    out = np.empty((B, S))
    p = np.full(D, 1.0 / D)
    for lo in range(0, B, 1000):
        hi = min(B, lo + 1000)
        C = rng.multinomial(D, p, size=(hi - lo, S)).astype(float)          # (b, S, D): own dates per setup
        t = tstat(np.einsum("bsd,ds->bs", C, x), np.einsum("bsd,ds->bs", C, x * x), np.einsum("bsd,ds->bs", C, a))
        t[np.einsum("bsd,ds->bs", (C > 0).astype(float), a) < MIN_DIST] = np.nan
        t[~np.isfinite(t)] = np.nan
        out[lo:hi] = t
    return out


def joint_flip(rng, m, a):
    W = rng.integers(0, 2, size=(B, m.shape[0])) * 2.0 - 1.0
    return tstat(W @ m, np.tile((m * m).sum(0), (B, 1)), np.tile(a.sum(0), (B, 1)))


def indep_flip(rng, m, a):
    D, S = m.shape
    out = np.empty((B, S))
    for lo in range(0, B, 1000):
        hi = min(B, lo + 1000)
        W = rng.integers(0, 2, size=(hi - lo, D, S)) * 2.0 - 1.0
        out[lo:hi] = tstat((W * m[None]).sum(1), np.tile((m * m).sum(0), (hi - lo, 1)), np.tile(a.sum(0), (hi - lo, 1)))
    return out


def romano_wolf(tobs, tnull):
    """Step-down max-|t| adjusted p. tnull (B, S) null-centred studentised draws, nan = not counted."""
    A = np.abs(tobs)
    order = np.argsort(-A)
    N = np.where(np.isnan(tnull), -np.inf, np.abs(tnull))[:, order]
    cm = np.maximum.accumulate(N[:, ::-1], axis=1)[:, ::-1]                 # max over setups ranked j or lower
    p = (1 + (cm >= A[order][None, :]).sum(0)) / (tnull.shape[0] + 1)
    p = np.maximum.accumulate(p)
    out = np.empty_like(p)
    out[order] = p
    return out


ARMS = [("arena", "ALL", 30, 15, ["N1", "N2", "N3", "N1_L3"]), ("arena", "PRE", 30, 15, ["N1", "N2", "N3"]),
        ("graveyard", "ALL", 30, 15, ["N1", "N2", "N3"]), ("arena", "POST", 30, 8, ["N3", "N3_indep"])]
seed_rows, infl_rows, rw = [], [], {}
t0 = time.time()
for pop, win, ml, md, nulls in ARMS:
    names, m, a = setup_mats(pop, win, ml, md)
    Dn = a.sum(0)
    tobs = tstat(m.sum(0), (m * m).sum(0), Dn)
    obs = summ(tobs[None, :])[0]
    print(pop, win, "setups", len(names), "sessions", m.shape[0], "observed", dict(zip(SUMS, np.round(obs, 2))), flush=True)
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        sds, q95 = {}, {}
        for nl in nulls:
            if nl == "N1":
                t = joint_boot(rng, m, a)
                if (pop, win) == ("arena", "ALL"):
                    rw[seed] = romano_wolf(tobs, t)
            elif nl == "N1_L3":
                t = joint_boot(rng, m, a, 3)
            elif nl == "N2":
                t = indep_boot(rng, m, a)
            elif nl == "N3":
                t = joint_flip(rng, m, a)
            else:
                t = indep_flip(rng, m, a)
            s = summ(t)
            drop = float(np.isnan(t).mean())
            for i, name in enumerate(SUMS):
                col = s[:, i]
                seed_rows.append(dict(population=pop, window=win, n_setups=len(names), null=nl, seed=seed, summary=name,
                                      observed=obs[i], null_mean=col.mean(), null_sd=col.std(ddof=1),
                                      null_p5=np.percentile(col, 5), null_p50=np.percentile(col, 50),
                                      null_p95=np.percentile(col, 95),
                                      p_at_or_above=(1 + (col >= obs[i]).sum()) / (B + 1),
                                      p_at_or_below=(1 + (col <= obs[i]).sum()) / (B + 1),
                                      share_setups_dropped=drop))
            sds[nl], q95[nl] = s[:, 2].std(ddof=1), np.percentile(s[:, 0], 95)
            sds[nl + "_lo"] = s[:, 4].std(ddof=1)
            q95[nl + "_min5"] = np.percentile(s[:, 1], 5)
        pairs = [("N1", "N2"), ("N3", "N2"), ("N1_L3", "N2")] if "N1" in nulls else [("N3", "N3_indep")]
        for j, i in pairs:
            if j in sds and i in sds:
                infl_rows.append(dict(population=pop, window=win, n_setups=len(names), seed=seed, joint=j, indep=i,
                                      sd_count_gt2_joint=sds[j], sd_count_gt2_indep=sds[i],
                                      sd_ratio_count_gt2=sds[j] / sds[i],
                                      sd_ratio_count_lt_m2=sds[j + "_lo"] / sds[i + "_lo"],
                                      max_t_p95_joint=q95[j], max_t_p95_indep=q95[i],
                                      min_t_p5_joint=q95[j + "_min5"], min_t_p5_indep=q95[i + "_min5"]))
        print("  seed", seed, f"{time.time() - t0:.0f}s", flush=True)
    if (pop, win) == ("arena", "ALL"):
        R = np.column_stack([rw[s] for s in SEEDS])
        pd.DataFrame(dict(setup=names, active_sessions=Dn.astype(int), day_t=np.round(tobs, 3),
                          rw_adj_p_seed1=np.round(R[:, 0], 4), rw_adj_p_min5seeds=np.round(R.min(1), 4),
                          rw_adj_p_max5seeds=np.round(R.max(1), 4))).to_csv(
            f"{cc.RES}/c_romano_wolf_arena_ALL.csv", index=False)

Sd = pd.DataFrame(seed_rows)
Sd.round(5).to_csv(f"{cc.RES}/c_sel_seeds.csv", index=False)
keys = ["population", "window", "n_setups", "null", "summary"]
G = Sd.groupby(keys, sort=False)
A = G.agg(observed=("observed", "first"), null_mean=("null_mean", "mean"), null_sd=("null_sd", "mean"),
          null_p5=("null_p5", "mean"), null_p50=("null_p50", "mean"), null_p95=("null_p95", "mean"),
          p_at_or_above=("p_at_or_above", "mean"), p_above_min=("p_at_or_above", "min"),
          p_above_max=("p_at_or_above", "max"), p_at_or_below=("p_at_or_below", "mean"),
          p_below_min=("p_at_or_below", "min"), p_below_max=("p_at_or_below", "max"),
          share_setups_dropped=("share_setups_dropped", "mean")).reset_index()
A.round(5).to_csv(f"{cc.RES}/c_sel_summary.csv", index=False)
pd.DataFrame(infl_rows).round(5).to_csv(f"{cc.RES}/c_sel_inflation.csv", index=False)
print("done", f"{time.time() - t0:.0f}s")
