"""Educational only — not financial advice.

KH-20 survivorship bend — SKEPTIC (statistics lens).  Own code; imports nothing from the analysts' scripts.
BAR STUDY on Live session bars (L rows) and 2-year history bars (Y rows); tiers never mixed; no trade, no R.
Reads only the builder tables in /home/user/kh20-scratch/build/ (no bar pack, no Alpaca, no MarcoFlow) and, for the
agreement check, the analysts' per-session CSVs.

What it does
  1. Rebuilds every universe from the raw columns (mv_up, mv_dn, nine facts, entity, gidx) and checks the builder's
     per-universe columns; scores the 12 pre-registered configurations again.
  2. For each: day t, 5-session block t, Newey-West t, exact / Monte-Carlo sign-flip p, sign test on the non-zero
     sessions, session bootstrap and 5-session block bootstrap intervals, w/o best day / top 2 days, best-day share.
  3. Exact Holm over the 12, with three different p-values (day t, block t, sign-flip), and a Bonferroni bound over
     every test cell the three analysts printed.
  4. Entity level: each dropped entity removed ALONE (its own contribution), additivity, sign counts, entity bootstrap.
  5. Scale: relative bias per 1% of names dropped, with intervals.
  6. Pooled-ratio version of the repeat ratio, tier gap, arithmetic identities, time-slope honesty check.
Run:  /home/user/kh20-scratch/venv/bin/python code/skeptic_stats_kh20.py     (about 2 minutes)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(__file__).resolve().parents[1]
REPO = RUN.parents[3]
sys.path.insert(0, str(REPO))
from mcf.analytics.robust import day_t  # noqa: E402

S = Path("/home/user/kh20-scratch/build")
OUT = RUN / "skeptic_stats"
OUT.mkdir(exist_ok=True)
FACTS = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]
COEF = json.loads((REPO / "research/kestrel/runs/2026-12-30-KH-repeat-movers/frozen/ranker_coefs.json").read_text())["holdout"]["main"]["B"]
RNG = np.random.default_rng(20270102)
NB = 20000


# ---------------------------------------------------------------- small statistics helpers (own)
def t_p(t: float, df: int) -> float:
    """two-sided p of Student t (numerical integration of the density; no scipy needed)."""
    if not np.isfinite(t) or df < 1:
        return float("nan")
    x = df / (df + t * t)
    # regularised incomplete beta I_x(df/2, 1/2) by numerical integration
    a, b = df / 2.0, 0.5
    n = 200000
    u = (np.arange(n) + 0.5) / n * x
    f = u ** (a - 1) * (1 - u) ** (b - 1)
    lb = math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)
    val = f.sum() * (x / n) / math.exp(lb)
    return float(min(1.0, max(0.0, val)))


def blocks5(d: np.ndarray) -> np.ndarray:
    k = len(d) // 5
    out = [d[i * 5:(i + 1) * 5].mean() for i in range(k)]
    rest = d[k * 5:]
    if len(rest) >= 3:
        out.append(rest.mean())
    elif len(rest) and out:
        out[-1] = d[(k - 1) * 5:].mean()
    return np.array(out)


def nw_t(d: np.ndarray, lag: int = 5) -> float:
    n = len(d)
    e = d - d.mean()
    v = (e @ e) / n
    for k in range(1, lag + 1):
        v += 2 * (1 - k / (lag + 1)) * (e[k:] @ e[:-k]) / n
    return float(d.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def signflip_p(d: np.ndarray) -> float:
    """two-sided sign-flip (randomisation) p of the mean; exact when <= 18 non-zero sessions."""
    nz = d[np.abs(d) > 1e-12]
    if len(nz) == 0:
        return 1.0
    obs = abs(nz.sum())
    if len(nz) <= 18:
        m = len(nz)
        signs = ((np.arange(2 ** m)[:, None] >> np.arange(m)) & 1) * 2 - 1
        s = np.abs(signs @ nz)
        return float((s >= obs - 1e-12).mean())
    s = np.abs(RNG.choice([-1.0, 1.0], size=(NB, len(nz))) @ nz)
    return float(((s >= obs - 1e-12).sum() + 1) / (NB + 1))


def binom_two_sided(k: int, n: int) -> float:
    if n == 0:
        return 1.0
    pm = [math.comb(n, i) * 0.5 ** n for i in range(n + 1)]
    return float(min(1.0, sum(p for p in pm if p <= pm[k] + 1e-15)))


def boot_ci(d: np.ndarray, block: int = 1) -> tuple[float, float, float]:
    """percentile 95% interval of the mean, resampling sessions (block = 1) or moving blocks; share with the mean's sign."""
    n = len(d)
    if block == 1:
        idx = RNG.integers(0, n, size=(NB, n))
    else:
        nb = int(math.ceil(n / block))
        st = RNG.integers(0, n - block + 1, size=(NB, nb))
        idx = (st[:, :, None] + np.arange(block)[None, None, :]).reshape(NB, -1)[:, :n]
    m = d[idx].mean(axis=1)
    sg = np.sign(d.mean())
    return float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975)), float((np.sign(m) == sg).mean())


