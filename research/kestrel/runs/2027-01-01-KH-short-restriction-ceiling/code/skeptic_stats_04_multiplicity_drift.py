"""KH-16 skeptic (statistics) 04 - multiple testing over ALL rows scored, DEV vs HOLDOUT drift, minimum detectable
effect, combined DEV + HOLDOUT readings, lane-A day structure, A15 as a classifier.
Educational only - not financial advice.  Bar study; tiers labelled per row; post hoc, descriptive, counted."""
import os, math, json
import numpy as np, pandas as pd
P = "/home/user/kh16-scratch/panel/"
RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(RUN, "skeptic_stats")
def Phi(z): return 0.5*math.erfc(-z/math.sqrt(2))
def tcdf_upper(t, df):
    """one-sided p of Student t (numeric integration; no scipy here)."""
    xs = np.linspace(t, t+60, 200001); c = math.gamma((df+1)/2)/(math.sqrt(df*math.pi)*math.gamma(df/2))
    return float(np.trapezoid(c*(1+xs*xs/df)**(-(df+1)/2), xs))
out = {}
# ---------- 1. how many statistic rows exist ----------
cnt = json.load(open(os.path.join(RUN, "holdout", "counts.json")))
dev_scorings = 128                                        # FROZEN.md section 1: A 56 + B 42 + C 30
ho_written = cnt["statistic_rows_written"]
sk = {f: len(pd.read_csv(os.path.join(OUT, f))) for f in ("01_rederive.csv", "02_lane_b_rows.csv", "03_lane_c.csv") if os.path.exists(os.path.join(OUT, f))}
out["rows"] = {"registered": 80, "gated_tests": 8, "dev_scorings": dev_scorings, "holdout_rows_written": ho_written, "skeptic_stats_rows_before_this_script": sk}
# ---------- 2. the gated cells under different family sizes ----------
g = []
V = json.load(open(os.path.join(RUN, "holdout", "verdicts.json")))
cells = [("A1", V["lane_A"]["A1"]["day_t"], 52, "1s"), ("A2", V["lane_A"]["A2"]["day_t"], 52, "1s"), ("A3", V["lane_A"]["A3"]["day_t"], 51, "1s"),
         ("B1", V["lane_B"]["day_t"], 110, "2s"), ("B2", V["lane_B"]["B2"]["day_t"], 137, "2s"), ("C1 vs null 5", V["lane_C"]["day_t"], 51, "1s"),
         ("C1 vs bar 10 (skeptic)", (V["lane_C"]["C1"]-10)/((V["lane_C"]["ci"][1]-V["lane_C"]["C1"])/1.96), 51, "1s"),
         ("C1 vs U-liq base rate 7.93 (skeptic)", (V["lane_C"]["C1"]-7.929)/((V["lane_C"]["ci"][1]-V["lane_C"]["C1"])/1.96), 51, "1s"),
         ("C1 restriction only, Live", 2.4247, 51, "1s"), ("C1 restriction only, 2y", 2.385, 86, "1s")]
for nm_, t, df, side in cells:
    p = tcdf_upper(abs(t) if side == "2s" else t, df) if (side == "2s" or t > 0) else 1-tcdf_upper(-t, df)
    p = min(1.0, 2*p) if side == "2s" else p
    g.append({"cell": nm_, "day_t": t, "df": df, "p_raw": p, "p_bonf_8": min(1, p*8), "p_bonf_80": min(1, p*80),
              "p_bonf_holdout_rows": min(1, p*ho_written), "p_bonf_all_scored": min(1, p*(dev_scorings+ho_written))})
pd.DataFrame(g).to_csv(os.path.join(OUT, "04_gated_multiplicity.csv"), index=False, float_format="%.5f")
# surprises: how many |t| >= 3.2 would chance give among the descriptive rows
out["surprise_line"] = {"two_sided_p_at_3p2_normal": 2*(1-Phi(3.2)), "expected_false_hits_in_holdout_rows": ho_written*2*(1-Phi(3.2))}
# ---------- 3. DEV vs HOLDOUT drift (Welch on per-session values; DEV = 2-year history bars) ----------
dr = []
def welch(name, m1, s1, n1, m2, s2, n2, note=""):
    se = math.sqrt(s1*s1/n1+s2*s2/n2)
    w1, w2 = n1/(s1*s1), n2/(s2*s2); mc = (m1*w1+m2*w2)/(w1+w2); sec = 1/math.sqrt(w1+w2)
    dr.append({"row": name, "dev_mean": m1, "dev_sessions": n1, "holdout_mean": m2, "holdout_sessions": n2, "diff": m2-m1, "welch_t": (m2-m1)/se,
               "combined_mean": mc, "combined_se": sec, "combined_t_vs0": mc/sec, "combined_ci_lo": mc-1.96*sec, "combined_ci_hi": mc+1.96*sec, "note": note})
