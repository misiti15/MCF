"""KQ-02 analyst C - collects the c_* result files into the tables quoted in ANALYST_C.md.
Educational only - not financial advice. Source: Live / Live, resampled sessions; R after LR8 costs.
Writes results/c_size_by_class.csv and results/c_ir_placebo.csv and prints the tables.
"""
import glob
import numpy as np
import pandas as pd
import c_common as cc

pd.set_option("display.width", 250)
print(cc.NOTE)
T = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f"{cc.RES}/c_pl[123]_*_tests.csv"))])
T["cls"] = T.unit_class
pooled = T[T.unit_class.isin(cc.POOLED)].assign(cls="POOLED4")
X = pd.concat([T, pooled])
g = X.groupby(["population", "window", "placebo", "test", "cls"], sort=False)
A = g.agg(units=("size", "size"), size_mean=("size", "mean"), size_min=("size", "min"), size_max=("size", "max"),
          too_high_mean=("size_too_high", "mean"), too_low_mean=("size_too_low", "mean"),
          worlds_scored_mean=("worlds_scored", "mean")).reset_index()
A["holds_3_8"] = ((A.size_mean >= 0.03) & (A.size_mean <= 0.08)).astype(int)
A.round(4).to_csv(f"{cc.RES}/c_size_by_class.csv", index=False)
order = ["a_196", "b_196", "c_20", "c_tD", "d_lot", "d_cell", "d_day", "e_2way", "f1_cr1", "f2_lot", "f2_day",
         "d3_lot", "d3_cell", "d3_day"]
corder = ["BOOK", "SIDE", "ORIGIN_SIDE", "FG", "FG_SIDE", "POOLED4", "SETUP"]
for (pop, win, pl), a in A.groupby(["population", "window", "placebo"], sort=False):
    print(f"\n=== {pop} W-{win} {pl}: size %, mean over units [min-max] (too high / too low) ===")
    a = a.copy()
    a["txt"] = [f"{100 * m:.1f} [{100 * lo:.1f}-{100 * hi:.1f}] ({100 * h:.1f}/{100 * l:.1f})" if u > 1 else
                f"{100 * m:.1f} ({100 * h:.1f}/{100 * l:.1f})"
                for m, lo, hi, h, l, u in zip(a.size_mean, a.size_min, a.size_max, a.too_high_mean, a.too_low_mean, a.units)]
    p = a.pivot(index="test", columns="cls", values="txt").reindex([o for o in order if o in set(a.test)])
    print(p[[c for c in corder if c in p.columns]].to_string())
    p = a.pivot(index="test", columns="cls", values="size_mean").reindex([o for o in order if o in set(a.test)])
    print("compact mean size %:")
    print((100 * p[[c for c in corder if c in p.columns]]).round(1).to_string())

H = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f"{cc.RES}/c_pl[123]_*_theta.csv"))])
cols = ["population", "window", "placebo", "unit_class", "unit", "worlds_scored", "sd_theta_lot", "sd_theta_cell",
        "sd_theta_day", "mean_se_a", "mean_se_b", "mean_se_c", "real_se_a", "real_se_b", "real_se_c", "real_se_cr1",
        "ir_a_vs_mean_naive", "ir_b_vs_mean_naive", "ir_c_vs_mean_naive", "ir_a_vs_real_naive", "ir_b_vs_real_naive",
        "ir_c_vs_real_naive", "inner_invalid_share_L1", "twoway_fallback_share"]
I = H[H.placebo.isin(["PL2", "PL3"])][cols]
I.round(5).to_csv(f"{cc.RES}/c_ir_placebo.csv", index=False)
print("\n=== third inflation estimate: sd of theta over PL2 (PL3 = blocks L=3) worlds / naive SE; book and sides ===")
print(I[I.unit_class.isin(["BOOK", "SIDE"])].drop(columns=["real_se_a", "real_se_b", "real_se_c", "mean_se_a",
      "mean_se_b", "mean_se_c", "inner_invalid_share_L1"]).round(4).to_string(index=False))
print("\n=== median [5%-95%] placebo IR by class, PL2 (vs mean naive SE) ===")
for (pop, win, pl), h in I[I.placebo == "PL2"].groupby(["population", "window", "placebo"], sort=False):
    for cls in ["FG_SIDE", "SETUP"]:
        x = h[h.unit_class == cls]
        if len(x):
            for k in ("a", "b", "c"):
                v = x[f"ir_{k}_vs_mean_naive"]
                print(f"{pop} {win} {cls:8s} IR_{k}: n {len(v)} median {v.median():.3f} p5 {v.quantile(.05):.3f} "
                      f"p95 {v.quantile(.95):.3f} share in 0.80-1.25 {((v >= .8) & (v <= 1.25)).mean():.2f}")
print("\nshare of PL2 worlds scored (>= 8 distinct active sessions), by class:")
print(H[H.placebo == "PL2"].assign(sh=lambda d: d.worlds_scored / 2000).groupby(["population", "window", "unit_class"]).sh
      .agg(["mean", "min"]).round(3).to_string())
print("\ninner (d) bootstrap invalid-draw share, mean by class (PL2):")
print(H[H.placebo == "PL2"].groupby(["population", "window", "unit_class"]).inner_invalid_share_L1.mean().round(4).unstack().to_string())
print("\ntwo-way fallback share (V_setup < V_cell or V <= 0), mean by class:")
print(H.groupby(["population", "window", "placebo", "unit_class"]).twoway_fallback_share.mean().round(3).unstack().to_string())

S = pd.read_csv(f"{cc.RES}/c_sel_summary.csv")
print("\n=== leaderboard null (5 seeds averaged; p range over seeds) ===")
print(S.round(3).to_string(index=False))
F = pd.read_csv(f"{cc.RES}/c_sel_inflation.csv")
print("\n=== selection inflation per seed ===")
print(F.round(3).to_string(index=False))
print(F.groupby(["population", "window", "joint", "indep"])[["sd_ratio_count_gt2", "sd_ratio_count_lt_m2",
      "max_t_p95_joint", "max_t_p95_indep", "min_t_p5_joint", "min_t_p5_indep"]].agg(["mean", "min", "max"]).round(3).T.to_string())
R = pd.read_csv(f"{cc.RES}/c_romano_wolf_arena_ALL.csv")
print("\n=== Romano-Wolf (arena W-ALL, 75 setups; no names) ===")
print("adj p < 0.05:", int((R.rw_adj_p_seed1 < 0.05).sum()), " < 0.10:", int((R.rw_adj_p_seed1 < 0.10).sum()),
      " min adj p (seed 1):", R.rw_adj_p_seed1.min(), " min over seeds range:", R.rw_adj_p_min5seeds.min(),
      R.rw_adj_p_max5seeds[R.rw_adj_p_seed1.idxmin()],
      " |t| > 2:", int((R.day_t.abs() > 2).sum()), " quartiles of adj p:", R.rw_adj_p_seed1.quantile([.25, .5, .75]).round(3).tolist())
print(pd.read_csv(f"{cc.RES}/c_pl4_arena_ALL.csv").round(4).to_string(index=False))