def holm(p: dict) -> dict:
    ks = sorted(p, key=lambda k: p[k])
    m, run, out = len(ks), 0.0, {}
    for i, k in enumerate(ks):
        run = max(run, min(1.0, (m - i) * p[k]))
        out[k] = run
    return out


def cell(d: np.ndarray, surv_mean: float) -> dict:
    d = np.asarray(d, float)
    n = len(d)
    m = d.mean()
    se = d.std(ddof=1) / math.sqrt(n)
    t = day_t(d.tolist())
    o = np.argsort(-d * np.sign(m) if m != 0 else -d, kind="stable")
    b = blocks5(d)
    bt = day_t(b.tolist())
    nz = d[np.abs(d) > 1e-12]
    lo, hi, same = boot_ci(d)
    blo, bhi, bsame = boot_ci(d, 5)
    return dict(sessions=n, mean_d=m, rel_bias_pct=100 * m / surv_mean, se=se, day_t=t, p_t=t_p(t, n - 1),
                wo_best=np.delete(d, o[:1]).mean(), wo_top2=np.delete(d, o[:2]).mean(),
                best_day_share_pct=100 * d[o[0]] / d.sum() if abs(d.sum()) > 1e-12 else float("nan"),
                top2_share_pct=100 * d[o[:2]].sum() / d.sum() if abs(d.sum()) > 1e-12 else float("nan"),
                n_nonzero=int(len(nz)), n_pos=int((nz > 0).sum()), n_neg=int((nz < 0).sum()),
                p_sign_test=binom_two_sided(int((nz > 0).sum()), len(nz)),
                block5_n=len(b), block5_t=bt, p_block=t_p(bt, len(b) - 1), nw5_t=nw_t(d, 5),
                p_signflip=signflip_p(d),
                boot_lo=lo, boot_hi=hi, boot_same_sign=same, bboot_lo=blo, bboot_hi=bhi, bboot_same_sign=bsame,
                band_lo_pct=100 * (m - 2 * se) / surv_mean, band_hi_pct=100 * (m + 2 * se) / surv_mean,
                bboot_lo_pct=100 * blo / surv_mean, bboot_hi_pct=100 * bhi / surv_mean)


# ---------------------------------------------------------------- own rebuild of a universe
def rebuild(raw: pd.DataFrame, drop: set, with_rep: bool = True) -> pd.DataFrame:
    """Per-session rates of the universe = raw rows whose entity is not in `drop`.  Everything re-made inside it."""
    rows = []
    hist: dict[int, tuple[set, set]] = {}
    coef = np.array([COEF["coef"][f + "_pr"] for f in FACTS])
    keepcols = {}
    for g, x in raw.groupby("gidx", sort=True):
        x = x[~x.entity.isin(drop)] if drop else x
        n = len(x)
        sym = x.symbol.to_numpy()
        ent = x.entity.to_numpy()
        up, dn = x.mv_up.to_numpy(), x.mv_dn.to_numpy()

        def top(v, k):
            idx = np.flatnonzero(np.isfinite(v))
            o = idx[np.lexsort((sym[idx], -v[idx]))][:k]
            z = np.zeros(n, bool)
            z[o] = True
            return z
        y = top(up, 25) | top(dn, 25)
        pr = np.column_stack([(x[f].rank(method="average").to_numpy() - 0.5) / n for f in FACTS])
        score = COEF["intercept"] + pr @ coef
        tg = top(pr[:, FACTS.index("gap")], 50)
        to = top(pr[:, FACTS.index("or20")], 50)
        ts = top(score, 50)
        rep = np.zeros(n, bool)
        nlag = 0
        if with_rep:
            for k in range(1, 6):
                if g - k in hist:
                    nlag += 1
                    rep |= np.isin(ent, list(hist[g - k][0]))
            hist[g] = (set(ent[y]), set(ent))
        nm = int(y.sum())
        rows.append(dict(gidx=g, session=x.session.iloc[0], n_E=n, movers=nm, n_rep=int(rep.sum()), rep_movers=int((rep & y).sum()),
                         hit_gap=int((tg & y).sum()), hit_or=int((to & y).sum()), hit_sc=int((ts & y).sum()), nlag=nlag))
        keepcols[g] = (x.index.to_numpy(), y, rep, tg, to, ts)
    r = pd.DataFrame(rows).set_index("session")
    r["R1"] = 100 * r.movers / r.n_E
    r["R2"] = np.where(r.n_rep > 0, 100 * r.rep_movers / r.n_rep.clip(lower=1), np.nan)
    r["R3"] = r.R2 / r.R1
    r["R4"] = (r.hit_or / r.movers) / (50 / r.n_E)
    r["R5"] = (r.hit_gap / r.movers) / (50 / r.n_E)
    r["R6"] = 100 * r.hit_sc / r.movers
    r.attrs["cols"] = keepcols
    return r


