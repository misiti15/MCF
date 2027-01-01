"""KQ-16 analyst A: the registered primary computation. Educational only - not financial advice.

Scores the 41 registered configurations + the T4 reproduction ONCE from the committed build tables
(data/study_lots.csv.gz: Live lots, R after LR8 costs; data/w1_whatif_blocks.csv.gz: What-if, NOT Live, W1 only).

  python3 score.py <run folder> <out dir> [--dry-run]

--dry-run permutes the R columns across lots (and the what-if outcomes across what-if rows) with a fixed seed before
anything is computed, so the whole pipeline can be exercised without a single real average R. The real run is made
once, after this file is committed.

Interpretations fixed BEFORE the real run (committed with this file; see README.md beside it):
  1. Jackknife n = sessions with at least one A or B lot of the configuration (every figure, every level).
  2. Amendment A3 step 3: "depends on setup weighting" (I and F opposite in sign) OVERRIDES a firm or leaning word
     (the conservative reading: fewer firm words). The word the listed-order reading would give is printed beside it.
  3. T4 gap = the KQ-01 definition (skeptic2.py `diff`): mean over sessions of (mean R of the active third - mean R
     of the quiet third) among sessions carrying both; the helper's lot-weighted figures are printed beside it as a
     description and are not the pass test.
  4. Degrees of freedom for p-values: sessions - 1; whole-session flags use the smaller side - 1 (C5: sessions since /
     before; C4: up days / down days). W1: sessions - 1.
  5. Bucket "best-day share" = best session's total R / the bucket's total R, printed only when the total is > 0.
  7. T5 note (seen on the shuffled dry run, before any real R): the registered placebo for C1-C3 shuffles the flag
     inside (setup, session) while F is the gap inside SETUPS, so the placebo mean of F is the part of F that comes
     from which SESSIONS fill the buckets, not necessarily zero. The registered rule is applied as written (T5 mean
     outside 0.005R -> INFRA). A diagnostic T5b is added (not a registered check, changes no verdict): on the same
     draws, the fixed-effects gap inside (setup, session) cells, whose placebo mean must be zero if the tool is right.
  6. Analyst A also prints the secondary blocks PREREG section 10 gives to analyst B (market-adjusted, own-setup
     thirds, Graveyard, W1), because the step brief asks for every registered table; B still recomputes blind.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

import robust_copy as R
from setup_mix import FIGS, _figures, aggregate, fe_regression, jackknife, setup_mix

RUN = Path(sys.argv[1]); OUT = Path(sys.argv[2]); DRY = "--dry-run" in sys.argv
OUT.mkdir(parents=True, exist_ok=True)
DATA = RUN / "data"
LOG = []


def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.append(s)


WINDOWS = json.loads((DATA / "breakpoints.json").read_text())["windows"]
U = pd.read_csv(DATA / "study_lots.csv.gz")
W1 = pd.read_csv(DATA / "w1_whatif_blocks.csv.gz")
assert U.date.min() >= "2026-10-06" and W1.date.min() >= "2026-10-06"          # locked block 2024-11..2025-02 not in range
assert len(U) == 49368 and not U.duplicated(["acct", "id"]).any()
if DRY:
    rng0 = np.random.default_rng(20270101)
    p = rng0.permutation(len(U))
    for c in ("r", "r_gross", "r_adjb"):
        U[c] = U[c].to_numpy()[p]
    W1["r_multiple"] = W1.r_multiple.to_numpy()[rng0.permutation(len(W1))]
    log("DRY RUN: R columns permuted across lots; every figure below is meaningless by construction")

A_ = U.graveyard == 0; GY = U.graveyard == 1
short = U.side_lbl == "short"; quote = U.spread_frac.notna()
H = U.acct == "primary"; core = U.c2_core == 1
c1A, c1B = U.c1_third == "wide", U.c1_third == "tight"
c3A, c3B = U.c3_third == "low", U.c3_third == "high"
c4A, c4B = U.c4_tide == "with", U.c4_tide == "against"
c5A, c5B = U.arena_era == 1, U.arena_era == 0
c2A, c2B = U.before13 == 1, U.before13 == 0


def win(name, d=U):
    lo, hi = WINDOWS[name]; return (d.date >= lo) & (d.date <= hi)


def own(col, a):
    return (U[col] == a, U[col] == ("bot" if a == "top" else "top"))


# (block, cut, population, window, mask, A, B, R view)  -- same order as data/cut_counts.csv rows 1..39
CFG = [("primary", "C1", "arena short lots", "PUB-1119", A_ & short, c1A, c1B, "r"),
       ("primary", "C2", "3 core setups, Testing H", "PUB-1119", A_ & H & core, c2A, c2B, "r"),
       ("primary", "C3", "arena lots with a quote", "PUB-1119", A_ & quote, c3A, c3B, "r"),
       ("primary", "C4", "arena lots, up and down days", "ARENA-PUB", A_, c4A, c4B, "r"),
       ("primary", "C5", "arena lots", "TO-1224", A_, c5A, c5B, "r")]
for w in ("LATER", "PRE", "ARENA", "FULL"):
    CFG.append(("secondary window", "C1", "arena short lots", w, A_ & short, c1A, c1B, "r"))
CFG += [("secondary window", "C2", "3 core setups, Testing H", "FULL", A_ & H & core, c2A, c2B, "r"),
        ("secondary window", "C2", "3 core setups, all arena accounts", "FULL", A_ & core, c2A, c2B, "r"),
        ("secondary window", "C2", "3 core setups, Testing H", "ARENA", A_ & H & core, c2A, c2B, "r")]
for w in ("LATER", "PRE", "ARENA", "FULL"):
    CFG.append(("secondary window", "C3", "arena lots with a quote", w, A_ & quote, c3A, c3B, "r"))
CFG += [("secondary window", "C4", "arena lots, up and down days", "ARENA", A_, c4A, c4B, "r"),
        ("secondary window", "C4", "arena lots, up and down days", "PRE", A_, c4A, c4B, "r"),
        ("secondary window", "C5", "arena lots", "FULL", A_, c5A, c5B, "r")]
for cut, pop, m, a, b, w1, w2 in [("C1", "arena short lots", A_ & short, c1A, c1B, "PUB-1119", "FULL"),
                                  ("C2", "3 core setups, Testing H", A_ & H & core, c2A, c2B, "PUB-1119", "FULL"),
                                  ("C3", "arena lots with a quote", A_ & quote, c3A, c3B, "PUB-1119", "FULL"),
                                  ("C4", "arena lots, up and down days", A_, c4A, c4B, "ARENA-PUB", "ARENA"),
                                  ("C5", "arena lots", A_, c5A, c5B, "TO-1224", "FULL")]:
    CFG += [("market-adjusted", cut, pop, w1, m, a, b, "r_adjb"), ("market-adjusted", cut, pop, w2, m, a, b, "r_adjb")]
CFG += [("own-setup thirds", "C1", "arena short lots, setups >= 30", "PUB-1119", A_ & short, *own("c1_own_pub", "top"), "r"),
        ("own-setup thirds", "C1", "arena short lots, setups >= 30", "FULL", A_ & short, *own("c1_own_full", "top"), "r"),
        ("own-setup thirds", "C3", "arena lots with a quote, setups >= 30", "PUB-1119", A_ & quote, *own("c3_own_pub", "bot"), "r"),
        ("own-setup thirds", "C3", "arena lots with a quote, setups >= 30", "FULL", A_ & quote, *own("c3_own_full", "bot"), "r"),
        ("graveyard", "C1", "Graveyard short lots", "FULL", GY & short, c1A, c1B, "r"),
        ("graveyard", "C3", "Graveyard lots with a quote", "FULL", GY & quote, c3A, c3B, "r"),
        ("graveyard", "C4", "Graveyard lots, up and down days", "FULL", GY, c4A, c4B, "r"),
        ("graveyard", "C5", "Graveyard lots", "FULL", GY, c5A, c5B, "r"),
        ("graveyard", "C1", "Graveyard short lots", "PUB-1119", GY & short, c1A, c1B, "r"),
        ("graveyard", "C3", "Graveyard lots with a quote", "PUB-1119", GY & quote, c3A, c3B, "r")]
assert len(CFG) == 39
CC = pd.read_csv(DATA / "cut_counts.csv")
BARS = {"C1": (32, 2.74), "C2": (24, 2.80), "C3": (32, 2.74), "C5": (16, 2.92), "C4": (5, 4.03)}   # Amendment A3
PUBLISHED = {"C1": "+0.142 (wide -0.045 minus tight -0.187)", "C2": "+0.355 (+0.207 minus -0.148)",
             "C3": "no single number published (\"R falls steadily as spread / stop rises\")",
             "C4": "with-tide +568R vs against -482R (totals; cells +0.238 / +0.134)", "C5": "+0.146 (-0.027 minus -0.173)"}


def frame(i):
    """Lots of configuration i (1-based), restricted to A + B, with flag, group columns; plus the lots outside the gap."""
    blk, cut, pop, w, m, a, b, rv = CFG[i - 1]
    d = U[m & win(w)]
    fa, fb = a[d.index], b[d.index]
    x = d[fa | fb].copy(); x["flagA"] = fa[x.index].astype(int)
    x["g2"] = x.strategy
    x["g3"] = x.strategy + "|" + (x.date if cut == "C2" else x.tb3)
    return x, d[~(fa | fb)]


def w1_frame(which):
    pub = win("PUB-1119")
    if which == "Testing H":
        b = W1[(W1.acct == "primary")]; b = b[~b.duplicated(["strategy", "symbol", "date", "hm"])]; t = U[A_ & H & pub]
    else:
        b = W1[(W1.graveyard == 0) & ~W1.dup_arena]; t = U[A_ & pub]
    x = pd.concat([pd.DataFrame({"strategy": t.strategy, "date": t.date, "tb3": t.tb3, "flagA": 1, "rw1": t.r_gross}),
                   pd.DataFrame({"strategy": b.strategy, "date": b.date, "tb3": b.tb3, "flagA": 0, "rw1": b.r_multiple})], ignore_index=True)
    x["g2"] = x.strategy; x["g3"] = x.strategy + "|" + x.tb3
    return x


def counts_of(x, grp="g2", tmin=(10, 10)):
    """Counts only (no R), for reconciliation with data/cut_counts.csv."""
    c = x.groupby(grp).flagA.agg(["sum", "count"]); c["nB"] = c["count"] - c["sum"]
    ok = c[(c["sum"] >= tmin[0]) & (c.nB >= tmin[1])].index; k = x[x[grp].isin(ok)]
    f = x.flagA.mean(); tot = f * (1 - f); gm = x.groupby(grp).flagA.transform("mean")
    return dict(lots_A=int(x.flagA.sum()), lots_B=int((1 - x.flagA).sum()), sessions=int(x.date.nunique()),
                sessions_A=int(x[x.flagA == 1].date.nunique()), sessions_B=int(x[x.flagA == 0].date.nunique()),
                setups=len(c), setups_overlap=int(((c["sum"] >= 1) & (c.nB >= 1)).sum()), setups_ge10_each=len(ok),
                lot_share_ge10=round(len(k) / len(x), 4), sessions_ge10=int(k.date.nunique()),
                V=round(float(1 - ((gm - f) ** 2).mean() / tot), 4) if tot > 0 else float("nan"))


# ---------------------------------------------------------------- step 0: reconcile lot counts BEFORE any R is read
CNT = {}
for i in range(1, 40):
    x, _ = frame(i); c = counts_of(x); CNT[i] = c; row = CC.iloc[i - 1]
    for k, v in c.items():
        assert abs(float(row[k]) - float(v)) < 1e-9, (i, k, row[k], v)
for i, which in ((40, "Testing H"), (41, "all arena accounts")):
    x = w1_frame(which); c = counts_of(x, tmin=(10, 5)); CNT[i] = c; row = CC.iloc[i - 1]
    for k in ("lots_A", "lots_B", "sessions", "sessions_A", "sessions_B", "setups", "setups_overlap", "setups_ge10_each", "lot_share_ge10"):
        assert abs(float(row[k]) - float(c[k])) < 1e-9, (i, k, row[k], c[k])
log("step 0: lot / session / setup counts and V of all 41 configurations equal data/cut_counts.csv (no R read)")
t7 = dict(arena_before=int((A_ & (U.arena_era == 0)).sum()), arena_since_to_1224=int((A_ & (U.arena_era == 1) & (U.date <= "2026-12-24")).sum()),
          core_lots=int((A_ & H & core & win("PUB-1119")).sum()), core_before13=int((A_ & H & core & win("PUB-1119") & c2A).sum()))
T = {"T7": {**t7, "pass": t7 == dict(arena_before=24865, arena_since_to_1224=6966, core_lots=530, core_before13=428)}}


# ---------------------------------------------------------------- helpers for tables
def bucket(d, rcol, label, extra=None):
    g = d.groupby("date")[rcol].agg(["size", "sum"])
    days = {k: [int(v["size"]), float(v["sum"])] for k, v in g.iterrows()}
    n = int(g["size"].sum()); tot = float(g["sum"].sum())
    best = g["sum"].idxmax() if len(g) else None
    o = dict(bucket=label, lots=n, sessions=len(g), avg_r=tot / n if n else float("nan"), total_r=tot,
             avg_wo_best_day=R.wo_top_days(days, 1), best_day=best,
             best_day_share=(float(g["sum"].max()) / tot if tot > 0 else float("nan")) if n else float("nan"),
             day_t=R.day_t_daily(days), avg_wo_top2=R.wo_top_days(days, 2))
    if extra:
        for c in extra:
            # (fix after the real run, formatting only: "avg_" + "r" used to overwrite the row's own avg_r on market-adjusted rows)
            o["avg_r_after_lr8" if c == "r" else "avg_" + c] = float(d[c].mean()) if n else float("nan")
    return o


def dof(cut, x):
    if cut == "C5":
        return min(x[x.flagA == 1].date.nunique(), x[x.flagA == 0].date.nunique()) - 1
    if cut == "C4":
        td = U[["date", "tide3"]].drop_duplicates().set_index("date").tide3[sorted(x.date.unique())]
        return min(int((td == "up").sum()), int((td == "down").sum())) - 1
    return x.date.nunique() - 1


LEV, SUM, BUCK, IDENT = [], [], [], []


def score(i, x, rcol, cut, tmin=(10, 10), view=None):
    """Three prints of one configuration on one R column. Appends to LEV / SUM; returns the level-2 result."""
    view = view or rcol
    res = {}
    for lv, g in ((1, None), (2, x.g2.to_numpy()), (3, x.g3.to_numpy())):
        o = setup_mix(x.flagA.to_numpy(), x[rcol].to_numpy(), g, x.date.to_numpy(), tally_min=tmin)
        res[lv] = o
        IDENT.append(abs(o["I"]["value"] + o["M"]["value"] + o["N"]["value"] - o["G"]["value"]))
        for k in FIGS:
            if lv == 1 and k != "G":
                continue
            f = o[k]
            LEV.append(dict(n=i, view=view, level=lv, fig=k, value=f["value"], se=f["se"], t=f["t"], jk_sessions=f["jk_n"],
                            wo_best=f["wo_best"], best_day=f.get("best_day"), best_day_share=f["best_day_share"],
                            wo_top2=f["wo_top2"], second_day=f.get("second_day")))
        if lv >= 2:
            G = o["G"]["value"]
            SUM.append(dict(n=i, view=view, level=lv, lots_A=o["lots_A"], lots_B=o["lots_B"], sessions=o["sessions"],
                            groups=o["groups"], groups_overlap=o["groups_overlap"], groups_A_only=o["groups_A_only"],
                            groups_B_only=o["groups_B_only"], lots_in_overlap=o["lots_in_overlap"], V=o["V"],
                            inside_share=o["I"]["value"] / G if G else float("nan"),
                            tally_groups=o["tally"]["groups"], tally_A_better=o["tally"]["A_better"], tally_B_better=o["tally"]["B_better"],
                            tally_sign_p=o["tally"]["sign_p"], tally_lots=o["tally"]["lots"], tally_lot_share=o["tally"]["lot_share"],
                            tally_sessions=o["tally"]["sessions"], paired_sessions=o["paired"]["sessions"], paired_mean=o["paired"]["mean"],
                            paired_t=o["paired"]["t"], df=dof(cut, x)))
    return res


# ---------------------------------------------------------------- the 39 Live configurations
RES = {}
for i in range(1, 40):
    blk, cut, pop, w, m, a, b, rv = CFG[i - 1]
    x, outside = frame(i)
    RES[i] = score(i, x, rv, cut)
    if cut in ("C1", "C3") and rv == "r":                       # Amendment A5.1: before-cost companion line
        RES[(i, "gross")] = score(i, x, "r_gross", cut)
    names = {"C1": ("wide third (A)", "tight third (B)"), "C2": ("before 13:00 (A)", "from 13:00 (B)"), "C3": ("low third (A)", "high third (B)"),
             "C4": ("with the tide (A)", "against the tide (B)"), "C5": ("since ARENA (A)", "before ARENA (B)")}[cut]
    if blk == "own-setup thirds":
        names = ("own-setup favoured third (A)", "own-setup other third (B)")
    extra = ["r_gross", "r_adjb"] if rv == "r" else ["r"]
    BUCK.append(dict(n=i, view=rv, **bucket(x[x.flagA == 1], rv, names[0], extra)))
    BUCK.append(dict(n=i, view=rv, **bucket(x[x.flagA == 0], rv, names[1], extra)))
    if len(outside):
        lab = {"C1": "middle third (outside the gap)", "C3": "middle third (outside the gap)", "C4": "flat days (outside the gap)"}.get(cut, "outside the gap")
        BUCK.append(dict(n=i, view=rv, **bucket(outside, rv, lab, extra)))

# ---------------------------------------------------------------- side table W1 (What-if vs Live; two sources, both before costs)
for i, which in ((40, "Testing H"), (41, "all arena accounts")):
    x = w1_frame(which)
    RES[i] = score(i, x, "rw1", "W1", tmin=(10, 5), view="before costs (Live r_gross vs What-if r_multiple)")
    BUCK.append(dict(n=i, view="before costs", **bucket(x[x.flagA == 1], "rw1", "taken: Live lots, R before costs (A)")))
    BUCK.append(dict(n=i, view="before costs", **bucket(x[x.flagA == 0], "rw1", "blocked by the spread gate: What-if rows, no costs (B)")))

# ---------------------------------------------------------------- C4: full side x day-type table (6 cells), arena
C4C = []
for wn in ("ARENA-PUB", "ARENA", "PRE"):
    d = U[A_ & win(wn)]
    for sd in ("long", "short"):
        for td in ("up", "down", "flat"):
            q = d[(d.side_lbl == sd) & (d.tide3 == td)]
            C4C.append(dict(window=wn, side=sd, day=td, **bucket(q, "r", f"{sd} on {td} days", ["r_gross", "r_adjb"])))

# ---------------------------------------------------------------- tool checks T3, T6 on the real tables
T["T3"] = {"tables": len(IDENT), "max_identity_error": float(np.nanmax(IDENT)), "pass": bool(np.nanmax(IDENT) < 1e-9)}
t6 = {}
for i in range(1, 6):
    x, _ = frame(i)
    for lv, g in ((2, "g2"), (3, "g3")):
        t6[f"{CFG[i-1][1]} level {lv}"] = abs(RES[i][lv]["F"]["value"] - fe_regression(x.flagA.to_numpy(), x.r.to_numpy(), x[g].to_numpy()))
T["T6"] = {"max_difference": float(max(t6.values())), "by_table": {k: float(v) for k, v in t6.items()}, "pass": bool(max(t6.values()) < 1e-8)}

# ---------------------------------------------------------------- T4: the KQ-01 known case (1 reproduction, not a configuration)
P = U[A_ & (U.date <= "2026-12-24") & U.t4_pool.notna()]
Wn = P[P.t4_own.notna()]


def kq01_diff(d, col):
    a = d[d[col] == "active"].groupby("date").r.mean(); b = d[d[col] == "quiet"].groupby("date").r.mean()
    v = (a - b).dropna().to_numpy()
    return dict(days=len(v), mean_diff=float(v.mean()), day_t=float(v.mean() / (v.std(ddof=1) / math.sqrt(len(v)))))


t4 = dict(pooled_lots=len(P), own_setups=int(Wn.strategy.nunique()), own_lots=len(Wn))
t4["count_ok"] = bool(abs(t4["pooled_lots"] / 31530 - 1) <= 0.01 and abs(t4["own_lots"] / 30388 - 1) <= 0.01 and abs(t4["own_setups"] / 204 - 1) <= 0.01)
if t4["count_ok"]:
    t4["pooled"] = kq01_diff(P, "t4_pool"); t4["own"] = kq01_diff(Wn, "t4_own")
    t4["pooled_target"], t4["own_target"] = -0.059, -0.013
    t4["pass"] = bool(abs(t4["pooled"]["mean_diff"] + 0.059) <= 0.015 and abs(t4["own"]["mean_diff"] + 0.013) <= 0.015)
    # the helper on the same case (description): A = quiet third (the favoured side), B = active third, pooled thirds
    q = P[P.t4_pool.isin(["quiet", "active"])]
    h = setup_mix((q.t4_pool == "quiet").astype(int).to_numpy(), q.r.to_numpy(), q.strategy.to_numpy(), q.date.to_numpy())
    t4["helper_pooled_thirds_quiet_minus_active"] = {k: {"value": h[k]["value"], "t": h[k]["t"]} for k in ("G", "I", "W", "F", "D")}
    q2 = Wn[Wn.t4_own.isin(["quiet", "active"])]
    h2 = setup_mix((q2.t4_own == "quiet").astype(int).to_numpy(), q2.r.to_numpy(), q2.strategy.to_numpy(), q2.date.to_numpy())
    t4["helper_own_thirds_quiet_minus_active"] = {k: {"value": h2[k]["value"], "t": h2[k]["t"]} for k in ("G", "I", "W", "F", "D")}
else:
    t4["pass"] = False
T["T4"] = t4

# ---------------------------------------------------------------- T5: placebo, 1,000 draws per primary cut (level 2)
NDRAW = 1000


def placebo(i, seed):
    blk, cut, pop, w, m, a, b, rv = CFG[i - 1]
    rng = np.random.default_rng(seed)
    if cut in ("C1", "C2", "C3"):
        x, _ = frame(i)
        cell = pd.factorize(x.g2 + "|" + x.date)[0]
        o0 = np.argsort(cell, kind="stable"); fs = x.flagA.to_numpy()[o0]; cs = cell[o0]
        cgrp, cgi = np.unique(cell, return_inverse=True)
    else:
        d = U[m & win(w)]
        d = d[d.tide3.isin(["up", "down"])] if cut == "C4" else d
        x = d.copy(); x["g2"] = x.strategy
    grp, gi = np.unique(x.g2.to_numpy(), return_inverse=True); ses, si = np.unique(x.date.to_numpy(), return_inverse=True)
    r = x.r.to_numpy()
    if cut == "C4":
        lab0 = U[["date", "tide3"]].drop_duplicates().set_index("date").tide3[ses].to_numpy() == "up"; isl = (x.side_lbl == "long").to_numpy()
    if cut == "C5":
        lab0 = np.array([s >= "2026-12-02" for s in ses])
    Fv, Ft, Dt, Fc = [], [], [], []
    for _ in range(NDRAW):
        if cut in ("C1", "C2", "C3"):
            o = np.lexsort((rng.random(len(cs)), cs)); f = np.empty(len(cs), int); f[o0[o]] = fs
        elif cut == "C4":
            up = rng.permutation(lab0)[si]; f = (up == isl).astype(int)
        else:
            f = rng.permutation(lab0)[si].astype(int)
        n, s = aggregate(f, r, gi, si, len(grp), len(ses)); j = jackknife(n, s)
        Fv.append(j["F"]["value"]); Ft.append(j["F"]["t"]); Dt.append(j["D"]["t"])
        if cut in ("C1", "C2", "C3"):
            nc, sc = aggregate(f, r, cgi, np.zeros(len(r), int), len(cgrp), 1)
            Fc.append(float(_figures(nc.sum(1), sc.sum(1))["F"]))
    Fv, Ft, Dt = np.array(Fv), np.array(Ft), np.array(Dt)
    df, bar = BARS[cut]; crit = float(stats.t.ppf(0.975, df)); ok = np.isfinite(Ft)
    rej = float((np.abs(Ft[ok]) > crit).mean()); p99 = float(np.percentile(np.abs(Ft[ok]), 99))
    return dict(cut=cut, draws=int(ok.sum()), mean_F=float(Fv[ok].mean()), sd_F=float(Fv[ok].std()), crit_5pct=crit, reject_share=rej,
                p99_abs_t=p99, bonferroni_bar=bar, bar_used=(max(bar, p99) if rej > 0.075 else bar),
                share_abs_tD_ge2=float((np.abs(Dt[np.isfinite(Dt)]) >= 2).mean()),
                t5b_mean_F_inside_setup_session=(float(np.mean(Fc)) if Fc else None),
                mean_pass=bool(abs(Fv[ok].mean()) < 0.005), size_pass=bool(rej <= 0.075))


T5 = [placebo(i, 1000 + i) for i in (1, 3, 5, 4, 2)]
for t5 in T5:                                               # T5b companion: the real F inside (setup, session) cells, C1-C3
    if t5["cut"] in ("C1", "C2", "C3"):
        i = {"C1": 1, "C2": 2, "C3": 3}[t5["cut"]]; x, _ = frame(i)
        o = setup_mix(x.flagA.to_numpy(), x.r.to_numpy(), (x.g2 + "|" + x.date).to_numpy(), x.date.to_numpy())
        t5["real_F_inside_setup_session"] = o["F"]["value"]; t5["real_F_inside_setup_session_t"] = o["F"]["t"]
        t5["real_F_level2"] = RES[i][2]["F"]["value"]
T["T5"] = {"by_cut": T5, "pass": bool(all(t["mean_pass"] for t in T5))}
BAR_USED = {t["cut"]: t["bar_used"] for t in T5}

# ---------------------------------------------------------------- verdict words (Amendment A3), primary cuts, level 2
VER = []
for i in (1, 3, 5, 4, 2):
    cut = CFG[i - 1][1]; o = RES[i][2]; c = CNT[i]; x, _ = frame(i)
    G, I, Wp, F, D = (o[k]["value"] for k in ("G", "I", "W", "F", "D"))
    tG, tF, tD = o["G"]["t"], o["F"]["t"], o["D"]["t"]
    side_min = None
    if cut in ("C4", "C5"):
        side_min = dof(cut, x) + 1
    s1 = []
    if c["V"] < 0.20: s1.append("V < 0.20")
    if c["lot_share_ge10"] < 0.30: s1.append("under 30% of lots in setups with >= 10 each side")
    if c["sessions_ge10"] < 15: s1.append(f"{c['sessions_ge10']} sessions (< 15)")
    if side_min is not None and side_min < 5: s1.append("fewer than 5 sessions on one side")
    same = (F > 0) == (G > 0)
    point = "inside setups" if (D >= 0 and same) else "which-setup effect"
    if abs(tD) >= 2 and ((point == "inside setups" and tD >= 2) or (point == "which-setup effect" and tD <= -2)):
        listed = point + " (firm)"
    elif abs(tD) < 2:
        listed = "leaning " + ("inside setups" if point == "inside setups" else "which-setup")
    else:
        listed = "depends on setup weighting"
    if s1:
        word = "cannot tell"
    elif G < 0 or abs(tG) < 2:
        word = "pooled gap not re-measured"
    elif (I > 0) != (F > 0):
        word = "depends on setup weighting"
    else:
        word = listed
    bar = BAR_USED[cut]
    mod = bool(same and abs(tF) >= bar)
    VER.append(dict(cut=cut, n=i, G=G, t_G=tG, I=I, W=Wp, F=F, t_F=tF, D=D, t_D=tD, inside_share=I / G if G else float("nan"),
                    step1=("; ".join(s1) or "clear"), word=word, firm=word.endswith("(firm)"), listed_order_word=listed,
                    I_and_F_differ_in_sign=bool((I > 0) != (F > 0)), bonferroni_bar=bar, inside_part_established=mod,
                    published=PUBLISHED[cut],
                    level3_inside_share=RES[i][3]["I"]["value"] / G if G else float("nan"), level3_F=RES[i][3]["F"]["value"],
                    level3_moves=bool(abs(RES[i][3]["I"]["value"] / G - I / G) > 0.25 or (RES[i][3]["F"]["value"] > 0) != (F > 0)) if G else None))

# ---------------------------------------------------------------- Benjamini-Hochberg 10% over the 36 description cells (level-2 F)
S = pd.DataFrame(SUM); L = pd.DataFrame(LEV)
desc = []
for i in range(6, 42):
    v = "before costs (Live r_gross vs What-if r_multiple)" if i >= 40 else CFG[i - 1][7]
    f = L[(L.n == i) & (L.view == v) & (L.level == 2) & (L.fig == "F")].iloc[0]
    df = int(S[(S.n == i) & (S.view == v) & (S.level == 2)].df.iloc[0])
    p = float(2 * stats.t.sf(abs(f.t), df)) if np.isfinite(f.t) and df > 0 else float("nan")
    desc.append(dict(n=i, t_F=f.t, df=df, p=p))
Dd = pd.DataFrame(desc).sort_values("p", na_position="last").reset_index(drop=True)
m = int(Dd.p.notna().sum()); thr = (np.arange(1, len(Dd) + 1) / m) * 0.10
passed = np.flatnonzero((Dd.p <= thr).to_numpy())
kmax = passed.max() if len(passed) else -1
Dd["bh_flag"] = np.arange(len(Dd)) <= kmax
BH = Dd.sort_values("n")

# ---------------------------------------------------------------- write machine-readable outputs
L.to_csv(OUT / "levels.csv", index=False); S.to_csv(OUT / "summary.csv", index=False)
pd.DataFrame(BUCK).to_csv(OUT / "buckets.csv", index=False); pd.DataFrame(C4C).to_csv(OUT / "c4_cells.csv", index=False)
pd.DataFrame(VER).to_csv(OUT / "verdicts.csv", index=False); BH.to_csv(OUT / "bh.csv", index=False)
(OUT / "tool_checks.json").write_text(json.dumps(T, indent=1, default=float))
firm = sum(v["firm"] for v in VER)
checks_ok = all(T[k]["pass"] for k in ("T3", "T5", "T6", "T7")) and T["T4"]["pass"]
log(f"tool checks: " + ", ".join(f"{k} {'pass' if T[k]['pass'] else 'FAIL'}" for k in sorted(T)))
log(f"firm words: {firm} of 5; words: " + "; ".join(f"{v['cut']} {v['word']}" for v in VER))
log("configurations scored: 41 + 1 reproduction (T4); dry run" if DRY else "configurations scored: 41 + 1 reproduction (T4); REAL RUN")
(OUT / "score_log.txt").write_text("\n".join(LOG) + "\n")
