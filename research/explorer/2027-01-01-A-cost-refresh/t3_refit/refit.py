"""A22 cost refresh - track T3: the ONE refit (PREREG "One refit", AMENDMENTS A1 / A3 / A11). Live = paper, run 1, costs in.
Research only: reads the builder's scored.parquet, writes small files in this folder. Never adopted here.
Educational only - not financial advice.

Fixed BEFORE the first run (nothing below was tuned after seeing a number):
 * spec v1 unchanged = build/prep.py fit(): cost_R = a / width_bps + b per price bucket x exit kind, kind fallback,
   cells >= 50 trades, own 1 / 99 pct clip inside the fit window (A11b).
 * fit half = TEST sessions 12-02..12-16 (11), scoring half = 12-17..12-31 (10), scored ONCE, frozen cells beside it.
 * E = predicted - realised, realised clipped at the A1 frozen bounds (build/winsor_bounds.json) for BOTH models.
 * primary cells = build/cells_primary.json (13 price x kind + long + short). "mean |E|" (A11c) = trade-weighted over
   the primary cells with >= 100 trades in the scoring half. Verdict version = all 15 primary cells (PREREG wording);
   the 13 price x kind cells alone are shown beside it as a reporting cut (sides re-count the same trades).
 * "better" = mean |E| falls >= 25% AND pooled |E| refit <= pooled |E| frozen.
 * ranges (A3): session-clustered bootstrap, the 21 TEST dates resampled with replacement, seed 20270101, 2,000 draws,
   percentile 5 / 95; the scoring half uses the scoring dates inside each draw; same draws for every line and for the
   paired refit-vs-frozen differences. t = t of the per-session mean E.
 * [added], no verdict: all-TEST fit and second-half fit, coefficients only (never scored)."""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); STUDY = os.path.dirname(HERE)
sys.path.insert(0, STUDY + "/build")
import prep as P  # noqa: E402
PACK = P.PACK
SEED, NDRAW = 20270101, 2000
H1_END, H2_START = "2026-12-16", "2026-12-17"


def rng_draws(dates):
    rng = np.random.default_rng(SEED)
    return rng.integers(0, len(dates), size=(NDRAW, len(dates)))


def stats(g, cols, dates, draws):
    """g: scoring-half trades of one cell. -> per column: mean, range, t of per-session mean; plus paired stats."""
    out = {"n": len(g), "sessions": g.date.nunique()}
    if not len(g): return out
    per = g.groupby("date")[cols].agg(["sum", "count"])
    idx = {d: i for i, d in enumerate(dates)}
    S = np.zeros((len(dates), len(cols))); N = np.zeros(len(dates))
    for d, row in per.iterrows():
        S[idx[d]] = [row[(c, "sum")] for c in cols]; N[idx[d]] = row[(cols[0], "count")]
    with np.errstate(invalid="ignore", divide="ignore"):
        B = S[draws].sum(axis=1) / N[draws].sum(axis=1)[:, None]          # NDRAW x cols
    for j, c in enumerate(cols):
        out[c] = g[c].mean()
        out[c + "_lo"], out[c + "_hi"] = np.nanpercentile(B[:, j], [5, 95])
        m = g.groupby("date")[c].mean()
        out[c + "_t"] = m.mean() / (m.std(ddof=1) / np.sqrt(len(m))) if len(m) > 2 and m.std(ddof=1) > 0 else np.nan
    out["_boot"] = B
    return out


