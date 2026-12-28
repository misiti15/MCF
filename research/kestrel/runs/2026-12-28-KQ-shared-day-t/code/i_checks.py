"""KQ-02 INTEGRATOR: three-way agreement table, block-length bar, placebo re-runs with A's tool, coverage count.
Usage: PYTHONDONTWRITEBYTECODE=1 python code/i_checks.py      (from the run folder; about 2 minutes, one process)
Source: Live closed lots, R after LR8 costs; resampled figures are "Live, resampled sessions". Educational only - not
financial advice. Rule-change note: ARENA rulebook from session 12-02 (W-ALL pools two regimes); LR8 re-costed on one
basis. Arena = Testing A-H + Setup Generator as one pool; Graveyard separate.

Parts
 1 slow rebuild: 300 date draws recomputed lot by lot (pandas, no sufficient statistics) vs A's tool, arena book.
 2 three-way table H1-H4: A (bootstrap, seed 2026122801 and 5-seed mean), B (analytic), C (placebo spread).
 3 why A is a little below B on IR_a: 20 x 9,999 pooled draws with A's tool (seeds 2026122841..60)
   - "post hoc, not pre-registered" (6 figures).
 4 block length: A's registered L = 3 numbers re-read, and re-drawn with C's block generator (c_common.stationary_idx,
   seeds 2026122841..45) - "post hoc, not pre-registered" cross-check (12 figures).
 5 placebo re-run of C's failing cell with A's tool: arena book, W-ALL and W-PRE, PL1 / PL2 / PL3, K = 2,000 worlds
   (same world seed 2026122821 as C), inner B = 999 from A's tool. Repeats of registered configurations for the book;
   PL3 on W-PRE is post hoc.
 6 coverage: registered statistics present in the result files, counted the way PREREG section 8 counts them.
Writes results/i_threeway.csv, i_bigB.csv, i_block.csv, i_placebo_book.csv, i_coverage.csv, i_slow_rebuild.csv.
"""
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
RES = os.path.join(RUN, "results")
sys.path.insert(0, HERE)
from shared_day_boot import (boot_from_arrays, counts_from_indices, draw_counts, draw_indices, point_stats,  # noqa: E402
                             shared_day_boot, unit_arrays)
import c_common as cc  # noqa: E402  (only stationary_idx is used: C's block generator)

WIN = {"ALL": ("2026-10-06", "2026-12-24"), "PRE": ("2026-10-06", "2026-12-01"), "POST": ("2026-12-02", "2026-12-24")}
t0 = time.time()
X0 = pd.read_csv(os.path.join(RUN, "data", "lots.csv.gz"), usecols=["date", "graveyard", "setup", "side", "r", "dup"])
X0 = X0[X0.dup == 0]
print("Educational only - not financial advice. Source: Live / Live, resampled sessions; R after LR8 costs.")
print("Rule-change note: ARENA rulebook from session 12-02 (W-ALL pools two regimes); LR8 re-costed on one basis.\n")


def panel(win, pop=0):
    a, b = WIN[win]
    return X0[(X0.graveyard == pop) & (X0.date >= a) & (X0.date <= b)].reset_index(drop=True)


def arrays(Y, mask=None):
    ses = np.array(sorted(Y.date.unique()))
    di = Y.date.map({s: i for i, s in enumerate(ses)}).values
    _, si = np.unique(Y.setup.values.astype(str), return_inverse=True)
    r = Y.r.values
    if mask is not None:
        di, si, r = di[mask], si[mask], r[mask]
    return unit_arrays(di, si, r, len(ses)), len(ses)


# ------------------------------------------------------------------------------------------- 1 slow rebuild
Y = panel("ALL")
assert len(Y) == 31831 and Y.date.nunique() == 57
u_all, D = arrays(Y)
rng = np.random.default_rng(2026122841)
idx = rng.integers(0, D, size=(300, D))
ses = np.array(sorted(Y.date.unique()))
groups = {s: g for s, g in Y.groupby("date")}
slow = np.empty((300, 3))
for b in range(300):
    parts = []
    for k, j in enumerate(idx[b]):
        g = groups[ses[j]][["setup", "r"]].copy()
        g["slot"] = k                       # a session drawn twice = two clusters
        parts.append(g)
    Z = pd.concat(parts)
    slow[b, 0] = Z.r.mean()
    slow[b, 1] = Z.groupby(["slot", "setup"]).r.mean().mean()
    slow[b, 2] = Z.groupby("slot").r.mean().mean()
