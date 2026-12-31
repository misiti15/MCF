"""KM-03 Kestrel-M v3 "within-setup ranking" - ANALYST B blind replication. Educational only - not financial advice.

Written from PREREG.md (with Addendum A) and ds_v3.parquet alone; v3_train.py / ANALYST_A.md / v3_results.json were
not read. Source: Live lots (paper fills), LR8 costs in `r` (trades.meta basis), sessions 2026-10-06..2026-12-24.
Research only, report only: a within-setup score is never a live per-setup filter (rule 26 STOP2).

Implements: W1 (primary, 24 columns on y_dm), W2 (primary, W1 z-scored inside the setup), W3 (GEOD-only control),
no-fit references B0 (20 random scores, MDE) and B1 (s_early = -entry order), metrics P-RHO, P-GAP and the
order-neutral rho-o / G-o of Addendum A1, paired differences, Holm, legs 1-3, ARENA halves, top / rest groups.
Fits: 3 configurations x 8 folds. Not replicated here: W4-W7, N1, N2, S1-S4, section 9 robustness lines.

usage: python replicate_b.py <ds_v3.parquet> <out.json> [<scores_out.parquet>]
"""
import json
import sys

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import rankdata
from sklearn.ensemble import HistGradientBoostingRegressor

LAST, ARENA = "2026-12-24", "2026-12-02"
GEOD = ["stop_pct_dec", "stop_atr_dec", "tgt_r_dec", "log_price_dec", "spread_bps", "stop_cost_r", "mins_from_open",
        "side"]
STATE = ["gap_pct", "gap_atr", "atr_pct_prior", "log_adv", "ret5d_prior", "dist_vwap_atr_dec", "from_open_atr",
         "range_pos", "range_so_far_atr", "or_pos", "rvol_so_far", "spy_vs_open", "spy_vs_0950", "day_lots_before",
         "setup_lots_today_before", "sym_lots_today_before"]
BANNED = ["setup_n_prior", "setup_avg_prior", "setup_last10_prior", "setup_shrunk_prior", "fam_n_prior",
          "fam_avg_prior", "fam_code", "strategy", "acct", "stop_pct", "stop_atr", "tgt_r", "log_price",
          "dist_vwap_atr", "slip_r"]
W1COLS = GEOD + STATE
assert len(W1COLS) == 24 and not set(W1COLS) & set(BANNED)
HP = dict(learning_rate=0.05, max_iter=200, max_leaf_nodes=15, min_samples_leaf=200, l2_regularization=1.0,
          early_stopping=False, random_state=0)
MIN_TRAIN, PURGE, BLOCK, SHRINK, CLIP, MIN_CELL, ZMIN = 20, 1, 5, 20.0, 3.0, 5, 30


# ---------------------------------------------------------------- fits
def setup_means(tr):
    yc = tr.r.clip(-CLIP, CLIP)
    g = yc.groupby(tr.strategy).agg(["sum", "count"])
    allm = float(yc.mean())
    m = (g["sum"] + SHRINK * allm) / (g["count"] + SHRINK)          # n/(n+20)*mean + 20/(n+20)*all
    chk = {s: (len(v) / (len(v) + SHRINK)) * v.mean() + SHRINK / (len(v) + SHRINK) * allm
           for s, v in list(yc.groupby(tr.strategy))[:5]}
    assert all(abs(m[s] - v) < 1e-12 for s, v in chk.items())
    return m, allm


def zscore(tr, te, cols):
    """W2: z inside the setup from the setup's TRAINING rows; < 30 non-missing -> family rows; < 30 -> all rows."""
    Ztr, Zte = tr[cols].astype(float).copy(), te[cols].astype(float).copy()
    fb = {"setup": 0, "family": 0, "all": 0}
    for c in cols:
        if c == "side":
            continue
        x = tr[c].astype(float)
        am, asd = x.mean(), x.std(ddof=1)
        ss = x.groupby(tr.strategy).agg(["count", "mean", "std"])
        fs = x.groupby(tr.family).agg(["count", "mean", "std"])
        for frame, Z in ((tr, Ztr), (te, Zte)):
            s = ss.reindex(frame.strategy.to_numpy())
            f = fs.reindex(frame.family.to_numpy())
            sn, fn = s["count"].fillna(0).to_numpy(), f["count"].fillna(0).to_numpy()
            use_s, use_f = sn >= ZMIN, (sn < ZMIN) & (fn >= ZMIN)
            mu = np.where(use_s, s["mean"].to_numpy(), np.where(use_f, f["mean"].to_numpy(), am))
            sd = np.where(use_s, s["std"].to_numpy(), np.where(use_f, f["std"].to_numpy(), asd))
            sd = np.where(np.isfinite(sd) & (sd >= 1e-9), sd, asd)
            Z[c] = np.clip((frame[c].astype(float).to_numpy() - mu) / sd, -5, 5)
            if frame is te:
                fb["setup"] += int(use_s.sum()); fb["family"] += int(use_f.sum())
                fb["all"] += int((~use_s & ~use_f).sum())
    return Ztr, Zte, fb


