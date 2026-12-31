"""KQ-07 SKEPTIC 2 - real-record checks. Reads committed result files only; no detector is re-run on idx >= 40 and
no holdout statistic is re-scored with new choices. Everything here is POST HOC, in no bar.
Educational only - not financial advice.

Source: Live (paper run 1), R after LR8 costs. HOLDOUT fire dates 2026-12-07..12-23 are after ARENA (2026-12-02: 1R
halved, -2R per-setup stop, cost filter 0.15R); reference levels estimated before ARENA. R-DEV is in-sample.
  1. leave-one-out of the forward gap G (fire date / setup / family) for every row with >= 2 scored alarms
  2. the 12 forward p-values under Bonferroni, Holm and Benjamini-Hochberg
  3. "3 alarms against 8.4 by chance" for the 12 outside configurations: where 3 sits in the shuffled worlds
  4. empirical sd of one fire-date gap -> minimum detectable effect of bar (b)
  5. recount of configurations / runs / thresholds from the result files
"""
import json
from pathlib import Path
import numpy as np, pandas as pd

RES = Path(__file__).resolve().parent.parent / "results"
OUT = {}


def G_of(a):
    return float(a.groupby("fire_idx").gap.mean().mean()) if len(a) else float("nan")


def fam(s):
    return s.split("-")[0]


# 1 ------------------------------------------------------------------------------------------------ leave-one-out
rows = []
for blk in ("HOLDOUT", "RDEV"):
    for an in "ABC":
        f = RES / f"forward_{blk}_{an}.json"
        if not f.exists():
            continue
        d = json.loads(f.read_text())
        A = pd.DataFrame(d["alarms"])
        if A.empty:
            continue
        A = A[A.status == "scored"]
        for (cfg, st), a in A.groupby(["config", "series_type"]):
            if len(a) < 2:
                rows.append(dict(block=blk, config=cfg, series=st, alarms=len(a), dates=a.fire_idx.nunique(), G=G_of(a)))
                continue
            dm = a.groupby("fire_idx").gap.mean()
            lod = {int(k): G_of(a[a.fire_idx != k]) for k in dm.index}
            los = {k: G_of(a[a.setup != k]) for k in a.setup.unique()}
            lof = {k: G_of(a[a.setup.map(fam) != k]) for k in a.setup.map(fam).unique()}
            srt = dm.sort_values()                       # most negative date first = the date that carries a negative G
            rows.append(dict(block=blk, config=cfg, series=st, alarms=len(a), dates=len(dm), G=G_of(a),
                             day_t=float(dm.mean() / (dm.std(ddof=1) / np.sqrt(len(dm)))) if len(dm) > 1 else np.nan,
                             G_wo_most_negative_date=float(srt.iloc[1:].mean()),
                             G_wo_2_most_negative_dates=float(srt.iloc[2:].mean()) if len(srt) > 2 else np.nan,
                             lo_date_min=min(lod.values()), lo_date_max=max(lod.values()),
                             lo_setup_min=min(los.values()), lo_setup_max=max(los.values()),
                             lo_family_min=min(lof.values()), lo_family_max=max(lof.values()),
                             families=len(lof), sign_flips_date=int(sum(np.sign(v) != np.sign(G_of(a)) for v in lod.values())),
                             sign_flips_setup=int(sum(np.sign(v) != np.sign(G_of(a)) for v in los.values()))))
L = pd.DataFrame(rows)
L.to_csv(RES / "s2_leaveout.csv", index=False, float_format="%.4g")
print(L.to_string())

# 2 ---------------------------------------------------------------------------------------------- multiple testing
P = []
for an in "ABC":
    d = json.loads((RES / f"forward_HOLDOUT_{an}.json").read_text())
    for r in d["results"]:
        P.append(dict(config=r["config"], series=r["series_type"], alarms=r["alarms"], G=r["G"], p=r["placebo_p"]))
P = pd.DataFrame(P).sort_values("p").reset_index(drop=True)
m = len(P)
P["bonferroni"] = np.minimum(1, P.p * m)
P["holm"] = np.maximum.accumulate(np.minimum(1, P.p * (m - np.arange(m))))
P["bh"] = np.minimum.accumulate((P.p * m / (np.arange(m) + 1))[::-1])[::-1].clip(upper=1)
P.to_csv(RES / "s2_multitest.csv", index=False, float_format="%.4g")
print(P.to_string())

