"""Educational only — not financial advice

KH-20 survivorship bend — ANALYST B: opening-range lift (R4), gap lift (R5) and recall@50 of the 09:50 who-moves
score (R6), full universe minus survivor-style universe.

BAR STUDY on "Live session bars" (L4, L5, L6, L8) and "2-year history bars" (Y3, Y4). No trade, no R, no order.
Reads only the builder's files in /home/user/kh20-scratch/build/ (universe_live.parquet, universe_2y.parquet,
sessions.csv) plus KH-04's frozen ranker coefficients and KH-04's committed per-session recall (level check).
No bar is opened here. Own code: every per-universe column used below is rebuilt by `rebuild()` in this file and
compared with the builder's column (0 names may differ) before any rate is formed.

Pre-registered configurations scored here (PREREG section 6): L4, L5, L6, L8, Y3, Y4 = 6.
Asked for by the task brief, NOT in PREREG, labelled POST-HOC and counted: the same 6 with the mover list held
fixed, two denominators (F1, F2) = 12 cells; the dropped names' own counts (1 look); the TRUE recall level
against KH-04 (1 basis check, the builder's unprinted check).

Run:  /home/user/kh20-scratch/venv/bin/python research/kestrel/runs/2027-01-01-KH-survivorship-bend/code/analyst_b_lifts_recall.py
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(RUN, "..", "..", "..", ".."))
sys.path.insert(0, ROOT)
from mcf.analytics.robust import day_t  # noqa: E402

BUILD = "/home/user/kh20-scratch/build"
OUT = os.path.join(RUN, "analyst_b")
COEF = os.path.join(ROOT, "research/kestrel/runs/2026-12-30-KH-repeat-movers/frozen/ranker_coefs.json")
KH04_PS = os.path.join(ROOT, "research/kestrel/runs/2026-12-30-KH-repeat-movers/holdout/holdout_per_session.csv")
NOTE = "Educational only — not financial advice"
BASE9 = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]
RATES = {"R4": "or", "R5": "gap", "R6": "score"}          # rate -> which top-50 list
CONFIGS = [  # id, block, full tag, survivor tag, membership column, rate, role
    ("L4", "LIVE", "t", "sl", "in_slist", "R4", "gated"),
    ("L5", "LIVE", "t", "sl", "in_slist", "R5", "gated"),
    ("L6", "LIVE", "t", "sl", "in_slist", "R6", "gated"),
    ("L8", "LIVE", "t", "sr", "in_srebuild", "R6", "secondary"),
    ("Y3", "2Y", "p", "pg", "in_pgone", "R5", "reverse check"),
    ("Y4", "2Y", "p", "pg", "in_pgone", "R6", "reverse check"),
]
N_PREREG_ALL = 12     # Holm family of PREREG section 7 (analyst A holds the other 6)


# ---------------------------------------------------------------- small statistics (no scipy in the venv)
def _betacf(a: float, b: float, x: float) -> float:
    tiny, qab, qap, qam = 1e-300, a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 400):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-14:
            break
    return h


def _betai(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def p_two_sided(t: float, df: int) -> float:
    """Two-sided p of Student t with df degrees of freedom."""
    if df <= 0 or not math.isfinite(t):
        return 1.0
    return _betai(df / 2.0, 0.5, df / (df + t * t))


def block_means(x: np.ndarray, k: int = 5) -> np.ndarray:
    """Means of consecutive blocks of k sessions in date order; a short tail is merged into the last block."""
    nb = max(len(x) // k, 1)
    edges = [i * k for i in range(nb)] + [len(x)]
    return np.array([x[edges[i]:edges[i + 1]].mean() for i in range(nb)])


def summarize(d: np.ndarray, r_full: np.ndarray, r_surv: np.ndarray) -> dict:
    n = len(d)
    m = float(d.mean())
    sd = float(d.std(ddof=1))
    se = sd / math.sqrt(n)
    t = day_t(d)
    sgn = 1.0 if m >= 0 else -1.0
    order = np.argsort(-sgn * d, kind="stable")           # "best" = largest d in the direction of the mean
    wo1 = float(np.delete(d, order[:1]).mean())
    wo2 = float(np.delete(d, order[:2]).mean())
    tot = float(d.sum())
    bm = block_means(d, 5)
    ms = float(r_surv.mean())
    rel = m / ms
    return {
        "sessions": n, "mean_full": float(r_full.mean()), "mean_surv": ms, "mean_d": m, "rel_bias_pct": 100 * rel,
        "se_day": se, "day_t": t, "p_raw": p_two_sided(t, n - 1),
        "d_wo_best": wo1, "d_wo_top2": wo2,
        "best_day_share_pct": (100 * float(d[order[0]]) / tot) if tot != 0 else float("nan"),
        "best_day_idx": int(order[0]),
        "share_d0_pct": 100 * float((d == 0).mean()), "sessions_d_nonzero": int((d != 0).sum()),
        "sessions_d_pos": int((d > 0).sum()), "sessions_d_neg": int((d < 0).sum()),
        "blocks5": int(len(bm)), "block5_t": day_t(bm),
        "lo2se_pct_of_surv": 100 * (m - 2 * se) / ms, "hi2se_pct_of_surv": 100 * (m + 2 * se) / ms,
        "sign_wo_top2_holds": bool(m != 0 and wo2 * m > 0),
    }


# ---------------------------------------------------------------- own rebuild of one universe on one session
def load_coef() -> tuple[float, dict]:
    j = json.load(open(COEF))["holdout"]["main"]["B"]
    return float(j["intercept"]), {k: float(v) for k, v in j["coef"].items()}


def top_k(v: np.ndarray, sym: np.ndarray, k: int) -> np.ndarray:
    """Boolean mask of the k largest values, ties A-Z."""
    o = np.lexsort((sym, -v))
    m = np.zeros(len(v), bool)
    m[o[:k]] = True
    return m


def rebuild(g: pd.DataFrame, icpt: float, coef: dict) -> pd.DataFrame:
    """g = the rows of ONE session that are in the universe. Everything is re-ranked among these rows only:
    catalogue (top 25 up + top 25 down), the nine percentiles, the frozen score, the three top-50 lists."""
    sym = g["symbol"].to_numpy().astype(str)
    n = len(g)
    score = np.full(n, icpt)
    pr = {}
    for f in BASE9:
        v = g[f].to_numpy(float)
        p = (pd.Series(v).rank(method="average").to_numpy() - 0.5) / n        # no fact is missing (checked)
        pr[f] = p
        score = score + coef[f"{f}_pr"] * p
    out = pd.DataFrame({"symbol": sym}, index=g.index)
    out["n_E"] = n
    out["y"] = top_k(g["mv_up"].to_numpy(float), sym, 25) | top_k(g["mv_dn"].to_numpy(float), sym, 25)
    out["top_or"] = top_k(pr["or20"], sym, 50)
    out["top_gap"] = top_k(pr["gap"], sym, 50)
    out["top_score"] = top_k(score, sym, 50)
    return out


def rates_of(x: pd.DataFrame, y: np.ndarray | None = None, denom: float | None = None) -> dict:
    """R4, R5 (lift@50 = recall of the fact's top 50 / (50 / n_E)) and R6 (recall@50 of the score, %).
    y / denom let the caller hold the mover list fixed."""
    yy = x["y"].to_numpy(bool) if y is None else y
    den = float(yy.sum()) if denom is None else float(denom)
    n = len(x)
    rec = {k: float((yy & x[f"top_{k}"].to_numpy(bool)).sum()) / den for k in ("or", "gap", "score")}
    return {"R4": rec["or"] / (50.0 / n), "R5": rec["gap"] / (50.0 / n), "R6": 100.0 * rec["score"],
            "n_E": n, "movers": den,
            "hits_or": rec["or"] * den, "hits_gap": rec["gap"] * den, "hits_score": rec["score"] * den}


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    icpt, coef = load_coef()
    st = pd.read_csv(os.path.join(BUILD, "sessions.csv"))
    scored = {"LIVE": st[(st.block == "LIVE") & st.scored_base].session.astype(str).tolist(),
              "2Y": st[(st.block == "2Y") & st.scored_base].session.astype(str).tolist()}
    need = ["session", "symbol", "entity", "mv_up", "mv_dn"] + BASE9
    U = {}
    for blk, fn, tags, mems in (("LIVE", "universe_live.parquet", ("t", "sl", "sr"), ("in_slist", "in_srebuild")),
                                ("2Y", "universe_2y.parquet", ("p", "pg"), ("in_pgone",))):
        cols = need + list(mems) + [f"{c}_{u}" for u in tags for c in ("n_E", "y", "top50_or", "top50_gap", "top50_score")]
        cols += [f"{f}_miss" for f in BASE9]
        u = pd.read_parquet(os.path.join(BUILD, fn), columns=cols)
        u["session"] = u.session.astype(str)
        assert set(u.session) == set(scored[blk]), f"{blk}: sessions differ from sessions.csv scored_base"
        assert not u[[f"{f}_miss" for f in BASE9]].to_numpy(bool).any() or blk == "2Y"
        assert np.isfinite(u[["mv_up", "mv_dn"] + BASE9].to_numpy(float)).all() or blk == "2Y"
        U[blk] = u.sort_values(["session", "symbol"]).reset_index(drop=True)

    # ---------------- 1. own rebuild of every universe, compared with the builder's columns
    check = {}
    RB: dict[tuple[str, str], pd.DataFrame] = {}          # (block, tag) -> rebuilt columns, all sessions
    for blk, tags, mem in (("LIVE", ("t", "sl", "sr"), {"t": None, "sl": "in_slist", "sr": "in_srebuild"}),
                           ("2Y", ("p", "pg"), {"p": None, "pg": "in_pgone"})):
        u = U[blk]
        miss_any = u[[f"{f}_miss" for f in BASE9]].to_numpy(bool).any(axis=1)
        check[f"{blk}_rows_with_missing_fact"] = int(miss_any.sum())
        for tag in tags:
            keep = np.ones(len(u), bool) if mem[tag] is None else u[mem[tag]].to_numpy(bool)
            parts = [rebuild(g, icpt, coef) for _, g in u[keep].groupby("session", sort=True)]
            rb = pd.concat(parts)
            RB[(blk, tag)] = rb
            b = u.loc[rb.index]
            diff = {c: int((rb[a].to_numpy(bool) != b[f"{c}_{tag}"].to_numpy(bool)).sum())
                    for a, c in (("y", "y"), ("top_or", "top50_or"), ("top_gap", "top50_gap"), ("top_score", "top50_score"))}
            diff["n_E"] = int((rb["n_E"].to_numpy() != b[f"n_E_{tag}"].to_numpy(int)).sum())
            diff["rows"] = int(len(rb))
            check[f"rebuild_vs_builder_{blk}_{tag}"] = diff
    print("own rebuild against the builder's columns (cells that differ):")
    for k, v in check.items():
        print("  ", k, v)
    if check["2Y_rows_with_missing_fact"]:
        # the builder's percentile sends a missing fact to 0.5; my rebuild ranks raw values. Say so loudly.
        print("  NOTE 2Y rows with a missing fact:", check["2Y_rows_with_missing_fact"])

    # ---------------- 2. per-session rates, pre-registered configurations
    per_rows, cells, fixed_cells, putback_rows = [], [], [], []
    drop_look = []
    summ_by_cfg = {}
    for cid, blk, ft, stag, memcol, rate, role in CONFIGS:
        u = U[blk]
        sess = scored[blk]
        keep = u[memcol].to_numpy(bool)
        full, surv = RB[(blk, ft)], RB[(blk, stag)]
        ses_full = u.session.to_numpy()
        gi_full = pd.Series(np.arange(len(u))).groupby(ses_full).indices
        # dropped entities, ranked by dropped eligible name-sessions
        dropped = u.loc[~keep]
        ent_n = dropped.groupby("entity").size().sort_values(ascending=False, kind="stable")
        top5 = ent_n.index[:5].tolist()
        rf, rs, rows = [], [], []
        f1, f2 = [], []
        pb = {e: [] for e in top5}
        for s in sess:
            ix = gi_full[s]
            k = keep[ix]
            xf = full.iloc[ix]            # full is aligned with u (keep = all rows)
            assert (xf.index.to_numpy() == u.index.to_numpy()[ix]).all()
            xs = surv.loc[u.index[ix][k]]
            a, b = rates_of(xf), rates_of(xs)
            rf.append(a[rate]); rs.append(b[rate])
            # list held fixed: movers = the FULL universe's catalogue; candidates and picks = the survivor universe
            y_fix = xf["y"].to_numpy(bool)[k]
            c1 = rates_of(xs, y=y_fix)                                   # F1: denominator = kept full-list movers
            c2 = rates_of(xs, y=y_fix, denom=float(xf["y"].sum()))       # F2: denominator = all full-list movers
            f1.append(c1[rate]); f2.append(c2[rate])
            g = u.iloc[ix]
            for e in top5:
                is_e = (g["entity"].to_numpy() == e) & ~k
                if is_e.any():
                    xe = rebuild(g[k | is_e], icpt, coef)
                    pb[e].append(rates_of(xe)[rate])
                else:
                    pb[e].append(b[rate])
            tl = RATES[rate]
            rows.append({"config": cid, "session": s, "r_full": a[rate], "r_surv": b[rate], "d": a[rate] - b[rate],
                         "n_E_full": a["n_E"], "n_E_surv": b["n_E"], "n_dropped": int((~k).sum()),
                         "movers_full": int(a["movers"]), "movers_surv": int(b["movers"]),
                         "hits_full": int(round(a[f"hits_{tl}"])), "hits_surv": int(round(b[f"hits_{tl}"])),
                         "dropped_movers_full_list": int(xf["y"].to_numpy(bool)[~k].sum()),
                         "dropped_in_top50_full": int(xf[f"top_{tl}"].to_numpy(bool)[~k].sum()),
                         "dropped_hits_full": int((xf["y"].to_numpy(bool) & xf[f"top_{tl}"].to_numpy(bool))[~k].sum()),
                         "r_fixed_kept_denom": c1[rate], "r_fixed_all_denom": c2[rate],
                         # same d split exactly in two: (recall_full - recall_surv) x scale_full  +  recall_surv x
                         # (scale_full - scale_surv); scale = n_E / 50 for a lift, 100 for recall in %
                         "d_recall_part": (a[f"hits_{tl}"] / a["movers"] - b[f"hits_{tl}"] / b["movers"])
                         * (a["n_E"] / 50.0 if rate != "R6" else 100.0),
                         "d_pool_size_part": (b[f"hits_{tl}"] / b["movers"])
                         * ((a["n_E"] - b["n_E"]) / 50.0 if rate != "R6" else 0.0)})
        rf, rs, f1, f2 = (np.array(v, float) for v in (rf, rs, f1, f2))
        d = rf - rs
        per_rows += rows
        S = summarize(d, rf, rs)
        rp = np.array([r["d_recall_part"] for r in rows], float)
        pp = np.array([r["d_pool_size_part"] for r in rows], float)
        assert np.allclose(rp + pp, d, atol=1e-9)
        S.update({"d_recall_part": float(rp.mean()), "d_recall_part_day_t": day_t(rp),
                  "d_recall_part_block5_t": day_t(block_means(rp, 5)),
                  "d_recall_part_sessions_nonzero": int((np.abs(rp) > 1e-12).sum()),
                  "d_pool_size_part": float(pp.mean()),
                  "recall_full_pct": 100 * float(np.mean([r["hits_full"] / r["movers_full"] for r in rows])),
                  "recall_surv_pct": 100 * float(np.mean([r["hits_surv"] / r["movers_surv"] for r in rows]))})
        S.update({"config": cid, "block": blk, "survivor_universe": {"sl": "S-LIST", "sr": "S-REBUILD", "pg": "P-GONE"}[stag],
                  "rate": rate, "role": role, "best_day": sess[S.pop("best_day_idx")],
                  "name_sessions_full": int(len(u)), "name_sessions_surv": int(keep.sum()),
                  "dropped_entities": int(dropped.entity.nunique()), "dropped_name_sessions": int(len(dropped)),
                  "sessions_touched": int(dropped.session.nunique())})
        # put-back: each of the 5 largest dropped entities back, one at a time
        pbm = {}
        for e in top5:
            de = rf - np.array(pb[e], float)
            pbm[e] = float(de.mean())
            putback_rows.append({"config": cid, "entity_put_back": e, "dropped_name_sessions_of_entity": int(ent_n[e]),
                                 "mean_d": float(de.mean()), "day_t": day_t(de),
                                 "rel_bias_pct": 100 * float(de.mean()) / float(np.mean(pb[e])),
                                 "mean_d_all_dropped": S["mean_d"]})
        S["putback_min"] = min(pbm.values()); S["putback_max"] = max(pbm.values())
        S["largest_entity"] = top5[0]
        S["d_largest_put_back"] = pbm[top5[0]]
        S["sign_largest_put_back_holds"] = bool(S["mean_d"] != 0 and pbm[top5[0]] * S["mean_d"] > 0)
        summ_by_cfg[cid] = S
        cells.append(S)
        # fixed-list decomposition (POST-HOC by the task brief, counted)
        for nm, fx, what in (("F1", f1, "list held fixed (full-universe catalogue), denominator = its kept movers"),
                             ("F2", f2, "list held fixed, denominator = all its movers (dropped movers count as missed)")):
            dd = rf - fx
            F = summarize(dd, rf, fx)
            F.pop("best_day_idx")
            F.update({"config": f"{cid}-{nm}", "parent": cid, "what": what, "label": "POST-HOC (task brief), counted",
                      "list_effect_mean": float((fx - rs).mean()), "list_effect_day_t": day_t(fx - rs),
                      "total_mean_d_rebuilt": S["mean_d"]})
            fixed_cells.append(F)
        # the dropped names' own counts (supporting, one look per universe pair)
        if cid in ("L6", "L8", "Y4"):
            xf_all = full
            dm = ~keep
            row = {"universe_pair": f"{blk} {S['survivor_universe']}", "dropped_name_sessions": int(dm.sum()),
                   "kept_name_sessions": int(keep.sum())}
            for nm, m in (("dropped", dm), ("kept", keep)):
                yv = xf_all["y"].to_numpy(bool)[m]
                row[f"{nm}_mover_rate_pct"] = 100 * float(yv.mean())
                for tl in ("or", "gap", "score"):
                    tv = xf_all[f"top_{tl}"].to_numpy(bool)[m]
                    row[f"{nm}_in_top50_{tl}_pct"] = 100 * float(tv.mean())
                    row[f"{nm}_top50_{tl}_n"] = int(tv.sum())
                    row[f"{nm}_top50_{tl}_hits"] = int((tv & yv).sum())
                row[f"{nm}_movers_n"] = int(yv.sum())
            drop_look.append(row)

    ev = []
    for blk, ft, memcol, lab in (("LIVE", "t", "in_slist", "S-LIST"), ("LIVE", "t", "in_srebuild", "S-REBUILD")):
        u, full = U[blk], RB[(blk, ft)]
        m = ~u[memcol].to_numpy(bool)
        x = pd.concat([u.loc[m, ["session", "symbol", "entity", "gap", "or20", "mv_up", "mv_dn"]],
                       full.loc[m, ["y", "top_or", "top_gap", "top_score"]]], axis=1)
        x = x[x[["y", "top_or", "top_gap", "top_score"]].any(axis=1)]
        x.insert(0, "dropped_by", lab)
        ev.append(x)
    ev = pd.concat(ev)
    ev.to_csv(os.path.join(OUT, "dropped_events_live.csv"), index=False)

    # ---------------- 3. Holm and classes (PREREG section 7)
    ps = sorted((c["p_raw"], c["config"]) for c in cells)
    holm6, run = {}, 0.0
    for i, (p, cid) in enumerate(ps):
        run = max(run, min(1.0, (len(ps) - i) * p))
        holm6[cid] = run
    for c in cells:
        c["p_holm_own6"] = holm6[c["config"]]                    # lower bound of the Holm-12 value
        c["p_bonf12"] = min(1.0, N_PREREG_ALL * c["p_raw"])      # upper bound of the Holm-12 value
        rel = abs(c["rel_bias_pct"])
        signs = c["sign_wo_top2_holds"] and c["sign_largest_put_back_holds"]

        def klass(p_adj: float) -> str:
            if p_adj < 0.05 and signs:
                k = "MATERIAL" if rel >= 10 else "FIRM-SMALL"
                return k if abs(c["block5_t"]) >= 2 else f"UNSTABLE (was {k}; 5-session block t under 2)"
            if rel < 2 and c["lo2se_pct_of_surv"] > -3 and c["hi2se_pct_of_surv"] < 3:
                return "FIRM-NONE"
            return "UNSTABLE"
        c["class_if_bonf12"] = klass(c["p_bonf12"])
        c["class_if_holm_own6"] = klass(c["p_holm_own6"])
        c["class"] = c["class_if_bonf12"] if c["class_if_bonf12"] == c["class_if_holm_own6"] else \
            f"{c['class_if_bonf12']} .. {c['class_if_holm_own6']} (depends on Holm over all 12)"

    # ---------------- 4. TRUE / PACK recall level against KH-04 (basis check the builder did not print)
    k4 = pd.read_csv(KH04_PS, comment="#")
    k4["session"] = k4.session.astype(str)
    per = pd.DataFrame(per_rows)
    lv = {}
    for cid, lab in (("L6", "LIVE TRUE, daily basis"), ("Y4", "2Y PACK (KH-04's own build)")):
        m = per[per.config == cid][["session", "r_full"]].merge(k4[["session", "recall50_B"]], on="session")
        dd = (m.r_full - m.recall50_B).to_numpy(float)
        lv[cid] = {"what": lab, "shared_sessions": int(len(m)), "here": float(m.r_full.mean()),
                   "kh04_minute_basis": float(m.recall50_B.mean()), "diff_points": float(dd.mean()),
                   "day_t": day_t(dd), "max_abs_session_diff": float(np.abs(dd).max()) if len(dd) else None,
                   "flag_over_3_points": bool(abs(dd.mean()) > 3)}

    # ---------------- 5. write
    per.to_csv(os.path.join(OUT, "per_session.csv"), index=False)
    pd.DataFrame(cells).to_csv(os.path.join(OUT, "cells.csv"), index=False)
    pd.DataFrame(fixed_cells).to_csv(os.path.join(OUT, "fixed_list_cells.csv"), index=False)
    pd.DataFrame(putback_rows).to_csv(os.path.join(OUT, "putback.csv"), index=False)
    pd.DataFrame(drop_look).to_csv(os.path.join(OUT, "dropped_look.csv"), index=False)
    for fn in ("per_session.csv", "cells.csv", "fixed_list_cells.csv", "putback.csv", "dropped_look.csv",
               "dropped_events_live.csv"):
        p = os.path.join(OUT, fn)
        body = open(p).read()
        open(p, "w").write(f"# {NOTE}\n" + body)
    summary = {"note": NOTE, "study": "BAR STUDY: Live session bars (L4, L5, L6, L8) and 2-year history bars (Y3, Y4); tiers never mixed",
               "configurations_scored": {"pre_registered": len(cells), "post_hoc_fixed_list": len(fixed_cells),
                                         "post_hoc_dropped_look": 1, "basis_check_recall_level": 1},
               "rebuild_check": check, "recall_level_vs_kh04": lv, "cells": cells, "fixed_list": fixed_cells,
               "putback": putback_rows, "dropped_look": drop_look}
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=1, default=float)

    pd.set_option("display.width", 250, "display.max_columns", 60, "display.float_format", lambda v: f"{v:.4f}")
    cdf = pd.DataFrame(cells)
    print(cdf[["config", "survivor_universe", "rate", "sessions", "name_sessions_full", "name_sessions_surv",
               "dropped_entities", "dropped_name_sessions", "mean_full", "mean_surv", "mean_d", "rel_bias_pct"]])
    print(cdf[["config", "se_day", "day_t", "p_raw", "p_holm_own6", "p_bonf12", "d_wo_best", "d_wo_top2",
               "best_day_share_pct", "best_day", "share_d0_pct", "sessions_d_pos", "sessions_d_neg"]])
    print(cdf[["config", "blocks5", "block5_t", "lo2se_pct_of_surv", "hi2se_pct_of_surv", "putback_min", "putback_max",
               "largest_entity", "d_largest_put_back", "sign_wo_top2_holds", "sign_largest_put_back_holds", "class"]])
    fdf = pd.DataFrame(fixed_cells)
    print(fdf[["config", "mean_full", "mean_surv", "mean_d", "rel_bias_pct", "day_t", "d_wo_best", "d_wo_top2",
               "best_day_share_pct", "share_d0_pct", "block5_t", "list_effect_mean", "list_effect_day_t", "total_mean_d_rebuilt"]])
    print(cdf[["config", "recall_full_pct", "recall_surv_pct", "d_recall_part", "d_recall_part_day_t",
               "d_recall_part_block5_t", "d_recall_part_sessions_nonzero", "d_pool_size_part"]])
    print("raw p:", {c["config"]: f"{c['p_raw']:.3g}" for c in cells})
    print(ev.to_string())
    print(pd.DataFrame(putback_rows))
    print(pd.DataFrame(drop_look).T)
    print(json.dumps(lv, indent=1))


if __name__ == "__main__":
    main()
