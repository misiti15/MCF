# Educational only — not financial advice
"""KH-10 statistics skeptic, part 2: is frozen s9 a fair baseline or a straw man on the HOLDOUT?  Would another
headline weight have worked?  All DESCRIPTIVE and post-hoc (run after the holdout was scored; no verdict changes).

Bar study on Live session bars (2-year history bars for the pre-live fits) with live-ingested news stamps.
No trade, no R, no cost line.  Own code; no import from analyst_*.py / holdout.py.

  1  baselines: frozen s9; the same logistic refitted on (R1) 2025-04-07..2026-05-21 [reproduction],
     (R2) 2025-04-07..2026-10-16, (R3) 2026-06-01..2026-10-16, (R4) R2's span + DEV, (R5) DEV only; tree t9.
     recall@50 on the HOLDOUT of each, paired against s9; then the A1 form on each (headline weight fitted on DEV).
  2  s9 recall@50 by month, pre-live to HOLDOUT (drift of the baseline).
  3  the headline weight: A1 on the HOLDOUT for fixed ratios c/b, the in-sample HOLDOUT fit and the
     leave-one-session-out HOLDOUT fit (upper bounds, never results).
Never reads a session before 2025-03-31 or after 2026-12-23 (asserted).
"""
from __future__ import annotations

import json
import math
import os
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
OUT = os.path.join(RUN, "skeptic_stats")
SCR = "/home/user/kh10-scratch"
NINE = ["atr_pct_pr", "ladv_pr", "prng_pr", "rr5_pr", "pdv_pr", "gap_pr", "or20_pr", "rvol20_pr", "fo20_pr"]
EXTRA = []

A = pd.read_parquet(f"{SCR}/work/u_all.parquet", columns=["session", "symbol", "block10", "s9", "t9", "y"] + NINE)
assert A.session.min() >= "2025-03-31" and A.session.max() <= "2026-12-23"
A = A.sort_values(["session", "symbol"]).reset_index(drop=True)
U = pd.read_parquet(f"{SCR}/locked/universe10_holdout.parquet").sort_values(["session", "symbol"]).reset_index(drop=True)
D = pd.read_parquet(f"{SCR}/universe10_dev.parquet").sort_values(["session", "symbol"]).reset_index(drop=True)
KH04 = json.load(open(f"{RUN}/../2026-12-30-KH-repeat-movers/frozen/ranker_coefs.json"))["holdout"]["main"]["B"]


def lr(X, y):
    return LogisticRegression(C=1.0, max_iter=2000, tol=1e-8).fit(np.asarray(X, float), np.asarray(y, int))


def top_mask(df, score, k=50):
    s = df.session.to_numpy()
    uniq, code = np.unique(s, return_inverse=True)
    score = np.asarray(score, float)
    m = np.zeros(len(df), bool)
    for c in range(len(uniq)):
        ix = np.nonzero(code == c)[0]
        m[ix[np.argsort(-score[ix], kind="stable")][:k]] = True
    return m


def recall(df, mask):
    y = df.y.to_numpy(float)
    g = pd.DataFrame({"s": df.session.to_numpy(), "h": y * mask, "y": y}).groupby("s")
    return 100 * g.h.sum() / g.y.sum()


def nw_t(x, L=3):
    x = np.asarray(x, float); n = len(x); e = x - x.mean(); v = e @ e / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def st(v):
    x = v.dropna().sort_index().to_numpy(float); n = len(x); srt = np.sort(x)[::-1]; tot = x.sum(); sd = x.std(ddof=1)
    return dict(sessions=n, mean=x.mean(), wo_best=srt[1:].mean(), wo_top2=srt[2:].mean(), best_share=(srt[0] / tot if tot > 0 else np.nan),
                best_day=v.idxmax(), day_t=(x.mean() / (sd / math.sqrt(n)) if sd > 0 else 0.0), carry_t=nw_t(x), pos=int((x > 0).sum()), neg=int((x < 0).sum()))


# ------------------------------------------------------------------------------------------- 1. baselines
spans = {"R1 refit 2025-04-07..2026-05-21 (reproduction of s9)": A[(A.session >= "2025-04-07") & (A.session <= "2026-05-21")],
         "R2 refit 2025-04-07..2026-10-16": A[(A.session >= "2025-04-07") & (A.session <= "2026-10-16")],
         "R3 refit 2026-06-01..2026-10-16 (recent only)": A[(A.session >= "2026-06-01") & (A.session <= "2026-10-16")],
         "R4 refit 2025-04-07..2026-10-16 + DEV": A[((A.session >= "2025-04-07") & (A.session <= "2026-10-16")) | (A.block10 == "dev")],
         "R5 refit DEV only (= DA1 baseline arm)": A[A.block10 == "dev"]}
