"""KH-20 survivorship bend - ANALYST A: base rate, repeat rate, repeat ratio (L1, L2, L3, L7, Y1, Y2).

Educational only - not financial advice.

BAR STUDY on "Live session bars" (L rows) and "2-year history bars" (Y rows); the tiers are never mixed in a number.
No trade, no R.  Reads only the builder's files in /home/user/kh20-scratch/build/ (no bar pack is opened here).
Own code: the catalogue (top 25 up + top 25 down, ties A-Z) and the repeat flags are rebuilt here from the raw
per-name moves and checked against the builder's columns before anything is scored; the same routine then builds the
"one dropped entity put back" universes of PREREG section 7.

Configurations scored: 6 (L1, L2, L3, L7, Y1, Y2), as assigned in PREREG section 8.  Companion prints (pooled rates,
the A5 difference R2 - R1, the KH-04 basis check) are the same six configurations aggregated another way, or
PREREG-named checks; they are not classed.

Run:  /home/user/kh20-scratch/venv/bin/python code/analyst_a_rates.py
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
REPO = os.path.abspath(os.path.join(RUN, "..", "..", "..", ".."))
sys.path.insert(0, REPO)
from mcf.analytics.robust import day_t  # noqa: E402  (PREREG: day-clustered t from this function)

BUILD = "/home/user/kh20-scratch/build"
OUT = os.path.join(RUN, "analyst_a")
LAGS = (1, 2, 3, 4, 5)
N_CONFIGS_ALL = 12          # Holm family of PREREG section 7 (A has 6 of them, B the other 6)


# ---------------------------------------------------------------- own universe builder
def top25(v: np.ndarray, sym: np.ndarray) -> np.ndarray:
    """True for the 25 largest finite values (ties A-Z)."""
    ok = np.isfinite(v)
    idx = np.flatnonzero(ok)
    o = idx[np.lexsort((sym[idx], -v[idx]))][:25]
    out = np.zeros(len(v), bool)
    out[o] = True
    return out


def build_universe(u: pd.DataFrame, keep: np.ndarray, warm: dict | None = None) -> pd.DataFrame:
    """Rows of u[keep] with n_E, y, rep5 rebuilt inside the universe.
    warm = {k: bool array over u rows} supplies lag-k membership where the lag session is before the first session
    of the file (2Y block only: the 5 warm-up list sessions are not in the file)."""
    x = u.loc[keep, ["session", "gidx", "symbol", "entity", "mv_up", "mv_dn"]].copy()
    pos = np.flatnonzero(keep)
    sym = x.symbol.to_numpy().astype(str)
    y = np.zeros(len(x), bool)
    nE = np.zeros(len(x), int)
    up, dn = x.mv_up.to_numpy(float), x.mv_dn.to_numpy(float)
    for _, ix in x.groupby("gidx", sort=False).indices.items():
        y[ix] = top25(up[ix], sym[ix]) | top25(dn[ix], sym[ix])
        nE[ix] = len(ix)
    x["n_E"], x["y"] = nE, y
    g = x.gidx.to_numpy()
    g0 = int(g.min())
    mem_set = set(zip(g[y].tolist(), x.entity.to_numpy().astype(str)[y].tolist()))
    ent = x.entity.to_numpy().astype(str)
    rep = np.zeros(len(x), bool)
    for k in LAGS:
        inside = (g - k) >= g0
        m = np.fromiter(((gi - k, e) in mem_set for gi, e in zip(g.tolist(), ent.tolist())), bool, len(x))
        m &= inside
        if warm is not None:
            m |= (~inside) & warm[k][pos]
        rep |= m
    x["rep5"] = rep
    return x


def per_session(x: pd.DataFrame) -> pd.DataFrame:
    g = x.groupby("session", sort=True)
    o = pd.DataFrame({"n_E": g.size(), "movers": g.y.sum(), "n_rep": g.rep5.sum(),
                      "rep_movers": (x.y & x.rep5).groupby(x.session).sum()})
    o["R1"] = 100.0 * o.movers / o.n_E
    o["R2"] = 100.0 * o.rep_movers / o.n_rep.where(o.n_rep > 0)
    o["R3"] = o.R2 / o.R1
    o["A5"] = o.R2 - o.R1
    return o


# ---------------------------------------------------------------- statistics
def t_p(t: float, df: int) -> float:
    """Two-sided p of Student t (regularised incomplete beta by continued fraction; no scipy needed)."""
    if df <= 0 or not math.isfinite(t):
        return float("nan")
    xx = df / (df + t * t)
    a, b = df / 2.0, 0.5

    def betacf(a, b, x):
        qab, qap, qam = a + b, a + 1.0, a - 1.0
        c, d = 1.0, 1.0 - qab * x / qap
        d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
        h = d
        for m in range(1, 400):
            m2 = 2 * m
            aa = m * (b - m) * x / ((qam + m2) * (a + m2))
            d = 1.0 + aa * d
            d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
            c = 1.0 + aa / c
            c = c if abs(c) > 1e-300 else 1e-300
            h *= d * c
            aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
            d = 1.0 + aa * d
            d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
            c = 1.0 + aa / c
            c = c if abs(c) > 1e-300 else 1e-300
            de = d * c
            h *= de
            if abs(de - 1.0) < 1e-14:
                break
        return h

    if xx <= 0:
        return 0.0
    if xx >= 1:
        return 1.0
    lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(xx) + b * math.log(1 - xx)
    if xx < (a + 1) / (a + b + 2):
        return min(1.0, math.exp(lb) * betacf(a, b, xx) / a)
    return min(1.0, 1.0 - math.exp(lb) * betacf(b, a, 1 - xx) / b)


def block_t(d: np.ndarray, size: int = 5) -> tuple[float, int]:
    """t on means of consecutive 5-session blocks (a final short block of < 3 sessions joins the block before)."""
    cuts = list(range(0, len(d), size))
    blocks = [d[i:i + size] for i in cuts]
    if len(blocks) > 1 and len(blocks[-1]) < 3:
        blocks[-2] = np.concatenate([blocks[-2], blocks[-1]])
        blocks.pop()
    return day_t([float(b.mean()) for b in blocks]), len(blocks)


def stats(d: np.ndarray, rf: np.ndarray, rs: np.ndarray) -> dict:
    n = len(d)
    md = float(d.mean())
    sd = float(d.std(ddof=1))
    se = sd / math.sqrt(n)
    t = day_t(d.tolist())
    sgn = 1.0 if md >= 0 else -1.0
    order = np.argsort(-sgn * d, kind="stable")          # largest d in the direction of the mean first
    wo1 = float(np.delete(d, order[:1]).mean())
    wo2 = float(np.delete(d, order[:2]).mean())
    tot = float(d.sum())
    bt, nb = block_t(d)
    mrs = float(rs.mean())
    return {"sessions": n, "mean_full": float(rf.mean()), "mean_surv": mrs, "mean_d": md,
            "rel_bias_pct": 100.0 * md / mrs, "se_d": se, "day_t": t, "p_raw": t_p(t, n - 1) if sd > 0 else 1.0,
            "mean_d_wo_best": wo1, "mean_d_wo_top2": wo2,
            "best_day_share_pct": (100.0 * float(d[order[0]]) / tot) if tot != 0 else float("nan"),
            "share_d_zero_pct": 100.0 * float((d == 0).mean()),
            "n_pos": int((d > 0).sum()), "n_neg": int((d < 0).sum()),
            "block5_t": bt, "block5_n": nb,
            "band_lo_pct_of_surv": 100.0 * (md - 2 * se) / mrs, "band_hi_pct_of_surv": 100.0 * (md + 2 * se) / mrs}


# ---------------------------------------------------------------- main
def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    ses = pd.read_csv(os.path.join(BUILD, "sessions.csv"))
    ses = ses[ses.good.astype(bool)]
    base_s = set(ses.session[ses.scored_base.astype(bool)])
    rep_s = set(ses.session[ses.scored_repeat.astype(bool)])

    lcols = ["session", "symbol", "entity", "gidx", "in_slist", "in_srebuild", "mv_up", "mv_dn"] + \
            [f"{c}_{u}" for u in ("t", "sl", "sr") for c in ("n_E", "y", "rep5")]
    ycols = ["session", "symbol", "entity", "gidx", "in_pgone", "hist_gap", "mv_up", "mv_dn"] + \
            [f"{c}_{u}" for u in ("p", "pg") for c in ("n_E", "y", "rep5")] + \
            [f"mem{k}_{u}" for u in ("p", "pg") for k in LAGS]
    UL = pd.read_parquet(os.path.join(BUILD, "universe_live.parquet"), columns=lcols).reset_index(drop=True)
    UY = pd.read_parquet(os.path.join(BUILD, "universe_2y.parquet"), columns=ycols).reset_index(drop=True)
    assert UL.session.min() >= "2026-10-06" and UY.session.min() >= "2025-04-07" and UY.session.max() <= "2026-10-05"
    assert set(UL.session) <= base_s and set(UY.session) <= base_s

    blocks = {
        "LIVE": dict(u=UL, full="t", warm=False, surv={"sl": UL.in_slist.to_numpy(bool),
                                                      "sr": UL.in_srebuild.to_numpy(bool)}),
        "2Y": dict(u=UY, full="p", warm=True, surv={"pg": UY.in_pgone.to_numpy(bool)}),
    }

    def warm_for(u: pd.DataFrame, tag_kept: str, putback: np.ndarray | None) -> dict:
        """Lag membership on the warm-up list sessions (not in the file): the builder's own flags of universe
        tag_kept; for put-back rows (outside tag_kept) the PACK flags.  Approximation only for put-back runs."""
        w = {}
        for k in LAGS:
            a = u[f"mem{k}_{tag_kept}"].to_numpy(dtype=object)
            a = np.where(pd.isna(a), False, a).astype(bool)
            if putback is not None:
                a = np.where(putback, u[f"mem{k}_p"].fillna(False).to_numpy(bool), a)
            w[k] = a
        return w

    # ---- 1. rebuild every universe with own code and compare with the builder's columns
    checks, PS, XU = {}, {}, {}
    for bname, B in blocks.items():
        u = B["u"]
        for tag, keep in [(B["full"], np.ones(len(u), bool))] + list(B["surv"].items()):
            x = build_universe(u, keep, warm_for(u, tag, None) if B["warm"] else None)
            ref = u.loc[keep]
            mm = {c: int((x[c].to_numpy() != ref[f"{c}_{tag}"].to_numpy(dtype=x[c].dtype)).sum())
                  for c in ("n_E", "y", "rep5")}
            checks[f"{bname}:{tag}"] = {"rows": int(keep.sum()), "mismatch_vs_builder": mm}
            assert sum(mm.values()) == 0, (bname, tag, mm)
            XU[tag] = x
            PS[tag] = per_session(x)

    # ---- 2. configurations
    CONFIGS = [("L1", "LIVE", "sl", "R1", base_s), ("L2", "LIVE", "sl", "R2", rep_s), ("L3", "LIVE", "sl", "R3", rep_s),
               ("L7", "LIVE", "sr", "R3", rep_s), ("Y1", "2Y", "pg", "R1", base_s), ("Y2", "2Y", "pg", "R3", rep_s)]

    def dropped_info(bname: str, tag: str, sess: list[str]) -> pd.Series:
        B = blocks[bname]
        u = B["u"]
        m = (~B["surv"][tag]) & u.session.isin(sess).to_numpy()
        return u.loc[m].groupby("entity").size().sort_values(ascending=False, kind="stable")

    rows, cells, putrows = [], [], []
    for cfg, bname, tag, rate, sset in CONFIGS:
        B = blocks[bname]
        u = B["u"]
        f, s = PS[B["full"]], PS[tag]
        sess = sorted(x for x in f.index if x in sset)
        rf, rs = f.loc[sess, rate].to_numpy(float), s.loc[sess, rate].to_numpy(float)
        assert np.isfinite(rf).all() and np.isfinite(rs).all()
        d = rf - rs
        st = stats(d, rf, rs)
        for i, se_ in enumerate(sess):
            rows.append({"config": cfg, "session": se_, "r_full": rf[i], "r_surv": rs[i], "d": d[i],
                         "n_E_full": int(f.n_E[se_]), "n_E_surv": int(s.n_E[se_]),
                         "n_rep_full": int(f.n_rep[se_]), "n_rep_surv": int(s.n_rep[se_])})
        drop = dropped_info(bname, tag, sess)
        xf, xs = XU[B["full"]], XU[tag]
        inS_f, inS_s = xf.session.isin(sess), xs.session.isin(sess)
        pooled = {}
        for nm, xx, ii in (("full", xf, inS_f), ("surv", xs, inS_s)):
            z = xx[ii]
            pooled[f"pool_R1_{nm}"] = 100.0 * z.y.mean()
            pooled[f"pool_R2_{nm}"] = 100.0 * z.y[z.rep5].mean()
            pooled[f"pool_R3_{nm}"] = pooled[f"pool_R2_{nm}"] / pooled[f"pool_R1_{nm}"]
            pooled[f"rows_{nm}"] = int(len(z))
            pooled[f"rep_rows_{nm}"] = int(z.rep5.sum())
        a5f, a5s = f.loc[sess, "A5"].to_numpy(float), s.loc[sess, "A5"].to_numpy(float)
        # put-back: each of the 5 largest dropped entities (by dropped eligible name-sessions) one at a time
        pb = []
        for e in drop.index[:5]:
            put = (u.entity == e).to_numpy() & ~B["surv"][tag]
            keep = B["surv"][tag] | put
            x = build_universe(u, keep, warm_for(u, tag, put) if B["warm"] else None)
            p = per_session(x)
            dd = rf - p.loc[sess, rate].to_numpy(float)
            pb.append({"config": cfg, "entity_put_back": e, "its_name_sessions": int(drop[e]),
                       "mean_d": float(dd.mean()), "day_t": day_t(dd.tolist()),
                       "share_d_zero_pct": 100.0 * float((dd == 0).mean())})
        putrows += pb
        pbm = [q["mean_d"] for q in pb]
        sgn = lambda v: 0 if v == 0 else (1 if v > 0 else -1)  # noqa: E731
        c = {"config": cfg, "block": bname, "survivor_universe": {"sl": "S-LIST", "sr": "S-REBUILD", "pg": "P-GONE"}[tag],
             "rate": rate, **st,
             "A5_full": float(a5f.mean()), "A5_surv": float(a5s.mean()), **pooled,
             "dropped_entities": int(len(drop)), "dropped_name_sessions": int(drop.sum()),
             "largest_dropped": f"{drop.index[0]} ({int(drop.iloc[0])})" if len(drop) else "",
             "putback_largest_mean_d": pbm[0] if pbm else float("nan"),
             "putback_min_mean_d": min(pbm) if pbm else float("nan"),
             "putback_max_mean_d": max(pbm) if pbm else float("nan"),
             "sign_wo_top2_holds": sgn(st["mean_d_wo_top2"]) == sgn(st["mean_d"]) != 0,
             "sign_putback_largest_holds": bool(pbm) and sgn(pbm[0]) == sgn(st["mean_d"]) != 0}
        cells.append(c)

    C = pd.DataFrame(cells)
    # ---- 3. Holm over the 12-configuration family.  Analyst B's six p-values are not read (independence), so two
    #         bounds: HI = B's six p-values all larger than mine (my ranks 1..6, multipliers 12..7);
    #                 LO = B's six all smaller (multipliers 6..1, and B's own adjusted p ignored).  Bonferroni = p x 12.
    o = C.p_raw.to_numpy().argsort(kind="stable")
    hi, lo = np.zeros(len(C)), np.zeros(len(C))
    rh = rl = 0.0
    for i, j in enumerate(o):
        rh = max(rh, min(1.0, (N_CONFIGS_ALL - i) * C.p_raw[j]))
        rl = max(rl, min(1.0, (N_CONFIGS_ALL - 6 - i) * C.p_raw[j]))
        hi[j], lo[j] = rh, rl
    C["p_holm_hi"], C["p_holm_lo"] = hi, lo
    C["p_bonf12"] = np.minimum(1.0, C.p_raw * N_CONFIGS_ALL)

    def klass(r) -> str:
        signs = r.sign_wo_top2_holds and r.sign_putback_largest_holds
        firm_none = abs(r.rel_bias_pct) < 2.0 and r.band_lo_pct_of_surv > -3.0 and r.band_hi_pct_of_surv < 3.0
        if r.p_holm_hi < 0.05 and signs:
            k = "MATERIAL" if abs(r.rel_bias_pct) >= 10.0 else "FIRM-SMALL"
            if abs(r.block5_t) < 2.0:
                k = "UNSTABLE (downgraded: block t < 2)" if not firm_none else "FIRM-NONE (FIRM-SMALL lost on block t < 2)"
            return k
        if r.p_holm_lo < 0.05 and signs and not firm_none:
            return "UNSTABLE/FIRM-SMALL? (depends on B's p-values)"
        return "FIRM-NONE" if firm_none else "UNSTABLE"

    C["class"] = C.apply(klass, axis=1)

    # ---- 4. mechanical part of the base-rate bias (exact identity, not a configuration)
    mech = {}
    for cfg, full, tag in (("L1", "t", "sl"), ("Y1", "p", "pg")):
        f, s = PS[full], PS[tag]
        # rate if the survivor universe kept its own mover count but had the full universe's name count
        mech[cfg] = {"mean_movers_full": float(f.movers.mean()), "mean_movers_surv": float(s.movers.mean()),
                     "mean_dropped_share_pct": float((100.0 * (f.n_E - s.n_E) / f.n_E).mean()),
                     "mean_d_from_name_count_only": float((100.0 * s.movers / f.n_E - 100.0 * s.movers / s.n_E).mean()),
                     "mean_d_from_mover_count_only": float((100.0 * (f.movers - s.movers) / f.n_E).mean()),
                     "sessions_movers_differ": int((f.movers != s.movers).sum())}

    # ---- 5. dropped names: their own pooled rates inside the FULL universe (companion to L2/L3; who drives d)
    who = []
    for bname, full, tag, sset in (("LIVE", "t", "sl", rep_s), ("LIVE", "t", "sr", rep_s), ("2Y", "p", "pg", rep_s)):
        B = blocks[bname]
        xf = XU[full]
        xf = xf[xf.session.isin(sset)]
        keepmask = pd.Series(B["surv"][tag], index=B["u"].index).reindex(xf.index).to_numpy()
        for lab, z in (("dropped", xf[~keepmask]), ("kept", xf[keepmask])):
            who.append({"block": bname, "survivor_universe": tag, "group": lab, "rows": int(len(z)),
                        "entities": int(z.entity.nunique()), "sessions": int(z.session.nunique()),
                        "mover_rate_pct": 100.0 * float(z.y.mean()) if len(z) else float("nan"),
                        "movers": int(z.y.sum()), "rep_rows": int(z.rep5.sum()),
                        "rep_movers": int((z.y & z.rep5).sum()),
                        "repeat_rate_pct": 100.0 * float(z.y[z.rep5].mean()) if z.rep5.any() else float("nan")})
        xd = xf[~keepmask]
        for e, z in xd.groupby("entity"):
            who.append({"block": bname, "survivor_universe": tag, "group": f"dropped:{e}", "rows": int(len(z)),
                        "entities": 1, "sessions": int(z.session.nunique()),
                        "mover_rate_pct": 100.0 * float(z.y.mean()), "movers": int(z.y.sum()),
                        "rep_rows": int(z.rep5.sum()), "rep_movers": int((z.y & z.rep5).sum()),
                        "repeat_rate_pct": 100.0 * float(z.y[z.rep5].mean()) if z.rep5.any() else float("nan")})

    # ---- 6. KH-04 basis check: A5 on TRUE, Live sessions shared with KH-04 (to 2026-12-23), repeat-scored here
    t = PS["t"]
    sh = sorted(x for x in t.index if x in rep_s and x <= "2026-12-23")
    xt = XU["t"]
    zt = xt[xt.session.isin(sh)]
    a5 = t.loc[sh, "A5"].to_numpy(float)
    o5 = np.argsort(-a5)
    basis = {"sessions": len(sh), "first": sh[0], "last": sh[-1], "rows": int(len(zt)), "rep_rows": int(zt.rep5.sum()),
             "pooled_repeat_rate_pct": 100.0 * float(zt.y[zt.rep5].mean()), "pooled_base_rate_pct": 100.0 * float(zt.y.mean()),
             "pooled_ratio": float(zt.y[zt.rep5].mean() / zt.y.mean()),
             "mean_session_R2": float(t.loc[sh, "R2"].mean()), "mean_session_R1": float(t.loc[sh, "R1"].mean()),
             "mean_session_ratio": float(t.loc[sh, "R3"].mean()),
             "A5_mean_pts": float(a5.mean()), "A5_day_t": day_t(a5.tolist()),
             "A5_wo_best": float(np.delete(a5, o5[:1]).mean()), "A5_wo_top2": float(np.delete(a5, o5[:2]).mean()),
             "A5_best_day_share_pct": 100.0 * float(a5[o5[0]] / a5.sum()),
             "kh04_published": {"sessions": 53, "rep_rows": 9800, "repeat_rate_pct": 7.11, "base_rate_pct": 3.95,
                                "ratio": 1.80, "A5_pts": 3.16, "day_t": 7.66}}
    # all 52 repeat-scored Live sessions, TRUE, for the record
    a5all = t.loc[sorted(x for x in t.index if x in rep_s), "A5"].to_numpy(float)
    basis["all52_A5_mean_pts"] = float(a5all.mean())
    basis["all52_A5_day_t"] = day_t(a5all.tolist())

    # ---- 7. write
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "per_session.csv"), index=False, float_format="%.8g")
    C.to_csv(os.path.join(OUT, "cells.csv"), index=False, float_format="%.8g")
    pd.DataFrame(putrows).to_csv(os.path.join(OUT, "putback.csv"), index=False, float_format="%.8g")
    pd.DataFrame(who).to_csv(os.path.join(OUT, "dropped_vs_kept.csv"), index=False, float_format="%.8g")
    summ = {"note": "Educational only - not financial advice", "configurations_scored": len(CONFIGS),
            "configs": [c[0] for c in CONFIGS], "own_rebuild_vs_builder": checks, "mechanical_base_rate": mech,
            "kh04_basis_check_TRUE_live": basis,
            "slist_dropped_in_base_sessions": {k: int(v) for k, v in dropped_info("LIVE", "sl", sorted(base_s)).items()},
            "slist_dropped_in_repeat_sessions": {k: int(v) for k, v in dropped_info("LIVE", "sl", sorted(rep_s)).items()}}
    with open(os.path.join(OUT, "summary.json"), "w") as fh:
        json.dump(summ, fh, indent=1, default=float)

    pd.set_option("display.width", 250, "display.max_columns", 60, "display.float_format", lambda v: f"{v:.5g}")
    print(json.dumps(checks))
    print(C.T.to_string())
    print(pd.DataFrame(putrows).to_string())
    print(pd.DataFrame(who).to_string())
    print(json.dumps(mech, indent=1))
    print(json.dumps(basis, indent=1))


if __name__ == "__main__":
    main()
