"""KQ-07 skeptic 1, check 1: look-ahead and independent re-derivation of the real-record alarms.
Educational only - not financial advice.

Source: Live (paper run 1), R after LR8 costs, arena setup x active session, whole window 2026-10-06..12-30 (spans the
ARENA rulebook change of 2026-12-02; nothing here is "decay"). The HOLDOUT was already scored once; this script only
re-derives what was scored, with the frozen thresholds, and changes no choice.

  (1) future-perturbation test on the analysts' own detector code: every value after session t is replaced by junk;
      the statistic at t must not move (all 20 configurations, X1 and X2, every arena series of >= 16 sessions).
  (2) X2 rebuilt from the raw panel (same-date rows only) against a truncated-panel rebuild.
  (3) every onset re-derived with s1_engine.py (written from PREREG only) and compared with results/alarms_<X>.csv.
Run: PYTHONDONTWRITEBYTECODE=1 python3 code/s1_lookahead.py   -> results/s1_lookahead.json
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_engine as E  # noqa: E402
import a_core, b_core, c_core  # noqa: E402  (detector functions only; their loaders are not used)

P = E.panel(59)
thr = E.thresholds()
out = {}

# ---- (2) X2 uses same-date rows only: rebuild on the panel cut at idx 39 and at idx 47, compare the shared rows
for cut in (39, 47):
    Q = E.panel(cut)
    m = P[P.session_idx <= cut].reset_index(drop=True)
    out[f"x2_max_diff_cut{cut}"] = float(np.abs(Q.x2.values - m.x2.values).max())

# ---- (1) future perturbation on the analysts' code
rng = np.random.default_rng(1)
worst = {}
nser = 0
series = {}
for s, g in P.groupby("series", sort=True):
    g = g.sort_values("session_idx")
    if len(g) < 16:
        continue
    series[s] = g
    nser += 1
    T = len(g)
    for stp, col in (("X1", "mean_r"), ("X2", "x2")):
        x = g[col].to_numpy(float); n = g.n_lots.to_numpy(float)
        X = np.tile(x, (T, 1)); N = np.tile(n, (T, 1))
        for t in range(T):                       # row t: sessions after t (0-based) replaced by junk
            X[t, t + 1:] = rng.normal(5.0, 30.0, T - t - 1)
            N[t, t + 1:] = rng.integers(1, 500, T - t - 1)
        X0 = x[None, :]; N0 = n[None, :]
        full = {}; pert = {}
        full.update(a_core.run_stats(X0, N0, configs=a_core.OWN)); pert.update(a_core.run_stats(X, N, configs=a_core.OWN))
        full.update({k: v for k, v in b_core.all_stats(X0, configs=b_core.MY_CONFIGS).items()})
        pert.update({k: v for k, v in b_core.all_stats(X, configs=b_core.MY_CONFIGS).items()})
        full.update(c_core.baseline_stats(X0.copy(), N0.copy())); pert.update(c_core.baseline_stats(X.copy(), N.copy()))
        for c in full:
            a = full[c][0, 15:]; b = np.diagonal(pert[c])[15:]
            fin = np.isfinite(a) | np.isfinite(b)
            d = 0.0 if not fin.any() else float(np.nanmax(np.where(a[fin] == b[fin], 0.0, np.abs(a[fin] - b[fin]))))
            worst[c] = max(worst.get(c, 0.0), d)
out["future_perturbation_series"] = nser
out["future_perturbation_max_abs_change_by_config"] = worst
out["future_perturbation_max"] = max(worst.values())

# ---- (3) independent onsets vs the alarm files (arena, alpha 10%, X1 and X2, whole record)
mine = []
for s, g in series.items():
    idx = g.session_idx.to_numpy()
    for stp, col in (("X1", "mean_r"), ("X2", "x2")):
        st = E.stats20(g[col].to_numpy(float)[None, :], g.n_lots.to_numpy(float)[None, :])
        for c in E.ALL20:
            on = E.onsets(st[c], thr[(stp, c, 0.10)])[0]
            for j in np.nonzero(on)[0]:
                mine.append((c, s, int(idx[j]), stp, float(st[c][0, j])))
mine = pd.DataFrame(mine, columns=["config", "setup", "fire_idx", "series_type", "stat_s1"])
theirs = pd.concat([pd.read_csv(E.RES / f"alarms_{a}.csv").assign(analyst=a) for a in "ABC"])
theirs = theirs[(theirs.pool == "arena") & np.isclose(theirs.alpha, 0.10) & theirs.series_type.isin(["X1", "X2"])]
k = ["config", "setup", "fire_idx", "series_type"]
m = mine.merge(theirs[k + ["stat", "band", "repeat", "analyst"]], on=k, how="outer", indicator=True)
out["onsets_mine"] = len(mine); out["onsets_theirs"] = len(theirs)
out["onsets_only_mine"] = int((m._merge == "left_only").sum()); out["onsets_only_theirs"] = int((m._merge == "right_only").sum())
both = m[m._merge == "both"]
out["onsets_both"] = len(both)
out["stat_max_abs_diff_on_shared_onsets"] = float(np.nanmax(np.abs(both.stat_s1 - both.stat).where(np.isfinite(both.stat_s1), 0)))
m["band_s1"] = np.select([m.fire_idx <= 39, m.fire_idx <= 42, m.fire_idx <= 55], ["DEV", "ARENA", "HOLDOUT"], "TAIL")
out["mismatch_rows"] = m[m._merge != "both"][k + ["band_s1", "_merge", "stat_s1", "stat"]].astype(str).to_dict("records")
out["onsets_by_band_mine_X1"] = mine[mine.series_type == "X1"].assign(
    band=lambda d: np.select([d.fire_idx <= 39, d.fire_idx <= 42, d.fire_idx <= 55], ["DEV", "ARENA", "HOLDOUT"], "TAIL")).groupby("band").size().to_dict()
mine.to_csv(E.RES / "s1_onsets.csv", index=False, float_format="%.6g")
(E.RES / "s1_lookahead.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k_: v for k_, v in out.items() if k_ != "mismatch_rows"}, indent=1))
print("mismatches:", out["mismatch_rows"][:20])