r9 = recall(U, top_mask(U, U.s9))
rows, coefs = [], {}
hlU, hlD = U.hl_any.to_numpy(float), D.hl_any.to_numpy(float)


def a1_form(score_dev, score_hold, base_recall):
    m = lr(np.c_[score_dev, hlD], D.y)
    b, c = m.coef_[0]
    return recall(U, top_mask(U, b * score_hold + c * hlU)) - base_recall, float(c / b)


a1_s9, ratio_s9 = a1_form(D.s9.to_numpy(float), U.s9.to_numpy(float), r9)
rows.append(dict(baseline="s9 frozen (KH-04, 280 sessions to 2026-05-21)", fit_sessions=280, fit_rows=None, recall50=r9.mean(), vs_s9=0.0, vs_s9_day_t=np.nan,
                 vs_s9_carry_t=np.nan, a1=a1_s9.mean(), a1_ratio=ratio_s9, **{f"a1_{k}": v for k, v in st(a1_s9).items() if k != "mean"}))
for name, F in spans.items():
    m = lr(F[NINE], F.y)
    coefs[name] = dict(intercept=float(m.intercept_[0]), **{k: float(v) for k, v in zip(NINE, m.coef_[0])})
    sd_, sh_ = m.decision_function(D[NINE].to_numpy(float)), m.decision_function(U[NINE].to_numpy(float))
    rb = recall(U, top_mask(U, sh_))
    d = st(rb - r9)
    a1, ratio = a1_form(sd_, sh_, rb)
    rows.append(dict(baseline=name, fit_sessions=int(F.session.nunique()), fit_rows=len(F), recall50=rb.mean(), vs_s9=d["mean"], vs_s9_day_t=d["day_t"],
                     vs_s9_carry_t=d["carry_t"], a1=a1.mean(), a1_ratio=ratio, **{f"a1_{k}": v for k, v in st(a1).items() if k != "mean"},
                     corr_with_s9=float(np.corrcoef(sh_, U.s9)[0, 1]), top50_overlap_with_s9=float((top_mask(U, sh_) & top_mask(U, U.s9)).sum() / (50 * 24))))
    if name.startswith(("R2", "R3", "R4")):
        EXTRA.append(f"A1 form on baseline {name}")
rt = recall(U, top_mask(U, U.t9))
d = st(rt - r9)
a1, ratio = a1_form(D.t9.to_numpy(float), U.t9.to_numpy(float), rt)
rows.append(dict(baseline="t9 tree (KH-04 setting, fitted to 2026-05-21) (= DA2)", fit_sessions=280, recall50=rt.mean(), vs_s9=d["mean"], vs_s9_day_t=d["day_t"],
                 vs_s9_carry_t=d["carry_t"], a1=a1.mean(), a1_ratio=ratio, **{f"a1_{k}": v for k, v in st(a1).items() if k != "mean"}))
T = pd.DataFrame(rows)
T.to_csv(f"{OUT}/02_baselines.csv", index=False)
r1 = coefs["R1 refit 2025-04-07..2026-05-21 (reproduction of s9)"]
repro_gap = max(abs(r1[k] - KH04["coef"][k]) for k in NINE)

# ------------------------------------------------------------------------------------------- 2. drift of s9
A["top"] = top_mask(A, A.s9)
g = A.assign(h=A.y.astype(float) * A.top, yf=A.y.astype(float)).groupby("session").agg(h=("h", "sum"), y=("yf", "sum"), n=("y", "size"), block=("block10", "first"))
g["recall50"] = 100 * g.h / g.y
g["random"] = 100 * 50 / g.n
g["month"] = g.index.str[:7]
M = g.groupby("month").agg(sessions=("recall50", "size"), recall50=("recall50", "mean"), random=("random", "mean"), n_E=("n", "mean"), movers=("y", "mean"))
M["lift_x"] = M.recall50 / M.random
M.to_csv(f"{OUT}/02_s9_recall_by_month.csv")
B = g.groupby("block").agg(sessions=("recall50", "size"), recall50=("recall50", "mean"), sd=("recall50", "std"), random=("random", "mean"), n_E=("n", "mean"))
fitspan = g[(g.index >= "2025-04-07") & (g.index <= "2026-05-21")].recall50
postfit = g[(g.index >= "2026-06-01") & (g.index <= "2026-10-16")].recall50

