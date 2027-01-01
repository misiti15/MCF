"""A22 parity gate (PREREG + AMENDMENTS A1 / A2). FIT window only (date <= 2026-11-25): refit with fit() and compare each
cell's (a, b, n) with the frozen research/primshorts_1126/cells_live.json; frozen-cell in-sample error per cell with the
A1 bounds; rebuilt odd-day validation vs the stored one. Touches no GAP / TEST cost number.
Writes parity.csv, parity.json, winsor_bounds.json, cells_primary.json (counts only, A4). Educational only - not financial advice."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prep as P
S = pd.read_parquet(P.PACK + "/scored.parquet")
frozen = json.load(open(P.CELLS)); stored = json.load(open(P.ROOT + "/research/primshorts_1126/calib_live.json"))
F = S[S.window == "FIT"].copy()
re = P.fit(F)
lo, hi = [float(v) for v in F.real_R.quantile([0.01, 0.99])]
F["y"] = F.real_R.clip(lo, hi); F["E"] = F.liveL_R - F.y
refit_pred = P.predict_R(re, F.ref_price, F.risk_ps, F.kind)
rows = []
for c in sorted(set(frozen) | set(re)):
    pb, kd = c.split("|")
    g = F[(F.kind == kd) & ((F.pb == pb) | (pb == "*"))]
    a0, b0, n0 = frozen.get(c, [np.nan] * 3); a1, b1, n1 = re.get(c, [np.nan] * 3)
    da, db = a1 - a0, b1 - b0
    oka = abs(da) <= max(0.02 * abs(a0), 0.002); okb = abs(db) <= max(0.02 * abs(b0), 0.002)
    wm = float(g.w_bps.median())
    rows.append(dict(cell=c, a_frozen=a0, a_refit=a1, a_diff=da, a_diff_pct=100 * da / a0, a_ok=oka,
                     b_frozen=b0, b_refit=b1, b_diff=db, b_diff_pct=100 * db / b0, b_ok=okb,
                     n_frozen=n0, n_refit=n1, n_diff=n1 - n0, cell_ok=bool(oka and okb),
                     med_w_bps_FIT=wm, pred_frozen_at_med_w=a0 / wm + b0, pred_refit_at_med_w=a1 / wm + b1,
                     pred_diff_at_med_w=(a1 / wm + b1) - (a0 / wm + b0),
                     mean_pred_diff_R=float((refit_pred - F.liveL_R)[g.index].mean()),
                     E_frozen_FIT_A1=float(g.E.mean()), E_ok_0p001=bool(abs(g.E.mean()) <= 0.001)))
D = pd.DataFrame(rows); D.round(6).to_csv(HERE + "/parity.csv", index=False)
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40)
print(D[["cell", "a_frozen", "a_refit", "a_diff_pct", "a_ok", "b_frozen", "b_refit", "b_diff", "b_diff_pct", "b_ok", "n_frozen", "n_refit",
         "pred_diff_at_med_w", "mean_pred_diff_R", "E_frozen_FIT_A1", "E_ok_0p001"]].round(4).to_string())
# odd-day validation, rebuilt exactly as the original __main__ (FIT dates only)
days = sorted(F.date.unique()); fitd = set(days[0::2])
Fe, V = F[F.date.isin(fitd)], F[~F.date.isin(fitd)].copy()
V["cal_R"] = P.predict_R(P.fit(Fe), V.ref_price, V.risk_ps, V.kind)
tv = P.tab(V)
Vf = V.copy(); Vf["cal_R"] = Vf.liveL_R; tf = P.tab(Vf)
Fa = F.copy(); Fa["cal_R"] = Fa.liveL_R; ta = P.tab(Fa)
out = dict(
    fit_window=[F.date.min(), F.date.max()], n_sessions=int(F.date.nunique()), n_used=int(len(F)), n_stored=32131,
    n_diff=int(len(F) - 32131), n_diff_pct=round(100 * (len(F) - 32131) / 32131, 3),
    n_by_kind_refit={k: re[f"*|{k}"][2] for k in ("market", "stop", "target")},
    n_by_kind_frozen={k: frozen[f"*|{k}"][2] for k in ("market", "stop", "target")},
    winsor_bounds_A1=dict(lo=lo, hi=hi, share_clipped_lo_FIT=float((F.real_R < lo).mean()), share_clipped_hi_FIT=float((F.real_R > hi).mean())),
    cells_total=int(len(D)), cells_ok=int(D.cell_ok.sum()), cells_fail=D[~D.cell_ok].cell.tolist(),
    a_fail=D[~D.a_ok].cell.tolist(), b_fail=D[~D.b_ok].cell.tolist(),
    max_abs_a_diff_pct=float(D.a_diff_pct.abs().max()), max_abs_b_diff=float(D.b_diff.abs().max()),
    max_abs_pred_diff_at_med_w=float(D.pred_diff_at_med_w.abs().max()),
    max_abs_mean_pred_diff_R=float(D.mean_pred_diff_R.abs().max()),
    pooled_mean_pred_diff_R=float((refit_pred - F.liveL_R).mean()),
    A2b_E_frozen_FIT_pooled=float(F.E.mean()), A2b_max_abs_cell_E=float(D.E_frozen_FIT_A1.abs().max()),
    A2b_cells_outside_0p001=D[~D.E_ok_0p001].cell.tolist(),
    odd_day_validation=dict(stored=stored["validation"]["ALL"], rebuilt_evenfit=tv.round(4).to_dict(),
                            frozen_cells_on_odd_days=tf.round(4).to_dict(), frozen_cells_all_FIT_tabclip=ta.round(4).to_dict()),
)
json.dump(out, open(HERE + "/parity.json", "w"), indent=1, default=float)
json.dump(dict(note="A1: pooled 1st / 99th percentile of real_R on the cleaned FIT set (Live, paper, run 1); apply unchanged everywhere",
               lo=lo, hi=hi, n_fit=int(len(F))), open(HERE + "/winsor_bounds.json", "w"), indent=1)
# A4: primary cell list by count only
T = S[S.window == "TEST"]
cnt = T.groupby(["pb", "kind"]).size()
cf = F.groupby(["pb", "kind"]).size(); cg = S[S.window == "GAP"].groupby(["pb", "kind"]).size()
cells = {f"{a}|{b}": dict(n_TEST=int(cnt.get((a, b), 0)), n_FIT=int(cf.get((a, b), 0)), n_GAP=int(cg.get((a, b), 0)))
         for a in P.PBL for b in ("stop", "market", "target")}
side = {("long" if s > 0 else "short"): dict(n_TEST=int((T.side == s).sum()), n_FIT=int((F.side == s).sum())) for s in (1, -1)}
json.dump(dict(note="A4: counts only, written before any E. primary = >= 200 cleaned TEST trades",
               primary_cells=[c for c, v in cells.items() if v["n_TEST"] >= 200],
               info_cells=[c for c, v in cells.items() if v["n_TEST"] < 200],
               primary_sides=[s for s, v in side.items() if v["n_TEST"] >= 200], counts=cells, side_counts=side),
          open(HERE + "/cells_primary.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items()}, indent=1, default=float))
print(json.dumps(cells), side)
# stored all-days n by pb / wb vs rebuilt
for col in ("pb", "wb"):
    st = {k: v["n"] for k, v in stored["all_days"][col].items()}
    print(col, {k: (int(st[k]), int((F[col] == k).sum())) for k in st})
print("per setup n stored vs rebuilt", {k: (int(v["n"]), int((F.strategy == k).sum())) for k, v in stored["per_setup"].items()})
print("odd-day n stored vs rebuilt", stored["validation"]["ALL"]["n"], len(V))
