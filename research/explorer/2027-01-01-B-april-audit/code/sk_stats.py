"""B25 skeptic (statistics lens): tries to break the pool conclusions of A1 / A2 / A5.
Educational only - not financial advice.

Source label for every number: 2-year screen (200 GEN-POOL-1222 rules, rebuilt per-day sums). Cost bases LR8 (primary) and
the screen's own production cost, side by side, never added. Everything here is DESCRIPTION: it sets no label.
Locked block 2024-11-01..2025-02-28: not in the inputs (asserted); the SPY daily rows are read with a date filter that
excludes it as well.

Checks
  (i)   fair nulls for "removing train sessions hurts a selected pool": random 7 train sessions, 7 highest-|SPY move|
        other sessions, 7 highest pool-activity other sessions, 7 pool-best other sessions (oracle), per-rule
        activity-matched random sessions. Flips / keep rate / pool mean under each.
  (ii)  overlapping runs: non-overlapping blocks, effective number of independent weeks, honest p.
  (iii) labels on the equal-day average instead of the per-trade average.
  (iv)  fragility: distance from zero in day-clustered standard errors; bootstrap over days.
  (v)   is the pool mean carried by a few rules; day bootstrap of the pool mean without the window.
  (vi)  day-clustered t by hand on 5 rules from the per-trade table.
  (vii) consistency of the study labels in studies_a3.csv / studies_a4.csv with the PREREG rule.

    PYTHONPATH=<scratch>/b25/pylib python code/sk_stats.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parents[1]
REPO = Path(__file__).resolve().parents[4]
RES = HERE / "results"
SCR = Path("/tmp/claude-0/-home-user-MCF/880e7477-6c53-5734-aa55-508b463dd509/scratchpad/b25")
W = ["2025-04-03", "2025-04-04", "2025-04-07", "2025-04-08", "2025-04-09", "2025-04-10", "2025-04-11"]
LOCK = ("2024-11-01", "2025-02-28")
RNG = np.random.default_rng(20270101)
OUT = {"source": "2-year screen (rebuilt pool, 200 rules)", "note": "skeptic description only; sets no label",
       "disclaimer": "Educational only - not financial advice"}


def load():
    panel = pd.read_csv(RES / "panel_days.csv")
    days = panel.date.tolist()
    assert len(days) == 478 and not any(LOCK[0] <= d <= LOCK[1] for d in days)
    pdx = pd.read_csv(RES / "pool_days.csv.gz")
    assert not pdx.date.between(*LOCK).any()
    pool = pd.read_csv(REPO / "research/gen_pool_1222/pool.csv", usecols=["pool_id", "side"])
    ids = pool.pool_id.tolist()
    ri = {p: i for i, p in enumerate(ids)}
    di = {d: i for i, d in enumerate(days)}
    N = np.zeros((200, 478))
    R = {"lr8": np.zeros((200, 478)), "screen": np.zeros((200, 478))}
    a, b = pdx.pool_id.map(ri).values, pdx.date.map(di).values
    N[a, b] = pdx.n.values
    R["lr8"][a, b] = pdx.sum_r_lr8.values
    R["screen"][a, b] = pdx.sum_r_screen.values
    return ids, days, (panel.split == "train").values, pool.side.values, N, R


def avg_ex(N, Rm, drop):
    """per-rule per-trade avg with the day index list `drop` removed (1-D) -> (avg, n)."""
    n = N.sum(1) - N[:, drop].sum(1)
    r = Rm.sum(1) - Rm[:, drop].sum(1)
    return np.where(n > 0, r / np.maximum(n, 1), np.nan), n


def labels(full, ex, n_in):
    lab = np.full(len(full), "KEEPS", dtype=object)
    lab[(ex > 0) & (ex < 0.5 * full)] = "SHRINKS"
    lab[~(ex > 0)] = "FLIPS"
    lab[n_in == 0] = "NOT AFFECTED"
    lab[~(full > 0)] = "NEVER POSITIVE"
    return lab


def summarise(N, Rm, drop, full):
    ex, _ = avg_ex(N, Rm, drop)
    lab = labels(full, ex, N[:, drop].sum(1))
    k, s, f = [(lab == x).sum() for x in ("KEEPS", "SHRINKS", "FLIPS")]
    return {"pos": int((ex > 0).sum()), "keeps": int(k), "shrinks": int(s), "flips": int(f),
            "keep_rate_affected": float(k / max(k + s + f, 1)), "pool_mean": float(np.nanmean(ex)),
            "trades_dropped": int(N[:, drop].sum()), "r_dropped": float(Rm[:, drop].sum())}


def q(x, ps=(0, 1, 5, 50, 95, 99, 100)):
    return {f"p{p}": float(np.percentile(x, p)) for p in ps}


def main():
    ids, days, train, side, N, R = load()
    di = {d: i for i, d in enumerate(days)}
    wi = np.array([di[d] for d in W])
    notw = np.ones(478, bool)
    notw[wi] = False
    tr_other = np.where(train & notw)[0]
    va = np.where(~train)[0]
    rows = []

    # SPY day move (open->close and range; no close-to-close so nothing is carried across the locked gap)
    spy = None
    try:
        import pyarrow.dataset as ds
        import datetime as dt
        f = SCR / "trunk/research/history2y/data/daily.parquet"
        d_ = ds.dataset(f)
        lo, hi = dt.date(2024, 11, 1), dt.date(2025, 2, 28)
        t = d_.to_table(filter=(ds.field("symbol") == "SPY") & ((ds.field("date") < lo) | (ds.field("date") > hi)),
                        columns=["date", "open", "high", "low", "close"]).to_pandas()
        t["date"] = t.date.astype(str)
        assert not t.date.between(*LOCK).any()
        t = t.set_index("date").reindex(days)
        spy = pd.DataFrame({"oc": (t.close / t.open - 1).abs() * 100, "rng": (t.high - t.low) / t.open * 100})
        OUT["spy_days_found"] = int(spy.oc.notna().sum())
    except Exception as e:  # noqa
        OUT["spy_error"] = repr(e)

    # ---------------- (i) nulls ----------------
    OUT["i_nulls"] = {}
    for b in ("lr8", "screen"):
        Rm = R[b]
        full = Rm.sum(1) / N.sum(1)
        o = {"april": summarise(N, Rm, wi, full)}
        act = N.sum(0)
        poolr = Rm.sum(0)
        sets = {
            "top7_activity_other_train": tr_other[np.argsort(-act[tr_other])[:7]],
            "top7_activity_valid": va[np.argsort(-act[va])[:7]],
            "top7_poolR_other_train(oracle)": tr_other[np.argsort(-poolr[tr_other])[:7]],
            "top7_poolR_valid(oracle)": va[np.argsort(-poolr[va])[:7]],
            "top7_poolR_ALL_incl_window(oracle)": np.argsort(-poolr)[:7],
        }
        if spy is not None:
            for k in ("oc", "rng"):
                v = spy[k].values
                sets[f"top7_spy_{k}_other_train"] = tr_other[np.argsort(-np.nan_to_num(v[tr_other], nan=-1))[:7]]
                sets[f"top7_spy_{k}_valid"] = va[np.argsort(-np.nan_to_num(v[va], nan=-1))[:7]]
                o[f"window_rank_spy_{k}"] = {days[i]: int((v > v[i]).sum() + 1) for i in wi}
        for name, idx in sets.items():
            s = summarise(N, Rm, idx, full)
            s["days"] = [days[i] for i in sorted(idx)]
            o[name] = s
            rows.append({"basis": b, "null": name, **{k: v for k, v in s.items() if k != "days"},
                         "days": " ".join(s["days"])})
        rows.append({"basis": b, "null": "APRIL WINDOW", **o["april"], "days": " ".join(W)})
        # random 7 train sessions (window sessions eligible), 5000 draws
        tr_all = np.where(train)[0]
        res = {k: [] for k in ("pos", "flips", "keep_rate_affected", "pool_mean")}
        for _ in range(5000):
            s = summarise(N, Rm, RNG.choice(tr_all, 7, replace=False), full)
            for k in res:
                res[k].append(s[k])
        ap = o["april"]
        o["random7_train_5000"] = {k: q(np.array(v)) for k, v in res.items()}
        o["random7_train_5000"]["draws_with_flips>=april"] = int((np.array(res["flips"]) >= ap["flips"]).sum())
        o["random7_train_5000"]["max_flips"] = int(max(res["flips"]))
        rows.append({"basis": b, "null": "random 7 train sessions (median of 5000)", "pos": np.median(res["pos"]),
                     "flips": np.median(res["flips"]), "keep_rate_affected": np.median(res["keep_rate_affected"]),
                     "pool_mean": np.median(res["pool_mean"])})
        rows.append({"basis": b, "null": "random 7 train sessions (worst of 5000)", "pos": min(res["pos"]),
                     "flips": max(res["flips"]), "keep_rate_affected": min(res["keep_rate_affected"]),
                     "pool_mean": min(res["pool_mean"])})
        # per-rule activity-matched: each window day with trades is replaced by a random other train day among the
        # 5 nearest in that rule's trade count (no repeats within a rule); 300 draws
        fl, ps, pm, kr = [], [], [], []
        cand = {}
        for r_ in range(200):
            nr = N[r_, tr_other]
            cand[r_] = [tr_other[np.argsort(np.abs(nr - N[r_, w]), kind="stable")[:5]] for w in wi if N[r_, w] > 0]
        for _ in range(300):
            n = N.sum(1).copy()
            rr = Rm.sum(1).copy()
            nin = np.zeros(200)
            for r_ in range(200):
                used = set()
                for c in cand[r_]:
                    c2 = [x for x in c if x not in used]
                    if not c2:
                        continue
                    x = c2[RNG.integers(len(c2))]
                    used.add(x)
                    n[r_] -= N[r_, x]
                    rr[r_] -= Rm[r_, x]
                    nin[r_] += N[r_, x]
            ex = np.where(n > 0, rr / np.maximum(n, 1), np.nan)
            lab = labels(full, ex, nin)
            k, s, f = [(lab == x).sum() for x in ("KEEPS", "SHRINKS", "FLIPS")]
            fl.append(f); ps.append((ex > 0).sum()); pm.append(np.nanmean(ex)); kr.append(k / max(k + s + f, 1))
        o["per_rule_activity_matched_300"] = {"flips": q(np.array(fl)), "pos": q(np.array(ps)),
                                              "pool_mean": q(np.array(pm)), "keep_rate_affected": q(np.array(kr))}
        rows.append({"basis": b, "null": "per-rule activity-matched other train days (median of 300)",
                     "pos": np.median(ps), "flips": np.median(fl), "keep_rate_affected": np.median(kr),
                     "pool_mean": np.median(pm)})
        # per-trade R inside the window against other heavy days (is the window special per trade, or just heavy?)
        top = np.argsort(-act)[:20]
        o["top20_activity_days"] = [{"date": days[i], "trades": int(act[i]), "pool_R": round(float(poolr[i]), 1),
                                     "avg_R_per_trade": round(float(poolr[i] / act[i]), 4),
                                     "in_window": bool(i in wi)} for i in top]
        # selection check: the 7 sessions' standardised pool R within train (day z of pool R)
        z = (poolr - poolr[train].mean()) / poolr[train].std(ddof=1)
        o["window_day_z_of_poolR_vs_train"] = {days[i]: round(float(z[i]), 2) for i in wi}
        o["largest_other_day_z"] = {days[i]: round(float(z[i]), 2) for i in np.argsort(-np.where(notw, z, -9))[:5]}
        OUT["i_nulls"][b] = o
    pd.DataFrame(rows).to_csv(RES / "sk_stats_nulls.csv", index=False)

    # ---------------- (ii) overlapping runs ----------------
    OUT["ii_runs"] = {}
    g = max(i for i, d in enumerate(days) if d < LOCK[0])
    segs = [(0, g), (g + 1, 477)]
    for b in ("lr8", "screen"):
        Rm = R[b]
        full = Rm.sum(1) / N.sum(1)
        starts = [s for a, e in segs for s in range(a, e - 5)]
        pos = np.array([(avg_ex(N, Rm, np.arange(s, s + 7))[0] > 0).sum() for s in starts])
        st = np.array(starts)
        ap = int(pos[st == wi[0]][0])
        # lag autocorrelation of the run statistic (second segment)
        x = pos[st > g].astype(float)
        ac = [float(np.corrcoef(x[:-k], x[k:])[0, 1]) for k in range(1, 8)]
        touching = (st + 6 >= wi[0]) & (st <= wi[-1])
        blocks = {}
        for off in range(7):
            bs = [s for a, e in segs for s in range(a + off, e - 5, 7)]
            bp = np.array([pos[st == s][0] for s in bs])
            has = [s for s in bs if s + 6 >= wi[0] and s <= wi[-1]]
            blocks[off] = {"blocks": len(bs), "train_blocks": int(sum(train[s] and train[s + 6] for s in bs)),
                           "min_pos": int(bp.min()), "second_min": int(np.sort(bp)[1]),
                           "blocks_touching_window": len(has),
                           "min_is_window_block": bool(bs[int(bp.argmin())] in has)}
        OUT["ii_runs"][b] = {
            "runs": len(starts), "april_pos": ap, "rank": int((pos < ap).sum() + 1),
            "runs_touching_window": int(touching.sum()),
            "runs_touching_window_below_min_of_rest": int((pos[touching] < pos[~touching].min()).sum()),
            "min_pos_not_touching": int(pos[~touching].min()), "median": float(np.median(pos)),
            "lag_autocorr_1to7": [round(a, 3) for a in ac],
            "independent_weeks_all": [blocks[o_]["blocks"] for o_ in blocks],
            "independent_weeks_train": [blocks[o_]["train_blocks"] for o_ in blocks],
            "blocks_by_offset": blocks,
            "honest_p_all_blocks": round(1 / np.mean([blocks[o_]["blocks"] for o_ in blocks]), 4),
            "honest_p_train_blocks": round(1 / np.mean([blocks[o_]["train_blocks"] for o_ in blocks]), 4),
            "caveat": "the window was chosen AFTER B5 saw it was the best week; 'most damaging of k weeks' has "
                      "probability 1 for a week picked as the maximum, so no p-value here is a real test"}

    # ---------------- (iii) equal-day labels ----------------
    OUT["iii_equal_day"] = {}
    rule_rows = {i: {"pool_id": ids[i], "side": side[i]} for i in range(200)}
    for b in ("lr8", "screen"):
        Rm = R[b]
        with np.errstate(invalid="ignore", divide="ignore"):
            dm = np.where(N > 0, Rm / N, np.nan)
        eq_full = np.nanmean(dm, 1)
        dm_ex = dm.copy()
        dm_ex[:, wi] = np.nan
        eq_ex = np.nanmean(dm_ex, 1)
        nin = N[:, wi].sum(1)
        lab_eq = labels(eq_full, eq_ex, nin)
        full = Rm.sum(1) / N.sum(1)
        ex = avg_ex(N, Rm, wi)[0]
        lab_pt = labels(full, ex, nin)
        ct = pd.crosstab(pd.Series(lab_pt, name="per_trade"), pd.Series(lab_eq, name="equal_day"))
        k, s, f = [(lab_eq == x).sum() for x in ("KEEPS", "SHRINKS", "FLIPS")]
        OUT["iii_equal_day"][b] = {
            "equal_day_label_counts": {x: int((lab_eq == x).sum()) for x in
                                       ("KEEPS", "SHRINKS", "FLIPS", "NEVER POSITIVE", "NOT AFFECTED")},
            "equal_day_keep_rate_affected": float(k / max(k + s + f, 1)),
            "eqday_pos_full": int((eq_full > 0).sum()), "eqday_pos_exW": int((eq_ex > 0).sum()),
            "pool_mean_eqday_full": float(eq_full.mean()), "pool_mean_eqday_exW": float(eq_ex.mean()),
            "crosstab": {str(a): {str(c): int(v) for c, v in row.items()} for a, row in ct.iterrows()},
            "eqday_pos_given_median_trades_per_day": None}
        for i in range(200):
            rule_rows[i].update({f"{b}_avg": full[i], f"{b}_avg_exW": ex[i], f"{b}_label": lab_pt[i],
                                 f"{b}_eqday": eq_full[i], f"{b}_eqday_exW": eq_ex[i], f"{b}_label_eqday": lab_eq[i]})
        # why is the equal-day mean negative? per-day mean R by trades-that-day bucket, pooled over rules
        nn, mm = N[N > 0], dm[N > 0]
        bk = pd.cut(nn, [0, 1, 2, 5, 20, 100, 1e9], labels=["1", "2", "3-5", "6-20", "21-100", ">100"])
        t = pd.DataFrame({"b": bk, "m": mm, "n": nn, "r": R[b][N > 0]}).groupby("b", observed=True).agg(
            rule_days=("m", "size"), mean_of_day_means=("m", "mean"), trades=("n", "sum"), total_r=("r", "sum"))
        t["per_trade_avg"] = t.total_r / t.trades
        OUT["iii_equal_day"][b]["by_trades_that_day"] = json.loads(t.round(4).reset_index().to_json(orient="records"))

    # ---------------- (iv) fragility ----------------
    OUT["iv_fragility"] = {}
    B = 4000
    for b in ("lr8", "screen"):
        Rm = R[b]
        full = Rm.sum(1) / N.sum(1)
        ex, nex = avg_ex(N, Rm, wi)
        nin = N[:, wi].sum(1)
        lab = labels(full, ex, nin)
        # day-clustered SE of the per-trade mean (ratio estimator, as the screen's own t)
        se = np.sqrt(((Rm - N * full[:, None]) ** 2).sum(1)) / N.sum(1)
        Nx, Rx = N[:, notw], Rm[:, notw]
        se_ex = np.sqrt(((Rx - Nx * ex[:, None]) ** 2).sum(1)) / Nx.sum(1)
        z, z_ex = full / se, ex / se_ex
        # bootstrap over panel days (same resampled days for all rules); rule's avg = sum R / sum n over drawn days
        wts = RNG.multinomial(478, np.ones(478) / 478, size=B).astype(float)      # B x D
        bn, br = wts @ N.T, wts @ Rm.T                                             # B x 200
        with np.errstate(invalid="ignore", divide="ignore"):
            bavg = br / bn
        p_pos = (bavg > 0).mean(0)
        lo = np.nanpercentile(bavg, 2.5, 0)
        # bootstrap over the 471 non-window days: would "without the window" be > 0?
        w2 = RNG.multinomial(471, np.ones(471) / 471, size=B).astype(float)
        with np.errstate(invalid="ignore", divide="ignore"):
            bex = (w2 @ Rx.T) / (w2 @ Nx.T)
        p_pos_ex = (bex > 0).mean(0)
        # label stability: keep the window fixed, bootstrap the other days, recompute the label
        bn2, br2 = w2 @ Nx.T, w2 @ Rx.T
        with np.errstate(invalid="ignore", divide="ignore"):
            f2 = (br2 + Rm[:, wi].sum(1)) / (bn2 + nin)
            e2 = br2 / bn2
        same = np.zeros(200)
        for i in range(B):
            same += labels(f2[i], e2[i], nin) == lab
        same /= B
        o = {}
        for L in ("FLIPS", "SHRINKS", "KEEPS", "NEVER POSITIVE"):
            m = lab == L
            o[L] = {"rules": int(m.sum()),
                    "full_avg_within_1se_of_zero": int((np.abs(z[m]) < 1).sum()),
                    "full_avg_within_2se_of_zero": int((np.abs(z[m]) < 2).sum()),
                    "full_boot_P(avg>0)>=0.975": int((p_pos[m] >= 0.975).sum()),
                    "full_boot_P(avg>0)>=0.95": int((p_pos[m] >= 0.95).sum()),
                    "full_boot_P(avg>0)>=0.80": int((p_pos[m] >= 0.80).sum()),
                    "median_full_z": float(np.median(z[m])),
                    "exW_avg_within_1se_of_zero": int((np.abs(z_ex[m]) < 1).sum()),
                    "exW_avg_within_2se_of_zero": int((np.abs(z_ex[m]) < 2).sum()),
                    "median_exW_z": float(np.nanmedian(z_ex[m])),
                    "exW_boot_P(avg>0)>=0.95": int((p_pos_ex[m] >= 0.95).sum()),
                    "exW_boot_P(avg>0)<=0.05": int((p_pos_ex[m] <= 0.05).sum()),
                    "label_same_in>=80%_of_boots": int((same[m] >= 0.8).sum()),
                    "median_label_stability": float(np.median(same[m]))}
        o["all200"] = {"full_z>=2": int((z >= 2).sum()), "full_z>=1": int((z >= 1).sum()),
                       "full_boot_lo2.5>0": int((lo > 0).sum()),
                       "exW_z>=2": int((z_ex >= 2).sum()), "exW_z>=1": int((z_ex >= 1).sum()),
                       "exW_z<=-1": int((z_ex <= -1).sum()), "exW_z<=-2": int((z_ex <= -2).sum()),
                       "max_full_z": float(z.max()), "max_exW_z": float(np.nanmax(z_ex))}
        OUT["iv_fragility"][b] = o
        for i in range(200):
            rule_rows[i].update({f"{b}_se_dayclustered": se[i], f"{b}_z": z[i], f"{b}_z_exW": z_ex[i],
                                 f"{b}_boot_p_pos": p_pos[i], f"{b}_boot_p_pos_exW": p_pos_ex[i],
                                 f"{b}_label_stability": same[i], f"{b}_n": N[i].sum(), f"{b}_n_in_W": nin[i]})

        # ---------------- (v) pool mean concentration + day bootstrap of the pool mean ----------------
        d = full - ex                                    # per-rule drop
        dsort = np.sort(d)[::-1]
        order = np.argsort(ex)                           # most negative first
        exs = ex[order]
        k0 = next((k for k in range(200) if np.nanmean(exs[k:]) > 0), None)
        nt = N.sum(1)
        top20 = np.argsort(-nt)[:20]
        rest = np.setdiff1d(np.arange(200), top20)
        bm_full = np.nanmean(bavg, 1)
        bm_ex = np.nanmean(bex, 1)
        # rule bootstrap (rules are NOT independent; shown as a lower bound on the noise)
        ri = RNG.integers(0, 200, size=(B, 200))
        rb = ex[ri].mean(1)
        OUT.setdefault("v_pool_mean", {})[b] = {
            "mean_full": float(full.mean()), "mean_exW": float(np.nanmean(ex)),
            "median_exW": float(np.nanmedian(ex)),
            "trimmed_mean_exW_10pct_each_side": float(np.sort(ex)[20:180].mean()),
            "winsorised_mean_exW_5pct": float(np.clip(ex, *np.percentile(ex, [5, 95])).mean()),
            "drop_total": float(d.sum() / 200), "top5_rules_share_of_drop": float(dsort[:5].sum() / d.sum()),
            "top10_rules_share_of_drop": float(dsort[:10].sum() / d.sum()),
            "top5_drop_rules": [(ids[i], round(float(d[i]), 4)) for i in np.argsort(-d)[:5]],
            "mean_exW_without_top5_drop_rules": float(np.delete(ex, np.argsort(-d)[:5]).mean()),
            "most_negative_rules_to_remove_for_mean>0": k0,
            "5_most_negative_exW": [(ids[i], round(float(ex[i]), 4), int(nex[i])) for i in order[:5]],
            "leave_one_out_mean_exW_range": [float(((ex.sum() - ex) / 199).min()), float(((ex.sum() - ex) / 199).max())],
            "trade_weighted(pooled)_exW": float((Rm[:, notw].sum()) / N[:, notw].sum()),
            "top20_by_trades_share_of_trades": float(nt[top20].sum() / nt.sum()),
            "mean_exW_top20_by_trades": float(ex[top20].mean()), "mean_exW_other180": float(ex[rest].mean()),
            "corr_trades_vs_exW_avg(spearman)": float(pd.Series(nt).rank().corr(pd.Series(ex).rank())),
            "day_bootstrap_pool_mean_full_ci95": [float(np.percentile(bm_full, 2.5)), float(np.percentile(bm_full, 97.5))],
            "day_bootstrap_P(pool_mean_full<=0)": float((bm_full <= 0).mean()),
            "day_bootstrap_pool_mean_exW_ci95": [float(np.percentile(bm_ex, 2.5)), float(np.percentile(bm_ex, 97.5))],
            "day_bootstrap_P(pool_mean_exW<=0)": float((bm_ex <= 0).mean()),
            "rule_bootstrap_pool_mean_exW_ci95(not independent)": [float(np.percentile(rb, 2.5)),
                                                                   float(np.percentile(rb, 97.5))],
            "day_bootstrap_rules_pos_exW_ci95": [float(np.percentile((bex > 0).sum(1), 2.5)),
                                                 float(np.percentile((bex > 0).sum(1), 97.5))],
            "day_bootstrap_rules_pos_full_ci95": [float(np.percentile((bavg > 0).sum(1), 2.5)),
                                                  float(np.percentile((bavg > 0).sum(1), 97.5))],
        }
    pd.DataFrame(rule_rows.values()).round(5).to_csv(RES / "sk_stats_rules.csv", index=False)

    # ---------------- (vi) hand check of the day-clustered t on 5 rules, from the per-trade table ----------------
    tr = pd.read_parquet(SCR / "pool_trades.parquet", columns=["pool_id", "date", "r_lr8", "r_screen"])
    assert not tr.date.between(*LOCK).any()
    a1 = pd.read_csv(RES / "pool_rescore.csv").set_index("pool_id")
    hand = []
    for pid in ["POOL1222-006", "POOL1222-064", "POOL1222-107", "POOL1222-188", "POOL1222-081"]:
        x = tr[tr.pool_id == pid]
        for scope, xx in (("full", x), ("exW", x[~x.date.isin(W)])):
            pm = xx.groupby("date").r_lr8.mean()                       # per-session mean R
            m, sd, k = pm.mean(), pm.std(ddof=1), len(pm)
            t_hand = m / (sd / math.sqrt(k))
            hand.append({"pool_id": pid, "scope": scope, "trades": len(xx), "days": k,
                         "avg_r_lr8": round(xx.r_lr8.mean(), 5), "mean_of_session_means": round(m, 5),
                         "sd_of_session_means": round(sd, 5), "day_t_by_hand": round(t_hand, 3),
                         "a1_day_t": a1.loc[pid, f"lr8_{scope}_day_t"],
                         "a1_avg": a1.loc[pid, f"lr8_{scope}_avg"],
                         "share_of_sessions_with_mean>0": round(float((pm > 0).mean()), 3),
                         "median_trades_per_session": float(xx.groupby("date").size().median()),
                         "per_trade_sd": round(xx.r_lr8.std(ddof=1), 4),
                         "naive_iid_t": round(xx.r_lr8.mean() / (xx.r_lr8.std(ddof=1) / math.sqrt(len(xx))), 3)})
    hd = pd.DataFrame(hand)
    hd["abs_gap_t"] = (hd.day_t_by_hand - hd.a1_day_t).abs().round(4)
    hd.to_csv(RES / "sk_stats_handcheck.csv", index=False)
    OUT["vi_hand_t"] = {"max_abs_gap_t": float(hd.abs_gap_t.max()),
                        "max_abs_gap_avg": float((hd.avg_r_lr8 - hd.a1_avg).abs().max())}
    # pooled book by hand
    for b, c in (("lr8", "r_lr8"), ("screen", "r_screen")):
        pm = tr.groupby("date")[c].mean()
        OUT["vi_hand_t"][f"pooled_book_{b}"] = {
            "days": len(pm), "mean_of_session_means": float(pm.mean()), "day_t": float(pm.mean() / (pm.std(ddof=1) / math.sqrt(len(pm)))),
            "sessions_with_mean>0": int((pm > 0).sum()), "median_session_mean": float(pm.median())}

    # ---------------- (viii) heavy days vs the window; subsets of the window ----------------
    OUT["viii_heavy_days"] = {}
    for b in ("lr8", "screen"):
        Rm = R[b]
        full = Rm.sum(1) / N.sum(1)
        heavy = N > 100
        inw = np.zeros_like(heavy)
        inw[:, wi] = True
        o = {}
        for nm, m in (("heavy_rule_days_in_window", heavy & inw), ("heavy_rule_days_outside_window", heavy & ~inw),
                      ("heavy_outside_train", heavy & ~inw & train[None, :]), ("heavy_outside_valid", heavy & ~inw & ~train[None, :]),
                      ("light_rule_days_in_window", ~heavy & inw & (N > 0)), ("light_rule_days_outside", ~heavy & ~inw & (N > 0))):
            o[nm] = {"rule_days": int(m.sum()), "trades": int(N[m].sum()), "total_r": round(float(Rm[m].sum()), 1),
                     "avg_r": round(float(Rm[m].sum() / N[m].sum()), 4),
                     "share_of_rule_days_with_sum>0": round(float((Rm[m] > 0).mean()), 3)}
        for nm, dd in (("only_04-08_04-09", ["2025-04-08", "2025-04-09"]),
                       ("only_04-04_07_08_09", ["2025-04-04", "2025-04-07", "2025-04-08", "2025-04-09"]),
                       ("only_04-03_10_11", ["2025-04-03", "2025-04-10", "2025-04-11"])):
            o["drop_" + nm] = summarise(N, Rm, np.array([di[d] for d in dd]), full)
        OUT["viii_heavy_days"][b] = o

    # ---------------- (vii) study label consistency ----------------
    chk = {}
    for f, ncol in (("studies_a3.csv", "n_in_window"), ("studies_a4.csv", "trades_in_window")):
        s = pd.read_csv(RES / f)
        bad = []
        for _, r_ in s.iterrows():
            L = str(r_.label)
            w_, wo = r_.avg_with, r_.avg_wo_window
            if L.split(" ")[0] not in ("KEEPS", "SHRINKS", "FLIPS") or pd.isna(w_):
                continue
            exp = "FLIPS" if not (wo > 0) else ("KEEPS" if wo >= 0.5 * w_ else "SHRINKS")
            if not (w_ > 0):
                exp = "NEVER POSITIVE"
            if not L.startswith(exp):
                bad.append({"id": r_.id, "rule": r_.rule, "sample": r_["sample"], "label": L, "expected": exp,
                            "with": w_, "without": wo})
        chk[f] = {"rows_checked": int(s.label.astype(str).str.split(" ").str[0].isin(["KEEPS", "SHRINKS", "FLIPS"]).sum()),
                  "inconsistent": bad}
    OUT["vii_study_label_consistency"] = chk

    json.dump(OUT, open(RES / "sk_stats.json", "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
    print(json.dumps(OUT, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x)))


if __name__ == "__main__":
    sys.exit(main())