W = counts_from_indices(idx, D)
o = boot_from_arrays(u_all, W, return_draws=True)
fast = np.column_stack([o["draws_lot"], o["draws_cell"], o["draws_day"]])
dmax = np.abs(fast - slow).max(0)
print("1 slow lot-by-lot rebuild vs A's tool, 300 draws, arena book W-ALL: largest difference theta_lot / cell / day",
      dmax)
pd.DataFrame([dict(check="slow rebuild of 300 date draws vs tool", theta_lot_maxdiff=dmax[0], theta_cell_maxdiff=dmax[1],
                   theta_day_maxdiff=dmax[2])]).to_csv(os.path.join(RES, "i_slow_rebuild.csv"), index=False)
assert dmax.max() < 1e-10

# ------------------------------------------------------------------------------------------- 2 three-way table
AS = pd.read_csv(os.path.join(RES, "a_seeds.csv"))
BU = pd.read_csv(os.path.join(RES, "b_units.csv"))
CI = pd.read_csv(os.path.join(RES, "c_ir_placebo.csv"))
rows = []
for h, win in (("H1-H3", "ALL"), ("H4", "PRE")):
    a = AS[(AS.population == "arena") & (AS.window == win) & (AS.unit_class == "BOOK") & (AS.L == 1)]
    b = BU[(BU.population == "arena") & (BU.window == win) & (BU.unit_class == "BOOK")].iloc[0]
    c = CI[(CI.population == "arena") & (CI.window == win) & (CI.unit_class == "BOOK") & (CI.placebo == "PL2")].iloc[0]
    for x, bcol, bexp, ccol, ccol2 in (("a", "IRa_analytic", "IRa_boot_expected", "ir_a_vs_mean_naive", "ir_a_vs_real_naive"),
                                       ("b", "IRb_analytic", "IRb_boot_expected", "ir_b_vs_mean_naive", "ir_b_vs_real_naive"),
                                       ("c", "IRc_analytic_cr1", "IRc_boot_expected", "ir_c_vs_mean_naive", "ir_c_vs_real_naive")):
        A1 = float(a[a.seed == 2026122801][f"IR_{x}"].iloc[0])
        A5 = float(a[f"IR_{x}"].mean())
        Bv, Cv = float(b[bcol]), float(c[ccol])
        med = float(np.median([A1, Bv, Cv]))
        if x == "c":
            devs = [A1 - med, Bv - med, Cv - med]
            ok = max(abs(d) for d in devs) <= 0.10
            tol = "+/-0.10 absolute"
        else:
            devs = [A1 / med - 1, Bv / med - 1, Cv / med - 1]
            ok = max(abs(d) for d in devs) <= 0.15
            tol = "+/-15% of median"
        name = {"a": "H1", "b": "H2", "c": "H3"}[x] if win == "ALL" else f"H4 IR_{x}"
        rows.append(dict(headline=name, stat=f"IR_{x}", window=win, A_boot_seed1=A1, A_boot_mean5=A5,
                         A_min5=float(a[f"IR_{x}"].min()), A_max5=float(a[f"IR_{x}"].max()),
                         A_spread_pct=100 * float(a[f"IR_{x}"].max() - a[f"IR_{x}"].min()) / A1,
                         B_analytic=Bv, B_boot_expected=float(b[bexp]), C_placebo=Cv, C_vs_real_naive=float(c[ccol2]),
                         median=med, dev_A=devs[0], dev_B=devs[1], dev_C=devs[2], tolerance=tol, within=int(ok),
                         directions_agree=int(not (max(A1, Bv, Cv) >= 1.15 and min(A1, Bv, Cv) <= 1.05))))