def main():
    t = pd.read_parquet(PACK + "/scored.parquet")
    wb = json.load(open(STUDY + "/build/winsor_bounds.json")); lo, hi = wb["lo"], wb["hi"]
    prim = json.load(open(STUDY + "/build/cells_primary.json"))
    frozen = json.load(open(P.CELLS))
    vj = sorted(glob.glob(STUDY + "/**/verdict.json", recursive=True))
    T = t[t.window == "TEST"].copy()
    dates = sorted(T.date.unique()); assert len(dates) == 21
    h1 = T[T.date <= H1_END].copy(); h2 = T[T.date >= H2_START].copy()
    assert h1.date.nunique() == 11 and h2.date.nunique() == 10
    draws = rng_draws(dates)

    # ---- the one refit (config 3 of A13): fit on the first half, score once on the second
    c1 = P.fit(h1)
    h2["cell"] = h2.pb + "|" + h2.kind
    h2["y"] = h2.real_R.clip(lo, hi)
    h2["refit_R"] = P.predict_R(c1, h2.ref_price, h2.risk_ps, h2.kind)
    chk = P.predict_R(frozen, h2.ref_price, h2.risk_ps, h2.kind)
    assert np.allclose(chk, h2.liveL_R), "frozen prediction does not match the builder's liveL_R"
    h2["E_frozen"] = h2.liveL_R - h2.y; h2["E_refit"] = h2.refit_R - h2.y
    cols = ["E_frozen", "E_refit", "y", "liveL_R", "refit_R"]
    allcells = [f"{p}|{k}" for p in P.PBL for k in ["stop", "market", "target"]]
    fallback = [c for c in allcells if c not in c1]
    groups = [("POOLED", "pooled", h2)] + [(c, "price x kind", h2[h2.cell == c]) for c in allcells] + \
             [("long", "side", h2[h2.side > 0]), ("short", "side", h2[h2.side < 0])]
    primset = set(prim["primary_cells"]) | set(prim["primary_sides"])
    rows, boots = [], {}
    for name, typ, g in groups:
        s = stats(g, cols, dates, draws); boots[name] = s.pop("_boot", None)
        n1 = int((h1.pb + "|" + h1.kind == name).sum()) if typ == "price x kind" else \
            (len(h1) if typ == "pooled" else int(((h1.side > 0) == (name == "long")).sum()))
        isprim = name in primset
        rows.append(dict(cell=name, type=typ, primary_A4=isprim, n_fit_half=n1, n_score_half=s["n"], sessions=s["sessions"],
                         in_mean_absE=bool(isprim and s["n"] >= 100),
                         refit_uses_kind_fallback=(name in fallback) if typ == "price x kind" else "",
                         realised_R=s.get("y"), frozen_pred_R=s.get("liveL_R"), refit_pred_R=s.get("refit_R"),
                         E_frozen=s.get("E_frozen"), E_frozen_lo=s.get("E_frozen_lo"), E_frozen_hi=s.get("E_frozen_hi"),
                         E_frozen_t=s.get("E_frozen_t"),
                         E_refit=s.get("E_refit"), E_refit_lo=s.get("E_refit_lo"), E_refit_hi=s.get("E_refit_hi"),
                         E_refit_t=s.get("E_refit_t")))
    H = pd.DataFrame(rows)
    H["absE_change"] = H.E_refit.abs() - H.E_frozen.abs()
    H["refit_closer"] = H.absE_change < 0

    def mean_abs(mask):
        sel = H[mask]; w = sel.n_score_half.to_numpy(float)
        mf = float((sel.E_frozen.abs() * w).sum() / w.sum()); mr = float((sel.E_refit.abs() * w).sum() / w.sum())
        Bf = np.stack([np.abs(boots[c][:, 0]) for c in sel.cell], 1); Br = np.stack([np.abs(boots[c][:, 1]) for c in sel.cell], 1)
        bf = np.nansum(Bf * w, 1) / w.sum(); br = np.nansum(Br * w, 1) / w.sum()
        fall = 1 - br / bf
        return dict(cells=int(len(sel)), frozen=mf, refit=mr, fall_pct=100 * (1 - mr / mf),
                    frozen_range=[float(x) for x in np.percentile(bf, [5, 95])],
                    refit_range=[float(x) for x in np.percentile(br, [5, 95])],
                    fall_pct_range=[float(100 * x) for x in np.percentile(fall, [5, 95])],
                    share_draws_fall_ge_25=float((fall >= 0.25).mean()), share_draws_refit_lower=float((br < bf).mean()))
    m15 = mean_abs(H.in_mean_absE)
    m13 = mean_abs(H.in_mean_absE & (H.type == "price x kind"))
    p = H[H.cell == "POOLED"].iloc[0]; bp = boots["POOLED"]
    pooled = dict(n=int(p.n_score_half), realised_R=float(p.realised_R), frozen_pred_R=float(p.frozen_pred_R),
                  refit_pred_R=float(p.refit_pred_R),
                  E_frozen=float(p.E_frozen), E_frozen_range=[float(p.E_frozen_lo), float(p.E_frozen_hi)], E_frozen_t=float(p.E_frozen_t),
                  E_refit=float(p.E_refit), E_refit_range=[float(p.E_refit_lo), float(p.E_refit_hi)], E_refit_t=float(p.E_refit_t),
                  absE_refit_minus_frozen=float(abs(p.E_refit) - abs(p.E_frozen)),
                  absE_diff_range=[float(x) for x in np.percentile(np.abs(bp[:, 1]) - np.abs(bp[:, 0]), [5, 95])],
                  share_draws_refit_abs_not_larger=float((np.abs(bp[:, 1]) <= np.abs(bp[:, 0])).mean()))
    better = bool(m15["fall_pct"] >= 25 and abs(pooled["E_refit"]) <= abs(pooled["E_frozen"]))
    better13 = bool(m13["fall_pct"] >= 25 and abs(pooled["E_refit"]) <= abs(pooled["E_frozen"]))
    clip = dict(score_half_at_lo=float((h2.real_R < lo).mean()), score_half_at_hi=float((h2.real_R > hi).mean()),
                fit_half_at_lo=float((h1.real_R < lo).mean()), fit_half_at_hi=float((h1.real_R > hi).mean()),
                refit_own_clip=[float(x) for x in h1.real_R.quantile([0.01, 0.99])], A1=[lo, hi])
    # in-sample check of the refit on its own fit half (A1 bounds; not zero only because the fit clips at its own pct)
    ins = float((P.predict_R(c1, h1.ref_price, h1.risk_ps, h1.kind) - h1.real_R.clip(lo, hi)).mean())
    H.round(5).to_csv(HERE + "/holdout.csv", index=False)

    # ---- [added], no verdict: all-TEST fit and second-half fit, coefficients only
    cT = P.fit(T); c2 = P.fit(h2)
    T["cell"] = T.pb + "|" + T.kind
    medw_fit = t[t.window == "FIT"].assign(cell=lambda d: d.pb + "|" + d.kind).groupby("cell").w_bps.median()
    medw_fitk = t[t.window == "FIT"].groupby("kind").w_bps.median()
    medw_test = T.groupby("cell").w_bps.median(); medw_testk = T.groupby("kind").w_bps.median()
    rows = []
    for c in ["*|stop", "*|market", "*|target"] + allcells:
        pbk, k = c.split("|")
        wf = float(medw_fitk[k] if pbk == "*" else medw_fit.get(c, np.nan)); wt = float(medw_testk[k] if pbk == "*" else medw_test.get(c, np.nan))
        r = dict(cell=c, primary_A4=c in primset, med_w_bps_FIT=wf, med_w_bps_TEST=wt)
        for lab, cc in [("frozen", frozen), ("allTEST", cT), ("h1", c1), ("h2", c2)]:
            a, b, n = cc.get(c, [np.nan, np.nan, 0])
            r.update({f"a_{lab}": a, f"b_{lab}": b, f"n_{lab}": n, f"pred_{lab}_at_FITw": a / wf + b, f"pred_{lab}_at_TESTw": a / wt + b})
        if pbk != "*":
            g = T[T.cell == c]; r["n_TEST_trades"] = len(g)
        r["allTEST_minus_frozen_R"] = r["pred_allTEST_at_FITw"] - r["pred_frozen_at_FITw"]
        r["h2_minus_h1_R"] = r["pred_h2_at_FITw"] - r["pred_h1_at_FITw"]
        r["a_h2_over_h1"] = r["a_h2"] / r["a_h1"] if r["a_h1"] else np.nan
        r["b_h2_minus_h1"] = r["b_h2"] - r["b_h1"]
        rows.append(r)
    C = pd.DataFrame(rows); C.round(5).to_csv(HERE + "/cells_compare.csv", index=False)
    # trade-weighted movement of the all-TEST fit vs frozen on the TEST trades' own price and width ([added])
    mv = P.predict_R(cT, T.ref_price, T.risk_ps, T.kind) - T.liveL_R
    hh = P.predict_R(c2, T.ref_price, T.risk_ps, T.kind) - P.predict_R(c1, T.ref_price, T.risk_ps, T.kind)
    cc = C[~C.cell.str.startswith("*") & C.n_h1.gt(0) & C.n_h2.gt(0)]
    stab = dict(cells_fitted_both_halves=int(len(cc)),
                mean_abs_h2_minus_h1_R_at_FITw=float(cc.h2_minus_h1_R.abs().mean()),
                max_abs_h2_minus_h1_R_at_FITw=float(cc.h2_minus_h1_R.abs().max()),
                worst_cell=str(cc.loc[cc.h2_minus_h1_R.abs().idxmax(), "cell"]),
                cells_moving_gt_0p03R=int((cc.h2_minus_h1_R.abs() > 0.03).sum()),
                cells_a_sign_flip=int((np.sign(cc.a_h1) != np.sign(cc.a_h2)).sum()),
                mean_abs_allTEST_minus_frozen_R_at_FITw=float(cc.allTEST_minus_frozen_R.abs().mean()),
                per_trade_h2_minus_h1_on_TEST_mix=dict(mean=float(hh.mean()), mean_abs=float(np.abs(hh).mean())),
                per_trade_allTEST_minus_frozen_on_TEST_mix=dict(mean=float(mv.mean()), mean_abs=float(np.abs(mv).mean())))
    res = dict(note="Live (paper, run 1), costs in. Educational only - not financial advice. Candidate research only, never adopted.",
               verdict_json_present_at_run=vj, fit_half=[dates[0], H1_END, len(h1)], score_half=[H2_START, dates[-1], len(h2)],
               refit_cells_kind_fallback=fallback, refit_in_sample_E_fit_half_A1=ins, clip_shares=clip, pooled=pooled,
               mean_absE_primary15=m15, mean_absE_pricekind13=m13, better=better, better_on_13_cut=better13,
               added_stability=stab, fits_run=dict(planned_scored=1, added_unscored=2))
    json.dump(res, open(HERE + "/refit_result.json", "w"), indent=1)
    if better:   # A11(e): candidate file, no out-of-sample score
        json.dump(dict({"_note": "CANDIDATE, UNVALIDATED: all-TEST (2026-12-02..12-31) refit of spec v1, Live paper run 1. "
                        "No out-of-sample score. Not adopted; do not use in place of research/primshorts_1126/cells_live.json."},
                       **cT), open(HERE + "/cells_candidate_UNVALIDATED.json", "w"), indent=1)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    print(json.dumps(res, indent=1))
    print(H[["cell", "primary_A4", "n_fit_half", "n_score_half", "in_mean_absE", "realised_R", "E_frozen", "E_frozen_lo", "E_frozen_hi",
             "E_frozen_t", "E_refit", "E_refit_lo", "E_refit_hi", "E_refit_t", "refit_closer"]].round(4).to_string())
    print(C[["cell", "a_frozen", "b_frozen", "n_frozen", "a_allTEST", "b_allTEST", "n_allTEST", "a_h1", "b_h1", "n_h1", "a_h2", "b_h2", "n_h2",
             "pred_frozen_at_FITw", "pred_allTEST_at_FITw", "pred_h1_at_FITw", "pred_h2_at_FITw"]].round(4).to_string())


if __name__ == "__main__":
    main()
