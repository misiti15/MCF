"""KQ-02 analyst A: panel check, unit stat lines, section 3 table (a, b, c, d at L = 1 / 2 / 3), 5-seed headlines.
Usage: python code/a_run.py   (from the run folder)
Source: Live / Live, resampled sessions; R after LR8 costs. Educational only - not financial advice."""
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from shared_day_boot import boot_from_arrays, draw_counts, reading_band, unit_arrays  # noqa: E402

B = 9999
SEEDS = [2026122801, 2026122802, 2026122803, 2026122804, 2026122805]
WIN = {"ALL": ("2026-10-06", "2026-12-24"), "PRE": ("2026-10-06", "2026-12-01"), "POST": ("2026-12-02", "2026-12-24")}
NOTE = ("Rule-change note: ARENA rulebook from session 12-02 (1R = 0.125% equity, -2R per-setup stop, 400 slots, "
        "SHOCK-V) - W-ALL pools two regimes; LR8 costs re-costed on one basis for the whole window.")

t0 = time.time()
Lraw = pd.read_csv(os.path.join(RUN, "data", "lots.csv.gz"),
                   usecols=["date", "graveyard", "setup", "family_group", "origin", "side", "r", "dup"])
PU = pd.read_csv(os.path.join(RUN, "data", "prereg_units.csv"))
log = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    log.append(s)


# ---------------------------------------------------------------------------------------------------- panel check
say("Educational only - not financial advice")
say("Source: Live (closed paper lots), R after LR8 costs.", NOTE)
infra = []
L0 = Lraw[Lraw.dup == 0].copy()
exp = {("raw", 47843): len(Lraw), ("dedup", 47822): len(L0)}
EXP = {(0, "ALL"): (57, 31831), (0, "PRE"): (40, 24865), (0, "POST"): (17, 6966),
       (1, "ALL"): (46, 15991), (1, "PRE"): (29, 12035), (1, "POST"): (17, 3956)}
for (k, want), got in exp.items():
    say(f"panel check {k}: want {want} got {got} {'OK' if want == got else 'MISMATCH'}")
    if want != got:
        infra.append(k)
for (g, w), (ws, wl) in EXP.items():
    a, b = WIN[w]
    Y = L0[(L0.graveyard == g) & (L0.date >= a) & (L0.date <= b)]
    ok = (Y.date.nunique() == ws) and (len(Y) == wl)
    say(f"panel check pop={'graveyard' if g else 'arena'} {w}: sessions {Y.date.nunique()} (want {ws}), "
        f"lots {len(Y)} (want {wl}), total R {Y.r.sum():.1f}, avg R {Y.r.mean():.4f} {'OK' if ok else 'MISMATCH'}")
    if not ok:
        infra.append((g, w))


def unit_masks(Y):
    """All units of a population-window: (class, key) -> boolean mask."""
    out = {("BOOK", "book"): np.ones(len(Y), bool)}
    for s in sorted(Y.side.unique()):
        out[("SIDE", s)] = (Y.side == s).values
    for (o, s), _ in Y.groupby(["origin", "side"]):
        out[("ORIGIN_SIDE", f"{o}|{s}")] = ((Y.origin == o) & (Y.side == s)).values
    for f in sorted(Y.family_group.unique()):
        out[("FG", f)] = (Y.family_group == f).values
    for (f, s), _ in Y.groupby(["family_group", "side"]):
        out[("FG_SIDE", f"{f}|{s}")] = ((Y.family_group == f) & (Y.side == s)).values
    for st in sorted(Y.setup.unique()):
        out[("SETUP", st)] = (Y.setup == st).values
    return out


# rebuild the unit list independently and compare with prereg_units.csv
rows = []
PANELS = {}
for pop, g in (("arena", 0), ("graveyard", 1)):
    for w, (a, b) in WIN.items():
        Y = L0[(L0.graveyard == g) & (L0.date >= a) & (L0.date <= b)].reset_index(drop=True)
        ses = np.array(sorted(Y.date.unique()))
        pos = {s: i for i, s in enumerate(ses)}
        day_idx = Y.date.map(pos).values.astype(np.int64)
        _, setup_idx = np.unique(Y.setup.values.astype(str), return_inverse=True)
        masks = unit_masks(Y)
        PANELS[(pop, w)] = dict(Y=Y, ses=ses, day_idx=day_idx, setup_idx=setup_idx, masks=masks)
        for (cls, key), mk in masks.items():
            n, d = int(mk.sum()), int(len(np.unique(day_idx[mk])))
            rows.append(dict(population=pop, window=w, unit_class=cls, unit=key, n_lots=n, active_sessions=d,
                             n_setups=int(len(np.unique(setup_idx[mk]))), eligible=int(n >= 30 and d >= 15)))