T3 = pd.DataFrame(rows)
T3["source"] = "Live, resampled sessions; R after LR8 costs; arena book, L = 1"
T3.round(4).to_csv(os.path.join(RES, "i_threeway.csv"), index=False)
print("\n2 three-way agreement (arena book, L = 1)")
print(T3[["headline", "window", "A_boot_seed1", "A_boot_mean5", "A_spread_pct", "B_analytic", "B_boot_expected",
          "C_placebo", "median", "dev_A", "dev_B", "dev_C", "within"]].round(4).to_string(index=False))

# ------------------------------------------------------------------------------------------- 3 large-B bootstrap
rows = []
for win in ("ALL", "PRE"):
    Yw = panel(win)
    u, Dw = arrays(Yw)
    ps = point_stats(u)
    dr = {k: [] for k in ("lot", "cell", "day")}
    for s in range(2026122841, 2026122861):
        o = boot_from_arrays(u, draw_counts(Dw, 1.0, 9999, s), return_draws=True)
        for k in dr:
            dr[k].append(o[f"draws_{k}"])
    sd = {k: float(np.std(np.concatenate(v), ddof=1)) for k, v in dr.items()}
    per = {k: [float(np.std(v, ddof=1)) for v in dr[k]] for k in dr}
    f = np.sqrt((Dw - 1) / Dw)
    rows.append(dict(window=win, draws=20 * 9999,
                     IR_a_bigB=sd["lot"] / ps["se_lot"], IR_a_linear_expected=ps["se_cr1"] * f / ps["se_lot"],
                     IR_a_seed_sd_pct=100 * np.std(per["lot"], ddof=1) / np.mean(per["lot"]),
                     IR_b_bigB=sd["cell"] / ps["se_cell"], IR_b_linear_expected=ps["se_cellcl"] * f / ps["se_cell"],
                     IR_b_seed_sd_pct=100 * np.std(per["cell"], ddof=1) / np.mean(per["cell"]),
                     IR_c_bigB=sd["day"] / ps["se_dayw"], IR_c_linear_expected=f,
                     IR_c_seed_sd_pct=100 * np.std(per["day"], ddof=1) / np.mean(per["day"])))
BB = pd.DataFrame(rows)
BB["label"] = "post hoc, not pre-registered; Live, resampled sessions; arena book, L = 1"
BB.round(4).to_csv(os.path.join(RES, "i_bigB.csv"), index=False)
print("\n3 pooled 199,980 draws with A's tool (post hoc): where the bootstrap IR settles vs B's linear formula")
print(BB.drop(columns="label").round(4).to_string(index=False))

# ------------------------------------------------------------------------------------------- 4 block length
AH = pd.read_csv(os.path.join(RES, "a_headlines.csv"))
rows = []
for win in ("ALL", "PRE"):
    Yw = panel(win)
    for unit, mask in (("book", None), ("long", (Yw.side == "long").values), ("short", (Yw.side == "short").values)):
        u, Dw = arrays(Yw, mask)
        ps = point_stats(u)
        ir = {1: [], 3: []}
        for s in range(2026122841, 2026122846):
            r1 = np.random.default_rng(s)
            for L in (1, 3):
                idxb = r1.integers(0, Dw, size=(9999, Dw)) if L == 1 else cc.stationary_idx(r1, 9999, Dw, 3)
                o = boot_from_arrays(u, counts_from_indices(idxb, Dw))
                ir[L].append((o["IR_a"], o["IR_b"], o["IR_c"]))
        m1, m3 = np.mean(ir[1], 0), np.mean(ir[3], 0)
        lo3, hi3 = np.min(ir[3], 0), np.max(ir[3], 0)
        ah = AH[(AH.headline == "L3 vs L1") & (AH.unit == f"arena {unit}") & (AH.window == win)].set_index("stat")
        for i, x in enumerate("abc"):
            rows.append(dict(window=win, unit=unit, stat=f"IR_{x}",
                             A_L1_mean5=float(ah.loc[f"IR_{x}", "L1_mean5"]), A_L3_mean5=float(ah.loc[f"IR_{x}", "mean5"]),
                             A_L3_min5=float(ah.loc[f"IR_{x}", "min5"]), A_L3_max5=float(ah.loc[f"IR_{x}", "max5"]),
                             A_ratio_L3_L1=float(ah.loc[f"IR_{x}", "ratio_L3_L1"]),
                             I_L1_mean5=m1[i], I_L3_mean5=m3[i], I_L3_min5=lo3[i], I_L3_max5=hi3[i],
                             I_ratio_L3_L1=m3[i] / m1[i],
                             within_15pct=int(abs(float(ah.loc[f"IR_{x}", "ratio_L3_L1"]) - 1) <= 0.15),
                             L3_le_1p15=int(float(ah.loc[f"IR_{x}", "max5"]) <= 1.15) if x == "c" else np.nan))