def fit(Xtr, y, Xte):
    return HistGradientBoostingRegressor(**HP).fit(np.asarray(Xtr, float), y).predict(np.asarray(Xte, float))


def walk_forward(T):
    days = sorted(T.date.unique())
    out, folds = [], []
    for s in range(MIN_TRAIN + PURGE, len(days), BLOCK):
        trd, ted = days[:s - PURGE], days[s:s + BLOCK]
        tr, te = T[T.date.isin(trd)], T[T.date.isin(ted)].copy()
        assert max(trd) < min(ted) and tr.date.max() < te.date.min()
        m, allm = setup_means(tr)
        y = (tr.r.clip(-CLIP, CLIP) - tr.strategy.map(m)).to_numpy()
        assert np.isfinite(y).all()
        te["s_w1"] = fit(tr[W1COLS], y, te[W1COLS])
        Ztr, Zte, fb = zscore(tr, te, W1COLS)
        te["s_w2"] = fit(Ztr, y, Zte)
        te["s_geo"] = fit(tr[GEOD], y, te[GEOD])
        seen = te.strategy.map(tr.strategy.value_counts()).fillna(0)
        folds.append(dict(test_first=ted[0], test_last=ted[-1], train_last=trd[-1], train_sessions=len(trd),
                          train_lots=len(tr), test_lots=len(te), train_mean_clipped_r=allm,
                          y_dm_mean=float(y.mean()), y_dm_sd=float(y.std()),
                          test_lots_setup_0_train=int((seen == 0).sum()),
                          test_lots_setup_1_29_train=int(((seen > 0) & (seen < 30)).sum()),
                          w2_cells_by_source=fb))
        out.append(te)
        print("fold", ted[0], "..", ted[-1], "train", len(tr), "test", len(te), flush=True)
    return pd.concat(out).reset_index(drop=True), folds


# ---------------------------------------------------------------- metrics
def corr(a, b):
    a, b = a - a.mean(), b - b.mean()
    den = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / den) if den > 1e-12 else 0.0


def resid(y, x):
    xc = x - x.mean()
    v = (xc * xc).sum()
    yc = y - y.mean()
    return yc if v < 1e-12 else yc - xc * ((xc * yc).sum() / v)


def build_cells(P):
    """Eligible cells: (setup, session) with >= 5 lots and non-constant r. Returns list of index arrays + meta."""
    cells = []
    for (d, s), ix in P.groupby(["date", "strategy"], sort=True).indices.items():
        r = P.r.to_numpy()[ix]
        if len(ix) >= MIN_CELL and r.max() > r.min():
            cells.append((d, s, ix))
    return cells


def cell_metrics(P, cells, col):
    sc_all, r_all, o_all, key = P[col].to_numpy(float), P.r.to_numpy(), P.o_time.to_numpy(), P.tie.to_numpy()
    rows, top_mask = [], np.zeros(len(P), bool)
    for d, s, ix in cells:
        sc, r, n = sc_all[ix], r_all[ix], len(ix)
        rs, rr, ro = rankdata(sc), rankdata(r), rankdata(o_all[ix])     # mid-ranks; o = entry order in the cell
        rho = corr(rs, rr) if sc.max() > sc.min() else 0.0
        es, er = resid(rs, ro), resid(rr, ro)
        rho_o = corr(es, er) if (np.ptp(es) > 1e-9 and np.ptp(er) > 1e-9) else 0.0
        rho_so = corr(rs, ro)
        k = max(1, int(np.floor(n / 4 + 0.5)))
        top = np.lexsort((key[ix], -sc))[:k]                              # highest score, ties by fixed key
        m = np.zeros(n, bool); m[top] = True
        gap = r[m].mean() - r[~m].mean()
        top_o = np.lexsort((key[ix], -np.round(es, 9)))[:k]
        mo = np.zeros(n, bool); mo[top_o] = True
        gap_o = r[mo].mean() - r[~mo].mean()
        top_mask[ix[top]] = True
        rows.append((d, s, n, k, rho, rho_o, gap, gap_o, rho_so))
    C = pd.DataFrame(rows, columns=["date", "strategy", "n", "k", "rho", "rho_o", "gap", "gap_o", "rho_so"])
    return C, top_mask