MY = pd.DataFrame(rows)
cmp = PU.merge(MY, on=["population", "window", "unit_class", "unit"], how="outer", suffixes=("_pre", "_a"),
               indicator=True)
bad = cmp[(cmp._merge != "both") | (cmp.n_lots_pre != cmp.n_lots_a) | (cmp.active_sessions_pre != cmp.active_sessions_a)
          | (cmp.eligible_pre != cmp.eligible_a) | (cmp.n_setups_pre != cmp.n_setups_a)]
say(f"unit check: prereg rows {len(PU)}, rebuilt rows {len(MY)}, eligible prereg {int(PU.eligible.sum())}, "
    f"eligible rebuilt {int(MY.eligible.sum())}, rows that differ {len(bad)}")
if len(bad) or int(MY.eligible.sum()) != 340:
    infra.append("units")
say(MY[MY.eligible == 1].groupby(["population", "window", "unit_class"]).size().unstack(fill_value=0).to_string())
if infra:
    say("INFRA: panel / unit counts do not reproduce:", infra)
    sys.exit(2)
say("PANEL OK: lot counts and all 340 eligible unit-windows reproduce.")

ELIG = MY[MY.eligible == 1].reset_index(drop=True)


# ---------------------------------------------------------------------------------------------------- unit lines
def stat_line(day_idx, r, D):
    n = np.bincount(day_idx, minlength=D).astype(float)
    T = np.bincount(day_idx, weights=r, minlength=D)
    act = n > 0
    nA, TA = n[act], T[act]
    N, tot, Dn = nA.sum(), TA.sum(), int(act.sum())
    order = np.argsort(-TA, kind="stable")  # best session by total R (ties: earliest date, as robust.wo_top_days)
    b1, b2 = order[0], order[:2]
    m = TA / nA
    sd = m.std(ddof=1)
    day_t = m.mean() / (sd / np.sqrt(Dn)) if Dn > 2 and sd > 0 else np.nan
    return dict(n_lots=int(N), active_days=Dn, total_r=tot, avg_r=tot / N,
                avg_r_wo_best_day=(tot - TA[b1]) / (N - nA[b1]) if N > nA[b1] else np.nan,
                best_day_r=TA[b1], best_day_share=(TA[b1] / tot) if tot > 0 else np.nan,
                day_t=day_t,
                avg_r_wo_top2_days=(tot - TA[b2].sum()) / (N - nA[b2].sum()) if Dn > 2 and N > nA[b2].sum() else np.nan)


lines = []
for _, e in ELIG.iterrows():
    P = PANELS[(e.population, e.window)]
    mk = P["masks"][(e.unit_class, e.unit)]
    s = stat_line(P["day_idx"][mk], P["Y"].r.values[mk], len(P["ses"]))
    lines.append(dict(population=e.population, window=e.window, unit_class=e.unit_class, unit=e.unit,
                      n_setups=e.n_setups, **s))
UL = pd.DataFrame(lines)
UL["best_day_share"] = UL.best_day_share.map(lambda v: "n/a" if v != v else f"{v:.3f}")
UL["source"] = "Live, R after LR8 costs"
UL.round(4).to_csv(os.path.join(RUN, "results", "unit_lines.csv"), index=False)
say(f"unit_lines.csv: {len(UL)} rows")

# ---------------------------------------------------------------------------------------------------- section 3
KEEP = ["n_lots", "active_sessions", "n_cells", "n_setups", "theta_lot", "theta_cell", "theta_day", "se_lot",
        "se_cell", "se_dayw", "se_cr1", "se_cellcl", "t_a", "t_b", "t_c", "t_cr1", "g_eff", "B_valid",
        "invalid_share", "se_boot_lot", "se_boot_cell", "se_boot_day", "t_d_lot", "t_d_cell", "t_d_day",
        "p_boot_lot", "p_boot_cell", "p_boot_day", "c95_lot", "c95_cell", "c95_day", "n_degenerate_lot",
        "n_degenerate_cell", "n_degenerate_day", "IR_a", "IR_b", "IR_c", "IR_f1"]
ARR = {}


def arrays(e):
    k = (e.population, e.window, e.unit_class, e.unit)
    if k not in ARR:
        P = PANELS[(e.population, e.window)]
        mk = P["masks"][(e.unit_class, e.unit)]
        ARR[k] = unit_arrays(P["day_idx"][mk], P["setup_idx"][mk], P["Y"].r.values[mk], len(P["ses"]))
    return ARR[k]


def score(e, L, seed):
    P = PANELS[(e.population, e.window)]
    W = draw_counts(len(P["ses"]), float(L), B, seed)
    o = boot_from_arrays(arrays(e), W)
    row = dict(population=e.population, window=e.window, unit_class=e.unit_class, unit=e.unit,
               window_sessions=len(P["ses"]), L=L, seed=seed, B=B)
    row.update({k: o[k] for k in KEEP})
    return row


