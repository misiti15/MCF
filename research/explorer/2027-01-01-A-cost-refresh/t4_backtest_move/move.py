"""A22 cost refresh - track T4: how far 2-year backtest results would move.
Live = paper, run 1, costs in. Research only; nothing here is adopted. No 2-year trade file is read or re-run.
  frozen   = research/primshorts_1126/cells_live.json (LIVE-L, fitted on Live <= 11-25)
  candidate= build/prep.py fit() on all cleaned TEST trades (12-02..12-31), spec v1, UNVALIDATED (no out-of-sample score)
Main movement (AMENDMENTS A12) = realised TEST cost (A1 frozen clip) minus the frozen prediction = -E, per cell, with a
session-clustered bootstrap range (A3). Secondary = candidate minus frozen, per grid point and weighted by three mixes.
Outputs: movement_grid.csv, movement_cells.csv, movement_mix.csv, move.json, movement.png
Educational only - not financial advice."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + "/../build")
import prep as P  # noqa: E402
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PACK = sys.argv[1] if len(sys.argv) > 1 else P.PACK
frozen = json.load(open(P.CELLS))
B = json.load(open(HERE + "/../build/winsor_bounds.json")); LO, HI = B["lo"], B["hi"]
PRIM = json.load(open(HERE + "/../build/cells_primary.json"))["primary_cells"]
t = pd.read_parquet(PACK + "/scored.parquet")
t["y"] = t.real_R.clip(LO, HI)                       # A1 frozen bounds
t["cell"] = t.pb + "|" + t.kind
t["sd"] = np.where(t.side > 0, "long", "short")
F, T = t[t.window == "FIT"].copy(), t[t.window == "TEST"].copy()
KINDS = ["stop", "market", "target"]; WG = [25, 50, 75, 100, 150, 200, 300, 500]; WA12 = [35, 75, 150, 300]

# ---- candidate: all-TEST refit, spec v1 (fit() clips at its own window's 1 / 99 pct, as A11(b) says)
cand = P.fit(T)
json.dump(cand, open(HERE + "/cells_candidate_T4_UNVALIDATED.json", "w"), indent=1)


def ab(cells, pb, k): return cells.get(f"{pb}|{k}", cells[f"*|{k}"])[:2]
def pred(cells, d): return P.predict_R(cells, d.ref_price, d.risk_ps, d.kind)


for d in (F, T):
    d["cand_R"] = pred(cand, d); d["mv"] = d.cand_R - d.liveL_R

# ---- 1. grid: candidate - frozen at price bucket x width x kind
rows = []
for pb in P.PBL:
    for k in KINDS:
        af, bf = ab(frozen, pb, k); ac, bc = ab(cand, pb, k)
        g = T[(T.pb == pb) & (T.kind == k)]; gf = F[(F.pb == pb) & (F.kind == k)]
        for w in WG:
            near = int(((g.w_bps >= w / 1.25) & (g.w_bps < w * 1.25)).sum())
            rows.append(dict(price=pb, kind=k, width_bps=w, frozen_R=af / w + bf, candidate_R=ac / w + bc,
                             move_R=ac / w + bc - af / w - bf, n_TEST_cell=len(g), n_FIT_cell=len(gf),
                             n_TEST_near_width=near, primary=f"{pb}|{k}" in PRIM,
                             own_cell_in_candidate=f"{pb}|{k}" in cand,
                             TEST_width_p10=g.w_bps.quantile(.1), TEST_width_p50=g.w_bps.median(),
                             TEST_width_p90=g.w_bps.quantile(.9)))
grid = pd.DataFrame(rows)
grid["thin"] = grid.n_TEST_near_width < 30
grid.round(4).to_csv(HERE + "/movement_grid.csv", index=False)

# ---- 2. realised minus frozen prediction (-E), by cell, bootstrap A3
dates = np.array(sorted(T.date.unique())); rng = np.random.default_rng(20270101)
DRAWS = rng.integers(0, len(dates), size=(2000, len(dates)))


def stat(g, col="d"):
    """mean of col with session-clustered 5/95 range and t of the per-session mean."""
    s = g.groupby("date")[col].agg(["sum", "count"]).reindex(dates).fillna(0.0)
    S, N = s["sum"].to_numpy()[DRAWS].sum(1), s["count"].to_numpy()[DRAWS].sum(1)
    bs = S[N > 0] / N[N > 0]
    pm = g.groupby("date")[col].mean()
    tt = pm.mean() / (pm.std(ddof=1) / np.sqrt(len(pm))) if len(pm) > 2 else np.nan
    return g[col].mean(), np.percentile(bs, 5), np.percentile(bs, 95), tt, len(pm)


T["d"] = T.y - T.liveL_R          # realised - frozen = -E  (> 0 = backtests under-charged)
T["dc"] = T.y - T.cand_R          # realised - candidate (in sample, ~0 by construction)
crow = []


def add(label, g, typ):
    if len(g) == 0: return
    m, lo, hi, tt, ns = stat(g)
    gf = F[F.index.isin([])]
    crow.append(dict(type=typ, cell=label, n_TEST=len(g), sessions=ns, realised_R=g.y.mean(), frozen_pred_R=g.liveL_R.mean(),
                     move_real_R=m, lo90=lo, hi90=hi, t_session=tt, cand_pred_R=g.cand_R.mean(),
                     move_cand_R=g.mv.mean(), med_width_bps=g.w_bps.median(), primary=(label in PRIM) or typ != "price x kind"))


add("ALL", T, "pooled")
for s in ["long", "short"]: add(s, T[T.sd == s], "side")
for k in KINDS: add(k, T[T.kind == k], "kind")
for s in ["long", "short"]:
    for k in KINDS: add(f"{s}|{k}", T[(T.sd == s) & (T.kind == k)], "side x kind")
for grp in ["Testing", "Graveyard"]: add(grp, T[T.group == grp], "group")
for pb in P.PBL:
    for k in KINDS: add(f"{pb}|{k}", T[(T.pb == pb) & (T.kind == k)], "price x kind")
cells = pd.DataFrame(crow)
fitn = F.groupby("cell").size()
cells["n_FIT"] = cells.cell.map(fitn)
cells.round(4).to_csv(HERE + "/movement_cells.csv", index=False)

# ---- 3. mixes
pk = cells[cells.type == "price x kind"].set_index("cell")
mix = []


def mixrow(name, cand_mv, real_mv, note):
    mix.append(dict(mix=name, move_cand_R=cand_mv, move_real_R=real_mv, note=note))


def cellw(d):  # -E per cell weighted by d's cell shares
    sh = d.groupby("cell").size() / len(d)
    return float((pk.move_real_R.reindex(sh.index) * sh).sum())


for name, d in [("FIT-period Live mix", F), ("TEST-period Live mix", T)]:
    real = T.d.mean() if d is T else cellw(F)
    mixrow(name, d.mv.mean(), real, "cand: each trade's own price and width; real: cell -E x this mix's cell shares")
    for s in ["long", "short"]:
        ds = d[d.sd == s]
        real = T[T.sd == s].d.mean() if d is T else cellw(ds)
        mixrow(f"{name} | {s}", ds.mv.mean(), real, "")
    for k in KINDS:
        dk = d[d.kind == k]
        mixrow(f"{name} | {k}", dk.mv.mean(), T[T.kind == k].d.mean() if d is T else cellw(dk), "")
ev = grid[grid.width_bps.isin([0])]
a12 = np.mean([ab(cand, pb, k)[0] / w + ab(cand, pb, k)[1] - ab(frozen, pb, k)[0] / w - ab(frozen, pb, k)[1]
               for pb in P.PBL for k in KINDS for w in WA12])
mixrow("even grid (A12: 5 price x 35/75/150/300 bp x 3 kinds)", a12, float(pk.move_real_R.mean()),
       "real: plain mean of the 15 cell -E values")
for k in KINDS:
    v = np.mean([ab(cand, pb, k)[0] / w + ab(cand, pb, k)[1] - ab(frozen, pb, k)[0] / w - ab(frozen, pb, k)[1]
                 for pb in P.PBL for w in WA12])
    mixrow(f"even grid | {k}", v, float(pk[pk.index.str.endswith(k)].move_real_R.mean()), "")
mixrow("[added] even grid, 8 widths 25..500 bp", grid.move_R.mean(), np.nan, "reporting cut of the task grid, no verdict")
mixrow("[added] 8-width grid, points with >= 30 TEST trades nearby only", grid[~grid.thin].move_R.mean(), np.nan,
       f"{int((~grid.thin).sum())} of {len(grid)} grid points")
mixdf = pd.DataFrame(mix); mixdf.round(4).to_csv(HERE + "/movement_mix.csv", index=False)

# mix description: FIT vs TEST
desc = {}
for name, d in [("FIT", F), ("TEST", T)]:
    desc[name] = dict(n=len(d), short_share=float((d.sd == "short").mean()),
                      kind_share={k: float((d.kind == k).mean()) for k in KINDS},
                      med_width_bps=float(d.w_bps.median()), med_price=float(d.ref_price.median()),
                      kind_share_long={k: float((d[d.sd == "long"].kind == k).mean()) for k in KINDS},
                      kind_share_short={k: float((d[d.sd == "short"].kind == k).mean()) for k in KINDS},
                      frozen_pred_R=float(d.liveL_R.mean()), realised_R=float(d.y.mean()), cand_pred_R=float(d.cand_R.mean()))
out = dict(label="Live (paper, run 1), costs in; candidate cells are UNVALIDATED", winsor=[LO, HI],
           sessions_TEST=len(dates), mix=desc, candidate_cells=cand,
           in_sample_check_realised_minus_candidate_R=float(T.dc.mean()),
           grid_move_min=float(grid.move_R.min()), grid_move_max=float(grid.move_R.max()),
           grid_points_thin=int(grid.thin.sum()), grid_points=len(grid))
json.dump(out, open(HERE + "/move.json", "w"), indent=1)

# ---- 4. chart
C = {"stop": "#c0392b", "market": "#2c6fbb", "target": "#3a8f5c"}
fig, ax = plt.subplots(1, 2, figsize=(13.5, 5.6), gridspec_kw=dict(width_ratios=[1.45, 1]))
x = np.arange(len(P.PBL)); wd = 0.26
for i, k in enumerate(KINDS):
    r = pk.loc[[f"{pb}|{k}" for pb in P.PBL]]
    xs = x + (i - 1) * wd
    ax[0].bar(xs, r.move_real_R, wd * 0.92, color=C[k], label=f"{k} exit",
              alpha=1.0, edgecolor=["none" if p else "black" for p in r.primary], hatch=None)
    ax[0].errorbar(xs, r.move_real_R, yerr=[r.move_real_R - r.lo90, r.hi90 - r.move_real_R], fmt="none", ecolor="#333", lw=1, capsize=2)
    ax[0].scatter(xs, r.move_cand_R, marker="D", s=22, color="white", edgecolor="black", zorder=5,
                  label="candidate refit minus frozen (TEST mix)" if i == 0 else None)
    for xx, p, n in zip(xs, r.primary, r.n_TEST):
        if not p: ax[0].text(xx, ax[0].get_ylim()[0], "", ha="center")
for v, ls in [(0.03, ":"), (-0.03, ":")]: ax[0].axhline(v, color="#888", ls=ls, lw=1)
ax[0].axhline(0, color="black", lw=0.8)
ax[0].set_xticks(x); ax[0].set_xticklabels([f"${p}" for p in P.PBL]); ax[0].set_xlabel("price bucket")
ax[0].set_ylabel("R per trade  (above 0 = December Live cost more than LIVE-L charges)")
ax[0].set_title("December Live cost minus frozen LIVE-L charge, by price and exit kind\n"
                "bars: realised minus frozen, 90% session-bootstrap range (21 sessions, somewhat too narrow)", fontsize=10)
ax[0].legend(fontsize=8, loc="best")
m3 = mixdf[mixdf.mix.isin(["FIT-period Live mix", "TEST-period Live mix", "even grid (A12: 5 price x 35/75/150/300 bp x 3 kinds)"])]
lab = ["FIT-period\nLive mix", "TEST-period\nLive mix", "even grid"]
xx = np.arange(3)
ax[1].bar(xx - 0.2, m3.move_real_R, 0.38, color="#555", label="realised minus frozen")
ax[1].bar(xx + 0.2, m3.move_cand_R, 0.38, color="#bbb", edgecolor="black", label="candidate refit minus frozen")
for a_, v in zip(xx - 0.2, m3.move_real_R): ax[1].text(a_, v, f"{v:+.3f}", ha="center", va="bottom" if v >= 0 else "top", fontsize=9)
for a_, v in zip(xx + 0.2, m3.move_cand_R): ax[1].text(a_, v, f"{v:+.3f}", ha="center", va="bottom" if v >= 0 else "top", fontsize=9)
ax[1].axhline(0, color="black", lw=0.8); ax[1].set_xticks(xx); ax[1].set_xticklabels(lab)
ax[1].set_ylabel("R per trade added to a backtest"); ax[1].legend(fontsize=8)
ax[1].set_title("Same thing weighted three ways\n(how much a 2-year backtest avg R would drop)", fontsize=10)
fig.suptitle("A22 T4 - Live (paper, run 1) 12-02..12-31 vs LIVE-L fitted <= 11-25. Candidate cells UNVALIDATED. "
             "Educational only - not financial advice", fontsize=9)
fig.tight_layout(rect=[0, 0, 1, 0.96]); fig.savefig(HERE + "/movement.png", dpi=110)

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
print(cells.round(4).to_string()); print(mixdf.round(4).to_string())
print(grid.pivot_table(index=["price", "kind"], columns="width_bps", values="move_R").round(3).to_string())
print(grid.pivot_table(index=["price", "kind"], columns="width_bps", values="n_TEST_near_width").to_string())
print(json.dumps(desc, indent=1)); print({k: [round(v[0], 3), round(v[1], 4), v[2]] for k, v in cand.items()})
print("in-sample realised - candidate", T.dc.mean())

# ---- 5. who is exposed: published avg R after LIVE-L, copied by hand from the .md files (NOT re-run; count only, A12)
# (file under research/, label, avg R after LIVE-L, n or '', source as the file names it)
PUB = [
 ("primshorts_1126/REPORT.md", "L3-fromopen CHECK", -0.100, "", "2-year backtest (bench10, CHECK split)"),
 ("primshorts_1126/REPORT.md", "L3-fromopen T2", -0.126, "", "2-year backtest (bench10, T2 split)"),
 ("primshorts_1126/REPORT.md", "RW3 CHECK", -0.088, "", "2-year backtest (bench10, CHECK split)"),
 ("primshorts_1126/REPORT.md", "RW3 T2", -0.142, "", "2-year backtest (bench10, T2 split)"),
 ("primshorts_1126/REPORT.md", "RW5 CHECK", -0.092, "", "2-year backtest (bench10, CHECK split)"),
 ("primshorts_1126/REPORT.md", "RW5 T2", -0.177, "", "2-year backtest (bench10, T2 split)"),
 ("primshorts_1126/REPORT.md", "L3-rsi5hi CHECK", -0.128, "", "2-year backtest (bench10, CHECK split)"),
 ("primshorts_1126/REPORT.md", "L3-rsi5hi T2", -0.135, "", "2-year backtest (bench10, T2 split)"),
 ("primshorts_1126/REPORT.md", "RW6 CHECK", -0.119, "", "2-year backtest (bench10, CHECK split)"),
 ("primshorts_1126/REPORT.md", "RW6 T2", -0.080, "", "2-year backtest (bench10, T2 split)"),
 ("arenastars_1127/REPORT.md", "G05 Live record re-costed", 0.488, 223, "Live (paper) at LIVE-L"),
 ("arenastars_1127/REPORT.md", "G07 Live record re-costed", 0.417, 238, "Live (paper) at LIVE-L"),
 ("arenastars_1127/REPORT.md", "G37 Live record re-costed", 0.449, 139, "Live (paper) at LIVE-L"),
 ("consultant_p4_1204/RESULTS.md", "BearDiv T2", 0.050, "", "backtest (pyramid round 4 bench, T2)"),
 ("consultant_p4_1204/RESULTS.md", "BearDiv CHECK", 0.001, "", "backtest (pyramid round 4 bench, CHECK)"),
 ("daytype_1127/REPORT.md", "best config Bvwap30/70 11:30 noTC QQQ, OOS", -0.058, "", "backtest (OOS splits)"),
 ("gapnews_1127/REPORT.md", "N2 OCO bracket CHECK", -0.049, "", "backtest (CHECK)"),
 ("gapnews_1127/REPORT.md", "N2 OCO bracket T2", -0.055, "", "backtest (T2)"),
 ("generator/remine_1205/REPORT.md", "85 finalists, T3 (mined window) mean", 0.149, "", "backtest (T3, in-sample for the miner)"),
 ("generator/remine_1205/REPORT.md", "85 finalists, T2 mean", -0.114, "", "backtest (T2)"),
 ("generator/remine_1205/REPORT.md", "85 finalists, 2024-26 mean", -0.097, "", "2-year backtest"),
 ("pockets_1205/REPORT.md", "all Live trades re-costed", -0.229, 39288, "Live (paper) at LIVE-L"),
 ("pockets_1205/REPORT.md", "bench base T3", -0.093, "", "backtest (T3)"),
 ("pockets_1205/REPORT.md", "bench base T2", -0.129, "", "backtest (T2)"),
 ("pockets_1205/REPORT.md", "bench base 2024-26", -0.067, "", "2-year backtest"),
 ("rework_1205/REPORT.md", "AMC earnings fade", -0.021, 859, "backtest (2021-22 window)"),
 ("rework_1205/REPORT.md", "go-with-the-gap (EARNAH1)", -0.098, "", "backtest (2021-22 window)"),
 ("upday_1127/REPORT.md", "RSL core (R1)", -0.004, "", "backtest"),
 ("wildcard_1127/REPORT.md", "H1 T2", -0.145, "", "backtest (T2)"),
 ("wildcard_1127/REPORT.md", "H1 CHECK", -0.183, "", "backtest (CHECK)"),
 ("workbench/gy_review_1205/RESULTS.md", "MF1-945-flowsell-vwapup WB1 T3", -0.391, "", "backtest (T3)"),
 ("workbench/gy_review_1205/RESULTS.md", "MF1-945-flowsell-vwapup WB1 T2", -0.206, "", "backtest (T2)"),
 ("workbench/gy_review_1212/RESULTS.md", "GEN-261019-03 WB2 T3", -0.003, "", "backtest (T3)"),
 ("workbench/gy_review_1212/RESULTS.md", "GEN-261019-03 WB2 T2", -0.134, "", "backtest (T2)"),
 ("workbench/gy_review_1212/RESULTS.md", "GEN-261019-03 parent T3", -0.025, "", "backtest (T3)"),
 ("workbench/gy_review_1212/RESULTS.md", "GEN-261027-02 parent 2Y", 0.113, "", "2-year backtest"),
 ("workbench/gy_review_1212/RESULTS.md", "GEN-261027-02 parent T3", 0.084, "", "backtest (T3)"),
 ("workbench/gy_review_1212/RESULTS.md", "GEN-261027-02 parent T2", 0.086, "", "backtest (T2)"),
 ("pyramid_1124/round5_1205/REPORT.md", "58 WB-TOP30 setups, T2 mean", -0.133, "", "backtest (T2)"),
 ("pyramid_1124/round5_1205/REPORT.md", "58 WB-TOP30 setups, T3 mean", -0.091, "", "backtest (T3)"),
 ("pyramid_1124/round5_1205/REPORT.md", "best pooled GEN-261026-02", 0.017, "", "backtest (T2 + T3 pooled)"),
 ("pyramid_1124/round6_1205/REPORT.md", "X1b over-extension short T2", 0.011, "", "backtest (T2)"),
 ("pyramid_1124/round6_1205/REPORT.md", "T1 TOM-IX 2024-26", 0.085, "", "2-year backtest (FIT + CHECK)"),
 ("pyramid_1124/round6_1205/REPORT.md", "T2 TOM-MEGA 2024-26", 0.014, "", "2-year backtest (FIT + CHECK)"),
 ("steady_1201/round9/REPORT.md", "best of 6 frozen configs", -0.021, "", "backtest (CHECK / T2)"),
]
pool, pool_hi = float(T.d.mean()), float(cells.hi90[0])
LV = {"m_pooled_TEST": pool, "m_pooled_hi90": pool_hi, "m_FITmix_cand": float(F.mv.mean()), "m_evengrid_cand": float(a12),
      "m_all_stops": float(T[T.kind == "stop"].d.mean())}
e = pd.DataFrame(PUB, columns=["file", "label", "avg_R_after_LIVE_L", "n", "source_as_named"])
e["file"] = "research/" + e.file
for k, v in LV.items():
    e[f"pos_below_{k}"] = (e.avg_R_after_LIVE_L > 0) & (e.avg_R_after_LIVE_L < v)       # sign could flip under added cost
    e[f"abs_below_{k}"] = e.avg_R_after_LIVE_L.abs() < v
e["re_run"] = "no"
e.to_csv(HERE + "/exposed.csv", index=False)
summ = dict(figures=len(e), files=int(e.file.nunique()), folders=int(e.file.str.split("/").str[1].nunique()),
            positive=int((e.avg_R_after_LIVE_L > 0).sum()), negative=int((e.avg_R_after_LIVE_L < 0).sum()),
            levels={k: round(v, 4) for k, v in LV.items()},
            positive_below={k: int(e[f"pos_below_{k}"].sum()) for k in LV},
            abs_below={k: int(e[f"abs_below_{k}"].sum()) for k in LV})
out["exposed"] = summ; json.dump(out, open(HERE + "/move.json", "w"), indent=1)
print(json.dumps(summ, indent=1))
print(e[e.abs_below_m_all_stops][["file", "label", "avg_R_after_LIVE_L"]].to_string())

# ---- 6. [added] cuts of the stop cells (no verdict): is the stop movement one family, one half, entry or exit?
S = t[t.kind == "stop"].copy(); S["d"] = S.y - S.liveL_R
S["holdtr"] = S.strategy.str.contains("holdtr")
ad = []
for (w_, h), g in S.groupby(["window", "holdtr"]):
    ad.append(dict(cut="[added] stops by trailing-stop family", window=w_, group=f"holdtr={h}", n=len(g), realised_minus_frozen_R=g.d.mean()))
ST = S[S.window == "TEST"]
for lab, g in ST.groupby(np.where(ST.date <= "2026-12-16", "12-02..12-16", "12-17..12-31")):
    ad.append(dict(cut="[added] TEST stops by half", window="TEST", group=lab, n=len(g), realised_minus_frozen_R=g.d.mean()))
for w_, g in S.groupby("window"):
    ad.append(dict(cut="[added] stops: realised entry part / exit part (R, unclipped)", window=w_,
                   group=f"entry {g.ent_R.mean():+.4f} / exit {g.ext_R.mean():+.4f}", n=len(g), realised_minus_frozen_R=g.d.mean()))
pd.DataFrame(ad).round(4).to_csv(HERE + "/movement_added.csv", index=False); print(pd.DataFrame(ad).round(4).to_string())