def session_values(C, sess):
    C = C[C.date.isin(sess)]
    f = lambda g, v, w: float((g[v] * g[w]).sum() / g[w].sum())
    return pd.DataFrame({"rho": C.groupby("date").apply(lambda g: f(g, "rho", "n")),
                         "rho_o": C.groupby("date").apply(lambda g: f(g, "rho_o", "n")),
                         "gap": C.groupby("date").apply(lambda g: f(g, "gap", "k")),
                         "gap_o": C.groupby("date").apply(lambda g: f(g, "gap_o", "k")),
                         "rho_so": C.groupby("date").apply(lambda g: f(g, "rho_so", "n"))})


def tline(x):
    x = np.asarray(x, float)
    n = len(x)
    sd = x.std(ddof=1) if n > 1 else float("nan")
    t = float(x.mean() / (sd / np.sqrt(n))) if n > 2 and sd > 0 else float("nan")
    return dict(n=int(n), mean=float(x.mean()), day_t=t,
                p_one_sided=float(stats.t.sf(t, n - 1)) if np.isfinite(t) else float("nan"))


def summary(v):
    """v = per-session Series (index date)."""
    s = np.sort(v.to_numpy())
    out = tline(v)
    out.update(share_above_0=float((v > 0).mean()), mean_wo_best1=float(s[:-1].mean()),
               mean_wo_best2=float(s[:-2].mean()),
               best_share_of_sum=float(s[-1] / s.sum()) if s.sum() != 0 else float("nan"), sum=float(s.sum()),
               before_arena=tline(v[v.index < ARENA]), from_arena=tline(v[v.index >= ARENA]))
    return out


def robust(g):
    """avg R + the robust columns (mcf/analytics/robust.py form) for a group of lots."""
    if len(g) == 0:
        return dict(lots=0)
    d = g.groupby("date").r.agg(["count", "sum"]).sort_values("sum", ascending=False)
    n, tot = int(d["count"].sum()), float(d["sum"].sum())
    wo = lambda k: float(d["sum"].iloc[k:].sum() / d["count"].iloc[k:].sum()) if len(d) > k else None
    dm = (d["sum"] / d["count"]).to_numpy()
    t = float(dm.mean() / (dm.std(ddof=1) / np.sqrt(len(dm)))) if len(dm) > 2 and dm.std(ddof=1) > 0 else None
    return dict(lots=n, sessions=int(len(d)), avg_r=tot / n, avg_r_wo_best_day=wo(1), avg_r_wo_top2_days=wo(2),
                best_day_share=float(d["sum"].iloc[0] / tot) if tot != 0 else None, day_t=t)


def robust3(g):
    return dict(all=robust(g), before_arena=robust(g[g.date < ARENA]), from_arena=robust(g[g.date >= ARENA]))