BL = pd.DataFrame(rows)
BL["label"] = "A_ = registered (A's tool, seeds ..01-05); I_ = post hoc cross-check with C's block generator, seeds ..41-45"
BL.round(4).to_csv(os.path.join(RES, "i_block.csv"), index=False)
print("\n4 block length, arena (A registered; I = integrator re-draw with C's block generator, post hoc)")
print(BL.drop(columns="label").round(3).to_string(index=False))

# ------------------------------------------------------------------------------------------- 5 placebo re-run, book
CRIT = {57: 2.00324, 40: 2.02269}      # t(D - 1) 5% two-sided (prereg section 3: 2.003 / 2.023)
K, B_IN = 2000, 999


def world(u, idx=None, sign=None, th0=(0.0, 0.0, 0.0)):
    """Slot arrays of one placebo world, shifted so that every test is H0: theta = th0 (lot, cell, day)."""
    g = {k: (u[k] if idx is None else u[k][idx]).astype(float).copy() for k in ("n", "T", "Q", "c", "A", "A2", "act", "m")}
    if sign is not None:
        for k in ("T", "A", "m"):
            g[k] = g[k] * sign
    tl, tc, td = th0
    g["Q"] = g["Q"] - 2 * tl * g["T"] + tl * tl * g["n"]
    g["T"] = g["T"] - tl * g["n"]
    g["A2"] = g["A2"] - 2 * tc * g["A"] + tc * tc * g["c"]
    g["A"] = g["A"] - tc * g["c"]
    g["m"] = (g["m"] - td) * g["act"]
    g["n_setups"] = u["n_setups"]
    return g


