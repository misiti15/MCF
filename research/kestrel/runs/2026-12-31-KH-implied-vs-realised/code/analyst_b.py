# Educational only — not financial advice
"""KH-09 analyst B (WHO) — DEV ONLY. Fits the lane-B rankers, scores DEV-score, writes the freeze file.

Reads ONLY universe09_dev.parquet and outcomes09_dev.parquet (never a *_holdout or un-suffixed file).
Source: bar study (2-year history bars + Alpaca option bars, DEV 2025-04-07..2026-05-21). Not Live trades, not
a 2-year backtest. Recall / precision only: no trade and no cost line in this lane.

Steps: (1) fit every ranker on DEV-fit (100 sessions) -> weights "dev_fit"; (2) score DEV-score (175 sessions)
with holdout_B.score_block (the SAME code the holdout run uses); (3) post-hoc cuts, labelled and counted;
(4) refit every ranker on all 280 DEV sessions -> weights "all280" (PREREG: holdout weights) and write
results/frozen_B.json. Logistic, L2 C = 1.0, no search (KH-04 fit_lr).

Run: /home/user/kh09-scratch/venv/bin/python code/analyst_b.py --data /home/user/kh09-scratch --out results
"""
import argparse, hashlib, json, math, os, sys, warnings
warnings.filterwarnings("ignore", category=FutureWarning)
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import holdout_B as H


def fit_lr(X, y):  # KH-04 analyst_a_who.fit_lr, unchanged
    return LogisticRegression(C=1.0, max_iter=2000, tol=1e-8).fit(X, y)


def fit_w(d, cols):
    m = fit_lr(d[cols].to_numpy(float), d.y.to_numpy(int))
    return dict(cols=list(cols), intercept=float(m.intercept_[0]), coef={c: float(v) for c, v in zip(cols, m.coef_[0])},
                fit_rows=int(len(d)), fit_sessions=int(d.session.nunique()), fit_movers=int(d.y.sum()))


def fit_all(d):
    """Every lane-B ranker on the sessions in d (E950 rows; OPTV rankers use the OPTV rows only)."""
    o = d[d.optv].copy()
    W = {"F9o": fit_w(o, H.F9P), "F9o_IM": fit_w(o, H.F9P + H.IMF), "F9o_STALE": fit_w(o, H.F9P + H.STF),
         "E_F9": fit_w(d, H.F9P), "E_MARK": fit_w(d, H.F9P + ["mark"]), "E_MARK_IM": fit_w(d, H.F9P + H.EMF),
         "NOISE": {}}
    for sd in range(H.N_SEEDS):
        o["noise"] = H.noise_col(o, sd)
        W["NOISE"][str(sd)] = fit_w(o, H.F9P + ["noise"])
    # post-hoc rankers (labelled; never gated)
    W["PH_F9o_imatr"] = fit_w(o, H.F9P + ["im_atr_o"]); W["PH_F9o_imrel"] = fit_w(o, H.F9P + ["im_rel_o"])
    return W


