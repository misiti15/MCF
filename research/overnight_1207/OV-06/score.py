"""OV-06 step 3: label movers (L2 = Move Hunt anchored at 09:50, L1 = moves.csv catalogue) and rank 09:50 features by
top-decile lift, fit on the first 11 sessions, test on the last 11.
    python score.py PANEL.parquet PM.parquet -> results_raw.json (this folder). Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research/swarm_1207/harness"))
P = pd.read_parquet(sys.argv[1])
try:
    pm = pd.read_parquet(sys.argv[2]); P = P.merge(pm, on=["symbol", "day"], how="left"); HAS_PM = True
except Exception:  # noqa: BLE001
    P["pmv"] = np.nan; HAS_PM = False
SECT = json.load(open(ROOT / "research/rework/web_families/sector_map.json"))
ETFS = set(SECT.values()) | {"SPY", "QQQ", "IWM", "DIA", "SMH", "XBI", "KRE"}
# sector ETF 09:30-09:50 return
etf = P[P.symbol.isin(ETFS)].assign(r=lambda d: d.px / d.o - 1).set_index(["symbol", "day"]).r
P = P[~P.symbol.isin(ETFS)]
P = P[(P.adv20 >= 95e6) & (P.o >= 5) & P.atr.gt(0) & P.px.notna() & P.fh.notna() & (P.nb >= 15)].copy()
a = P.atr
P["f_absgap_pct"] = (P.o / P.pc - 1).abs() * 100
P["f_gap_atr"] = (P.o - P.pc).abs() / a
P["f_range20_atr"] = (P.eh - P.el) / a
P["f_absret20_atr"] = (P.px - P.o).abs() / a
P["f_rvol0950"] = P.ev / P.ev_avg20
P["f_absvwapdist_atr"] = (P.px - P.vwap).abs() / a
P["f_prevrange_atr"] = P.prng / a
P["f_atr_pct"] = a / P.pc * 100
P["f_pmvol_adv"] = P.pmv.fillna(0) / P.advsh20 if HAS_PM else np.nan
try:
    import swarmlib
    e = swarmlib.earnings(); rd = set(zip(e.symbol, e.react_date))
    prev = {d: p for p, d in zip(sorted(P.day.unique())[:-1], sorted(P.day.unique())[1:])}
    P["f_earn_1d"] = [float((s, d) in rd or (s, prev.get(d, "")) in rd) for s, d in zip(P.symbol, P.day)]
except Exception as ex:  # noqa: BLE001
    print("earnings n/a", ex); P["f_earn_1d"] = np.nan
P["f_abs_sector_ret20"] = [abs(etf.get((SECT.get(s), d), np.nan)) * 100 if SECT.get(s) else np.nan for s, d in zip(P.symbol, P.day)]
# labels
P["up90"] = (P.fh - P.px) / a; P["dn90"] = (P.px - P.fl) / a
P["L2_long"] = P.groupby("day").up90.rank(ascending=False, method="first") <= 25
P["L2_short"] = P.groupby("day").dn90.rank(ascending=False, method="first") <= 25
P["L2"] = P.L2_long | P.L2_short
m = pd.read_csv(ROOT / "research/bdi/moves/moves.csv"); m = m[(m.set == "all") & (m.date <= "2026-12-03")]
cat = set(zip(m.symbol, m.date)); P["L1"] = [(s, d) in cat for s, d in zip(P.symbol, P.day)]
P = P[P.day.isin(set(m.date))].copy()
cov = {"catalogue_rows": len(m), "catalogue_symbol_days": len(cat), "in_panel_universe": int(P.L1.sum())}
days = sorted(P.day.unique()); FIT, TEST = days[:len(days) // 2], days[len(days) // 2:]
FEATS = [c for c in P.columns if c.startswith("f_")]


def top(x, f, hi):
    v = x[f]
    if f == "f_earn_1d":
        return (v == 1) if hi else (v == 0)
    pr = x.groupby("day")[f].rank(pct=True, ascending=hi)
    return (pr >= 0.9) & v.notna()


def evalset(x, sel, lab):
    d = x.assign(sel=sel).groupby("day").apply(lambda g: pd.Series({"prec": g.loc[g.sel, lab].mean() if g.sel.any() else np.nan,
                                                                    "base": g[lab].mean(), "nsel": g.sel.sum()}), include_groups=False)
    prec = x.loc[sel, lab].mean(); base = x[lab].mean()
    dd = (d.prec - d.base).dropna()
    t = dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))) if len(dd) > 2 and dd.std() > 0 else None
    capture = x.loc[sel, lab].sum() / max(x[lab].sum(), 1)
    return {"n_sel": int(sel.sum()), "precision": round(float(prec), 4), "base": round(float(base), 4),
            "lift_x": round(float(prec / base), 2) if base else None, "day_t": None if t is None else round(float(t), 2),
            "share_of_movers_caught": round(float(capture), 3), "days": int(len(dd))}


out = {"coverage": cov, "has_premarket": HAS_PM, "fit_days": [FIT[0], FIT[-1]], "test_days": [TEST[0], TEST[-1]],
       "universe_rows": len(P), "names_per_day": round(len(P) / len(days), 1), "labels": {}, "configs": 0}
F, T = P[P.day.isin(FIT)], P[P.day.isin(TEST)]
for lab in ("L2", "L1"):
    res = {}
    for f in FEATS:
        if P[f].notna().mean() < 0.2:
            res[f] = {"skipped": "coverage < 20%", "coverage": round(float(P[f].notna().mean()), 3)}; continue
        fh, fl = evalset(F, top(F, f, True), lab), evalset(F, top(F, f, False), lab)
        hi = (fh["precision"] or 0) >= (fl["precision"] or 0)
        res[f] = {"orientation": "high" if hi else "low", "fit": fh if hi else fl, "test": evalset(T, top(T, f, hi), lab),
                  "coverage": round(float(P[f].notna().mean()), 3)}
        out["configs"] += 1
    ok = [f for f in res if "fit" in res[f] and f != "f_earn_1d"]
    best3 = sorted(ok, key=lambda f: -res[f]["fit"]["precision"])[:3]
    def comb(x):
        s = sum(x.groupby("day")[f].rank(pct=True, ascending=res[f]["orientation"] == "high").fillna(0.5) for f in best3)
        return x.assign(_c=s)
    Fc, Tc = comb(F), comb(T)
    res["combined_top3"] = {"features": best3, "fit": evalset(Fc, top(Fc, "_c", True), lab), "test": evalset(Tc, top(Tc, "_c", True), lab)}
    out["configs"] += 1
    out["labels"][lab] = res
# descriptive direction: among L2 movers, does the gap sign match the move side?
mv = P[P.L2_long ^ P.L2_short]
out["direction_descriptive"] = {"L2_single_side_movers": len(mv), "gap_sign_matches_side": round(float(((mv.o > mv.pc) == mv.L2_long).mean()), 3),
                                "ret20_sign_matches_side": round(float(((mv.px > mv.o) == mv.L2_long).mean()), 3)}
# move size payoff in the top decile of the best L2 test feature (descriptive, ATR, no costs)
json.dump(out, open(HERE / "results_raw.json", "w"), indent=1, default=str)
P[["symbol", "day", "L1", "L2", "up90", "dn90"] + FEATS].to_parquet(Path(sys.argv[1]).with_name("scored.parquet"))
print(out["configs"], cov, out["names_per_day"])