main, n_cfg = [], 0
for (pop, w), P in PANELS.items():
    Ls = [1] if w == "POST" else [1, 2, 3]
    E = ELIG[(ELIG.population == pop) & (ELIG.window == w)]
    for L in Ls:
        for _, e in E.iterrows():
            row = score(e, L, SEEDS[0])
            if e.unit_class == "SETUP":  # for one setup (b) = (c): keep (b) columns as the (c) values, flagged
                row["b_equals_c"] = 1
                n_cfg += (2 if L == 1 else 0) + 1   # a, c once; d per L (one setup: 1 estimator family)
            else:
                row["b_equals_c"] = 0
                n_cfg += (3 if L == 1 else 0) + 3   # a, b, c once; d = 3 estimators per L
            main.append(row)
    say(f"scored {pop} {w}: {len(E)} units x L {Ls}  ({time.time() - t0:.0f}s)")
AU = pd.DataFrame(main)
for x in "abc":
    AU[f"band_{x}"] = AU[f"IR_{x}"].map(reading_band)
AU["source"] = "Live, resampled sessions; R after LR8 costs"
AU.round(5).to_csv(os.path.join(RUN, "results", "a_units.csv"), index=False)
say(f"a_units.csv: {len(AU)} rows (unit-window x L); unit-windows {AU[AU.L == 1].shape[0]}; "
    f"section-3 configurations scored by A (a, b, c, d): {n_cfg}")
say("max invalid-draw share, book rows:", AU[AU.unit_class == "BOOK"].invalid_share.max())
if AU[AU.unit_class == "BOOK"].invalid_share.max() > 0.20:
    say("INFRA: > 20% invalid draws for a book")

# ---------------------------------------------------------------------------------------------------- 5 seeds
seedrows = []
for (pop, w), P in PANELS.items():
    Ls = [1] if w == "POST" else [1, 3]
    E = ELIG[(ELIG.population == pop) & (ELIG.window == w)]
    for L in Ls:
        for seed in SEEDS:
            for _, e in E.iterrows():
                if L == 3 and e.unit_class not in ("BOOK", "SIDE"):
                    continue
                r = score(e, L, seed)
                seedrows.append({k: r[k] for k in ("population", "window", "unit_class", "unit", "L", "seed", "IR_a",
                                                    "IR_b", "IR_c", "IR_f1", "se_boot_lot", "se_boot_cell",
                                                    "se_boot_day", "p_boot_lot", "p_boot_cell", "p_boot_day",
                                                    "c95_lot", "c95_cell", "c95_day", "invalid_share")})
SD = pd.DataFrame(seedrows)
SD.round(5).to_csv(os.path.join(RUN, "results", "a_seeds.csv"), index=False)
say(f"a_seeds.csv: {len(SD)} rows ({time.time() - t0:.0f}s)")


def spread(v):
    v = np.asarray(v, float)
    return f"{v[0]:.3f} (5 seeds {v.min():.3f}..{v.max():.3f}, spread {100 * (v.max() - v.min()) / abs(np.mean(v)):.1f}%)"


head = []
say("\n=== HEADLINES (arena, L = 1, B = 9,999; first value = seed 2026122801) - Live, resampled sessions, R after LR8")
say(NOTE)
for w, tag in (("ALL", "H1-H3 W-ALL"), ("PRE", "H4 W-PRE"), ("POST", "(W-POST, not a headline)")):
    x = SD[(SD.population == "arena") & (SD.window == w) & (SD.unit_class == "BOOK") & (SD.L == 1)].sort_values("seed")
    for c in ("IR_a", "IR_b", "IR_c"):
        say(f"{tag} BOOK {c}: {spread(x[c].values)}")
        head.append(dict(headline=tag, stat=c, unit="arena BOOK", window=w, L=1, seed1=x[c].values[0],
                         min5=x[c].min(), max5=x[c].max(), mean5=x[c].mean(),
                         spread_pct=100 * (x[c].max() - x[c].min()) / abs(x[c].mean())))
for cls in ("FG_SIDE", "SETUP"):
    x = SD[(SD.population == "arena") & (SD.window == "ALL") & (SD.unit_class == cls) & (SD.L == 1)]
    med = x.groupby("seed").IR_c.median().sort_index().values
    share = x.groupby("seed").IR_c.apply(lambda v: ((v >= 0.80) & (v <= 1.25)).mean()).sort_index().values
    nu = x.unit.nunique()
    say(f"H5 {cls} ({nu} units) median IR_c: {spread(med)}; share inside 0.80-1.25: {spread(share)}")
    head.append(dict(headline="H5 median IR_c", stat="median IR_c", unit=f"arena {cls} n={nu}", window="ALL", L=1,
                     seed1=med[0], min5=med.min(), max5=med.max(), mean5=med.mean(),
                     spread_pct=100 * (med.max() - med.min()) / abs(med.mean())))
    head.append(dict(headline="H5 share in 0.80-1.25", stat="share", unit=f"arena {cls} n={nu}", window="ALL", L=1,
                     seed1=share[0], min5=share.min(), max5=share.max(), mean5=share.mean(),
                     spread_pct=100 * (share.max() - share.min()) / abs(share.mean())))