def check_builder(raw: pd.DataFrame, r: pd.DataFrame, u: str) -> dict:
    mis = dict(y=0, rep5=0, top50_gap=0, top50_or=0, top50_score=0, rows=0)
    for g, (idx, y, rep, tg, to, ts) in r.attrs["cols"].items():
        x = raw.loc[idx]
        mis["rows"] += len(x)
        mis["y"] += int((x[f"y_{u}"].to_numpy().astype(bool) != y).sum())
        mis["rep5"] += int((x[f"rep5_{u}"].to_numpy().astype(bool) != rep).sum()) if r.loc[x.session.iloc[0], "nlag"] == 5 else 0
        mis["top50_gap"] += int((x[f"top50_gap_{u}"].to_numpy().astype(bool) != tg).sum())
        mis["top50_or"] += int((x[f"top50_or_{u}"].to_numpy().astype(bool) != to).sum())
        mis["top50_score"] += int((x[f"top50_score_{u}"].to_numpy().astype(bool) != ts).sum())
    return mis


def main() -> None:
    res: dict = {"note": "Educational only — not financial advice. BAR STUDY; Live session bars and 2-year history bars kept separate; no R."}
    cols = ["session", "symbol", "entity", "gidx", "mv_up", "mv_dn"] + FACTS
    live = pd.read_parquet(S / "universe_live.parquet", columns=cols + ["in_slist", "in_srebuild"] + [f"{c}_{u}" for u in ("t", "sl", "sr") for c in ("y", "rep5", "top50_gap", "top50_or", "top50_score")])
    twoy = pd.read_parquet(S / "universe_2y.parquet", columns=cols + ["in_pgone"] + [f"{c}_{u}" for u in ("p", "pg") for c in ("y", "rep5", "top50_gap", "top50_or", "top50_score")])
    ses = pd.read_csv(S / "sessions.csv")
    rep_ok_live = set(ses[(ses.block == "LIVE") & ses.scored_repeat.astype(str).eq("True")].session)
    assert live.session.min() >= "2026-10-06" and twoy.session.min() >= "2025-04-07"

    d_sl = set(live.loc[~live.in_slist, "entity"])
    d_sr = set(live.loc[~live.in_srebuild, "entity"])
    d_pg = set(twoy.loc[~twoy.in_pgone, "entity"])
    res["dropped"] = dict(slist=sorted(d_sl), srebuild=sorted(d_sr), pgone=sorted(d_pg),
                          slist_rows=int((~live.in_slist).sum()), srebuild_rows=int((~live.in_srebuild).sum()), pgone_rows=int((~twoy.in_pgone).sum()))
    print("dropped", res["dropped"])

    U = dict(t=rebuild(live, set()), sl=rebuild(live, d_sl), sr=rebuild(live, d_sr), p=rebuild(twoy, set()), pg=rebuild(twoy, d_pg))
    res["own_rebuild_mismatches"] = {u: check_builder(live if u in ("t", "sl", "sr") else twoy, U[u], u) for u in U}
    print("own rebuild vs builder:", res["own_rebuild_mismatches"])

    # 2Y repeat flags: the 5 warm-up lists are not in the file, so my own flags are exact only from the 6th session.
    # For Y2 I therefore use the builder's rep5 columns (checked above on the other 368 sessions).
    def builder_rates(df, u):
        x = df[df[f"y_{u}"].notna()]
        g = x.groupby("session")
        y = x[f"y_{u}"].astype(bool)
        rp = x[f"rep5_{u}"].astype(bool)
        r = pd.DataFrame(dict(n_E=g.size(), movers=y.groupby(x.session).sum(), n_rep=rp.groupby(x.session).sum(), rep_movers=(y & rp).groupby(x.session).sum()))
        r["R1"] = 100 * r.movers / r.n_E
        r["R2"] = 100 * r.rep_movers / r.n_rep
        r["R3"] = r.R2 / r.R1
        return r
    for u in ("p", "pg"):
        b = builder_rates(twoy, u)
        U[u][["n_rep", "rep_movers", "R2", "R3"]] = b[["n_rep", "rep_movers", "R2", "R3"]]

    CFG = [("L1", "t", "sl", "R1", False), ("L2", "t", "sl", "R2", True), ("L3", "t", "sl", "R3", True), ("L4", "t", "sl", "R4", False),
           ("L5", "t", "sl", "R5", False), ("L6", "t", "sl", "R6", False), ("L7", "t", "sr", "R3", True), ("L8", "t", "sr", "R6", False),
           ("Y1", "p", "pg", "R1", False), ("Y2", "p", "pg", "R3", False), ("Y3", "p", "pg", "R5", False), ("Y4", "p", "pg", "R6", False)]
    cells, per = {}, []
    for c, f, s, r, need_rep in CFG:
        a, b = U[f][r], U[s][r]
        if need_rep:
            a, b = a[a.index.isin(rep_ok_live)], b[b.index.isin(rep_ok_live)]
        d = (a - b)
        assert d.notna().all(), c
        k = cell(d.to_numpy(), b.mean())
        k.update(config=c, mean_full=a.mean(), mean_surv=b.mean())
        cells[c] = k
        per.append(pd.DataFrame(dict(config=c, session=d.index, r_full=a.values, r_surv=b.values, d=d.values)))
    per = pd.concat(per)
    per.to_csv(OUT / "per_session.csv", index=False)

    # ---- Holm over the 12, three p-value choices
    for key in ("p_t", "p_block", "p_signflip"):
        h = holm({c: cells[c][key] for c in cells})
        for c in cells:
            cells[c]["holm12_" + key] = h[c]
    ct = pd.DataFrame(cells).T
    front = ["config", "sessions", "mean_full", "mean_surv", "mean_d", "rel_bias_pct", "day_t", "block5_t", "nw5_t", "p_t", "p_block", "p_signflip",
             "holm12_p_t", "holm12_p_block", "holm12_p_signflip", "wo_best", "wo_top2", "best_day_share_pct", "top2_share_pct", "n_nonzero", "n_pos", "n_neg", "p_sign_test"]
    ct = ct[front + [c for c in ct.columns if c not in front]]
    ct.to_csv(OUT / "cells.csv", index=False)
    pd.set_option("display.width", 250, "display.max_columns", 40, "display.float_format", lambda v: f"{v:.5g}")
    print(ct[front].to_string(index=False))
    print(ct[["config", "band_lo_pct", "band_hi_pct", "boot_lo", "boot_hi", "boot_same_sign", "bboot_lo_pct", "bboot_hi_pct", "bboot_same_sign"]].to_string(index=False))
    res["cells"] = cells

    # ---- agreement with the analysts (tolerance check C did not do)
    agree = {}
    A = pd.read_csv(RUN / "analyst_a/per_session.csv")
    B = pd.read_csv(RUN / "analyst_b/per_session.csv", comment="#")
    C = pd.read_csv(RUN / "analyst_c/per_session_live.csv")
    for nm, X in (("A", A), ("B", B)):
        m = per.merge(X[["config", "session", "d", "r_full"]], on=["config", "session"], suffixes=("", "_x"))
        for c, g in m.groupby("config"):
            agree[f"{nm}:{c}"] = dict(n=len(g), max_abs_d_diff=float((g.d - g.d_x).abs().max()), max_abs_level_diff=float((g.r_full - g.r_full_x).abs().max()))
    for c, col in (("L1", "d_R1"), ("L3", "d_R3"), ("L5", "d_R5"), ("L6", "d_R6")):
        m = per[per.config == c].merge(C[["session", col]], on="session")
        agree[f"C:{c}"] = dict(n=len(m), max_abs_d_diff=float((m.d - m[col]).abs().max()))
    res["agreement"] = agree
    print("agreement:", json.dumps(agree))

    # ---- arithmetic identities
    t_, sl_, p_, pg_ = U["t"], U["sl"], U["p"], U["pg"]
    ident = {}
    ident["L1_same_mover_count_sessions"] = int((t_.movers == sl_.movers).sum())
    ident["L1_max_abs_resid_vs_identity"] = float((t_.R1 - sl_.R1 - 100 * t_.movers * (1 / t_.n_E - 1 / sl_.n_E)).abs().max())
    ident["Y1_same_mover_count_sessions"] = int((p_.movers == pg_.movers).sum())
    arith = 100 * pg_.movers * (1 / p_.n_E - 1 / pg_.n_E)
    ident["Y1_mean_arith"] = float(arith.mean())
    ident["Y1_mean_resid"] = float((p_.R1 - pg_.R1 - arith).mean())
    ident["Y1_resid_day_t"] = day_t((p_.R1 - pg_.R1 - arith).tolist())
    for nm, a, b, h in (("L4", t_, sl_, "hit_or"), ("L5", t_, sl_, "hit_gap"), ("Y3", p_, pg_, "hit_gap")):
        ra, rb = a[h] / a.movers, b[h] / b.movers
        rec_part = (ra - rb) * a.n_E / 50
        pool_part = rb * (a.n_E - b.n_E) / 50
        ident[nm] = dict(recall_part=float(rec_part.mean()), recall_part_t=day_t(rec_part.tolist()), recall_part_block_t=day_t(blocks5(rec_part.to_numpy()).tolist()),
                         recall_part_signflip_p=signflip_p(rec_part.to_numpy()), recall_part_nonzero=int((rec_part.abs() > 1e-12).sum()),
                         pool_part=float(pool_part.mean()), pool_share_pct=float(100 * pool_part.mean() / (rec_part.mean() + pool_part.mean())),
                         recall_full_pct=float(100 * ra.mean()), recall_surv_pct=float(100 * rb.mean()),
                         recall_rel_pct=float(100 * (ra - rb).mean() / rb.mean()))
    res["identities"] = ident
    print("identities:", json.dumps(ident, indent=1))

    # ---- pooled (ratio of sums) repeat ratio: estimand check for L3 / L7 / Y2, session bootstrap
    def pooled_boot(a, b, sessions):
        a, b = a.loc[sessions], b.loc[sessions]
        M = np.column_stack([a.rep_movers, a.n_rep, a.movers, a.n_E, b.rep_movers, b.n_rep, b.movers, b.n_E]).astype(float)

        def f(m):
            s = m.sum(axis=-2)
            ra = (s[..., 0] / s[..., 1]) / (s[..., 2] / s[..., 3])
            rb = (s[..., 4] / s[..., 5]) / (s[..., 6] / s[..., 7])
            return ra, rb
        ra, rb = f(M)
        idx = RNG.integers(0, len(M), size=(NB, len(M)))
        ba, bb = f(M[idx])
        dd = ba - bb
        return dict(pooled_full=float(ra), pooled_surv=float(rb), d=float(ra - rb), rel_pct=float(100 * (ra - rb) / rb),
                    boot_lo=float(np.quantile(dd, .025)), boot_hi=float(np.quantile(dd, .975)), boot_same_sign=float((np.sign(dd) == np.sign(ra - rb)).mean()),
                    boot_lo_pct=float(100 * np.quantile(dd, .025) / rb), boot_hi_pct=float(100 * np.quantile(dd, .975) / rb))
    ls = sorted(rep_ok_live)
    res["pooled_ratio"] = dict(L3=pooled_boot(t_, sl_, ls), L7=pooled_boot(t_, U["sr"], ls), Y2=pooled_boot(p_, pg_, list(p_.index)))
    print("pooled ratio:", json.dumps(res["pooled_ratio"], indent=1))

    # ---- entity level: each dropped entity removed ALONE
    ent_rows = []

    def ent_effects(raw, full, dropset, cfgs, sessions_for, tag, skip_first_rep=0):
        for e in sorted(dropset):
            u1 = rebuild(raw, {e})
            nrow = int((raw.entity == e).sum())
            for c, r, need_rep in cfgs:
                ss = sessions_for(need_rep)
                if r in ("R2", "R3") and skip_first_rep:
                    ss = ss[skip_first_rep:]
                d = (full.loc[ss, r] - u1.loc[ss, r])
                fr = full.loc[ss, r]
                if r in ("R2", "R3") and tag == "2Y":      # own flags on both sides, first 5 sessions skipped
                    d = OWNP.loc[ss, r] - u1.loc[ss, r]
                ent_rows.append(dict(tier=tag, config=c, entity=e, rows=nrow, mean_d=float(d.mean()), day_t=day_t(d.tolist()), n_nonzero=int((d.abs() > 1e-12).sum()),
                                     rel_pct=float(100 * d.mean() / fr.mean())))
    all_live = list(t_.index)
    live_cfg = [("L1", "R1", False), ("L2", "R2", True), ("L3", "R3", True), ("L4", "R4", False), ("L5", "R5", False), ("L6", "R6", False)]
    ent_effects(live, t_, d_sl, live_cfg, lambda rep: ls if rep else all_live, "LIVE")
    OWNP = rebuild(twoy, set())
    y_sessions = list(p_.index)
    ent_effects(twoy, p_, d_pg, [("Y1", "R1", False), ("Y2", "R3", True), ("Y3", "R5", False), ("Y4", "R6", False)], lambda rep: y_sessions, "2Y", skip_first_rep=5)
    E = pd.DataFrame(ent_rows)
    E.to_csv(OUT / "entity_alone.csv", index=False)
    esum = {}
    for c, g in E.groupby("config"):
        v = g.mean_d.to_numpy()
        joint = cells[c]["mean_d"]
        bs = v[RNG.integers(0, len(v), size=(NB, len(v)))].sum(axis=1)
        t_ent = v.mean() / (v.std(ddof=1) / math.sqrt(len(v))) if len(v) > 2 and v.std() > 0 else float("nan")
        surv = cells[c]["mean_surv"]
        esum[c] = dict(entities=len(v), sum_alone=float(v.sum()), joint=float(joint), n_pos=int((v > 1e-12).sum()), n_neg=int((v < -1e-12).sum()), n_zero=int((np.abs(v) <= 1e-12).sum()),
                       entity_t=float(t_ent), p_entity_t=t_p(t_ent, len(v) - 1) if np.isfinite(t_ent) else float("nan"),
                       largest=g.iloc[np.argmax(np.abs(v))].entity, largest_share_pct=float(100 * v[np.argmax(np.abs(v))] / v.sum()) if abs(v.sum()) > 1e-12 else float("nan"),
                       ent_boot_lo=float(np.quantile(bs, .025)), ent_boot_hi=float(np.quantile(bs, .975)), ent_boot_same_sign=float((np.sign(bs) == np.sign(v.sum())).mean()),
                       ent_boot_lo_pct=float(100 * np.quantile(bs, .025) / surv), ent_boot_hi_pct=float(100 * np.quantile(bs, .975) / surv))
    res["entity_level"] = esum
    print(E.pivot(index="entity", columns="config", values="mean_d").to_string())
    print(pd.DataFrame(esum).T.to_string())

    # ---- scale: relative bias per 1% of name-sessions dropped
    scale = {}
    share = dict(L1=56 / 64754, L4=56 / 64754, L5=56 / 64754, L6=56 / 64754)
    nlive_rep = int(t_.loc[ls, "n_E"].sum())
    share.update(L2=(nlive_rep - int(sl_.loc[ls, "n_E"].sum())) / nlive_rep, L3=(nlive_rep - int(sl_.loc[ls, "n_E"].sum())) / nlive_rep,
                 L7=(nlive_rep - int(U["sr"].loc[ls, "n_E"].sum())) / nlive_rep, L8=(64754 - int(U["sr"].n_E.sum())) / 64754)
    sy = (int(p_.n_E.sum()) - int(pg_.n_E.sum())) / int(p_.n_E.sum())
    share.update(Y1=sy, Y2=sy, Y3=sy, Y4=sy)
    for c in cells:
        k = cells[c]
        s = 100 * share[c]
        scale[c] = dict(dropped_share_pct=s, rel_bias_per_1pct=k["rel_bias_pct"] / s, t2se_lo=k["band_lo_pct"] / s, t2se_hi=k["band_hi_pct"] / s,
                        bboot_lo=k["bboot_lo_pct"] / s, bboot_hi=k["bboot_hi_pct"] / s,
                        ent_lo=esum[c]["ent_boot_lo_pct"] / s if c in esum else None, ent_hi=esum[c]["ent_boot_hi_pct"] / s if c in esum else None)
    res["scale_per_1pct_dropped"] = scale
    print(pd.DataFrame(scale).T.to_string())

    # ---- tier gap of the TRUE-universe repeat ratio (two tiers, shown side by side, never pooled)
    a, b = t_.loc[ls, "R3"].to_numpy(), p_.R3.to_numpy()
    se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    ba, bb = blocks5(a), blocks5(b)
    seb = math.sqrt(ba.var(ddof=1) / len(ba) + bb.var(ddof=1) / len(bb))
    res["tier_gap"] = dict(live_R3=float(a.mean()), live_sd=float(a.std(ddof=1)), twoy_R3=float(b.mean()), twoy_sd=float(b.std(ddof=1)), gap=float(a.mean() - b.mean()),
                           welch_t=float((a.mean() - b.mean()) / se), welch_t_blocks=float((ba.mean() - bb.mean()) / seb),
                           twoy_rolling52_min=float(pd.Series(b).rolling(52).mean().min()), twoy_rolling52_max=float(pd.Series(b).rolling(52).mean().max()),
                           twoy_share_of_52windows_ge_live=float((pd.Series(b).rolling(52).mean().dropna() >= a.mean()).mean()),
                           twoy_last52=float(b[-52:].mean()))
    print("tier gap:", json.dumps(res["tier_gap"], indent=1))

    # ---- time profile honesty: the dropped share of E(s) is a step made of 5 exits
    ds = ses[(ses.block == "LIVE") & ses.scored_base.astype(str).eq("True")].set_index("session")
    shr = 100 * (t_.n_E - sl_.n_E) / t_.n_E
    x = ds.loc[shr.index, "dist_sessions"].to_numpy(float)
    yv = shr.to_numpy()
    X = np.column_stack([np.ones_like(x), x])
    beta = np.linalg.lstsq(X, yv, rcond=None)[0]
    last_elig = live[~live.in_slist].groupby("entity").session.agg(["min", "max", "size"])
    # Poisson interval on 5 exits (exact, via chi-square quantiles tabulated: 5 events -> 1.62 .. 11.67)
    n_ent_live = live.entity.nunique()
    res["time_profile"] = dict(slope_per_21=float(21 * beta[1]), intercept=float(beta[0]), exits=last_elig.reset_index().astype(str).to_dict("records"),
                               entities_ever_eligible=int(n_ent_live), dropped_entities=len(d_sl), dropped_entity_share_pct=100 * len(d_sl) / n_ent_live,
                               poisson95_events=[1.62, 11.67], share_first_session_pct=float(shr.iloc[0]), share_far_third_pct=float(shr.iloc[:19].mean()),
                               sessions_with_any=int((shr > 0).sum()), last_session_with_any=str(shr[shr > 0].index.max()))
    print("time profile:", json.dumps(res["time_profile"], indent=1))

    # ---- dropped names' own rates with honest small-count intervals (Clopper-Pearson by bisection)
    def cp(k, n, a=0.05):
        def cdf(p, kk):
            return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(kk + 1))

        def solve(f, target):
            lo, hi = 0.0, 1.0
            for _ in range(60):
                mid = (lo + hi) / 2
                if f(mid) > target:
                    lo = mid
                else:
                    hi = mid
            return (lo + hi) / 2
        lo = 0.0 if k == 0 else solve(lambda p: 1 - cdf(p, k - 1) < a / 2 and 1 or 0, 0.5)
        hi = 1.0 if k == n else solve(lambda p: cdf(p, k), a / 2)
        return 100 * lo, 100 * hi
    x = live[~live.in_slist]
    xr = x[x.session.isin(rep_ok_live)]
    own = dict(live_rows=len(x), live_movers=int(x.y_t.astype(bool).sum()), live_mover_ci=cp(int(x.y_t.astype(bool).sum()), len(x)),
               live_rep_rows=int(xr.rep5_t.astype(bool).sum()), live_rep_movers=int((xr.rep5_t.astype(bool) & xr.y_t.astype(bool)).sum()),
               live_rep_ci=cp(int((xr.rep5_t.astype(bool) & xr.y_t.astype(bool)).sum()), int(xr.rep5_t.astype(bool).sum())))
    z = twoy[~twoy.in_pgone]
    by = z.assign(y=z.y_p.astype(bool), r=z.rep5_p.astype(bool)).groupby("entity").agg(rows=("y", "size"), movers=("y", "sum"), rep=("r", "sum"))
    by["rep_movers"] = z[z.rep5_p.astype(bool)].groupby("entity").y_p.sum().reindex(by.index).fillna(0)
    kept = twoy[twoy.in_pgone]
    kr = 100 * kept.y_p.astype(bool).mean()
    krr = 100 * kept.loc[kept.rep5_p.astype(bool), "y_p"].astype(bool).mean()
    er = 100 * by.movers / by.rows
    # entity bootstrap of the pooled dropped rates
    ii = RNG.integers(0, len(by), size=(NB, len(by)))
    bm = 100 * by.movers.to_numpy()[ii].sum(1) / by.rows.to_numpy()[ii].sum(1)
    br = 100 * by.rep_movers.to_numpy()[ii].sum(1) / np.maximum(by.rep.to_numpy()[ii].sum(1), 1)
    own.update(pgone_rows=int(by.rows.sum()), pgone_mover_pct=float(100 * by.movers.sum() / by.rows.sum()), kept_mover_pct=float(kr),
               pgone_mover_entboot=[float(np.quantile(bm, .025)), float(np.quantile(bm, .975))], pgone_entities_above_kept=int((er > kr).sum()),
               pgone_entity_t=float((er.mean() - kr) / (er.std(ddof=1) / math.sqrt(len(er)))),
               pgone_rep_pct=float(100 * by.rep_movers.sum() / by.rep.sum()), kept_rep_pct=float(krr),
               pgone_rep_entboot=[float(np.quantile(br, .025)), float(np.quantile(br, .975))],
               pgone_top3_mover_share_pct=float(100 * by.movers.sort_values().iloc[-3:].sum() / by.movers.sum()))
    res["dropped_own_rates"] = own
    print("dropped own rates:", json.dumps(own, indent=1))

    # ---- MODEL bounds (not a measurement): repeat-rate bias = missing rep-row share x (dropped rep rate - kept rep rate)
    model = {}
    k_live = 100 * float(sl_.loc[ls, "rep_movers"].sum() / sl_.loc[ls, "n_rep"].sum())
    for miss in (0.8, 2.4, 5.6):
        for nm, lo, hi, base in (("live_dropped_0of8_CP95", own["live_rep_ci"][0], own["live_rep_ci"][1], k_live),
                                 ("pgone_entity_boot", own["pgone_rep_entboot"][0], own["pgone_rep_entboot"][1], krr)):
            model[f"miss{miss}_{nm}"] = dict(bias_pts_lo=miss / 100 * (lo - base), bias_pts_hi=miss / 100 * (hi - base),
                                             rel_lo_pct=100 * miss / 100 * (lo - base) / base, rel_hi_pct=100 * miss / 100 * (hi - base) / base)
    res["model_bounds"] = model
    print("model bounds:", json.dumps(model, indent=1))

    # ---- multiple testing over every test cell the analysts printed (p-values read from their files where stored)
    fam = {c: cells[c]["p_t"] for c in cells}
    F = pd.read_csv(RUN / "analyst_b/fixed_list_cells.csv", comment="#")
    for _, r in F.iterrows():
        fam["B:" + r.config] = float(r.p_raw)
        if r.config.endswith("F1"):
            n = int(r.sessions)
            fam["B:" + r.parent + "-listeffect"] = t_p(float(r.list_effect_day_t), n - 1)
    Bc = pd.read_csv(RUN / "analyst_b/cells.csv", comment="#")
    for _, r in Bc.iterrows():
        if r.config in ("L4", "L5", "Y3"):
            fam["B:" + r.config + "-recallpart"] = t_p(float(r.d_recall_part_day_t), int(r.sessions) - 1)
    D4 = pd.read_csv(RUN / "analyst_c/d4_bias_by_third.csv")
    for _, r in D4.iterrows():
        if r.sessions_d_nonzero > 0:
            fam[f"C:D4-{r.config}-{r.third}"] = t_p(float(r.day_t), int(r.sessions) - 1)
    Cj = json.loads((RUN / "analyst_c/results.json").read_text())
    for c, v in Cj["D4_slope_d_vs_dist"].items():
        fam[f"C:D4slope-{c}"] = t_p(float(v["t_newey_west10"]), int(v["n"]) - 2)
    for k, v in Cj["D2"].items():
        if isinstance(v, dict) and "t_newey_west10" in v:
            fam[f"C:D2-{k}"] = t_p(float(v["t_newey_west10"]), int(v["n"]) - 2)
    for k in ("per_session_diff_mover_rate", "per_session_diff_repeat_rate"):
        v = Cj["D5"][k]
        fam[f"C:D5-{k}"] = t_p(float(v["day_t"]), int(v["sessions"]) - 1)
    fam["B:basis-recall-vs-KH04"] = t_p(-2.43, 52)
    hf = holm(fam)
    famtab = pd.DataFrame(dict(p_raw=fam, holm_all=hf)).sort_values("p_raw")
    famtab.to_csv(OUT / "family_holm.csv")
    res["family"] = dict(n_tests=len(fam), table=famtab.reset_index().rename(columns={"index": "cell"}).to_dict("records"))
    print("family size", len(fam))
    print(famtab.head(25).to_string())

    (OUT / "results.json").write_text(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