# 3 ------------------------------------------------------------------------------ outside alarm total vs shuffles
H = pd.read_csv(RES / "alarms_holdout.csv")
out_cfg = sorted(c for c in H.config.unique() if c.startswith("A-") or c.startswith("B-BOC") or c.startswith("B-SR"))
real = H[(H.band == "HOLDOUT") & (H.series_type == "X1") & (H["repeat"] == 0) & (H.pool == "arena") & H.config.isin(out_cfg) & (H.alpha == 0.1)]
tot = []
for an in "AB":
    q = pd.read_parquet(f"/tmp/kq07/alarms/perm_{an}.parquet")
    q = q[(q.block == "HOLDOUT") & (q.series_type == "X1") & (q.pool == "arena") & q.fire_idx.between(43, 55) & (q["repeat"] == 0) & q.config.isin(out_cfg)]
    tot.append(q.groupby("world").size().reindex(range(1, 1001), fill_value=0))
tot = tot[0] + tot[1]
OUT["outside_configs"] = len(out_cfg)
OUT["outside_real_alarms"] = int(len(real)); OUT["outside_real_setups"] = int(real.setup.nunique())
OUT["outside_placebo_mean"] = float(tot.mean()); OUT["outside_placebo_p05_p50_p95"] = [float(tot.quantile(x)) for x in (.05, .5, .95)]
OUT["outside_p_le_real"] = float((1 + (tot <= len(real)).sum()) / 1001)
OUT["outside_flat_expectation_12x267x0.0035"] = 12 * 267 * (1 - 0.9 ** (1 / 30))

# 4 ----------------------------------------------------------------------------------- sd of a gap, bar (b) MDE
g = []
for blk in ("HOLDOUT", "RDEV"):
    for an in "ABC":
        f = RES / f"forward_{blk}_{an}.json"
        if f.exists():
            A = pd.DataFrame(json.loads(f.read_text())["alarms"])
            if len(A):
                A = A[(A.status == "scored") & (A.series_type == "X1")].drop_duplicates(["setup", "fire_idx"])
                A["block"] = blk; g.append(A[["block", "setup", "fire_idx", "gap", "n_fwd"]])
g = pd.concat(g).drop_duplicates(["block", "setup", "fire_idx"])
sd = float(g.gap.std(ddof=1))
OUT["gap_n_distinct_alarms_X1"] = int(len(g)); OUT["gap_sd_empirical"] = sd
C = json.loads((RES / "forward_HOLDOUT_C.json").read_text())["results"][0]
OUT["roll10_placebo_G_mean_p05_p95"] = [C["placebo_G_mean"], C["placebo_G_p05"], C["placebo_G_p95"]]
for name, s in (("prereg_sd_0.29", 0.29), ("empirical_sd", sd)):
    OUT[f"mde_{name}"] = {f"A={a}": round(2.8 * s / np.sqrt(a), 3) for a in (1, 5, 8, 15, 30, 66)}
    OUT[f"alarms_needed_for_0.10R_{name}"] = float((2.8 * s / 0.10) ** 2)

# 5 ------------------------------------------------------------------------------------------------------ recount
T = pd.concat([pd.read_csv(RES / f"thresholds_{a}.csv").assign(analyst=a) for a in "ABC"])
B = pd.concat([pd.read_csv(RES / f"blockS_{a}.csv").assign(analyst=a) for a in "ABC"])
own = {"A": lambda c: c.startswith("A-"), "B": lambda c: c.startswith("B-BOC") or c.startswith("B-SR"),
       "C": lambda c: c.startswith("B-") and not (c.startswith("B-BOC") or c.startswith("B-SR"))}
To = T[[own[a](c) for a, c in zip(T.analyst, T.config)]]
OUT["configs_distinct_all_files"] = int(T.config.nunique())
OUT["configs_owned"] = int(To.config.nunique())
OUT["threshold_rows_owned (config x series x alpha)"] = int(len(To))
OUT["threshold_rows_all_incl_copies"] = int(len(T))
OUT["copies_of_other_analysts_configs"] = int(len(T) - len(To))
OUT["blockS_cells_all (config x series x alpha x plant x world set)"] = int(len(B))
OUT["blockS_distinct_plants"] = sorted(B.plant.unique().tolist())
OUT["blockS_world_sets"] = sorted(B.world_set.unique().tolist())
OUT["holdout_forward_statistics"] = int(m)
OUT["holdout_alarm_list_rows"] = int(len(H))
(RES / "s2_real.json").write_text(json.dumps(OUT, indent=1))
print(json.dumps(OUT, indent=1))