da = pd.read_csv(os.path.join(RUN, "analyst_a", "dev_per_session_d950.csv"))
for t in ("2y", "live"):
    h = pd.read_csv(os.path.join(OUT, f"01_per_session_A_{t}.csv"))
    welch(f"A1 BLK: DEV 2y vs HOLDOUT {t}", da.BLK.mean(), da.BLK.std(), len(da), h.BLK.mean(), h.BLK.std(), len(h))
    welch(f"A2 RSIZE: DEV 2y vs HOLDOUT {t}", da.RSIZE.mean(), da.RSIZE.std(), len(da), h.RSIZE.mean(), h.RSIZE.std(), len(h))
h2, hl = pd.read_csv(os.path.join(OUT, "01_per_session_A_2y.csv")), pd.read_csv(os.path.join(OUT, "01_per_session_A_live.csv"))
welch("A1 BLK: HOLDOUT 2y vs HOLDOUT Live (tier seam)", h2.BLK.mean(), h2.BLK.std(), len(h2), hl.BLK.mean(), hl.BLK.std(), len(hl))
db = pd.read_csv(os.path.join(RUN, "analyst_b", "dev_rows.csv")).set_index("row"); hb = pd.read_csv(os.path.join(RUN, "holdout", "rows_lane_b.csv"))
hb = hb[hb.block == "HOLDOUT all"].set_index("row") if "HOLDOUT all" in set(hb.block) else hb.drop_duplicates("row").set_index("row")
for r in ("B1", "B2", "B7", "B8", "B10", "B13", "B14", "B17", "B24", "B25", "B26", "B27"):
    if r in db.index and r in hb.index:
        welch(f"{r}: DEV vs HOLDOUT all", db.loc[r, "mean"], db.loc[r, "sd_sessions"], int(db.loc[r, "sessions"]), hb.loc[r, "mean"], hb.loc[r, "sd_sessions"], int(hb.loc[r, "sessions"]))
b1 = pd.read_csv(os.path.join(OUT, "01_per_session_B1.csv")); ses = pd.read_csv(P+"sessions.csv").set_index("session")
b1["tier"] = b1.session.map(ses.tier); a, b = b1[b1.tier == "2y"].b1, b1[b1.tier == "live"].b1
welch("B1: HOLDOUT 2y vs HOLDOUT Live ('tiers disagree in sign')", a.mean(), a.std(), len(a), b.mean(), b.std(), len(b))
pd.DataFrame(dr).to_csv(os.path.join(OUT, "04_drift_dev_holdout.csv"), index=False, float_format="%.5f")
# ---------- 4. minimum detectable effect at the run's own gate ----------
md = []
def mde(name, sd, n, bar, null=0.0, est=None):
    se = sd/math.sqrt(n)
    md.append({"cell": name, "se": se, "mde_as_printed_2p49se": 2.49*se, "mde_80pct_at_gate_t2p5": (2.5+0.8416)*se, "bar_minus_null": bar-null,
               "power_at_bar_with_gate": Phi((bar-null)/se-2.5), "estimate": est})
