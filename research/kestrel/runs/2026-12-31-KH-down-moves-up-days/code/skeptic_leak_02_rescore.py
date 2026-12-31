# Educational only — not financial advice
"""KH-06 leak skeptic, step 2: my own refit and re-score of A1 / A6 / C1 on the HOLDOUT, then the data attacks:
history-gap rows, sessions that follow an excluded pack (stale prior close), the first Live sessions after the
2026-10-06 tier seam, names with a 10-50% basis jump at the seam, class-unknown / dead names, survivorship.

Bar study: 2-year history bars (to 2026-10-05) + Live session bars (from 2026-10-06).  Trade rows: engine
"KH-04 bar-return event study with costs" (LR8-strict column of the build).  The holdout was already scored, so
every variant here is POST-HOC, counted, never a finalist.  Locked block not read (assert).  No Alpaca / MarcoFlow.
"""
import json, math, os
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression

S = "/home/user/kh06-scratch"
RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"{RUN}/skeptic_leak"
FC = json.load(open(f"{RUN}/build/build_counts.json"))["feature_cols"]
RSF, RDN = FC["RSF950"], FC["RDN950"]
SEAM21 = json.load(open(f"{OUT}/01_rawrebuild.json"))["2026-10-06"]["seam_names_gap_ge_10pct"]
NCFG = [0]


def day_t(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))) if len(x) > 2 and x.std(ddof=1) > 0 else 0.0