# ------------------------------------------------------------------------------------------- 3. the headline weight
wrows = []
s9U = U.s9.to_numpy(float)
for ratio in (0.1, 0.2, 0.3, ratio_s9, 0.7, 1.0, 1.5):
    v = recall(U, top_mask(U, s9U + ratio * hlU)) - r9
    wrows.append(dict(weight=f"fixed c/b = {ratio:.3f}" + (" (frozen DEV fit)" if ratio == ratio_s9 else ""), ratio=ratio, **st(v),
                      swaps_per_session=float((top_mask(U, s9U + ratio * hlU) & ~top_mask(U, s9U)).sum() / 24)))
    if ratio != ratio_s9:
        EXTRA.append(f"A1 on the HOLDOUT at fixed c/b = {ratio}")
m = lr(np.c_[s9U, hlU], U.y)
rin = float(m.coef_[0][1] / m.coef_[0][0])
v = recall(U, top_mask(U, s9U + rin * hlU)) - r9
wrows.append(dict(weight="HOLDOUT in-sample fit (upper bound, not a result)", ratio=rin, **st(v)))
EXTRA.append("A1 with the weight fitted IN-SAMPLE on the HOLDOUT")
ses = U.session.to_numpy()
sc = np.empty(len(U)); ratios = []
for s in np.unique(ses):
    te = ses == s
    m = lr(np.c_[s9U[~te], hlU[~te]], U.y[~te])
    ratios.append(m.coef_[0][1] / m.coef_[0][0])
    sc[te] = s9U[te] + ratios[-1] * hlU[te]
v = recall(U, top_mask(U, sc)) - r9
wrows.append(dict(weight="HOLDOUT leave-one-session-out fit (not a result)", ratio=float(np.mean(ratios)), **st(v)))
EXTRA.append("A1 with the weight fitted leave-one-session-out on the HOLDOUT")
# DEV in-sample ratio by half of DEV (stability of the one fitted number)
halves = {}
Ds = sorted(D.session.unique())
for tag, ss_ in (("DEV first 8", Ds[:8]), ("DEV last 8", Ds[8:])):
    Dh = D[D.session.isin(ss_)]
    m = lr(np.c_[Dh.s9.to_numpy(float), Dh.hl_any.to_numpy(float)], Dh.y)
    halves[tag] = float(m.coef_[0][1] / m.coef_[0][0])
# the same weight with results headlines set aside: fit on DEV using hl_other rows only as the flag is DA5 (registered); here
# the DEV weight of hl_any among names WITHOUT a results headline (what the HOLDOUT mostly contains)
Dn = D[~D.hl_res.to_numpy(bool)]
m = lr(np.c_[Dn.s9.to_numpy(float), Dn.hl_any.to_numpy(float)], Dn.y)
halves["DEV, names without a results headline"] = float(m.coef_[0][1] / m.coef_[0][0])
W = pd.DataFrame(wrows)
W.to_csv(f"{OUT}/02_weight_grid.csv", index=False)
out = dict(note="Educational only - not financial advice",
           source="bar study on Live session bars (pre-live fits: 2-year history bars to 2026-10-05, then Live session bars) with live-ingested news stamps",
           s9_reproduction_max_coef_gap=float(repro_gap), refit_coefs=coefs, kh04_coefs=KH04,
           s9_recall50=dict(fit_span_280_sessions=float(fitspan.mean()), fit_span_sd=float(fitspan.std()), post_fit_2026_06_to_10_16=float(postfit.mean()),
                            post_fit_sessions=int(len(postfit)), by_block=B.reset_index().to_dict("records")),
           headline_weight=dict(frozen_ratio=ratio_s9, holdout_in_sample_ratio=rin, holdout_loso_mean_ratio=float(np.mean(ratios)), **halves),
           extra_configurations_part2=EXTRA)
json.dump(out, open(f"{OUT}/02_summary.json", "w"), indent=1, default=float)
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 60); pd.set_option("display.max_colwidth", 60)
print(T.round(3).to_string()); print("s9 reproduction max coef gap", repro_gap)
print(M.round(2).to_string()); print(B.round(2).to_string())
print("fit span", fitspan.mean(), "post fit", postfit.mean(), len(postfit))
print(W.round(3).to_string()); print(out["headline_weight"]); print(len(EXTRA), EXTRA)