say("\n=== L = 3 vs L = 1 (book and sides), 5 seeds")
for pop in ("arena", "graveyard"):
    for w in ("ALL", "PRE"):
        for cls, unit in (("BOOK", "book"), ("SIDE", "long"), ("SIDE", "short")):
            x = SD[(SD.population == pop) & (SD.window == w) & (SD.unit_class == cls) & (SD.unit == unit)]
            for c in ("IR_a", "IR_b", "IR_c"):
                v1 = x[x.L == 1].sort_values("seed")[c].values
                v3 = x[x.L == 3].sort_values("seed")[c].values
                say(f"{pop} {w} {unit} {c}: L1 {v1[0]:.3f} [{v1.min():.3f}..{v1.max():.3f}]  "
                    f"L3 {v3[0]:.3f} [{v3.min():.3f}..{v3.max():.3f}]  ratio L3/L1 {v3.mean() / v1.mean():.3f}")
                head.append(dict(headline="L3 vs L1", stat=c, unit=f"{pop} {unit}", window=w, L=3, seed1=v3[0],
                                 min5=v3.min(), max5=v3.max(), mean5=v3.mean(),
                                 spread_pct=100 * (v3.max() - v3.min()) / abs(v3.mean()),
                                 L1_mean5=v1.mean(), ratio_L3_L1=v3.mean() / v1.mean()))
pd.DataFrame(head).round(4).to_csv(os.path.join(RUN, "results", "a_headlines.csv"), index=False)

# class summaries at L = 1 (seed 1)
say("\n=== IR by class, L = 1, seed 2026122801 (median [min..max]; share of units per reading band for IR_c)")
summ = []
for (pop, w, cls), x in AU[AU.L == 1].groupby(["population", "window", "unit_class"]):
    d = dict(population=pop, window=w, unit_class=cls, n_units=len(x))
    for c in ("IR_a", "IR_b", "IR_c", "IR_f1"):
        d[f"{c}_median"], d[f"{c}_min"], d[f"{c}_max"] = x[c].median(), x[c].min(), x[c].max()
    d["IR_c_share_080_125"] = ((x.IR_c >= 0.80) & (x.IR_c <= 1.25)).mean()
    d["IR_c_share_090_110"] = ((x.IR_c >= 0.90) & (x.IR_c <= 1.10)).mean()
    d["IR_a_share_ge_115"] = (x.IR_a >= 1.15).mean()
    d["invalid_share_max"] = x.invalid_share.max()
    d["invalid_share_median"] = x.invalid_share.median()
    for k in ("lot", "cell", "day"):
        d[f"p_{k}_lt05"] = int((x[f"p_boot_{k}"] < 0.05).sum())
    d["expected_by_chance"] = 0.05 * len(x)
    d["c95_day_median"] = x.c95_day.median()
    summ.append(d)
SM = pd.DataFrame(summ)
SM.round(4).to_csv(os.path.join(RUN, "results", "a_class_summary.csv"), index=False)
with pd.option_context("display.width", 250, "display.max_columns", 40):
    say(SM[["population", "window", "unit_class", "n_units", "IR_a_median", "IR_b_median", "IR_c_median", "IR_c_min",
            "IR_c_max", "IR_c_share_080_125", "invalid_share_max", "p_day_lt05", "expected_by_chance",
            "c95_day_median"]].round(3).to_string(index=False))
    say("\n=== book and side rows, L = 1 / 2 / 3 (seed 1)")
    x = AU[AU.unit_class.isin(["BOOK", "SIDE", "ORIGIN_SIDE"])]
    say(x[["population", "window", "unit_class", "unit", "L", "n_lots", "active_sessions", "theta_lot", "theta_day",
           "t_a", "t_b", "t_c", "t_cr1", "t_d_lot", "t_d_cell", "t_d_day", "p_boot_lot", "p_boot_day", "c95_lot",
           "c95_day", "invalid_share", "IR_a", "IR_b", "IR_c", "IR_f1"]].round(3).to_string(index=False))
with open(os.path.join(RUN, "results", "a_run_log.txt"), "w") as f:
    f.write("\n".join(log) + "\n")
say(f"done in {time.time() - t0:.0f}s")
