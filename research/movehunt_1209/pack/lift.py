"""Base rates + single-precursor lift (FIT only for selection; VALIDATE shown for the same bin, not used to pick).
Label: top25 mover of the session by side, h90 (best decision >= 09:50) in the liquid universe. Features at 09:50.
Bins = FIT deciles of each numeric feature; flags as is. Lift = mover rate in bin / FIT base rate. Educational only."""
import sys, numpy as np, pandas as pd
P = pd.read_csv(sys.argv[1] + "/precursors.csv.gz", low_memory=False)
L = P[P.liquid].copy()
print("liquid symbol-days", len(L), "sessions", L.date.nunique(), "per session ~", round(len(L) / L.date.nunique()))
for sp in ("FIT", "VALIDATE", "LIVE_OOS"):
    x = L[L.split == sp]
    print(sp, "sessions", x.date.nunique(), "rows", len(x),
          {f"{s}_{h}": round(x[f"top25_{s}_{h}"].mean(), 4) for s in ("long", "short") for h in ("h90", "rod")},
          "median move_atr top25 h90 long/short", round(x[x.top25_long_h90].long_h90_atr.median(), 2), round(x[x.top25_short_h90].short_h90_atr.median(), 2))
FEATS = ["gap", "fromOpen", "vwapDistPct", "rsi", "rsi5", "volumeRatio", "volumeSurge", "buyPressure", "heat", "atrPct", "pricePosition",
         "dist_hod_atr", "dist_lod_atr", "dist_pdh_atr", "dist_pdl_atr", "sma20_dist_pct", "sma50_dist_pct", "sma20_slope_pct", "momentum",
         "flow3", "spy_fo", "qqq_fo", "breadth", "sector_fo", "rel_sector_fo", "ret_1d", "ret_5d", "ret_20d", "prev_close_loc", "prev_rvol",
         "atr_pct_d", "or_range_atr", "or_pos", "prev_range_atr", "adv20"]
L["absgap"] = L.gap.abs(); L["abs_fromOpen"] = L.fromOpen.abs(); L["abs_ret_1d"] = L.ret_1d.abs()
FEATS += ["absgap", "abs_fromOpen", "abs_ret_1d"]
FLAGS = ["earn_event", "earn_win4", "letf_or_inverse"]
F, V = L[L.split == "FIT"], L[L.split == "VALIDATE"]
out = []
for side in ("long", "short"):
    lab = f"top25_{side}_h90"; bF, bV = F[lab].mean(), V[lab].mean()
    for c in FEATS:
        q = F[c].quantile(np.linspace(0, 1, 11)).to_numpy(); q[0], q[-1] = -np.inf, np.inf; q = np.unique(q)
        if len(q) < 3: continue
        bf = pd.cut(F[c], q, include_lowest=True); bv = pd.cut(V[c], q, include_lowest=True)
        gf = F.groupby(bf, observed=True)[lab].agg(["mean", "size"]); gv = V.groupby(bv, observed=True)[lab].agg(["mean", "size"])
        for b, r in gf.iterrows():
            out.append(dict(side=side, feature=c, bin=str(b), n_fit=int(r["size"]), prec_fit=r["mean"], lift_fit=r["mean"] / bF,
                            n_val=int(gv["size"].get(b, 0)), lift_val=gv["mean"].get(b, np.nan) / bV))
    for c in FLAGS:
        for v in (True,):
            mf = F[c] == v; mv = V[c] == v
            out.append(dict(side=side, feature=c, bin=str(v), n_fit=int(mf.sum()), prec_fit=F.loc[mf, lab].mean(), lift_fit=F.loc[mf, lab].mean() / bF,
                            n_val=int(mv.sum()), lift_val=V.loc[mv, lab].mean() / bV))
O = pd.DataFrame(out); O = O[O.n_fit >= 1000]
O.round(4).to_csv(sys.argv[1] + "/precursor_lift_fit.csv", index=False)
best = O.sort_values("lift_fit", ascending=False).groupby(["side", "feature"]).head(1)
for side in ("long", "short"):
    print(f"\nTOP 10 single precursors by FIT lift, side={side} (best decile per feature; n_fit>=1000)")
    print(best[best.side == side].head(10)[["feature", "bin", "n_fit", "prec_fit", "lift_fit", "n_val", "lift_val"]].round(3).to_string(index=False))