rows = []
for win in ("ALL", "PRE"):
    Yw = panel(win)
    u, Dw = arrays(Yw)
    ps0 = point_stats(u)
    th_real = (ps0["theta_lot"], ps0["theta_cell"], ps0["theta_day"])
    for pl in ("PL1", "PL2", "PL3"):
        rw = np.random.default_rng(2026122821)
        if pl == "PL1":
            signs = rw.integers(0, 2, size=(K, Dw)) * 2.0 - 1.0
        elif pl == "PL2":
            idxs = rw.integers(0, Dw, size=(K, Dw))
        else:
            idxs = draw_indices(Dw, 3.0, K, rw)          # A's block generator for the worlds
        rej = {t: np.zeros(K) for t in ("c_tD", "c_20", "f1_cr1", "d_lot", "d_cell", "d_day", "d3_lot", "d3_cell", "d3_day")}
        th = np.empty((K, 3))
        se = np.empty((K, 4))
        for k in range(K):
            g = world(u, sign=signs[k]) if pl == "PL1" else world(u, idx=idxs[k], th0=th_real)
            o = boot_from_arrays(g, draw_counts(Dw, 1.0, B_IN, 2026122822 * 10000 + k))
            # o's thetas are shifted by th0; record the unshifted world estimates for the spread ratio
            th[k] = (o["theta_lot"], o["theta_cell"], o["theta_day"])
            se[k] = (o["se_lot"], o["se_cell"], o["se_dayw"], o["se_cr1"])
            crit = CRIT[Dw]
            rej["c_tD"][k] = np.sign(o["t_c"]) * (abs(o["t_c"]) > crit)
            rej["c_20"][k] = np.sign(o["t_c"]) * (abs(o["t_c"]) > 2.0)
            rej["f1_cr1"][k] = np.sign(o["t_cr1"]) * (abs(o["t_cr1"]) > crit)
            for nm, tk, pk in (("d_lot", "t_cr1", "p_boot_lot"), ("d_cell", "t_cellcl", "p_boot_cell"), ("d_day", "t_c", "p_boot_day")):
                rej[nm][k] = np.sign(o[tk]) * (o[pk] < 0.05)
            if pl == "PL3":
                o3 = boot_from_arrays(g, draw_counts(Dw, 3.0, B_IN, 2026122822 * 10000 + k))
                for nm, tk, pk in (("d3_lot", "t_cr1", "p_boot_lot"), ("d3_cell", "t_cellcl", "p_boot_cell"), ("d3_day", "t_c", "p_boot_day")):
                    rej[nm][k] = np.sign(o3[tk]) * (o3[pk] < 0.05)
        Ct = pd.read_csv(os.path.join(RES, f"c_{pl.lower()}_arena_{win}_tests.csv"))
        Ct = Ct[(Ct.unit_class == "BOOK")].set_index("test")
        for t, v in rej.items():
            if t.startswith("d3") and pl != "PL3":
                continue
            rows.append(dict(window=win, placebo=pl, test=t, K=K, size_tool=float((v != 0).mean()),
                             too_high_tool=float((v > 0).mean()), too_low_tool=float((v < 0).mean()),
                             size_C=float(Ct.loc[t, "size"]) if t in Ct.index else np.nan,
                             holds_3_8_tool=int(0.03 <= (v != 0).mean() <= 0.08),
                             inside_2_10_tool=int(0.02 <= (v != 0).mean() <= 0.10),
                             spread_IR_a=float(th[:, 0].std(ddof=1) / se[:, 0].mean()),
                             spread_IR_b=float(th[:, 1].std(ddof=1) / se[:, 1].mean()),
                             spread_IR_c=float(th[:, 2].std(ddof=1) / se[:, 2].mean()),
                             registered=int(not (pl == "PL3" and win == "PRE"))))
        print(f"  placebo {win} {pl} done {time.time() - t0:.0f}s", flush=True)
PB = pd.DataFrame(rows)
PB["source"] = "Live, resampled sessions; R after LR8 costs; arena book; inner B = 999, A's tool"
PB.round(4).to_csv(os.path.join(RES, "i_placebo_book.csv"), index=False)
print("\n5 placebo size for the arena book, A's tool vs C (nominal 5%; bar 3-8%; FAIL line 2-10% under PL2)")
print(PB[["window", "placebo", "test", "size_tool", "too_high_tool", "too_low_tool", "size_C", "holds_3_8_tool",
          "inside_2_10_tool"]].round(4).to_string(index=False))
print(PB.groupby(["window", "placebo"])[["spread_IR_a", "spread_IR_b", "spread_IR_c"]].first().round(3).to_string())

# ------------------------------------------------------------------------------------------- 6 coverage count
PU = pd.read_csv(os.path.join(RUN, "data", "prereg_units.csv"))
E = PU[PU.eligible == 1]
AU = pd.read_csv(os.path.join(RES, "a_units.csv"))
key = ["population", "window", "unit_class", "unit"]
reg = got = 0
miss = []
for _, e in E.iterrows():
    pooled = e.unit_class != "SETUP"
    Ls = [1, 2, 3] if e.window != "POST" else [1]
    a = AU[(AU.population == e.population) & (AU.window == e.window) & (AU.unit_class == e.unit_class) & (AU.unit == e.unit)]
    b = BU[(BU.population == e.population) & (BU.window == e.window) & (BU.unit_class == e.unit_class) & (BU.unit == e.unit)]
    need = []
    a1 = a[a.L == 1]
    need += [("a", len(a1) == 1 and np.isfinite(a1.t_a.iloc[0])), ("c", len(a1) == 1 and np.isfinite(a1.t_c.iloc[0]))]
    if pooled:
        need += [("b", len(a1) == 1 and np.isfinite(a1.t_b.iloc[0]))]
    need += [("f1", len(b) == 1 and np.isfinite(b.t_f1.iloc[0]) and np.isfinite(b.p_f1_tD1.iloc[0])),
             ("f2_lot", len(b) == 1 and np.isfinite(b.p_f2_lot.iloc[0])), ("f2_day", len(b) == 1 and np.isfinite(b.p_f2_day.iloc[0]))]
    for L in Ls:
        aL = a[a.L == L]
        for est in ("lot", "cell", "day"):
            need.append((f"d_{est}_L{L}", len(aL) == 1 and np.isfinite(aL[f"p_boot_{est}"].iloc[0])
                         and np.isfinite(aL[f"se_boot_{est}"].iloc[0])))
    if pooled and e.n_setups >= 2:
        need.append(("e", len(b) == 1 and np.isfinite(b.t_e.iloc[0])))
    reg += len(need)
    got += sum(1 for _, okk in need if okk)
    miss += [(e.population, e.window, e.unit_class, e.unit, nm) for nm, okk in need if not okk]
