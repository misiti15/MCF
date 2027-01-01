# Educational only — not financial advice
"""KH-10 holdout scorer (PREREG sections 6-9 + Amendment 1).  The ONLY script allowed to open locked/.

Bar study on Live session bars with live-ingested Alpaca news stamps.  No trade, no R, no cost line, no simulator.
Target = y (KH-04's label, decision points to 15:00).  y1530 = side check only (not a configuration).

  holdout.py --block dev      # mechanical dry run on universe10_dev.parquet ONLY (never opens locked/): the
                              # lane B / C rows carry no fitted number and must reproduce the analysts' DEV values;
                              # lane A rows are IN-SAMPLE there (frozen full-DEV weights on DEV) and are never quoted.
  holdout.py --block holdout --confirm-holdout   # called ONCE by freeze_holdout.py after the freeze is pushed.

Nothing is fitted here: every weight comes from frozen/coefs.json.  All cells are computed in memory first; nothing
is printed or written until every cell exists (so a crash leaves no number behind).
Functions are imported from the committed analyst scripts (hashed in frozen/manifest.json):
  analyst_a_recall.py : topk, recall_of, reorder_mask        analyst_b_match.py : match, cell_values, b1_form,
  placebo_cc, nw_t;   mcf.analytics.robust.day_t for the day-clustered t.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import analyst_a_recall as AA  # noqa: E402  (import only: its main() is not run)
import analyst_b_match as AB  # noqa: E402
from mcf.analytics.robust import day_t  # noqa: E402  (path set by analyst_b_match)

SCR = "/home/user/kh10-scratch"
NINE = AA.NINE
T_GATED, T_LEAD, T_SURPRISE = 2.40, 1.71, 3.2
KINDS = ["EARN", "MNA", "OFFER", "FDA", "LEGAL", "ANALYST", "DEAL", "OTHER"]
DA5_FACTS = ["hl_strict", "hl_on", "hl_pm", "hl_open", "hl_n", "hl_res", "hl_other", "hl_fresh"]
BOOLS = ["hl_any", "hl_strict", "hl_on", "hl_pm", "hl_open", "hl_res", "hl_other", "hl_fresh", "hl_any_shift5"]
KH04_HS = os.path.join(RUN, "..", "2026-12-30-KH-repeat-movers", "skeptic_costs", "04_half_spread_table_holdout.csv")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def st(v) -> dict:
    """Statistics of a per-session series (PREREG section 7)."""
    v = pd.Series(v).dropna().astype(float).sort_index()
    k = len(v)
    o = {"sessions": int(k), "mean": float(v.mean()) if k else np.nan}
    if k < 3:
        return o
    s = v.sort_values(ascending=False, kind="mergesort")
    tot = float(v.sum())
    o.update(wo_best=float(s.iloc[1:].mean()), wo_top2=float(s.iloc[2:].mean()), best_day=str(s.index[0]),
             best_day_val=float(s.iloc[0]), best_share=float(s.iloc[0] / tot) if tot > 0 else np.nan,
             day_t=float(day_t(v.values)), carry_t=float(AB.nw_t(v.values)), pos_days=int((v > 0).sum()),
             neg_days=int((v < 0).sum()), sd=float(v.std(ddof=1)), worst_day=str(s.index[-1]),
             worst_day_val=float(s.iloc[-1]))
    return o


class Book:
    def __init__(self, block):
        self.rows, self.per, self.block = [], {}, block

    def add(self, lane, cfg, label, role, v, n, level=None, base=None, counted=True, **extra):
        r = dict(lane=lane, cfg=cfg, label=label, role=role, block=self.block, n=int(n),
                 level=None if level is None else float(level), base=None if base is None else float(base))
        r["ratio"] = (r["level"] / r["base"]) if (r["level"] is not None and r["base"]) else np.nan
        r.update(st(v))
        r["counted"] = bool(counted)
        r.update(extra)
        self.rows.append(r)
        self.per[cfg] = pd.Series(v).dropna().sort_index()
        return r

    def get(self, cfg):
        return next(r for r in self.rows if r["cfg"] == cfg)


def lin(df, fit):
    return sum(float(c) * df[k].astype(float).to_numpy() for k, c in fit["coef"].items())


# ---------------------------------------------------------------------------------------------------- lane A
def lane_a(U, C, bk):
    N = len(U)
    S = sorted(U.session.unique())
    top9 = {k: AA.topk(U, U.s9, k) for k in (25, 50, 100)}
    assert (top9[50] == (U.s9_rank <= 50).to_numpy()).all(), "s9 top 50 differs from the builder's s9_rank"
    r9 = {k: AA.recall_of(U, top9[k]) for k in (25, 50, 100)}
    s1 = lin(U, C["S1"])
    top1 = {k: AA.topk(U, s1, k) for k in (25, 50, 100)}
    r1 = {k: AA.recall_of(U, top1[k]) for k in (25, 50, 100)}
    a1 = r1[50] - r9[50]
    bk.add("A", "A1", "recall@50(S1) - recall@50(s9), frozen DEV weight", "GATED", a1, N, r1[50].mean(), r9[50].mean())
    m_a2 = AA.reorder_mask(U, U.s9_rank.to_numpy(), 100, 50)
    ra2 = AA.recall_of(U, m_a2)
    bk.add("A", "A2", "re-order: top 100 by s9, headline names first, keep 50", "GATED", ra2 - r9[50], N, ra2.mean(), r9[50].mean())

    rb = AA.recall_of(U, AA.topk(U, lin(U, C["DA1_nine"]), 50))
    rh = AA.recall_of(U, AA.topk(U, lin(U, C["DA1_nine_plus_hl"]), 50))
    bk.add("A", "DA1", "both arms refitted on DEV: nine facts + hl_any vs nine facts, @50", "descriptive (W4)", rh - rb, N, rh.mean(), rb.mean())
    rt = AA.recall_of(U, AA.topk(U, U.t9, 50))
    rth = AA.recall_of(U, AA.topk(U, lin(U, C["DA2_t9"]), 50))
    bk.add("A", "DA2", "tree baseline: t9 + hl_any vs t9, @50", "descriptive (W4)", rth - rt, N, rth.mean(), rt.mean())
    ri = AA.recall_of(U, AA.topk(U, lin(U, C["DA3"]), 50))
    bk.add("A", "DA3", "S1 + hl_any x s9 vs s9, @50", "descriptive", ri - r9[50], N, ri.mean(), r9[50].mean())
    for k, pool in ((25, 50), (100, 200)):
        bk.add("A", f"DA4-A1@{k}", f"A1 form at recall@{k}", "descriptive", r1[k] - r9[k], N, r1[k].mean(), r9[k].mean())
        mk = AA.reorder_mask(U, U.s9_rank.to_numpy(), pool, k)
        rk = AA.recall_of(U, mk)
        bk.add("A", f"DA4-A2@{k}", f"A2 form: top {pool} by s9, keep {k}", "descriptive", rk - r9[k], N, rk.mean(), r9[k].mean())
    for f in DA5_FACTS:
        D = U[U.fresh_defined.to_numpy(bool)].reset_index(drop=True) if f == "hl_fresh" else U
        rf = AA.recall_of(D, AA.topk(D, lin(D, C["DA5"][f]), 50))
        rb_ = AA.recall_of(D, AA.topk(D, D.s9, 50))
        bk.add("A", f"DA5-{f}", f"s9 + {f} vs s9, @50", "descriptive (W6)" if f == "hl_strict" else "descriptive",
               rf - rb_, len(D), rf.mean(), rb_.mean(), flag_rows=int((D[f].astype(float) > 0).sum()))
    rp1, rp0 = AA.recall_of(U, top1[50], "y_pct"), AA.recall_of(U, top9[50], "y_pct")
    bk.add("A", "DA6", "A1 lists against y_pct", "descriptive", rp1 - rp0, N, rp1.mean(), rp0.mean())
    U["y_common"] = U.y.astype(float) * U.common.astype(float)
    rc1, rc0 = AA.recall_of(U, top1[50], "y_common"), AA.recall_of(U, top9[50], "y_common")
    bk.add("A", "DA7", "A1 lists, recall over common-stock movers", "descriptive", rc1 - rc0, N, rc1.mean(), rc0.mean(),
           common_movers=int(U.y_common.sum()))
    D8 = U[U.shift5_defined.to_numpy(bool)].reset_index(drop=True)
    r8 = AA.recall_of(D8, AA.topk(D8, lin(D8, C["DA8"]), 50))
    r8b = AA.recall_of(D8, AA.topk(D8, D8.s9, 50))
    bk.add("A", "DA8", "PLACEBO: s9 + hl_any of 5 good sessions earlier vs s9, @50", "placebo (W5)", r8 - r8b, len(D8), r8.mean(), r8b.mean(),
           flag_rows=int(D8.hl_any_shift5.sum()))
    a1_same = a1[a1.index.isin(D8.session.unique())]
    # DA9 next-session carry
    nib = U.next_in_block.to_numpy(bool)
    D9 = U[nib].copy()
    tot = U.groupby("session").y.sum()
    nxt = {s: S[i + 1] for i, s in enumerate(S[:-1])}
    den9 = pd.Series({s: float(tot[nxt[s]]) for s in sorted(D9.session.unique())})
    D9["y_n"] = D9.y_next.astype("float").fillna(0.0)
    r91 = AA.recall_of(D9, top1[50][nib], "y_n", den9)
    r90 = AA.recall_of(D9, top9[50][nib], "y_n", den9)
    bk.add("A", "DA9", "today's S1 top 50 on the NEXT session's movers minus s9's", "descriptive", r91 - r90, len(D9), r91.mean(), r90.mean())
    # DA10 levels
    g = U.groupby("session")
    ses = U.session.to_numpy()
    yv = U.y.astype(float).to_numpy()

    def per(x):
        return pd.Series(np.asarray(x, float), index=ses).groupby(level=0).sum()
    in_, out_ = top1[50] & ~top9[50], ~top1[50] & top9[50]
    lev = pd.DataFrame({"n_E": g.size(), "movers": g.y.sum().astype(float), "hits_s9": per(yv * top9[50]), "hits_S1": per(yv * top1[50]),
                        "hits_A2": per(yv * m_a2), "swapped_in": per(in_), "in_hits": per(yv * in_), "out_hits": per(yv * out_),
                        "swapped_A2": per(m_a2 & ~top9[50]), "hl_in_s9top50": per(U.hl_any.to_numpy(float) * top9[50]),
                        "hl_names": per(U.hl_any.to_numpy(float))})
    lev["recall_s9"] = 100 * lev.hits_s9 / lev.movers
    lev["recall_S1"] = 100 * lev.hits_S1 / lev.movers
    lev["recall_random"] = 100 * 50 / lev.n_E
    lev["prec_s9"], lev["prec_S1"], lev["prec_random"] = 2 * lev.hits_s9, 2 * lev.hits_S1, 100 * lev.movers / lev.n_E
    lev["A1"], lev["A2"] = a1, ra2 - r9[50]
    bk.add("A", "DA10", "levels: recall@50(s9) - random (50 / eligible)", "descriptive (not fresh)", lev.recall_s9 - lev.recall_random, N,
           lev.recall_s9.mean(), lev.recall_random.mean(), prec_s9=float(lev.prec_s9.mean()), prec_S1=float(lev.prec_S1.mean()),
           prec_random=float(lev.prec_random.mean()), swapped_per_session=float(lev.swapped_in.mean()))
    m11 = AA.reorder_mask(U, U.s9_rank.to_numpy(), None, 50)
    r11 = AA.recall_of(U, m11)
    bk.add("A", "DA11", "all headline names first in s9 order, keep 50", "descriptive", r11 - r9[50], N, r11.mean(), r9[50].mean())
    # side check y1530 (not configurations)
    for nm, m in (("A1", top1[50]), ("A2", m_a2)):
        ra, rb0 = AA.recall_of(U, m, "y1530"), AA.recall_of(U, top9[50], "y1530")
        bk.add("A", f"{nm}-y1530", f"side check, y1530: {nm}", "side check", ra - rb0, N, ra.mean(), rb0.mean(), counted=False)
    bk.add("A", "A1-on-DA8-sessions", "A1 on DA8's sessions (sub-row of A1 for W5)", "sub-row", a1_same, len(D8), counted=False)
    return lev, top1[50], top9[50]


# ---------------------------------------------------------------------------------------------------- lane B
def brow(bk, lane, cfg, label, role, ur, cr, nm, nu, counted=True, **extra):
    return bk.add(lane, cfg, label, role, (ur - cr), nm, ur.mean() if len(ur) else None, cr.mean() if len(cr) else None,
                  counted=counted, n_units=int(nu), dropped=int(nu - nm), **extra)


def lane_b(U, bk, U8):
    y = U.y.to_numpy(bool)
    hl = U.hl_any.to_numpy(bool)
    ur, cr, nm, nu, pairs, unit = AB.b1_form(U, "hl_any")
    brow(bk, "B", "B1", "matched precision: hl_any names vs 5 matched no-headline controls", "GATED", ur, cr, nm, nu)
    pu, pc, pn = AB.placebo_cc(U, pairs, y)
    brow(bk, "B", "PB1", "PLACEBO: each unit's first control vs its other controls", "placebo", pu, pc, pn, pn)
    bk.add("B", "B1-PB1", "B1 net of PB1 (the gate's size number; per-session difference)", "derived", bk.per["B1"] - bk.per["PB1"], nm, counted=False)
    sd5 = U.shift5_defined.to_numpy(bool)
    a, b, c, d, _, _ = AB.b1_form(U, "hl_any_shift5", restrict=sd5)
    brow(bk, "B", "PB2", "PLACEBO: units = names with a headline 5 good sessions earlier", "placebo (Y4)", a, b, c, d)
    s_pb2 = sorted(set(U.session.to_numpy()[sd5]))
    bk.add("B", "B1-on-PB2-sessions", "B1 on PB2's sessions (sub-row of B1 for Y4)", "sub-row",
           bk.per["B1"][bk.per["B1"].index.isin(s_pb2)], int((hl & sd5).sum()), counted=False)
    for col, kk, nmx in (("or20_q5", 5, "or20 quintile"), ("gap_t3", 3, "gap tercile"), ("rvol_t3", 3, "rvol20 tercile")):
        for q in range(kk):
            a, b, c, d = AB.cell_values(U, pairs, y, unit, report=U[col].to_numpy() == q)
            brow(bk, "B", f"DB1_{col}_{q}", f"B1 inside {nmx} {q + 1} of {kk} (1 = lowest)", "descriptive", a, b, c, d)
    a, b, c, d, _, _ = AB.b1_form(U, "hl_any", bins=AB.BINS + ["ladv_t3"])
    brow(bk, "B", "DB2", "B1 with a ladv tercile added to the match", "descriptive", a, b, c, d)
    g = pd.DataFrame({"s": U.session.to_numpy(), "hl": hl, "y": y.astype(float)})
    a, b = g[g.hl].groupby("s").y.mean() * 100, g[~g.hl].groupby("s").y.mean() * 100
    brow(bk, "B", "DB3", "unmatched: P(y | hl_any) - P(y | no headline)", "descriptive (not fresh)", a, b, int(hl.sum()), int(hl.sum()),
         base_rate=float((g.groupby("s").y.mean() * 100).mean()))
    top = U.s9_rank.to_numpy() <= 50
    for tag, rep in (("in", top), ("out", ~top)):
        a, b, c, d = AB.cell_values(U, pairs, y, unit, report=rep)
        brow(bk, "B", f"DB4_{tag}", f"B1, units {'inside' if tag == 'in' else 'outside'} s9's top 50", "descriptive", a, b, c, d)
    a, b, c, d, _, _ = AB.b1_form(U, "hl_strict")
    brow(bk, "B", "DB5", "B1 with hl_strict (units hl_strict = 1, pool hl_strict = 0)", "descriptive (Y5)", a, b, c, d)
    a, b, c, d = AB.cell_values(U, pairs, U.y_pct.to_numpy(bool), unit)
    brow(bk, "B", "DB6", "B1 against y_pct", "descriptive", a, b, c, d)
    a, b, c, d, _, _ = AB.b1_form(U, "hl_any", restrict=U.common.to_numpy(bool))
    brow(bk, "B", "DB7", "B1 on common names only (units and controls)", "descriptive", a, b, c, d)
    # DB8 reproduction row (not fresh): KH-06 down-movers with a headline (f3_kh06) vs their KH-06-style controls
    ydn, yup = U8.y1530_dn.to_numpy(bool), U8.y1530_up.to_numpy(bool)
    p8 = AB.match(U8, ydn, ~ydn & ~yup, bins=["or20_q5", "atr_t3", "ladv_t3"], dist="or20")
    a, b, c, d = AB.cell_values(U8, p8, U8.f3_kh06.to_numpy(bool), ydn)
    brow(bk, "B", "DB8", "reproduction, not fresh, two-sided: share of KH-06 down-movers with a headline (f3_kh06) - their controls; "
         + "+".join(sorted(U8.block10.unique())), "descriptive (not fresh)", a, b, c, d)
    # side check
    a, b, c, d = AB.cell_values(U, pairs, U.y1530.to_numpy(bool), unit)
    brow(bk, "B", "B1-y1530", "side check, y1530: B1", "side check", a, b, c, d, counted=False)
    # fairness of the match (no outcome)
    nc = pairs.groupby("i").size()
    fair = {"units": int(hl.sum()), "matched": int(len(nc)), "no_control": int(hl.sum() - len(nc)),
            "fewer_than_5_controls": int((nc < 5).sum())}
    for cn in ["s9", "or20_pr", "gap_pr", "rvol20_pr", "ladv_pr", "common"]:
        x = U[cn].to_numpy(float)
        fair[f"{cn}_units"] = float(x[nc.index.to_numpy()].mean())
        fair[f"{cn}_controls"] = float(pd.Series(x[pairs.j.to_numpy()]).groupby(pairs.i.to_numpy()).mean().mean())
    return fair


# ---------------------------------------------------------------------------------------------------- lane C
def lane_c(U, C, bk, lev, top1, top9):
    y = U.y.to_numpy(bool)
    hl = U.hl_any.to_numpy(bool)
    nohl = ~hl

    def form(cfg, label, role, unit, frame=None, counted=True, ycol="y"):
        F = U if frame is None else frame
        un = np.asarray(unit, bool)
        pairs = AB.match(F, un, ~F.hl_any.to_numpy(bool))
        a, b, c, d = AB.cell_values(F, pairs, F[ycol].to_numpy(bool), un)
        return brow(bk, "C", cfg, label, role, a, b, c, d, counted=counted)

    c1 = form("C1", "units = hl_other names (no results headline), pool = no headline at all", "GATED", U.hl_other.to_numpy(bool))
    bk.add("C", "C1-PB1", "C1 net of lane B's PB1 (per-session difference)", "derived", bk.per["C1"] - bk.per["PB1"], c1["n"], counted=False)
    form("C1-y1530", "side check, y1530: C1", "side check", U.hl_other.to_numpy(bool), counted=False, ycol="y1530")
    for f in ("hl_on", "hl_pm", "hl_open"):
        form(f"DC1-{f}", f"B1 form, units {f}", "descriptive", U[f].to_numpy(bool))
    ni = U.n_items.to_numpy()
    form("DC2-1", "exactly 1 item", "descriptive", ni == 1)
    form("DC2-2", "exactly 2 items", "descriptive", ni == 2)
    form("DC2-3+", "3 or more items", "descriptive", ni >= 3)
    form("DC3", "units hl_res (results headline)", "descriptive", U.hl_res.to_numpy(bool))
    F = U[U.fresh_defined.to_numpy(bool)].reset_index(drop=True)
    form("DC4-fresh", "units hl_fresh", "descriptive", F.hl_fresh.to_numpy(bool), frame=F)
    form("DC4-notfresh", "units hl_any and not fresh", "descriptive", F.hl_any.to_numpy(bool) & ~F.hl_fresh.to_numpy(bool), frame=F)
    kind = U.hl_kind.to_numpy().astype(str)
    for k in KINDS:
        r = form(f"DC5-{k}", f"first item of kind {k}", "descriptive", hl & (kind == k))
        r["thin"] = bool(r["n_units"] < 200)

    # U1 width
    g = U.groupby("session")
    ses = U.session.to_numpy()
    yf = y.astype(float)

    def per(x):
        return pd.Series(np.asarray(x, float), index=ses).groupby(level=0).sum()
    U1 = pd.DataFrame({"n_E": g.size(), "hl_any": per(hl), "hl_res": per(U.hl_res), "hl_other": per(U.hl_other), "hl_strict": per(U.hl_strict),
                       "movers": per(yf), "movers_hl_any": per(yf * hl), "movers_hl_res": per(yf * U.hl_res.to_numpy(float)),
                       "movers_hl_other": per(yf * U.hl_other.to_numpy(float))})
    U1["share_any"] = 100 * U1.hl_any / U1.n_E
    U1["share_res_of_flag"] = 100 * U1.hl_res / U1.hl_any
    bk.add("C", "U1", "width: headline names as a share of E(s), per session (level, not a difference)", "descriptive", U1.share_any, int(hl.sum()),
           hl_median=float(U1.hl_any.median()), hl_min=float(U1.hl_any.min()), hl_max=float(U1.hl_any.max()),
           res_share_of_flag=float(100 * U1.hl_res.sum() / U1.hl_any.sum()), sessions_under_100=int((U1.hl_any < 100).sum()))
    # U2 overlap with the results mark (no short list: KH-29 fence)
    U2s = 100 * U1.movers_hl_res / U1.movers_hl_any.replace(0, np.nan)
    mv = U[y]
    bk.add("C", "U2", "share of flagged movers that carry a results headline, per session (level)", "descriptive", U2s, int(mv.hl_any.sum()),
           movers=int(len(mv)), movers_flagged=int(mv.hl_any.sum()), movers_res=int(mv.hl_res.sum()), movers_other_only=int(mv.hl_other.sum()),
           rate_res=float(100 * U[U.hl_res.to_numpy(bool)].y.mean()), rate_other=float(100 * U[U.hl_other.to_numpy(bool)].y.mean()),
           rate_none=float(100 * U[nohl].y.mean()), base_rate=float(100 * U.y.mean()),
           share_pooled=float(100 * mv.hl_res.sum() / max(1, mv.hl_any.sum())))
    # U3 where the flagged movers sit
    rk = U.s9_rank.to_numpy()
    band = np.where(rk <= 50, "top 50", np.where(rk <= 100, "51-100", "beyond 100"))
    U3 = []
    for nm, m in (("all movers", y), ("flagged movers (hl_any)", y & hl), ("movers hl_res", y & U.hl_res.to_numpy(bool)),
                  ("movers hl_other", y & U.hl_other.to_numpy(bool)), ("movers, no headline", y & nohl), ("all flagged names", hl),
                  ("all names", np.ones(len(U), bool))):
        vc = pd.Series(band[m]).value_counts()
        U3.append(dict(group=nm, n=int(m.sum()), **{b_: int(vc.get(b_, 0)) for b_ in ("top 50", "51-100", "beyond 100")},
                       **{f"{b_} %": float(100 * vc.get(b_, 0) / max(1, m.sum())) for b_ in ("top 50", "51-100", "beyond 100")}))
    U3 = pd.DataFrame(U3)
    fm = y & hl
    beyond = 100 * per(fm & (rk > 100)) / per(fm).replace(0, np.nan)
    bt = U.assign(band=band).groupby(["band", "hl_any"]).y.agg(["size", "sum", "mean"])
    bt["mean"] *= 100
    bk.add("C", "U3", "share of flagged movers beyond s9 rank 100, per session (level)", "descriptive", beyond, int(fm.sum()))
    # U4 swap table of A1
    sin, sout = top1 & ~top9, top9 & ~top1
    hr = (100 * per(yf * sin) / per(sin).replace(0, np.nan)) - (100 * per(yf * sout) / per(sout).replace(0, np.nan))
    sw = pd.DataFrame({"swapped_in": per(sin), "in_hits": per(yf * sin), "swapped_out": per(sout), "out_hits": per(yf * sout)})
    sw["net_movers"] = sw.in_hits - sw.out_hits
    bk.add("C", "U4", "swap table of A1: hit rate of swapped-in minus swapped-out names, per session", "descriptive", hr, int(sin.sum() + sout.sum()),
           100 * yf[sin].mean() if sin.any() else None, 100 * yf[sout].mean() if sout.any() else None,
           swaps_per_session=float(sw.swapped_in.mean()), in_hits=int(sw.in_hits.sum()), out_hits=int(sw.out_hits.sum()),
           net_movers=int(sw.net_movers.sum()), in_res_share=float(100 * U.hl_res.to_numpy(float)[sin].mean()) if sin.any() else None,
           sessions_with_no_swap=int((sw.swapped_in == 0).sum()))
    # U5 cost profile
    hs = pd.read_csv(KH04_HS, comment="#")
    hb = hs.groupby("px_bucket").apply(lambda t: np.average(t.hs_x, weights=t.n), include_groups=False)
    labs = ["$5-10", "$10-20", "$20-50", "$50-100", "$100-250", "$250+"]

    def prof(d):
        if not len(d):
            return dict(n=0)
        pb = pd.cut(d.prev_close, [0, 10, 20, 50, 100, 250, 1e9], labels=labs).astype(str)
        return dict(n=int(len(d)), price_median=float(d.prev_close.median()), price_under_20_share=float(100 * (d.prev_close < 20).mean()),
                    atr_pct_median=float(100 * d.atr_pct.median()), adv20_median_musd=float(d.adv20.median() / 1e6),
                    hs_x_bp_mean=float(pb.map(hb).astype(float).mean()), common_share=float(100 * d.common.mean()),
                    lev_inv_share=float(100 * d.lev_inv.mean()), etb_share=float(100 * d.etb.mean()))
    U5 = pd.DataFrame({"swapped in": prof(U[sin]), "swapped out": prof(U[sout]), "s9 top 50 (all)": prof(U[top9]),
                       "swapped-in hits": prof(U[sin & y]), "swapped-out hits": prof(U[sout & y])})
    pb_all = pd.cut(U.prev_close, [0, 10, 20, 50, 100, 250, 1e9], labels=labs).astype(str).map(hb).astype(float).to_numpy()
    d5 = (per(np.where(sin, pb_all, 0)) / per(sin).replace(0, np.nan)) - (per(np.where(sout, pb_all, 0)) / per(sout).replace(0, np.nan))
    bk.add("C", "U5", "cost profile: mean hs_x half-spread (bp, 11:21 table by price bucket) of swapped-in minus swapped-out names", "descriptive",
           d5, int(sin.sum() + sout.sum()))
    return U1, U3, bt, sw, U5


# ---------------------------------------------------------------------------------------------------- verdicts
def verdicts(bk, C, dev):
    g = bk.get
    ok = lambda x: x is not None and np.isfinite(x)  # noqa: E731
    A1, A2, DA1, DA2, DA8, DS = g("A1"), g("A2"), g("DA1"), g("DA2"), g("DA8"), g("DA5-hl_strict")
    A1s = g("A1-on-DA8-sessions")
    tA = min(A1["day_t"], A1["carry_t"])
    W = {"W1": bool(A1["mean"] >= 1.0 and tA >= T_GATED),
         "W2": bool(A1["wo_best"] > 0 and A1["wo_top2"] > 0 and ok(A1["best_share"]) and A1["best_share"] < 0.5),
         "W3": bool(C["S1"]["coef"]["hl_any"] > 0 and dev["A1"] > 0),
         "W4": bool(DA1["mean"] > 0 and DA2["mean"] > 0),
         "W5": bool(DA8["mean"] < 0.5 * A1s["mean"]),
         "W6": bool(DS["mean"] > 0 and DS["mean"] >= 0.5 * A1["mean"])}
    if all(W.values()):
        va = "PASS"
    elif W["W2"] and W["W3"] and A1["mean"] >= 1.0 and ((T_LEAD <= tA < T_GATED) or (W["W1"] and not (W["W4"] and W["W5"] and W["W6"]))):
        failed = [w for w, nm in (("W4", "weak baseline"), ("W5", "newsy names"), ("W6", "09:30 batch")) if not W[w]]
        va = "PROMISING" + (f" ({', '.join(failed)} failed)" if W["W1"] else " (t between 1.71 and 2.40)")
    elif A1["mean"] > 0 and tA >= T_GATED and A1["mean"] < 1.0:
        va = "FAIL — real but too small for a 50-name list"
    elif abs(A1["mean"]) < 1.0 and tA < T_LEAD:
        va = "FAIL — no lift over the price facts (effects above the printed MDE are ruled out)"
    else:
        va = "FAIL"
    tA2 = min(A2["day_t"], A2["carry_t"])
    a2_holds = bool(A2["mean"] >= 1.0 and tA2 >= T_GATED and A2["wo_best"] > 0 and A2["wo_top2"] > 0 and ok(A2["best_share"]) and A2["best_share"] < 0.5)

    B1, PB1, NB, PB2, DB5, B1s = g("B1"), g("PB1"), g("B1-PB1"), g("PB2"), g("DB5"), g("B1-on-PB2-sessions")
    tB = min(B1["day_t"], B1["carry_t"])

    def rob(r):
        return bool(r["wo_best"] > 0 and r["wo_top2"] > 0 and ok(r["best_share"]) and r["best_share"] < 0.5)
    infra_b = bool(B1["dropped"] > 0.2 * B1["n_units"])
    Y = {"Y1": bool(NB["mean"] >= 1.0 and B1["ratio"] >= 1.20 and tB >= T_GATED),
         "Y2_cell": rob(B1), "Y2_net": rob(NB), "Y3": bool(dev["B1"] > 0),
         "Y4": bool(PB2["mean"] < 0.5 * B1s["mean"]), "Y5": bool(DB5["mean"] > 0)}
    Y["Y2"] = bool(Y["Y2_cell"] and Y["Y2_net"])
    if infra_b:
        vb = "INFRA (more than 20% of units without a matched control)"
    elif Y["Y1"] and Y["Y2"] and Y["Y3"] and Y["Y4"] and Y["Y5"]:
        vb = "PROMISING"
    elif Y["Y1"] and Y["Y2"] and Y["Y3"] and not Y["Y4"]:
        vb = "FAIL — a newsy-name trait, not today's catalyst"
    else:
        vb = "FAIL"
    C1, NC = g("C1"), g("C1-PB1")
    tC = min(C1["day_t"], C1["carry_t"])
    infra_c = bool(C1["dropped"] > 0.2 * C1["n_units"] or C1["n_units"] < 1500)
    Z = {"Z1": bool(NC["mean"] >= 0.5 and tC >= T_GATED), "Z2_cell": rob(C1), "Z2_net": rob(NC), "Z3": bool(dev["C1"] > 0)}
    Z["Z2"] = bool(Z["Z2_cell"] and Z["Z2_net"])
    if infra_c:
        vc = "INFRA (C1 units under 1,500 or more than 20% unmatched)"
    elif Z["Z1"] and Z["Z2"] and Z["Z3"]:
        vc = "PROMISING"
    elif vb == "PROMISING":
        vc = "FAIL — the headline tag is the earnings tag"
    else:
        vc = "FAIL"
    sur = [r["cfg"] for r in bk.rows if r["counted"] and r["role"] != "GATED" and ok(r.get("day_t", np.nan))
           and abs(r["day_t"]) >= T_SURPRISE and abs(r.get("carry_t", 0)) >= T_SURPRISE and not r.get("thin", False)
           and r["cfg"] not in ("DA10", "U1", "U2", "U3")]
    return {"lane_A": {"verdict": va, "rules": W, "t_min_day_carry": tA, "A2_second_reading_holds": a2_holds, "A2_t_min": tA2,
                       "W5_DA8": DA8["mean"], "W5_A1_same_sessions": A1s["mean"], "W6_hl_strict": DS["mean"]},
            "lane_B": {"verdict": vb, "rules": Y, "t_min_day_carry": tB, "net_of_PB1": NB["mean"], "ratio": B1["ratio"],
                       "Y4_PB2": PB2["mean"], "Y4_B1_same_sessions": B1s["mean"]},
            "lane_C": {"verdict": vc, "rules": Z, "t_min_day_carry": tC, "net_of_PB1": NC["mean"], "units": C1["n_units"]},
            "descriptive_rows_with_abs_t_ge_3.2_day_and_carry": sur}


# ---------------------------------------------------------------------------------------------------- output
def f2(x, d=2, plus=True):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "—"
    return f"{x:+.{d}f}" if plus else f"{x:.{d}f}"


def md_table(rows, dev):
    out = ["| cell | what | DEV | DEV day t | n | ses | level | base | ratio | HOLDOUT | w/o best | w/o top 2 | best-day share | best day | day t | carry t | + days |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        dv = dev.get(r["cfg"], {})
        thin = r.get("thin", False)
        bs = r.get("best_share", np.nan)
        out.append("| " + " | ".join([
            r["cfg"] + (" (thin)" if thin else ""), r["label"], f2(dv.get("mean")), f2(dv.get("day_t")), f"{r['n']:,}", str(r["sessions"]),
            f2(r["level"], 2, False), f2(r["base"], 2, False), f2(r.get("ratio"), 2, False), "**" + f2(r["mean"]) + "**", f2(r.get("wo_best")),
            f2(r.get("wo_top2")), (f"{100 * bs:.0f}%" if isinstance(bs, float) and np.isfinite(bs) else "n/a (total <= 0)"),
            r.get("best_day", "—"), "thin" if thin else f2(r.get("day_t")), "thin" if thin else f2(r.get("carry_t")),
            f"{r.get('pos_days', '—')}/{r['sessions']}"]) + " |")
    return "\n".join(out)


def load_dev(run):
    """Analysts' DEV values (lane A leave-one-session-out) keyed by this script's cell ids."""
    dev = {}
    a = pd.read_csv(os.path.join(run, "analyst_a", "lane_a_dev_rows.csv"))
    for _, r in a.iterrows():
        dev[r.cfg] = {"mean": float(r["mean"]), "day_t": float(r.day_t)}
    b = pd.read_csv(os.path.join(run, "analyst_b", "dev_cells.csv"))
    for _, r in b.iterrows():
        if not str(r.cell).startswith("X"):
            dev[r.cell] = {"mean": float(r.avg), "day_t": float(r.day_t)}
    c = pd.read_csv(os.path.join(run, "analyst_c", "dev_cells.csv"))
    cmap = {"C1 hl_other": "C1", "C1 net of PB1 (per-session C1 - PB1)": "C1-PB1", "C1 side check, y1530": "C1-y1530",
            "DC1 hl_on": "DC1-hl_on", "DC1 hl_pm": "DC1-hl_pm", "DC1 hl_open": "DC1-hl_open", "DC2 exactly 1 item": "DC2-1",
            "DC2 exactly 2 items": "DC2-2", "DC2 3+ items": "DC2-3+", "DC3 hl_res": "DC3", "DC4 hl_fresh": "DC4-fresh",
            "DC4 hl_any, not fresh": "DC4-notfresh", **{f"DC5 first item {k}": f"DC5-{k}" for k in KINDS}}
    for _, r in c.iterrows():
        if r.cell in cmap:
            dev[cmap[r.cell]] = {"mean": float(r.avg), "day_t": float(r.day_t)}
    assert all(k in dev for k in ("A1", "A2", "B1", "PB1", "C1")), "DEV table incomplete"
    return dev


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--block", required=True, choices=["dev", "holdout"])
    ap.add_argument("--coefs", default=os.path.join(RUN, "frozen", "coefs.json"))
    ap.add_argument("--out", default=None)
    ap.add_argument("--confirm-holdout", action="store_true")
    a = ap.parse_args()
    C = json.load(open(a.coefs))["fits"]
    dev = load_dev(RUN)
    devp = os.path.join(SCR, "universe10_dev.parquet")
    if a.block == "holdout":
        assert a.confirm_holdout and os.environ.get("KH10_FREEZE_TOKEN") == "frozen-and-pushed", "holdout runs only through freeze_holdout.py"
        out = a.out or os.path.join(RUN, "holdout")
        src = os.path.join(SCR, "locked", "universe10_holdout.parquet")
        U = pd.read_parquet(src)
        assert set(U.block10.unique()) == {"holdout"} and U.session.min() >= "2026-11-16" and U.session.max() <= "2026-12-23"
        assert U.session.nunique() == 24 and len(U) == 28436
        R19 = pd.read_parquet(os.path.join(SCR, "locked", "universe10_repro1019.parquet"))
        assert set(R19.session.unique()) == {"2026-10-19"}
        U8 = pd.concat([pd.read_parquet(devp), U, R19], ignore_index=True)
    else:
        out = a.out or os.path.join(SCR, "dryrun_dev")
        src = devp
        U = pd.read_parquet(src)
        assert set(U.block10.unique()) == {"dev"} and U.session.nunique() == 16
        U8 = U.copy()
    assert U.session.max() <= "2026-12-23" and U.session.min() >= "2026-10-20"

    def prep(X):
        X = X.sort_values(["session", "symbol"]).reset_index(drop=True)
        assert not X.duplicated(["session", "symbol"]).any()
        X["gidx"] = pd.factorize(X.session, sort=True)[0]
        return X
    U, U8 = prep(U), prep(U8)
    U["hlxs9"] = U.hl_any.astype(float) * U.s9

    bk = Book(a.block.upper())
    lev, top1, top9 = lane_a(U, C, bk)
    fair = lane_b(U, bk, U8)
    U1, U3, bt, sw, U5 = lane_c(U, C, bk, lev, top1, top9)
    V = verdicts(bk, C, {k: dev[k]["mean"] for k in ("A1", "B1", "C1")})
    counted = [r["cfg"] for r in bk.rows if r["counted"]]
    assert len(counted) == 68 and len(set(counted)) == 68, len(counted)   # 69 registered; U6 (quote sample) is "not done"
    sdA = bk.get("A1")["sd"]
    mde = {c_: {"sd": bk.get(c_)["sd"], "MDE_t2.40": (T_GATED + 0.86) * bk.get(c_)["sd"] / math.sqrt(bk.get(c_)["sessions"]),
                "MDE_t1.71": (T_LEAD + 0.86) * bk.get(c_)["sd"] / math.sqrt(bk.get(c_)["sessions"])} for c_ in ("A1", "A2", "B1", "C1")}
    assert sdA >= 0

    # ------------------------------------------------ everything exists: write, then print
    os.makedirs(out, exist_ok=True)
    R = pd.DataFrame(bk.rows)
    R.to_csv(os.path.join(out, "cells.csv"), index=False)
    P = pd.DataFrame(bk.per).sort_index()
    P.index.name = "session"
    P.to_csv(os.path.join(out, "per_session.csv"))
    lev.to_csv(os.path.join(out, "DA10_levels_per_session.csv"))
    U1.to_csv(os.path.join(out, "U1_width_by_session.csv"))
    U3.to_csv(os.path.join(out, "U3_rank_bands.csv"), index=False)
    bt.to_csv(os.path.join(out, "U3_rate_by_band_flag.csv"))
    sw.to_csv(os.path.join(out, "U4_swaps_by_session.csv"))
    U5.to_csv(os.path.join(out, "U5_cost_profile.csv"))
    meta = {"note": "Educational only - not financial advice", "block": a.block, "source": "bar study on Live session bars with live-ingested Alpaca news stamps",
            "target": "y (KH-04, decision points to 15:00); y1530 side check only", "universe": src, "universe_sha256": sha(src), "rows": int(len(U)),
            "sessions": int(U.session.nunique()), "movers_y": int(U.y.sum()), "hl_any_rows": int(U.hl_any.sum()),
            "registered_configurations_scored": len(counted), "not_done": ["U6 (no stored 09:51 quote sample; costs skeptic only)"],
            "side_checks_not_counted": [r["cfg"] for r in bk.rows if not r["counted"]], "coefs_sha256": sha(a.coefs),
            "script_sha256": sha(os.path.abspath(__file__)), "verdicts": V, "mde_realised": mde, "match_fairness_B1": fair,
            "DB8_blocks": sorted(U8.block10.unique().tolist()), "DB8_sessions": int(U8.session.nunique())}
    json.dump(meta, open(os.path.join(out, "summary.json"), "w"), indent=1, default=str)
    tabs = []
    for lane, title in (("A", "Lane A — added recall (points of recall@K)"), ("B", "Lane B — matched precision (points of P(mover))"),
                        ("C", "Lane C — anatomy and usability (B1 form unless a level)")):
        tabs.append(f"### {title}\n\n" + md_table([r for r in bk.rows if r["lane"] == lane], dev))
    open(os.path.join(out, "tables.md"), "w").write("Educational only — not financial advice\n\n" + "\n\n".join(tabs) + "\n")
    pd.set_option("display.width", 320, "display.max_columns", 60, "display.max_rows", 300, "display.max_colwidth", 70)
    cols = ["lane", "cfg", "role", "n", "sessions", "level", "base", "ratio", "mean", "wo_best", "wo_top2", "best_share", "best_day", "day_t",
            "carry_t", "pos_days", "sd", "dropped"]
    print(f"BLOCK {a.block.upper()}  rows {len(U):,}  sessions {U.session.nunique()}  movers {int(U.y.sum())}  hl_any rows {int(U.hl_any.sum())}")
    print(R[cols].round(3).to_string(index=False))
    print(json.dumps(V, indent=1, default=str))
    print(json.dumps(mde, indent=1))
    print(json.dumps(fair, indent=1))
    print("U3\n", U3.round(1).to_string(index=False)); print(bt.round(2).to_string())
    print("U5\n", U5.round(2).to_string())
    extra = ["flag_rows", "common_movers", "prec_s9", "prec_S1", "prec_random", "swapped_per_session", "base_rate", "hl_median", "hl_min", "hl_max",
             "res_share_of_flag", "sessions_under_100", "movers", "movers_flagged", "movers_res", "movers_other_only", "rate_res", "rate_other",
             "rate_none", "share_pooled", "swaps_per_session", "in_hits", "out_hits", "net_movers", "in_res_share", "sessions_with_no_swap", "thin"]
    for r in bk.rows:
        e = {k: r[k] for k in extra if k in r and r[k] is not None and not (isinstance(r[k], float) and np.isnan(r[k]))}
        if e:
            print("EXTRA", r["cfg"], json.dumps(e, default=str))
    print("registered configurations scored:", len(counted), "of 69 (U6 not done)")


if __name__ == "__main__":
    main()