def nw_t(x, L=5):
    x = np.asarray(x, float); x = x[np.isfinite(x)]; n = len(x)
    e = x - x.mean(); v = (e @ e) / n
    for l in range(1, min(L, n - 1) + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def rob(v, n=None):
    v = pd.Series(v).dropna().sort_index(); s = v.sort_values(ascending=False); tot = v.sum()
    NCFG[0] += 1
    return dict(n=n, sessions=int(len(v)), avg=round(float(v.mean()), 3), wo_best=round(float(s.iloc[1:].mean()), 3),
                wo_top2=round(float(s.iloc[2:].mean()), 3), best_share=round(float(s.iloc[0] / tot), 3) if tot > 0 else None,
                day_t=round(day_t(v), 2), carry_t=round(nw_t(v.values), 2))


def fit(F, cols, y):
    m = LogisticRegression(C=1.0, max_iter=5000, tol=1e-8).fit(F[cols].to_numpy(float), F[y].to_numpy(int))
    return lambda X: m.decision_function(X[cols].to_numpy(float))


def top50(H, score, k=50):
    o = H.assign(_s=score).sort_values(["session", "_s", "symbol"], ascending=[True, False, True])
    return o.groupby("session").cumcount().reindex(H.index) < k


def recall(H, top, y):
    g = H.assign(_h=top & H[y]).groupby("session")
    return 100 * g._h.sum() / H.groupby("session")[y].sum()


def main():
    cols = sorted(set(["session", "symbol", "split", "tier", "gidx", "hist_gap", "prev_is_lag1", "class_known", "common", "kind",
                       "lev_inv", "etb", "in_last20_packs", "y_dn950", "y_up950", "y_dn950_pct", "shortable950", "ts_valid",
                       "ts_R_strict", "ts_gross_R", "ts_R_lr8", "ts_R_quote", "sec_mapped", "prev_close", "atr14", "adv20",
                       "a950_mv_d_atr", "a950_mv_d_pct", "ssr_f", "beta"] + RDN))
    D = pd.read_parquet(f"{S}/universe06_dev.parquet", columns=cols)
    H = pd.read_parquet(f"{S}/universe06_holdout.parquet", columns=cols).sort_values(["session", "symbol"]).reset_index(drop=True)
    for x in (D, H):
        assert x.session.min() >= "2025-03-03" and not ((x.session >= "2024-11-01") & (x.session <= "2025-02-28")).any()
    st = pd.read_csv(f"{RUN}/build/sessions.csv", dtype=str)
    packs = st.session.tolist(); good = dict(zip(st.session, st.good == "True"))
    after_excl = [packs[i + 1] for i in range(len(packs) - 1) if not good[packs[i]]]
    tier = H.groupby("session").tier.first()
    live_ses = sorted(tier.index[tier == "live"])
    res = {"fit_rows": int(len(D)), "fit_sessions": int(D.session.nunique()), "holdout_rows": int(len(H)),
           "sessions_after_excluded_pack_all": after_excl}
    f_dn, f_sf = fit(D, RDN, "y_dn950"), fit(D, RSF, "y_dn950")
    f_dnp, f_sfp = fit(D, RDN, "y_dn950_pct"), fit(D, RSF, "y_dn950_pct")
    H["s_dn"], H["s_sf"], H["s_dnp"], H["s_sfp"] = f_dn(H), f_sf(H), f_dnp(H), f_sfp(H)

    def a1(Hx, ya="y_dn950", a="s_dn", b="s_sf"):
        Hx = Hx.reset_index(drop=True)
        ra, rb = recall(Hx, top50(Hx, Hx[a]), ya), recall(Hx, top50(Hx, Hx[b]), ya)
        r = rob(ra - rb, int(len(Hx))); r["lhs"], r["rhs"] = round(float(ra.mean()), 2), round(float(rb.mean()), 2)
        d = ra - rb
        for t in ("2y", "live"):
            k = tier.reindex(d.index) == t
            r[t] = round(float(d[k].mean()), 2) if k.any() else None
        return r, d

    A = {}
    A["A1_reproduced"], d_a1 = a1(H)
    A["A6_reproduced_pct_label"], d_a6 = a1(H, "y_dn950_pct", "s_dnp", "s_sfp")
    A["A1_no_hist_gap_rows_scored"], _ = a1(H[~H.hist_gap])
    A["A1_no_sessions_after_excluded_pack"], _ = a1(H[~H.session.isin(after_excl)])
    A["A1_no_first_15_live_sessions"], _ = a1(H[~H.session.isin(live_ses[:15])])
    A["A1_no_seam21_names_first_15_live"], _ = a1(H[~(H.symbol.isin(SEAM21) & H.session.isin(live_ses[:15]))])
    A["A1_class_known_rows_only"], _ = a1(H[H.class_known])
    A["A1_names_in_last20_packs_only"], _ = a1(H[H.in_last20_packs])
    A["A1_all_three_data_filters"], _ = a1(H[~H.hist_gap & ~H.session.isin(after_excl) & ~H.session.isin(live_ses[:15])])
    A["A6_no_first_15_live_sessions"], _ = a1(H[~H.session.isin(live_ses[:15])], "y_dn950_pct", "s_dnp", "s_sfp")
    A["A6_no_lev_inv_rows"], _ = a1(H[~H.lev_inv], "y_dn950_pct", "s_dnp", "s_sfp")
    A["A6_class_known_rows_only"], _ = a1(H[H.class_known], "y_dn950_pct", "s_dnp", "s_sfp")
    A["A6_common_rows_only"], _ = a1(H[H.common], "y_dn950_pct", "s_dnp", "s_sfp")
    res["A"] = A
    # A6 by calendar month (is the Live-tier drop a tier break or a month-to-month swing?) + DEV-score months with the DEV-fit weights
    mm = d_a6.groupby(d_a6.index.str[:7]).agg(["mean", "size"]).round(2)
    res["A6_by_month_holdout"] = {k: [float(v["mean"]), int(v["size"])] for k, v in mm.iterrows()}
    Dp = pd.read_parquet(f"{S}/universe06_dev.parquet", columns=["session", "symbol", "dev_part"])
    D = D.merge(Dp, on=["session", "symbol"])
    Df, Ds = D[D.dev_part == "fit"], D[D.dev_part == "score"].sort_values(["session", "symbol"]).reset_index(drop=True)
    g1, g2 = fit(Df, RDN, "y_dn950_pct"), fit(Df, RSF, "y_dn950_pct")
    Ds["s_dnp"], Ds["s_sfp"] = g1(Ds), g2(Ds)
    dd = recall(Ds, top50(Ds, Ds.s_dnp), "y_dn950_pct") - recall(Ds, top50(Ds, Ds.s_sfp), "y_dn950_pct")
    NCFG[0] += 1
    res["A6_by_month_dev_score"] = {k: [round(float(v["mean"]), 2), int(v["size"])] for k, v in dd.groupby(dd.index.str[:7]).agg(["mean", "size"]).iterrows()}
    res["A6_dev_score_reproduced"] = round(float(dd.mean()), 2)
    # composition of the % list by tier (what is different about it?)
    comp = {}
    for t in ("2y", "live"):
        x = H[H.tier == t]
        comp[t] = {"rows": int(len(x)), "lev_inv_share_rows": round(float(x.lev_inv.mean()), 4),
                   "lev_inv_share_of_pct_list": round(float(x[x.y_dn950_pct].lev_inv.mean()), 4),
                   "class_unknown_share_rows": round(float((~x.class_known).mean()), 4),
                   "class_unknown_share_of_pct_list": round(float((~x[x.y_dn950_pct].class_known).mean()), 4),
                   "class_unknown_share_of_atr_list": round(float((~x[x.y_dn950].class_known).mean()), 4),
                   "common_share_of_atr_list": round(float(x[x.y_dn950].common.mean()), 4),
                   "median_atr_pct_of_pct_list": round(float((x[x.y_dn950_pct].atr14 / x[x.y_dn950_pct].prev_close).median()), 4),
                   "overlap_pct_list_and_atr_list": round(float((x.y_dn950_pct & x.y_dn950).sum() / x.y_dn950.sum()), 3)}
    res["list_composition_by_tier"] = comp
    # ---- survivorship / dead names ----
    sv = {}
    for blk, x in (("dev", D), ("holdout_2y", H[H.tier == "2y"]), ("holdout_live", H[H.tier == "live"])):
        sv[blk] = {"rows": int(len(x)), "rows_not_in_last20_packs": int((~x.in_last20_packs).sum()),
                   "share_rows": round(float((~x.in_last20_packs).mean()), 4),
                   "share_of_D25": round(float((~x[x.y_dn950].in_last20_packs).mean()), 4),
                   "share_of_U25": round(float((~x[x.y_up950].in_last20_packs).mean()), 4),
                   "class_unknown_share_rows": round(float((~x.class_known).mean()), 4),
                   "class_unknown_share_of_D25": round(float((~x[x.y_dn950].class_known).mean()), 4),
                   "class_unknown_share_of_U25": round(float((~x[x.y_up950].class_known).mean()), 4)}
    res["survivorship"] = sv
    # last pack in which each ever-listed pack symbol appears (builder's daily reduction = all pack symbols)
    last, first = {}, {}
    gs = st[st.good == "True"].session.tolist()
    for s in gs:
        for y in pd.read_parquet(f"{S}/daily/{s}.parquet", columns=["symbol"]).symbol:
            last[y] = s; first.setdefault(y, s)
    ls = pd.Series(last); fs = pd.Series(first)
    gone = ls[ls < gs[-20]]
    res["pack_symbols"] = {"ever": int(len(ls)), "last_seen_before_last20_packs": int(len(gone)),
                           "last_seen_by_quarter": gone.str[:7].map(lambda m: f"{m[:4]}Q{(int(m[5:7]) - 1) // 3 + 1}").value_counts().sort_index().to_dict(),
                           "last_seen_exactly_2026-10-05_(2y_tier_end)": int((ls == "2026-10-05").sum()),
                           "first_seen_exactly_2026-10-06_(live_tier_start)": int((fs == "2026-10-06").sum()),
                           "first_seen_by_quarter": fs[fs > gs[0]].str[:7].map(lambda m: f"{m[:4]}Q{(int(m[5:7]) - 1) // 3 + 1}").value_counts().sort_index().to_dict()}
    # ---- seam: names with a 10-50% jump are NOT held out by the break rule (>= 50%) ----
    x = H[H.symbol.isin(SEAM21) & H.session.isin(live_ses[:15])]
    res["seam21"] = {"names": SEAM21, "eligible_rows_first_15_live_sessions": int(len(x)), "eligible_names": sorted(x.symbol.unique().tolist()),
                     "rows_in_D25": int(x.y_dn950.sum()), "rows_in_U25": int(x.y_up950.sum())}
    x = H[H.session.isin(after_excl)]
    res["after_excluded"] = {"holdout_sessions": sorted(x.session.unique().tolist()), "rows": int(len(x))}
    # ---- C1 rebuilt: shortable names of the top 50 of RDN950 ----
    H["top"] = top50(H, H.s_dn)
    ev = H[H.top & H.shortable950 & H.ts_valid]

    def c1(e, col="ts_R_strict"):
        r = rob(e.groupby("session")[col].mean(), int(len(e)))
        for t in ("2y", "live"):
            r[t] = round(float(e[e.tier == t].groupby("session")[col].mean().mean()), 3)
        return r
    C = {"C1_reproduced_LR8_strict": c1(ev), "C1_gross": c1(ev, "ts_gross_R"), "C1_at_quote": c1(ev, "ts_R_quote"),
         "C1_no_hist_gap": c1(ev[~ev.hist_gap]), "C1_no_sessions_after_excluded_pack": c1(ev[~ev.session.isin(after_excl)]),
         "C1_no_first_15_live_sessions": c1(ev[~ev.session.isin(live_ses[:15])]),
         "C1_all_three_data_filters": c1(ev[~ev.hist_gap & ~ev.session.isin(after_excl) & ~ev.session.isin(live_ses[:15])])}
    # what the class snapshot removed from the top 50: names with no class row (dead / renamed by 2026-12) and their short R
    un = H[H.top & ~H.class_known & H.ts_valid]
    C["top50_class_unknown_rows_(not_tradable_in_C1)"] = {"rows": int(len(un)), "share_of_top50": round(float(len(un) / H.top.sum()), 4),
                                                          "in_D25_pct": round(100 * float(un.y_dn950.mean()), 2), "in_U25_pct": round(100 * float(un.y_up950.mean()), 2),
                                                          "short_LR8_strict": c1(un), "short_gross": c1(un, "ts_gross_R")}
    al = H[H.top & H.ts_valid & ~H.ssr_f]
    C["top50_every_name_short_ignoring_class_and_borrow"] = c1(al)
    res["C"] = C
    res["posthoc_configurations_scored_here"] = NCFG[0]
    json.dump(res, open(f"{OUT}/02_rescore.json", "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