R = pd.read_csv(os.path.join(OUT, "01_rederive.csv")).set_index("row")
mde("A1 Live (53)", R.loc["A1 BLK(D950) [live]", "sd"], 53, 10, 5, R.loc["A1 BLK(D950) [live]", "mean"])
mde("A2 Live (53)", R.loc["A2 RSIZE(D950) [live]", "sd"], 53, 15, 5, R.loc["A2 RSIZE(D950) [live]", "mean"])
mde("A3 Live (52)", R.loc["A3 carry-over [live]", "sd"], 52, 3, 0, R.loc["A3 carry-over [live]", "mean"])
mde("B1 all (111)", R.loc["B1 [all 141]", "sd"], 111, 0.05, 0, R.loc["B1 [all 141]", "mean"])
mde("B1 Live (42)", R.loc["B1 [live]", "sd"], 42, 0.05, 0, R.loc["B1 [live]", "mean"])
mde("B2 all (138)", R.loc["B2 day 2 [all 141]", "sd"], 138, 0.10, 0, R.loc["B2 day 2 [all 141]", "mean"])
mde("C1 Live (52)", R.loc["C1 dated flag [live]", "sd"], 52, 10, 5, R.loc["C1 dated flag [live]", "mean"])
pd.DataFrame(md).to_csv(os.path.join(OUT, "04_mde.csv"), index=False, float_format="%.5f")
# ---------- 5. lane A: what kind of day carries the blocked size ----------
la = hl.merge(ses.reset_index()[["session", "S950", "n_uliq_carry", "n_uliq_trip_today", "spy_ret_950"]], on="session")
ps = pd.read_csv(os.path.join(RUN, "holdout", "per_session_d950_live.csv")); la = la.merge(ps[["session", "S"]], on="session")
x = la.sort_values("session").BLK.to_numpy()
out["lane_A_live"] = {"sessions": len(la), "sessions_zero": int((la.BLK == 0).sum()), "sessions_ge_10": int((la.BLK >= 10).sum()),
                      "share_of_summed_BLK_in_top5_sessions": float(np.sort(x)[-5:].sum()/x.sum()),
                      "corr_BLK_with_list_size_S": float(np.corrcoef(la.BLK, la.S)[0, 1]), "corr_BLK_with_carried_names": float(np.corrcoef(la.BLK, la.n_uliq_carry)[0, 1]),
                      "corr_BLK_with_trips_today": float(np.corrcoef(la.BLK, la.n_uliq_trip_today)[0, 1]),
                      "lag1_autocorr_BLK": float(np.corrcoef(x[1:], x[:-1])[0, 1]),
                      "corr_BLK_today_with_trips_yesterday": float(np.corrcoef(x[1:], la.sort_values("session").n_uliq_trip_today.to_numpy()[:-1])[0, 1]),
                      "BLK_by_S950": {k: {"mean": float(v.BLK.mean()), "sessions": int(len(v))} for k, v in la.groupby("S950")},
                      "BLK_mean_top_third_sessions_by_list_size": float(la.sort_values("S").tail(len(la)//3).BLK.mean()),
                      "BLK_mean_bottom_third_sessions_by_list_size": float(la.sort_values("S").head(len(la)//3).BLK.mean())}
# ---------- 6. A15 as a classifier, not only a ratio (13 borrow-file sessions; prior-session short volume) ----------
sv = pd.read_parquet(P+"holdout_outcomes_a15_shortvol.parquet")
sv = sv[sv.good_session & sv.in_pack & sv.pc.notna() & (sv.short_volume > 0)].copy()
sv["ex"] = sv.short_exempt_volume/sv.short_volume; sv["pr"] = sv.proxy_restricted.fillna(False).astype(bool)
g = sv.groupby("session"); keep = g.pr.sum()[lambda s: s >= 5].index; sv = sv[sv.session.isin(keep)]
def E(d): return d.short_exempt_volume.sum()/d.short_volume.sum()
ratio = sv.groupby("session").apply(lambda d: E(d[d.pr])/E(d[~d.pr]))
big = sv[sv.short_volume >= 10000]
a15 = {"sessions": int(len(ratio)), "ratio_mean": float(ratio.mean()), "ratio_min": float(ratio.min()), "names_proxy_restricted": int(sv.pr.sum()), "names_other": int((~sv.pr).sum())}
for thr in (0.02, 0.05, 0.10):
    hi = big.ex >= thr
    a15[f"thr_{thr}"] = {"share_of_proxy_restricted_names_with_exempt_share_ge_thr": float(hi[big.pr].mean()),
                         "share_of_other_names_with_exempt_share_ge_thr": float(hi[~big.pr].mean()),
                         "names_ge_thr": int(hi.sum()), "of_which_proxy_restricted": float(big.pr[hi].mean()),
                         "other_names_ge_thr_count": int((hi & ~big.pr).sum())}
a15["in_uliq_only_thr_0.05"] = {"restricted_ge": float((big[big.in_uliq & big.pr].ex >= .05).mean()), "others_ge": float((big[big.in_uliq & ~big.pr].ex >= .05).mean()),
                                "n_restricted": int((big.in_uliq & big.pr).sum()), "others_ge_count": int(((big.ex >= .05) & big.in_uliq & ~big.pr).sum())}
out["A15_classifier"] = a15
json.dump(out, open(os.path.join(OUT, "04_summary.json"), "w"), indent=1)
pd.set_option("display.width", 300, "display.max_columns", 40, "display.max_colwidth", 80)
print(pd.DataFrame(g_ for g_ in json.load(open(os.path.join(OUT, "04_summary.json")))["rows"].items()))
print(pd.read_csv(os.path.join(OUT, "04_gated_multiplicity.csv")).round(5).to_string())
print(pd.DataFrame(dr).drop(columns=["note"]).round(4).to_string()); print(pd.DataFrame(md).round(4).to_string()); print(json.dumps({k: out[k] for k in ("surprise_line", "lane_A_live", "A15_classifier")}, indent=1))