def main(ds, out_json, out_scores=None):
    T = pd.read_parquet(ds).sort_values(["entry_time", "lot_id"]).reset_index(drop=True)
    assert T.date.max() <= LAST and T.entry_time.dt.strftime("%Y-%m-%d").max() <= LAST
    assert not ((T.date >= "2024-11-01") & (T.date <= "2025-02-28")).any() and np.isfinite(T.r).all()
    P, folds = walk_forward(T)
    N = len(P)
    # fixed tie key (Addendum A2): default_rng(6000).random(N) on the OOS lots sorted by lot_id ascending
    order = np.argsort(P.lot_id.to_numpy(), kind="stable")
    key = np.empty(N); key[order] = np.random.default_rng(6000).random(N)
    P["tie"] = key
    P["o_time"] = P.entry_time.astype("int64")
    for i in range(20):
        P[f"rand_{i:02d}"] = np.random.default_rng(5000 + i).random(N)
    cells = build_cells(P)
    in_cell = np.zeros(N, bool)
    for _, _, ix in cells:
        in_cell[ix] = True
    P["covered"] = in_cell
    P["o"] = np.nan
    ov = np.full(N, np.nan)
    for _, _, ix in cells:
        ov[ix] = rankdata(P.o_time.to_numpy()[ix])
    P["o"] = ov
    P["s_early"] = -P.o_time.astype(float)            # B1: earlier = higher (same rank inside every cell as -o)
    cd = pd.DataFrame([(d, len(ix)) for d, _, ix in cells], columns=["date", "n"]).groupby("date").n.agg(["count", "sum"])
    sess = sorted(cd.index[(cd["count"] >= 3) & (cd["sum"] >= 30)])
    days = sorted(P.date.unique())
    res = dict(source="Live (paper fills), LR8 costs (trades.meta basis), sessions 2026-10-06..2026-12-24",
               note="Educational only - not financial advice. Report only; never a live per-setup filter.",
               configs_fitted=3, folds=folds,
               coverage=dict(oos_lots=N, oos_sessions=len(days), oos_first=days[0], oos_last=days[-1],
                             oos_setups=int(P.strategy.nunique()),
                             cells_all=int(P.groupby(["date", "strategy"]).ngroups), cells_eligible=len(cells),
                             cells_constant_r_ge5=int(sum(1 for _, g in P.groupby(["date", "strategy"])
                                                          if len(g) >= 5 and g.r.max() == g.r.min())),
                             covered_lots=int(in_cell.sum()), covered_share=float(in_cell.mean()),
                             covered_setups=int(P[in_cell].strategy.nunique()), eligible_sessions=len(sess),
                             sessions_before_arena=int(sum(d < ARENA for d in sess)),
                             sessions_from_arena=int(sum(d >= ARENA for d in sess)),
                             cells_k1=int(sum(1 for _, _, ix in cells if max(1, int(np.floor(len(ix) / 4 + .5))) == 1)),
                             top_lots=int(sum(max(1, int(np.floor(len(ix) / 4 + .5))) for _, _, ix in cells)),
                             cells_all_same_entry_time=int(sum(1 for _, _, ix in cells
                                                               if np.ptp(P.o_time.to_numpy()[ix]) == 0))),
               left_out_lots=robust3(P[~in_cell]), covered_lots_r=robust3(P[in_cell]))
    assert len(sess) >= 20, "coverage guard"
    # B0 first: MDE (stated before the models are read)
    b0 = {m: [] for m in ("rho", "rho_o", "gap", "gap_o")}
    b0se = {m: [] for m in b0}
    for i in range(20):
        C, _ = cell_metrics(P, cells, f"rand_{i:02d}")
        V = session_values(C, sess)
        for m in b0:
            b0[m].append(float(V[m].mean())); b0se[m].append(float(V[m].std(ddof=1) / np.sqrt(len(V))))
    n = len(sess)
    mult = float(stats.t.ppf(0.975, n - 1) + stats.t.ppf(0.80, n - 1))
    res["B0"] = {m: dict(mean=float(np.mean(b0[m])), sd=float(np.std(b0[m], ddof=1)), min=float(min(b0[m])),
                         max=float(max(b0[m])), SE0=float(np.median(b0se[m])), MDE=mult * float(np.median(b0se[m])))
                 for m in b0}
    res["B0"]["mde_multiplier"] = mult
    print("MDE", {m: round(res["B0"][m]["MDE"], 4) for m in b0}, flush=True)
    # scores
    SV, CM = {}, {}
    res["scores"] = {}
    for col in ("s_w1", "s_w2", "s_geo", "s_early"):
        C, top = cell_metrics(P, cells, col)
        V = session_values(C, sess)
        SV[col], CM[col] = V, C
        inS = P.date.isin(sess) & P.covered
        res["scores"][col] = dict(
            P_RHO=summary(V.rho), P_RHO_order_neutral=summary(V.rho_o), P_GAP=summary(V.gap),
            P_GAP_order_neutral=summary(V.gap_o), rank_corr_score_with_entry_order=summary(V.rho_so),
            pooled_cell_mean_rho_lot_weighted=float((C.rho * C.n).sum() / C.n.sum()),
            top_group_descriptive_setup_mix_differs=robust3(P[inS & top]),
            rest_group_descriptive_setup_mix_differs=robust3(P[inS & ~top]))
    # paired
    res["paired"] = {}
    for a, b in (("s_w1", "s_geo"), ("s_w2", "s_geo"), ("s_w1", "s_w2"), ("s_w1", "s_early"), ("s_w2", "s_early")):
        res["paired"][f"{a}-{b}"] = {m: tline(SV[a][m] - SV[b][m]) for m in ("rho", "rho_o", "gap", "gap_o")}
    # Holm over the two raw one-sided P-RHO p values
    p = {c: res["scores"][c]["P_RHO"]["p_one_sided"] for c in ("s_w1", "s_w2")}
    lo, hi = sorted(p, key=p.get)
    holm = {lo: min(1.0, 2 * p[lo])}
    holm[hi] = min(1.0, max(holm[lo], p[hi]))
    legs = {}
    for c in ("s_w1", "s_w2"):
        S, pr = res["scores"][c], res["paired"][f"{c}-s_geo"]
        l1 = S["P_RHO"]["mean"] > 0 and S["P_RHO"]["day_t"] >= 2.0 and holm[c] <= 0.05
        l1o = S["P_RHO_order_neutral"]["mean"] > 0 and S["P_RHO_order_neutral"]["day_t"] >= 2.0
        l2 = pr["rho"]["mean"] > 0 and pr["rho"]["day_t"] >= 2.0
        l2o = pr["rho_o"]["mean"] > 0 and pr["rho_o"]["day_t"] >= 2.0
        l3 = S["P_GAP"]["mean"] >= 0.05 and S["P_GAP"]["day_t"] >= 2.0 and S["P_GAP"]["mean_wo_best1"] > 0
        l3o = S["P_GAP_order_neutral"]["mean"] > 0
        legs[c] = dict(holm_p=holm[c], leg1_raw=bool(l1), leg1_order_neutral=bool(l1o), leg2_raw=bool(l2),
                       leg2_order_neutral=bool(l2o), leg3_raw=bool(l3), leg3_order_neutral=bool(l3o))
    best = max(("s_w1", "s_w2"), key=lambda c: res["scores"][c]["P_RHO"]["day_t"])
    L = legs[best]
    if not any(legs[c]["leg1_raw"] for c in legs):
        verdict = "FAIL"
    elif L["leg1_raw"] and not L["leg1_order_neutral"]:
        verdict = "FAIL (entry-order / latch selection)"
    elif not (L["leg2_raw"] and L["leg2_order_neutral"]):
        verdict = "FAIL (mechanical)"
    elif not (L["leg3_raw"] and L["leg3_order_neutral"]):
        verdict = "PROMISING (leg 3 fails; PASS conditions not replicated here)"
    else:
        verdict = "legs 1-3 hold (PASS needs nulls / robustness lines not replicated here)"
    res["legs"], res["better_primary"], res["verdict_from_replicated_legs"] = legs, best, verdict
    res["per_session"] = {c: {m: {d: float(x) for d, x in SV[c][m].items()} for m in ("rho", "rho_o", "gap", "gap_o")}
                          for c in SV}
    res["score_rank_corr_pooled"] = {f"{a}~{b}": float(stats.spearmanr(P[a], P[b])[0])
                                     for a, b in (("s_w1", "s_w2"), ("s_w1", "s_geo"), ("s_w2", "s_geo"))}
    json.dump(res, open(out_json, "w"), indent=1, default=str)
    if out_scores:
        P[["lot_id", "date", "strategy", "r", "s_w1", "s_w2", "s_geo", "tie", "o", "covered"]].to_parquet(out_scores)
    print(json.dumps({k: res[k] for k in ("coverage", "B0", "legs", "verdict_from_replicated_legs")}, indent=1))
    for c in res["scores"]:
        for m in ("P_RHO", "P_RHO_order_neutral", "P_GAP", "P_GAP_order_neutral"):
            print(c, m, json.dumps(res["scores"][c][m]))
    print(json.dumps(res["paired"], indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
