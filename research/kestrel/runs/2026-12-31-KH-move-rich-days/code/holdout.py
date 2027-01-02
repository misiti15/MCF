# Educational only — not financial advice
"""KH-08 HOLDOUT pass — run ONCE, after FROZEN.md is committed and pushed. Prints and writes every HOLDOUT number of
PREREG sections 7-8 in one pass (results/holdout.json). Recipe frozen in FROZEN.md: per target F = ridge alpha 100 on
the 34 inputs, shock week kept, monthly refit on past sessions only; N* = B4 (T1, T2), B2 (T3), B3 (T4)."""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load_kh08 import load, model_inputs
import kh08_score as S
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
assert os.path.exists(os.path.join(HERE, "..", "FROZEN.md")), "freeze first"
OUT = os.path.join(HERE, "..", "results", "holdout.json")
assert not os.path.exists(OUT), "the holdout was already scored; no second pass"
FROZEN = {"T1": ("B4", 100), "T2": ("B4", 100), "T3": ("B2", 100), "T4": ("B3", 100)}
d = load(holdout=True)
ho = (d.split == "HOLDOUT").to_numpy(); rows = np.where(ho)[0]
tier = d.tier.to_numpy(); fomc = d.fomc.to_numpy() == 1
R = {"n_holdout": int(ho.sum()), "tiers": {t: int((tier[ho] == t).sum()) for t in ("2y", "live")}, "targets": {}}
ec = pd.read_csv(os.path.join(HERE, "..", "..", "..", "..", "earnings_cal_1222", "earnings_calendar.csv"))
ec = ec[ec.timing != "INTRADAY"].groupby("reaction_date").symbol.nunique()
for T, (nstar, alpha) in FROZEN.items():
    k = S.K[T]; y = d[f"y{k}"].to_numpy(float); N = d[f"N{k}"].to_numpy(float)
    B = S.baselines(d, T); X = model_inputs(T)
    F = S.walk_forward(d, T, "ridge", X, alpha=alpha)
    assert not np.isnan(F[ho]).any() and not np.isnan(B[nstar][ho]).any()
    o = {"N_star": nstar, "F": f"ridge alpha {alpha}"}
    o["rows"] = {b: S.row_stats(B[b][ho], y[ho], N[ho]) for b in B}; o["rows"]["F"] = S.row_stats(F[ho], y[ho], N[ho])
    o["F_spearman"] = S.spear(F[ho], y[ho]); o["Nstar_spearman"] = float(spearmanr(B[nstar][ho], y[ho])[0])
    o["F_vs_Nstar"] = S.paired(y[ho] - B[nstar][ho], y[ho] - F[ho])
    o["by_tier"] = {}
    for t in ("2y", "live"):
        m = ho & (tier == t)
        dd = np.abs(y[m] - B[nstar][m]) - np.abs(y[m] - F[m])
        o["by_tier"][t] = dict(n=int(m.sum()), mean_d=float(dd.mean()), t_nw5=float(S.nw_t(dd)),
                               mae_ratio=float(np.abs(y[m] - F[m]).mean() / np.abs(y[m] - B[nstar][m]).mean()),
                               rho_F=float(spearmanr(F[m], y[m])[0]), rho_Nstar=float(spearmanr(B[nstar][m], y[m])[0]))
    m = ho & ~fomc
    o["wo_fomc"] = dict(n=int(m.sum()), mae_ratio=float(np.abs(y[m] - F[m]).mean() / np.abs(y[m] - B[nstar][m]).mean()),
                        rho_F=float(spearmanr(F[m], y[m])[0]))
    o["C4_F_vs_B5"] = S.paired(y[ho] - B["B5"][ho], y[ho] - F[ho])
    hf = S.tercile_hits(F, y, rows); hn = S.tercile_hits(B[nstar], y, rows)
    o["C1_tercile"] = dict(hit_F=float(hf.mean()), hit_Nstar=float(hn.mean()), paired_t_nw5=float(S.nw_t(hf - hn)))
    o["C2_top_fifth"] = dict(F=S.top_fifth(F, y, rows), Nstar=S.top_fifth(B[nstar], y, rows))
    Z = [d[c].to_numpy(float)[ho] for c in ("spy_or20", "spy_tr_prev", "spy_atr_pct")]
    o["C3_partial_rho"] = S.partial_spear(F[ho], y[ho], Z)
    o["Nstar_partial_rho"] = S.partial_spear(B[nstar][ho], y[ho], Z)
    o["calib_slope"] = float(np.polyfit(F[ho], y[ho], 1)[0])
    o["pois_dev_drop_vs_Nstar"] = o["rows"][nstar]["pois_dev"] - o["rows"]["F"]["pois_dev"]
    o["count_summary"] = dict(mean=float(N[ho].mean()), median=float(np.median(N[ho])), min=float(N[ho].min()),
                              max=float(N[ho].max()), y_sd=float(y[ho].std()))
    # share version (universe growth): Spearman of F with the share N / n_elig
    den = d["n_elig_common" if T == "T2" else "n_elig"].to_numpy(float)
    o["rho_F_vs_share"] = float(spearmanr(F[ho], (N / den)[ho])[0])
    if T == "T2":   # C6 earnings add-on, description (calendar covers 2026-04-29..12-22)
        e = d.session.map(ec).fillna(0).to_numpy(float)
        o["C6_earnings"] = dict(rho_err_vs_ln_reporters=float(spearmanr((y - F)[ho], np.log1p(e[ho]))[0]),
                                sessions_with_reporters=int((e[ho] > 0).sum()))
    g = o["F_vs_Nstar"]; rho = o["F_spearman"]["rho"]
    both = all(o["by_tier"][t]["mean_d"] > 0 for t in ("2y", "live"))
    p = (rho >= 0.40 and g["mae_ratio"] <= 0.90 and g["day_t_nw5"] >= 2.5 and g["mean_wo_best"] > 0
         and g["mean_wo_top2"] > 0 and (g["best_day_share"] is not None and g["best_day_share"] < 0.20) and both)
    pr = (not p) and g["mae_ratio"] < 1.0 and g["day_t_nw5"] >= 1.65 and g["mean_wo_top2"] > 0
    o["verdict"] = "PASS (pending forward re-score)" if p else ("PROMISING" if pr else "FAIL")
    R["targets"][T] = o
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(R, open(OUT, "w"), indent=1)
print(json.dumps(R, indent=1))