def auc_by_session(o, score):
    """Per-session AUC (probability a mover outranks a non-mover), ties 0.5."""
    out = {}
    t = pd.DataFrame({"session": o.session.values, "y": o.y.values, "s": np.asarray(score, float)})
    for s, g in t.groupby("session"):
        n1 = int(g.y.sum()); n0 = len(g) - n1
        if n1 == 0 or n0 == 0:
            continue
        r = g.s.rank(method="average")
        out[s] = (r[g.y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
    return pd.Series(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="/home/user/kh09-scratch")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    df, shas = H.load(a.data, "_dev")
    assert df.session.max() <= "2026-05-21" and set(df.split.unique()) == {"dev"}
    fit = df[df.dev_part == "fit"]; sc = df[df.dev_part == "score"].reset_index(drop=True)
    assert fit.session.max() < "2025-09-02" and sc.session.min() >= "2025-09-09"
    assert fit.session.nunique() == 100 and sc.session.nunique() == 175 and df.session.nunique() == 280

    W_fit = fit_all(fit)
    o_sc = sc[sc.optv]
    med = float(o_sc[o_sc.flag].im_atr.median())      # DB6: DEV-score median of im_atr inside L50 n OPTV
    frozen = {"note": "Educational only — not financial advice",
              "what": "KH-09 lane B (WHO) freeze: every parameter holdout_B.py needs. Written from DEV files only.",
              "source": "bar study: 2-year history bars + Alpaca option bars, DEV 2025-04-07..2026-05-21",
              "rules": {"sub_universe": "OPTV(s) = valid 09:50 straddle", "min_movers": H.MIN_MOVERS, "list": H.LIST_N,
                        "K_prop": "max(5, floor(50 * OPTV(s) / E950(s) + 0.5))", "ties": "A-Z",
                        "option_fact_ranks": "KH-04 pct_rank inside OPTV(s), missing -> 0.5",
                        "DB4_non_OPTV_rows": "mark 0, option facts 0.5",
                        "DB7_noise": "im_atr percentiles permuted inside the session, numpy default_rng([seed, yyyymmdd]), seeds 0..19",
                        "DB9_DB10": "same weights; rows removed before ranking; option-fact ranks not recomputed; K(s) and >= 5 movers recomputed",
                        "t_bar_dev": H.DEV_T_BAR, "t_bar_holdout": H.HOLD_T_BAR, "floor_points": H.FLOOR_PTS,
                        "verdict_cell": "B2 (median OPTV on DEV-score under 200: 'list too large' rule)"},
              "db6_im_atr_median": med,
              "weights": {"dev_fit": W_fit, "all280": fit_all(df)},
              "dev_input_sha256": shas}
    frozen["weights_sha256"] = hashlib.sha256(json.dumps(frozen["weights"], sort_keys=True).encode()).hexdigest()
    json.dump(frozen, open(os.path.join(a.out, "frozen_B.json"), "w"), indent=1)

    R, ps = H.score_block(sc, W_fit, frozen, "DEV-score (weights fitted on DEV-fit)", by_tier=False, earnings=False)
    R["source"] = frozen["source"] + "; not Live trades, not a 2-year backtest"
    print("Educational only — not financial advice"); print(R["source"])
    H.print_block(R, H.DEV_T_BAR)
    print("\nCoefficients (DEV-fit):")
    for k in ["F9o", "F9o_IM", "F9o_STALE", "E_MARK", "E_MARK_IM"]:
        w = W_fit[k]
        print(f"  {k} (rows {w['fit_rows']}, movers {w['fit_movers']}): intercept {w['intercept']:+.3f} | " +
              " | ".join(f"{c} {v:+.3f}" for c, v in w["coef"].items()))
    nz = pd.Series([W_fit["NOISE"][str(i)]["coef"]["noise"] for i in range(H.N_SEEDS)])
    print(f"  noise coefficient over 20 seeds: mean {nz.mean():+.3f}, sd {nz.std(ddof=1):.3f}, range {nz.min():+.3f}..{nz.max():+.3f}")

    # ------------------------------------------------------------------ post-hoc (labelled, counted, never gated)
    o = sc[sc.optv].copy(); f = H.frame(o)
    s9, sim = H.lin(o, W_fit["F9o"]), H.lin(o, W_fit["F9o_IM"])
    PH = []
    for k in (10, 25):                                                  # PH1, PH2
        d, _ = H.diff_cell(o, f, sim, s9, k, f"PH recall@{k} F9o+IM - F9o"); PH.append(d)
    for key, nm in [("PH_F9o_imatr", "PH F9o + im_atr only"), ("PH_F9o_imrel", "PH F9o + im_rel only")]:  # PH3, PH4
        d, _ = H.diff_cell(o, f, H.lin(o, W_fit[key]), s9, f.K, f"{nm} - F9o @K"); PH.append(d)
    a9, ai = auc_by_session(o, s9), auc_by_session(o, sim)              # PH5
    keep = f.index[f.keep]
    PH.append(H.stats(100 * (ai - a9).loc[keep], n=f.movers.loc[keep].sum(), cell="PH AUC x 100, F9o+IM - F9o",
                      recall_new=float(100 * ai.loc[keep].mean()), recall_base=float(100 * a9.loc[keep].mean())))
    aa = auc_by_session(o, o.im_atr_o.to_numpy()); ar = auc_by_session(o, o.im_rel_o.to_numpy())
    PH.append(H.stats(100 * (aa - 0.5).loc[keep], n=f.movers.loc[keep].sum(), cell="PH AUC x 100 of im_atr alone, minus 50",
                      recall_new=float(100 * aa.loc[keep].mean()), recall_base=50.0))
    PH.append(H.stats(100 * (ar - 0.5).loc[keep], n=f.movers.loc[keep].sum(), cell="PH AUC x 100 of im_rel alone, minus 50",
                      recall_new=float(100 * ar.loc[keep].mean()), recall_base=50.0))
    # PH6: B2 on ALL sessions with >= 1 mover (no >= 5 rule): does the session filter matter
    f1 = f.copy(); f1["keep"] = f1.movers >= 1
    d, _ = H.diff_cell(o, f1, sim, s9, f1.K, "PH B2 on every session with >= 1 mover in OPTV"); PH.append(d)
    # PH7: KH-04 L50 as a third reference: of OPTV movers, share inside the frozen all-universe L50
    fl = o[o.flag].groupby("session").y.sum().reindex(f.index).fillna(0)
    PH.append(H.stats((100 * fl / f.movers).loc[keep], n=f.movers.loc[keep].sum(),
                      cell="PH level: OPTV movers inside the frozen L50 (all-universe list), %", unit="%"))
    print("\nPOST-HOC (exploratory, counted, cannot be a finalist):")
    print("cell | n | sessions | new | base | mean | w/o best | w/o top2 | best-day share | day t | carry t")
    for r in PH:
        bs = r["best_day_share"]
        print(f"{r['cell']} | {r['n']} | {r['sessions']} | {r.get('recall_new', float('nan')):.2f} | {r.get('recall_base', float('nan')):.2f} | "
              f"{H.fmt(r['mean'])} | {H.fmt(r['wo_best'])} | {H.fmt(r['wo_top2'])} | {'n/a' if not np.isfinite(bs) else f'{100 * bs:.0f}%'} | "
              f"{H.fmt(r['day_t'])} | {H.fmt(r['carry_t'])}")
    R["posthoc"] = PH
    R["coef_dev_fit"] = {k: W_fit[k] for k in W_fit if k != "NOISE"}
    R["configs"] = dict(registered_scored_on_dev=10, registered_holdout_only=2, registered_total=12, posthoc=11, extra_list_size_readings=5)
    R["note"] = "Educational only — not financial advice"
    json.dump(R, open(os.path.join(a.out, "analyst_B_dev.json"), "w"), indent=1, default=str)
    pd.DataFrame(ps).to_csv(os.path.join(a.out, "analyst_B_dev_per_session.csv"))
    print("\nfrozen:", os.path.join(a.out, "frozen_B.json"), "weights sha256", frozen["weights_sha256"][:12], "DB6 median", med)


if __name__ == "__main__":
    main()