bp = pd.read_csv(os.path.join(RES, "b_pairs.csv"))
bi = pd.read_csv(os.path.join(RES, "b_icc.csv"))
bm = pd.read_csv(os.path.join(RES, "b_meff.csv"))
bd = pd.read_csv(os.path.join(RES, "b_dk.csv"))
cs = pd.read_csv(os.path.join(RES, "c_sel_summary.csv"))
cz = pd.read_csv(os.path.join(RES, "c_size_by_class.csv"))
p4 = pd.read_csv(os.path.join(RES, "c_pl4_arena_ALL.csv"))
sy = pd.read_csv(os.path.join(RES, "a_syn_tests.csv"))
rwf = pd.read_csv(os.path.join(RES, "c_romano_wolf_arena_ALL.csv"))
cov = [dict(block="Section 3 core", registered=4820, found=got, note=f"prereg-convention recount {reg}; missing {len(miss)}"),
       dict(block="Section 4 pairwise", registered=24,
            found=int(bp[bp.split == "all"].groupby(["population", "window", "basis", "definition"]).ngroups), note="tables (each with 8-9 splits)"),
       dict(block="Section 4 ICC", registered=144, found=int(bi.icc.notna().sum()), note=""),
       dict(block="Section 4 Meff", registered=36, found=int(bm[["meff_nyholt", "meff_liji", "meff_galwey"]].notna().sum().sum()), note=""),
       dict(block="Section 4 Driscoll-Kraay", registered=9, found=int((bd.basis == "raw").sum()),
            note=f"+{int((bd.basis == 'adj').sum())} on adjusted R = post hoc (B)"),
       dict(block="Section 5 null runs x 6 summaries", registered=66, found=int((cs.null != "N1_L3").sum()), note=""),
       dict(block="Section 5 L = 3 sensitivity", registered=6, found=int((cs.null == "N1_L3").sum()), note=""),
       dict(block="Section 5 Romano-Wolf column", registered=1, found=int(len(rwf) == 75), note="75 setups"),
       dict(block="Section 6 PL1 / PL2", registered=88,
            found=int(cz[cz.placebo.isin(["PL1", "PL2"]) & (cz.cls == "BOOK")].groupby(["population", "window", "placebo", "test"]).ngroups), note=""),
       dict(block="Section 6 PL3 (arena W-ALL)", registered=14,
            found=int(cz[(cz.placebo == "PL3") & (cz.cls == "BOOK") & (cz.window == "ALL")].test.nunique()),
            note="PL3 on W-PRE also run by C = post hoc"),
       dict(block="Section 6 PL4", registered=3, found=len(p4), note=""),
       dict(block="Section 6 SYN", registered=22, found=len(sy), note="run by A")]
CV = pd.DataFrame(cov)
CV.loc[len(CV)] = dict(block="TOTAL", registered=int(CV.registered.sum()), found=int(CV.found.sum()), note="")
CV.to_csv(os.path.join(RES, "i_coverage.csv"), index=False)
print("\n6 coverage of the registered configurations (counted from the result files)")
print(CV.to_string(index=False))
if miss:
    print("missing:", miss[:20])
print(f"\ndone {time.time() - t0:.0f}s")
