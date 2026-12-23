"""MECHPLATEAU step 3/4: forward test (Live D+1..12-21) of (i) own live, (ii) own FASTSIG, (iii) mechanism posterior,
(iii-L), (iii-T), (iv) plateau, (v) combo; pass test with day-clustered bootstrap; funnel. Educational only - not
financial advice. Every kill / admission use is a rule-26 guardrail + testing-admission item: owner's yes first."""
import json
import math

import numpy as np
import pandas as pd
from scipy.stats import norm, spearmanr

import mech as M

H = M.HERE
KAPPAS = [0.25, 0.5, 1.0, 2.0]
PREDS = ["i", "i0", "ii", "iii", "iiiL", "iiiT", "iv", "v"]
SEL_END = "2026-12-03"


def auc(y, p):
    y = np.asarray(y, bool); p = np.asarray(p, float)
    pos, neg = p[y], p[~y]
    if not len(pos) or not len(neg):
        return np.nan
    r = pd.Series(np.r_[pos, neg]).rank().to_numpy()
    return (r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def probs(R, pred, kappa, base):
    m, s = R[f"{pred}_m"].to_numpy(float), R[f"{pred}_s"].to_numpy(float)
    p = norm.cdf(kappa * m / s)
    return np.where(np.isfinite(p), p, base)


def add_v(R):
    a_m, a_s = R.iii_m.to_numpy(float), R.iii_s.to_numpy(float)
    b_m, b_s = R.iv_m.to_numpy(float), R.iv_s.to_numpy(float)
    has = np.isfinite(b_m) & np.isfinite(b_s)
    wa, wb = 1 / a_s ** 2, np.where(has, 1 / np.where(has, b_s, 1) ** 2, 0)
    R["v_m"] = np.where(has, (a_m * wa + np.where(has, b_m, 0) * wb) / (wa + wb), a_m)
    R["v_s"] = np.where(has, np.sqrt(1 / (wa + wb)), a_s)
    return R


def metrics(R, pred, kappa, base, target="T1"):
    t = R[R[target].notna()]
    y = t[target].astype(bool).to_numpy()
    p = probs(t, pred, kappa, base)
    m = t[f"{pred}_m"].to_numpy(float)
    bad = ~y
    fp = ((p > 0.5) & bad).sum() / bad.sum() if bad.sum() else np.nan
    sp = spearmanr(np.where(np.isfinite(m), m, np.nanmedian(m) if np.isfinite(m).any() else 0), t.j_avg).statistic if len(t) > 2 else np.nan
    pred_loser = p <= 0.5
    prec = (bad & pred_loser).sum() / pred_loser.sum() if pred_loser.sum() else np.nan
    return dict(rows=int(len(t)), positives=int(y.sum()), auc=auc(y, p), brier=float(np.mean((p - y) ** 2)),
                spearman=float(sp), false_pass=float(fp), base_loser=float(bad.mean()),
                precision_loser=float(prec) if np.isfinite(prec) else None,
                lift_loser=(float(prec) - float(bad.mean())) if np.isfinite(prec) else None,
                coverage=float(np.isfinite(m).mean()))


def daily(L):
    return {s: g.groupby("date").r.agg(["count", "sum"]) for s, g in L.groupby("setup")}


def boot(R, DLY, dates, preds, B=1000, seed=20261223, base=0.1, kap=None, cluster="day"):
    """dAUC(pred) - AUC(i) on T1 under day-weight draws (targets and (i) recomputed) or setup-cluster draws."""
    rng = np.random.default_rng(seed)
    t = R[R.T1.notna()].reset_index(drop=True)
    di = {d: i for i, d in enumerate(dates)}
    # per row arrays of later and own day sums
    rows = []
    for r in t.itertuples():
        g = DLY[r.setup]
        lat = g[g.index > r.D]; own = g[g.index <= r.D]
        rows.append((np.array([di[d] for d in lat.index]), lat["count"].to_numpy(float), lat["sum"].to_numpy(float),
                     np.array([di[d] for d in own.index]), own["count"].to_numpy(float), own["sum"].to_numpy(float)))
    fixed = {p: probs(t, p, kap[p], base) for p in preds}
    out = {p: [] for p in preds if p != "i"}
    setups = t.setup.unique()
    for b in range(B):
        if cluster == "day":
            w = np.bincount(rng.integers(0, len(dates), len(dates)), minlength=len(dates)).astype(float)
            y, pi, keep = [], [], []
            for j, (li, lc, ls, oi, oc, os_) in enumerate(rows):
                ww = w[li]
                c, s_ = lc * ww, ls * ww
                G = (ww > 0).sum()
                if G < 3 or c.sum() < 5:
                    keep.append(False); y.append(False); pi.append(base); continue
                bi = np.argmax(np.where(ww > 0, ls, -np.inf))
                n_wo = c.sum() - lc[bi]; tot_wo = s_.sum() - ls[bi]
                y.append(bool(n_wo > 0 and tot_wo / n_wo > 0)); keep.append(True)
                if t.k.iloc[j] == 0 or not len(oi):
                    pi.append(base); continue
                wo = w[oi]
                n = (oc * wo).sum()
                if n <= 0:
                    pi.append(base); continue
                mu = (os_ * wo).sum() / n
                se = math.sqrt(((os_ * wo - oc * wo * mu) ** 2).sum()) / n if (wo > 0).sum() > 1 else 0.1
                pi.append(norm.cdf(kap["i"] * mu / max(se, M.SE_FLOOR)))
            keep = np.array(keep); y = np.array(y)[keep]; pi = np.array(pi)[keep]
            a_i = auc(y, pi)
            for p in out:
                out[p].append(auc(y, fixed[p][keep]) - a_i)
        else:
            ss = rng.choice(setups, len(setups))
            idx = np.concatenate([np.flatnonzero(t.setup.to_numpy() == s) for s in ss])
            y = t.T1.astype(bool).to_numpy()[idx]
            a_i = auc(y, fixed["i"][idx])
            for p in out:
                out[p].append(auc(y, fixed[p][idx]) - a_i)
    return {p: dict(mean=float(np.nanmean(v)), lo=float(np.nanpercentile(v, 2.5)), hi=float(np.nanpercentile(v, 97.5)),
                    n_draws=int(np.isfinite(v).sum())) for p, v in out.items()}


def main():
    R = pd.read_parquet(H / "rowsM.parquet")
    PL = pd.read_csv(H / "plateau.csv")
    R = R.merge(PL[["setup", "iv_m", "iv_s", "NB_MED", "NB_POS", "NB_SLOPE", "NB_CURV", "NB_RANK", "NB_ISO", "n_counted",
                    "centre_n", "centre_avg"]], on="setup", how="left")
    R.loc[R.n_counted.fillna(0) < 1, ["iv_m", "iv_s"]] = np.nan
    R = add_v(R)
    R["popP"] = R.setup.isin(PL.setup)
    R["sel"] = R.gen & (R.D <= SEL_END)
    J = R[R.judged & R.T1.notna()].copy()
    S = J[J.sel]
    base = float(S.T1.astype(bool).mean())
    kap = {}
    selrep = {}
    for p in PREDS:
        b = {k: metrics(S, p, k, base)["brier"] for k in KAPPAS}
        kap[p] = min(b, key=b.get); selrep[p] = b
    res = {"note": "Educational only - not financial advice. Forward test on LATER Live lots (D+1..12-21), LR8. "
                   "Kill / admission uses are rule-26 guardrail + testing-admission items: owner's yes first.",
           "selection": dict(rows=int(len(S)), base_T1=base, kappa=kap, brier_by_kappa=selrep)}
    SC = J[~J.sel]
    pops = {"POP-P scored (stacked k)": SC[SC.popP], "POP-M scored (stacked k)": SC,
            "POP-P all judged (secondary; kappa only from selection)": J[J.popP],
            "POP-M all judged (secondary)": J}
    for k in [0, 1, 3, 5]:
        pops[f"POP-M scored k={k}"] = SC[SC.k == k]
        pops[f"POP-P scored k={k}"] = SC[SC.popP & (SC.k == k)]
        pops[f"POP-P all k={k}"] = J[J.popP & (J.k == k)]
    tab = []
    for nm, X in pops.items():
        for p in PREDS:
            for tg in ["T1", "T2", "T3_keep"]:
                XX = X.copy()
                if tg == "T3_keep":
                    XX["T3_keep"] = XX.T3_keep.astype(object)
                mt = metrics(XX, p, kap[p], base, tg)
                tab.append(dict(population=nm, predictor=p, target=tg, **mt))
    T = pd.DataFrame(tab)
    T.to_csv(H / "forward_table.csv", index=False)
    res["table"] = "forward_table.csv"
    L = pd.read_parquet(M.FV / "baseline/_all_live.parquet", columns=["setup", "date", "r"])
    L["date"] = L.date.astype(str).str[:10]
    L = L[(L.date <= M.END) & L.r.notna()]
    DLY = daily(L)
    dates = sorted(set(L.date))
    PP = SC[SC.popP]
    res["pass_test"] = dict(population="POP-P scored, stacked k, T1", rows=int(len(PP)), positives=int(PP.T1.astype(bool).sum()),
                            auc_v=metrics(PP, "v", kap["v"], base)["auc"], auc_i=metrics(PP, "i", kap["i"], base)["auc"],
                            fp_v=metrics(PP, "v", kap["v"], base)["false_pass"], fp_i=metrics(PP, "i", kap["i"], base)["false_pass"],
                            day_boot=boot(PP, DLY, dates, PREDS, base=base, kap=kap),
                            setup_boot=boot(PP, DLY, dates, PREDS, base=base, kap=kap, cluster="setup"))
    pt = res["pass_test"]
    pt["PASS"] = bool(pt["day_boot"]["v"]["lo"] > 0 and pt["fp_v"] <= pt["fp_i"])
    MM = SC
    res["secondary_iii_vs_i_popM"] = dict(rows=int(len(MM)), positives=int(MM.T1.astype(bool).sum()),
                                          auc_iii=metrics(MM, "iii", kap["iii"], base)["auc"],
                                          auc_i=metrics(MM, "i", kap["i"], base)["auc"],
                                          day_boot=boot(MM, DLY, dates, ["i", "iii", "iiiL", "iiiT", "ii"], base=base, kap=kap))
    # funnel at k = 0
    fun = []
    for nm, X, preds in (("POP-P k=0 (all judged)", J[J.popP & (J.k == 0)], ["v", "iii", "iv", "ii"]),
                         ("POP-M k=0 (all judged)", J[J.k == 0], ["iii", "iiiL", "iiiT"])):
        y = X.T1.astype(bool)
        fun.append(dict(screen=nm, predictor="kill everything", thr=None, admitted_not=int(len(X)),
                        R_freed=float(-X.j_tot.sum()), slots_freed=int(X.j_slots.sum()), winners_missed=int(y.sum()),
                        precision=float((~y).mean())))
        for p in preds:
            for thr in (-0.05, -0.10, -0.15):
                m = X[f"{p}_m"]
                kill = X[m <= thr]
                yk = kill.T1.astype(bool)
                fun.append(dict(screen=nm, predictor=p, thr=thr, admitted_not=int(len(kill)),
                                R_freed=float(-kill.j_tot.sum()), slots_freed=int(kill.j_slots.sum()),
                                winners_missed=int(yk.sum()), precision=float((~yk).mean()) if len(kill) else None,
                                winners_list=[dict(setup=r.setup, later_avg=round(r.j_avg, 3), later_wo=round(r.j_wo, 3),
                                                   best_share=None if pd.isna(r.j_best_share) else round(r.j_best_share, 2),
                                                   day_t=None if pd.isna(r.j_tday) else round(r.j_tday, 2))
                                              for r in kill[yk].itertuples()]))
    res["funnel"] = fun
    pd.DataFrame([{k: v for k, v in f.items() if k != "winners_list"} for f in fun]).to_csv(H / "funnel.csv", index=False)
    # plateau descriptives vs later live (POP-P k=0)
    X = J[J.popP & (J.k == 0)]
    res["plateau_stats_vs_T1"] = {c: dict(auc=auc(X.T1.astype(bool), X[c].fillna(X[c].median())),
                                          spearman_vs_later_avg=float(spearmanr(X[c].fillna(X[c].median()), X.j_avg).statistic))
                                  for c in ["NB_MED", "NB_POS", "NB_SLOPE", "NB_CURV", "NB_RANK", "NB_ISO", "centre_avg"]
                                  if X[c].notna().sum() > 3}
    R.to_parquet(H / "rows_scored.parquet")
    json.dump(res, open(H / "results.json", "w"), indent=1, default=str)
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
    print(json.dumps({k: v for k, v in res.items() if k not in ("funnel",)}, indent=1, default=str)[:6000])
    print(T[T.target == "T1"].to_string())


if __name__ == "__main__":
    main()
