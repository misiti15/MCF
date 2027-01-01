"""Educational only - not financial advice.

KH-10 analyst A, lane A (ADDED RECALL), DEV block only.
Bar study on Live session bars with live-ingested news stamps. No trade, no R, no cost line.
Opens ONLY universe10_dev.parquet. Never opens locked/ or any holdout / purge file.

Registered lane-A configurations scored here on DEV (23): A1, A2, DA1, DA2, DA3, DA4 x4, DA5 x8, DA6, DA7, DA8,
DA9, DA10, DA11.  Controls (not configurations): within-session shuffle of hl_any (20 seeds).
Side check (not a configuration, Amendment 1b): A1 / A2 on y1530.

Every DEV-fitted row is leave-one-session-out (weight fitted on the other DEV sessions).
Run:  /home/user/kh10-scratch/venv/bin/python code/analyst_a_recall.py
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys

import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

warnings.filterwarnings("ignore", category=FutureWarning)  # sklearn: C renamed, same fit
SCR = "/home/user/kh10-scratch"
SRC = os.path.join(SCR, "universe10_dev.parquet")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "analyst_a")
os.makedirs(OUT, exist_ok=True)

assert "locked" not in SRC and "holdout" not in SRC and "purge" not in SRC
NINE = ["atr_pct_pr", "ladv_pr", "prng_pr", "rr5_pr", "pdv_pr", "gap_pr", "or20_pr", "rvol20_pr", "fo20_pr"]
T_GATED, T_LEAD, T_DEV = 2.40, 1.71, 2.92


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def fit_lr(X, y):  # KH-04 fit_lr: plain L2, C = 1.0, lbfgs, no re-weighting, no search
    m = LogisticRegression(C=1.0, max_iter=2000, tol=1e-8)
    m.fit(np.asarray(X, float), np.asarray(y, int))
    return m


def day_t(x):  # mcf/analytics/robust.py day_t
    x = np.asarray(x, float); n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def nw_t(x, L=3):  # carry t: Newey-West (Bartlett), 3 session lags (PREREG section 7)
    x = np.asarray(x, float); n = len(x)
    if n <= 2:
        return 0.0
    e = x - x.mean(); v = (e @ e) / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def topk(df, score, k):
    """Boolean mask: the k highest-scored eligible names per session, ties A-Z."""
    t = pd.DataFrame({"session": df.session.values, "symbol": df.symbol.values, "s": np.asarray(score, float)},
                     index=df.index)
    t = t.sort_values(["session", "s", "symbol"], ascending=[True, False, True], kind="mergesort")
    r = t.groupby("session").cumcount()
    return (r < k).reindex(df.index).values


def recall_of(df, mask, ycol="y", den=None):
    """Per-session recall in points: movers inside the list / movers that session."""
    y = df[ycol].astype(float).values
    hit = pd.Series(y * mask, index=df.session.values).groupby(level=0).sum()
    tot = pd.Series(y, index=df.session.values).groupby(level=0).sum() if den is None else den
    return 100.0 * hit / tot.reindex(hit.index)


def loso_score(df, cols, ycol="y"):
    """Leave-one-session-out decision scores + per-fold coefficients."""
    out = pd.Series(np.nan, index=df.index)
    folds = []
    X = df[cols].astype(float).values; y = df[ycol].astype(int).values; ses = df.session.values
    for s in sorted(df.session.unique()):
        te = ses == s
        m = fit_lr(X[~te], y[~te])
        out[df.index[te]] = m.decision_function(X[te])
        folds.append({"held_out": s, "intercept": float(m.intercept_[0]), **{c: float(v) for c, v in zip(cols, m.coef_[0])}})
    return out.values, folds


def full_fit(df, cols, ycol="y"):
    m = fit_lr(df[cols].astype(float).values, df[ycol].astype(int).values)
    return {"intercept": float(m.intercept_[0]), "coef": {c: float(v) for c, v in zip(cols, m.coef_[0])},
            "n": int(len(df)), "sessions": int(df.session.nunique()), "y_sum": int(df[ycol].sum())}


def reorder_mask(df, base_rank, pool, keep, flag="hl_any"):
    """A2 form: top `pool` by the baseline rank; flagged names first, each group in baseline order; keep `keep`.
    pool = None -> no limit (DA11)."""
    t = pd.DataFrame({"session": df.session.values, "r": base_rank, "f": df[flag].astype(bool).values}, index=df.index)
    if pool is not None:
        t = t[t.r <= pool]
    t = t.sort_values(["session", "f", "r"], ascending=[True, False, True], kind="mergesort")
    pos = t.groupby("session").cumcount()
    return (pos < keep).reindex(df.index).fillna(False).astype(bool).values


ROWS = []
PER = {}


def row(cfg, label, v, n, level=None, base=None, note="", counted=True):
    """v = per-session series of paired differences (points)."""
    v = pd.Series(v).dropna().sort_index()
    x = v.values; k = len(x)
    srt = np.sort(x)[::-1]
    tot = x.sum()
    best = v.idxmax()
    r = dict(cfg=cfg, label=label, block="DEV", n=int(n), sessions=k, mean=float(x.mean()),
             level=None if level is None else float(level), base=None if base is None else float(base),
             wo_best=float(srt[1:].mean()) if k > 1 else np.nan,
             wo_top2=float(srt[2:].mean()) if k > 2 else np.nan,
             best_day=str(best), best_day_val=float(srt[0]),
             best_day_share=float(srt[0] / tot) if tot > 0 else np.nan,
             day_t=day_t(x), carry_t=nw_t(x), pos_days=int((x > 0).sum()), neg_days=int((x < 0).sum()),
             zero_days=int((x == 0).sum()), sd=float(x.std(ddof=1)) if k > 1 else np.nan,
             worst_day=float(srt[-1]), note=note, counted=counted)
    ROWS.append(r); PER[cfg] = v
    return r


def main():
    U = pd.read_parquet(SRC)
    assert set(U.block10.unique()) == {"dev"} or U.session.max() <= "2026-11-10", U.block10.unique()
    assert U.session.min() >= "2026-10-20" and U.session.max() <= "2026-11-10" and U.session.nunique() == 16
    U = U.sort_values(["session", "symbol"]).reset_index(drop=True)
    for c in ["hl_any", "hl_strict", "hl_on", "hl_pm", "hl_open", "hl_res", "hl_other", "hl_fresh", "hl_any_shift5",
              "y", "y_pct", "y1530", "common"]:
        U[c] = U[c].astype(float)
    U["hl_n"] = U["hl_n"].astype(float)
    U["hlxs9"] = U.hl_any * U.s9
    N = len(U); S = sorted(U.session.unique())
    meta = {"src": SRC, "src_sha256_12": sha(SRC)[:12], "rows": N, "sessions": len(S), "movers_y": int(U.y.sum()),
            "hl_any_rows": int(U.hl_any.sum()), "missing_nine": int(U[[c.replace("_pr", "_miss") for c in NINE]].sum().sum())}
    print("META", json.dumps(meta))

    top_s9 = {k: topk(U, U.s9, k) for k in (25, 50, 100, 200)}
    assert (top_s9[50] == (U.s9_rank <= 50).values).all(), "s9 top-50 differs from builder's s9_rank"
    r_s9 = {k: recall_of(U, top_s9[k]) for k in (25, 50, 100)}

    # ---------- A1 (LOSO) ----------
    sc_S1, folds_S1 = loso_score(U, ["s9", "hl_any"])
    top_S1 = {k: topk(U, sc_S1, k) for k in (25, 50, 100)}
    r_S1 = {k: recall_of(U, top_S1[k]) for k in (25, 50, 100)}
    a1 = r_S1[50] - r_s9[50]
    row("A1", "recall@50(S1) - recall@50(s9), LOSO weight", a1, N, r_S1[50].mean(), r_s9[50].mean(), "GATED (holdout only)")
    full_S1 = full_fit(U, ["s9", "hl_any"])
    ratio = full_S1["coef"]["hl_any"] / full_S1["coef"]["s9"]
    fr = pd.DataFrame(folds_S1); fr["ratio_c_over_b"] = fr.hl_any / fr.s9
    fr.to_csv(os.path.join(OUT, "a1_loso_folds.csv"), index=False)

    # ---------- A2 (no fitted number) ----------
    m_a2 = reorder_mask(U, U.s9_rank.values, 100, 50)
    a2 = recall_of(U, m_a2) - r_s9[50]
    row("A2", "re-order: top 100 by s9, headline first, keep 50", a2, N, recall_of(U, m_a2).mean(), r_s9[50].mean(), "GATED (holdout only)")

    # ---------- DA1 both arms refitted (LOSO) ----------
    sc9, _ = loso_score(U, NINE); sc9h, f_da1 = loso_score(U, NINE + ["hl_any"])
    rb, rh = recall_of(U, topk(U, sc9, 50)), recall_of(U, topk(U, sc9h, 50))
    row("DA1", "refit nine facts + hl_any vs refit nine facts, @50", rh - rb, N, rh.mean(), rb.mean(), "weak-baseline guard")
    full_DA1b, full_DA1h = full_fit(U, NINE), full_fit(U, NINE + ["hl_any"])

    # ---------- DA2 tree baseline t9 in the A1 form ----------
    sct, f_da2 = loso_score(U, ["t9", "hl_any"])
    rt9 = recall_of(U, topk(U, U.t9, 50)); rt9h = recall_of(U, topk(U, sct, 50))
    row("DA2", "t9 + hl_any vs t9, @50", rt9h - rt9, N, rt9h.mean(), rt9.mean(), "stronger learner")
    full_DA2 = full_fit(U, ["t9", "hl_any"])

    # ---------- DA3 interaction ----------
    sci, f_da3 = loso_score(U, ["s9", "hl_any", "hlxs9"])
    ri = recall_of(U, topk(U, sci, 50))
    row("DA3", "S1 + hl_any x s9 vs s9, @50", ri - r_s9[50], N, ri.mean(), r_s9[50].mean(), "interaction")
    full_DA3 = full_fit(U, ["s9", "hl_any", "hlxs9"])

    # ---------- DA4 other list lengths ----------
    for k, pool in ((25, 50), (100, 200)):
        row(f"DA4-A1@{k}", f"A1 form at recall@{k}", r_S1[k] - r_s9[k], N, r_S1[k].mean(), r_s9[k].mean())
        mk = reorder_mask(U, U.s9_rank.values, pool, k)
        row(f"DA4-A2@{k}", f"A2 form: top {pool} by s9, keep {k}", recall_of(U, mk) - r_s9[k], N, recall_of(U, mk).mean(), r_s9[k].mean())

    # ---------- DA5 the 8 other facts in the A1 form ----------
    full_DA5 = {}
    for f in ["hl_strict", "hl_on", "hl_pm", "hl_open", "hl_n", "hl_res", "hl_other", "hl_fresh"]:
        D = U[U.fresh_defined.astype(bool)] if f == "hl_fresh" else U
        sc, _ = loso_score(D, ["s9", f])
        rf, rb_ = recall_of(D, topk(D, sc, 50)), recall_of(D, topk(D, D.s9, 50))
        ff = full_fit(D, ["s9", f]); full_DA5[f] = ff
        row(f"DA5-{f}", f"s9 + {f} vs s9, @50", rf - rb_, len(D), rf.mean(), rb_.mean(),
            f"flag rows {int((D[f] > 0).sum())}; full-DEV c/b {ff['coef'][f] / ff['coef']['s9']:.3f}")

    # ---------- DA6 % label (same S1 and s9 lists, recall counted against y_pct; no new weight) ----------
    rp1, rp0 = recall_of(U, top_S1[50], "y_pct"), recall_of(U, top_s9[50], "y_pct")
    row("DA6", "A1 lists against y_pct", rp1 - rp0, N, rp1.mean(), rp0.mean(), "% label; weight fitted on y")

    # ---------- DA7 common-stock movers ----------
    U["y_common"] = U.y * U.common
    rc1, rc0 = recall_of(U, top_S1[50], "y_common"), recall_of(U, top_s9[50], "y_common")
    row("DA7", "A1 lists, recall over common-stock movers", rc1 - rc0, N, rc1.mean(), rc0.mean(),
        f"common movers {int(U.y_common.sum())} of {int(U.y.sum())}")

    # ---------- DA8 shifted-day placebo ----------
    D8 = U[U.shift5_defined.astype(bool)]
    sc8, _ = loso_score(D8, ["s9", "hl_any_shift5"])
    r8, r8b = recall_of(D8, topk(D8, sc8, 50)), recall_of(D8, topk(D8, D8.s9, 50))
    full_DA8 = full_fit(D8, ["s9", "hl_any_shift5"])
    row("DA8", "PLACEBO s9 + hl_any of 5 sessions earlier vs s9, @50", r8 - r8b, len(D8), r8.mean(), r8b.mean(),
        f"flag rows {int(D8.hl_any_shift5.sum())}; full-DEV c/b {full_DA8['coef']['hl_any_shift5'] / full_DA8['coef']['s9']:.3f}")
    # A1 on the same 11 sessions, for the W5 ratio (not a new configuration: a sub-row of A1)
    a1_11 = a1[a1.index >= "2026-10-27"]

    # ---------- DA9 next-session carry ----------
    D9 = U[U.next_in_block.astype(bool)].copy()
    tot_next = U.groupby("session").y.sum()
    nxt = {s: S[i + 1] for i, s in enumerate(S[:-1])}
    den9 = pd.Series({s: tot_next[nxt[s]] for s in sorted(D9.session.unique())})
    D9["y_n"] = D9.y_next.astype(float).fillna(0.0)
    m1 = pd.Series(top_S1[50], index=U.index).reindex(D9.index).values
    m0 = pd.Series(top_s9[50], index=U.index).reindex(D9.index).values
    r91, r90 = recall_of(D9, m1, "y_n", den9), recall_of(D9, m0, "y_n", den9)
    row("DA9", "today's S1 top 50 on NEXT session's movers minus s9's", r91 - r90, len(D9), r91.mean(), r90.mean(),
        "15 sessions with a next DEV session; denominator = next session's movers")

    # ---------- DA11 extreme re-order ----------
    m11 = reorder_mask(U, U.s9_rank.values, None, 50)
    row("DA11", "all headline names first in s9 order, keep 50", recall_of(U, m11) - r_s9[50], N, recall_of(U, m11).mean(), r_s9[50].mean())

    # ---------- DA10 levels and the swap count ----------
    g = U.groupby("session")
    nE, ny = g.size(), g.y.sum()
    lev = pd.DataFrame({"n_E": nE, "movers": ny,
                        "hits_s9": pd.Series(U.y.values * top_s9[50], index=U.session.values).groupby(level=0).sum(),
                        "hits_S1": pd.Series(U.y.values * top_S1[50], index=U.session.values).groupby(level=0).sum(),
                        "hits_A2": pd.Series(U.y.values * m_a2, index=U.session.values).groupby(level=0).sum(),
                        "swapped": pd.Series((top_S1[50] & ~top_s9[50]).astype(int), index=U.session.values).groupby(level=0).sum(),
                        "swapped_A2": pd.Series((m_a2 & ~top_s9[50]).astype(int), index=U.session.values).groupby(level=0).sum(),
                        "in_hits": pd.Series(U.y.values * (top_S1[50] & ~top_s9[50]), index=U.session.values).groupby(level=0).sum(),
                        "out_hits": pd.Series(U.y.values * (~top_S1[50] & top_s9[50]), index=U.session.values).groupby(level=0).sum(),
                        "hl_in_s9top50": pd.Series(U.hl_any.values * top_s9[50], index=U.session.values).groupby(level=0).sum(),
                        "hl_in_S1top50": pd.Series(U.hl_any.values * top_S1[50], index=U.session.values).groupby(level=0).sum(),
                        "hl_in_s9top100": pd.Series(U.hl_any.values * top_s9[100], index=U.session.values).groupby(level=0).sum()})
    lev["recall_s9"] = 100 * lev.hits_s9 / lev.movers; lev["recall_S1"] = 100 * lev.hits_S1 / lev.movers
    lev["recall_random"] = 100 * 50 / lev.n_E
    lev["prec_s9"] = 100 * lev.hits_s9 / 50; lev["prec_S1"] = 100 * lev.hits_S1 / 50; lev["prec_random"] = 100 * lev.movers / lev.n_E
    lev["A1"] = a1; lev["A2"] = a2
    lev.to_csv(os.path.join(OUT, "da10_levels_per_session.csv"))
    row("DA10", "levels: recall@50(s9) - random (50/eligible)", lev.recall_s9 - lev.recall_random, N, lev.recall_s9.mean(), lev.recall_random.mean(),
        f"precision@50 s9 {lev.prec_s9.mean():.2f} / S1 {lev.prec_S1.mean():.2f} / random {lev.prec_random.mean():.2f}; "
        f"names swapped per session {lev.swapped.mean():.2f} (A2 {lev.swapped_A2.mean():.2f})")

    # ---------- controls: within-session shuffle of hl_any, 20 seeds (not configurations) ----------
    ses_idx = [np.where(U.session.values == s)[0] for s in S]
    sh_ref, sh_fix, sh_a2 = [], [], []
    y = U.y.values
    for seed in range(20):
        rng = np.random.default_rng(1000 + seed)
        h = U.hl_any.values.copy()
        for ix in ses_idx:
            h[ix] = rng.permutation(h[ix])
        T = U[["session", "symbol", "s9", "y", "s9_rank"]].copy(); T["hl_any"] = h
        sc, _ = loso_score(T, ["s9", "hl_any"])                       # (i) weight refitted on the shuffled flag
        sh_ref.append((recall_of(T, topk(T, sc, 50)) - r_s9[50]).values)
        sh_fix.append((recall_of(T, topk(T, T.s9 + ratio * h, 50)) - r_s9[50]).values)   # (ii) real full-DEV ratio
        sh_a2.append((recall_of(T, reorder_mask(T, T.s9_rank.values, 100, 50)) - r_s9[50]).values)
    sh_ref, sh_fix, sh_a2 = np.array(sh_ref), np.array(sh_fix), np.array(sh_a2)

    def sh_stats(a):
        return {"mean": float(a.mean()), "sd_per_session_pooled": float(a.std(ddof=1)),
                "sd_of_seed_means": float(a.mean(axis=1).std(ddof=1)),
                "seed_mean_min": float(a.mean(axis=1).min()), "seed_mean_max": float(a.mean(axis=1).max())}
    shuffle = {"A1_refit_weight": sh_stats(sh_ref), "A1_real_ratio": sh_stats(sh_fix), "A2_reorder": sh_stats(sh_a2),
               "A1_real_rank_vs_seeds_ge": int((sh_fix.mean(axis=1) >= a1.mean()).sum()),
               "A2_real_rank_vs_seeds_ge": int((sh_a2.mean(axis=1) >= a2.mean()).sum()), "seeds": 20}

    def mde(sd, n, t):
        return (t + 0.86) * sd / math.sqrt(n)
    sds = {"A1 real sd (DEV, 16 sessions)": float(a1.std(ddof=1)), "A1 shuffle sd, real ratio": shuffle["A1_real_ratio"]["sd_per_session_pooled"],
           "A1 shuffle sd, refitted weight": shuffle["A1_refit_weight"]["sd_per_session_pooled"],
           "A2 real sd (DEV)": float(a2.std(ddof=1)), "A2 shuffle sd": shuffle["A2_reorder"]["sd_per_session_pooled"]}
    mde_tab = [{"sd_source": k, "sd": v, "MDE_dev16_t2.40": mde(v, 16, T_GATED), "MDE_dev16_t1.71": mde(v, 16, T_LEAD),
                "MDE_ho24_t2.40": mde(v, 24, T_GATED), "MDE_ho24_t1.71": mde(v, 24, T_LEAD)} for k, v in sds.items()]

    # ---------- side check y1530 (Amendment 1b; NOT a configuration) ----------
    side = {}
    for nm, m in (("A1", top_S1[50]), ("A2", m_a2)):
        d = recall_of(U, m, "y1530") - recall_of(U, top_s9[50], "y1530")
        side[nm] = {"mean": float(d.mean()), "day_t": day_t(d.values), "carry_t": nw_t(d.values), "sessions": int(len(d))}

    # ---------- write ----------
    R = pd.DataFrame(ROWS)
    R.to_csv(os.path.join(OUT, "lane_a_dev_rows.csv"), index=False)
    pd.DataFrame(PER).to_csv(os.path.join(OUT, "lane_a_dev_per_session.csv"))
    cand = {"note": "Educational only - not financial advice. Analyst A's CANDIDATE full-DEV fits (16 sessions; 11 for hl_fresh / DA8). "
                    "The freeze script writes the binding frozen/coefs.json; this file is the cross-check.",
            "fit": "sklearn LogisticRegression(C=1.0, max_iter=2000, tol=1e-8) on raw s9 (logit) and the 0/1 flag, target y",
            "S1": full_S1, "S1_ratio_c_over_b": ratio, "DA1_nine": full_DA1b, "DA1_nine_plus_hl": full_DA1h, "DA2_t9": full_DA2,
            "DA3": full_DA3, "DA5": full_DA5, "DA8": full_DA8}
    with open(os.path.join(OUT, "candidate_coefs.json"), "w") as f:
        json.dump(cand, f, indent=1)
    summ = {"meta": meta, "configs_scored_dev": int(R.counted.sum()), "config_ids": R.cfg.tolist(),
            "A1_on_11_sessions_from_1027": {"mean": float(a1_11.mean()), "day_t": day_t(a1_11.values)},
            "loso_ratio_min_max": [float(fr.ratio_c_over_b.min()), float(fr.ratio_c_over_b.max())],
            "loso_c_min": float(fr.hl_any.min()), "shuffle": shuffle, "mde": mde_tab, "side_check_y1530": side,
            "swap": {k: float(lev[k].mean()) for k in ["swapped", "swapped_A2", "in_hits", "out_hits", "hl_in_s9top50", "hl_in_S1top50", "hl_in_s9top100"]},
            "swap_totals": {"in_names": int(lev.swapped.sum()), "in_hits": int(lev.in_hits.sum()), "out_hits": int(lev.out_hits.sum())},
            "script_sha256_12": sha(os.path.abspath(__file__))[:12]}
    with open(os.path.join(OUT, "lane_a_dev_summary.json"), "w") as f:
        json.dump(summ, f, indent=1)

    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_colwidth", 60)
    print("\nMDE LINE (printed before any cell mean)"); print(pd.DataFrame(mde_tab).round(3).to_string(index=False))
    print("\nSHUFFLE", json.dumps(shuffle, indent=1))
    print("\nS1 full-DEV fit", json.dumps(full_S1), "ratio c/b", round(ratio, 4))
    print("LOSO folds\n", fr.round(4).to_string(index=False))
    print("\nROWS\n", R[["cfg", "n", "sessions", "mean", "level", "base", "wo_best", "wo_top2", "best_day", "best_day_share",
                        "day_t", "carry_t", "pos_days", "neg_days", "zero_days", "sd", "worst_day"]].round(3).to_string(index=False))
    print("\nNOTES\n", R[["cfg", "note"]].to_string(index=False))
    print("\nLEVELS\n", lev.round(2).to_string())
    print("\nSIDE y1530", json.dumps(side)); print("A1 on 11 sessions", summ["A1_on_11_sessions_from_1027"])
    print("swap", summ["swap"], summ["swap_totals"])
    print("configs scored on DEV:", summ["configs_scored_dev"])


if __name__ == "__main__":
    sys.exit(main())
