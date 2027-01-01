"""I14 / T3, 2-year screen part: does the traded stock's position against its own bands at the signal bar separate winners from losers inside a setup? PREREG.md "T3. In setups".
Signed readings: x = side x reading (higher = the entry is stretched in the trade's own direction): bb_z20, bb_z12_5m (primary), kc_z20, bb_z20d. Unsigned (as planned): bb_width20, bb_squeeze.
Source: 2-year screen (screen costs, not LR8); the label says which universe the screen was built on. Never pooled with Live or Live Graveyard.
usage: t3_screen.py SCREEN_DIR RESULTS        (SCREEN_DIR/ck/*.sig from t3_screen_build_signals.py; RESULTS/t3_live_rules.csv = the groups, the Live analyst's file written before any R was loaded)
Statistics are I11's Live functions, imported unchanged from ../../ind-market/code/t3_live.py (prep / row / diff: the same as I1's and I12's): 6 readings x USES / NOT = 12 slopes (planned, counted),
R per within-setup sd, day-clustered, with best-day share, without the best day / top 2 days, the day-and-ticker t, thirds.
Companions of the same 12 tests (planned in PREREG T3, listed apart, not in the 12): the within same side-and-5-min-bar control (setup + date x bar x side fixed effects) for every reading,
and one signal per bet (stock, side, bar) for the two primaries. Not counted (same fits cut up): splits by side and month, USES subgroups (Z12 / BB_PCTB12), VWAP_BAND inside NOT, per-setup slopes, USES minus NOT.
The months are ones on which many setups were selected: averages are inflated or deflated, only the within-setup separation is meaningful. Report only: no gate, switch or filter.
Educational only - not financial advice."""
import glob, importlib.util, inspect, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.simplefilter("ignore"); sys.path.insert(0, str(Path(__file__).resolve().parent)); import t3_screen_env as SE  # noqa: E402
READ = ["bb_z20", "bb_z12_5m", "bb_width20", "bb_squeeze", "kc_z20", "bb_z20d"]; PRIM = READ[:2]; UNSIGNED = ["bb_width20", "bb_squeeze"]      # = t3_screen_bb.READ / PRIM / UNSIGNED (PREREG T3)
_p = Path(__file__).resolve().parents[2] / "ind-market" / "code" / "t3_live.py"; _s = importlib.util.spec_from_file_location("i11_t3_live", _p); L = importlib.util.module_from_spec(_s); _s.loader.exec_module(L)      # I11's statistics, unchanged
X, RES = Path(sys.argv[1]), Path(sys.argv[2]); SRC = SE.label(X)
t = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(X / "ck" / "*.sig")))], ignore_index=True); t["date"] = t.date.astype(str); assert not t.date.between("2024-11-01", "2025-02-28").any() and set(t.date.str[:7]) <= set(SE.MONTHS) and t.date.max() <= SE.LAST
R = pd.read_csv(RES / "t3_live_rules.csv"); R["subgroup"] = R.subgroup.fillna(""); t = t.merge(R[["setup", "group", "subgroup"]].drop_duplicates("setup"), on="setup", how="left", validate="m:1"); t["month"] = t.date.str[:7]; t["side"] = t.side.astype(int); t["one"] = 1
t["sig"] = (pd.to_datetime(t.date) + pd.to_timedelta(t.tod // 100 * 60 + t.tod % 100, unit="m")).dt.tz_localize("UTC"); t["cell"] = t.date + "|" + t.tod.astype(str) + "|" + t.side.astype(str)      # clock label only; cell = same side and 5-min bar
sd = lambda x: "one" if x in UNSIGNED else "side"; prep = lambda g, x: L.prep(g, x, side=sd(x))
n = t[np.isfinite(t.r)].groupby("setup").size()
cov = dict(source=SRC, universe=SE.universe(X), live_setups=R.setup.nunique(), setups_run=t.setup.nunique(), setups_20plus=int((n >= 20).sum()), signals=len(t), sessions=t.date.nunique(), symbols=t.symbol.nunique(), no_r=int(t.r.isna().sum()),
           signals_at_0950_row=int((t.tod == 950).sum()), no_bb_row=int(t.no_bb_row.sum()), not_traded_yet=int(t.not_traded_yet.sum()), **{f"no_{x}": int(t[x].isna().sum()) for x in READ}, uses_setups=t[t.group == "USES"].setup.nunique(), not_setups=t[t.group == "NOT"].setup.nunique(),
           uses_signals=int((t.group == "USES").sum()), not_signals=int((t.group == "NOT").sum()), unknown_or_unclassified_signals=int((~t.group.isin(["USES", "NOT"])).sum()),
           **{f"{g}_{x}_setups20/signals/days": "{}/{}/{}".format(u_.setup.nunique(), len(u_), u_.date.nunique()) for x in PRIM for g in ("USES", "NOT") for u_ in [prep(t[t.group == g], x)]},
           **{f"subgroup_{s or 'blank'}_setups/signals": "{}/{}".format(v.setup.nunique(), len(v)) for s, v in t.groupby("subgroup")}, symbol_side_bar_cells=t.groupby(["symbol", "date", "tod", "side"]).ngroups, long_signals=int((t.side == 1).sum()), short_signals=int((t.side == -1).sum()),
           date_bar_side_cells=t.groupby(["date", "tod", "side"]).ngroups, live_setups_not_in_screen=int(R.setup.nunique() - t.setup.nunique()))
pd.Series(cov).to_csv(RES / "t3_screen_coverage.csv", header=["value"]); print(pd.Series(cov).to_string(), flush=True)
GR = pd.DataFrame([L.meanR(t[t.group == g], source=SRC, group=g) for g in ("USES", "NOT")]); GR.to_csv(RES / "t3_screen_groups.csv", index=False)
M, SP, TH, PS, DF, SG, CT = [], [], [], [], [], [], []
for x in READ:
    U = {}
    for g in ("USES", "NOT"):
        k = dict(source=SRC, reading=x, signed=x not in UNSIGNED, group=g, primary=x in PRIM); u = prep(t[t.group == g], x); U[g] = u; M.append(L.row(u, **k, config="planned"))
        CT.append(L.row(u, full=False, fe=("setup", "cell"), **k, check="within same side and 5-min bar (setup + date x bar x side fixed effects)", config="planned companion", cells=u.cell.nunique(), share_signals_in_cells_of_2plus=float((u.groupby("cell").z.transform("size") > 1).mean()) if len(u) else np.nan))
        if x in PRIM: b = L.bets(u); CT.append(L.row(b, full=False, fe=(), **k, check="one signal per bet (stock, side, 5-min bar)", config="planned companion", signals=len(u), share_cells_with_2plus=float((b.trades > 1).mean()) if len(b) else np.nan))
        for s_, v in u.groupby("subgroup"):
            if (g == "USES" or s_ != "NONE") and x in PRIM: SG.append(L.row(v, **k, subgroup=f"{s_} (inside {g})", config="described, not counted"))
        for d in ("side", "month"):
            for lv, y in u.groupby(d): SP.append(L.row(y, full=False, **k, split=d, level={1: "long", -1: "short"}.get(lv, lv)))
        for q, y in u.groupby("third"): TH.append(dict(**k, third=["low", "mid", "high"][q], n=len(y), days=y.date.nunique(), x_median=y.x.median(), avgR=y.r.mean(), win=(y.r > 0).mean()))
        if x in PRIM:
            for s, y in u.groupby("setup"): z = y.z - y.z.mean(); PS.append(dict(reading=x, group=g, setup=s, side=int(y.side.iloc[0]), n=len(y), days=y.date.nunique(), slope=float(z @ y.r / (z @ z)), x_mean=y.x.mean(), x_sd=y.x.std(), R_low=y[y.third == 0].r.mean(), R_high=y[y.third == 2].r.mean()))
    if len(U["USES"]) >= 50 and len(U["NOT"]) >= 50: a, se, tt, G = L.diff(U["USES"], U["NOT"]); DF.append(dict(source=SRC, reading=x, uses_minus_not=a, se=se, t=tt, days=G))
    print(x, flush=True)
M = pd.DataFrame(M)
if "p" in M: i = M.index[M.primary & M.p.notna()]; M.loc[i, "p_holm_primary"] = L.holm(M.loc[i, "p"].to_numpy()); M["holm_family"] = np.where(M.index.isin(i), len(i), np.nan)      # Holm over the screen's own primary slopes that could be tested (never mixed with the Live family)
for nm, z in (("main", M), ("controls", pd.DataFrame(CT)), ("splits", pd.DataFrame(SP)), ("thirds", pd.DataFrame(TH)), ("per_setup", pd.DataFrame(PS)), ("diffs", pd.DataFrame(DF)), ("subgroups", pd.DataFrame(SG))): z.to_csv(RES / f"t3_screen_{nm}.csv", index=False)
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 50); pd.set_option("display.max_rows", 500); print(GR.round(4).to_string())
c = [a for a in ["reading", "group", "config", "n", "days", "setups", "too_few_to_test", "avgR", "slope", "lo", "hi", "t", "p", "p_holm_primary", "t_day_and_ticker", "slope_best_day", "slope_best_day_share", "slope_wo_best", "slope_wo_top2", "mde80"] if a in M]; print(M[c].round(4).to_string())
c = [a for a in ["reading", "group", "R_low", "R_mid", "R_high", "high_minus_low", "hl_lo", "hl_hi", "hl_t", "hl_best_share", "hl_wo_best", "auc", "auc_lo", "auc_hi", "setups_pos", "setups_neg", "x_low", "x_high"] if a in M]; print(M[c].round(3).to_string())
C_ = pd.DataFrame(CT); c = [a for a in ["reading", "group", "check", "n", "days", "slope", "lo", "hi", "t", "p", "slope_wo_best", "slope_wo_top2", "cells", "share_signals_in_cells_of_2plus"] if a in C_]; print(C_[c].round(4).to_string())
print(pd.DataFrame(DF).round(4).to_string()); S_ = pd.DataFrame(SP); c = [a for a in ["reading", "group", "split", "level", "n", "days", "slope", "lo", "hi", "t", "slope_wo_best"] if a in S_]; print(S_[S_.reading.isin(PRIM)][c].round(3).to_string()); G_ = pd.DataFrame(SG); c = [a for a in ["reading", "subgroup", "n", "days", "setups", "avgR", "slope", "lo", "hi", "t", "p", "slope_wo_best", "slope_wo_top2", "R_low", "R_high"] if a in G_]; print(G_[c].round(4).to_string() if len(G_) else "no subgroup rows")
print("CONFIGS planned", len(M), "| companion fits", len(C_))
_q = Path(__file__).resolve().parent / "t3_live.py"
if _q.exists():      # the I14 Live part, if present: are its statistics functions the same text as the ones used here?
    src = _q.read_text(); print("I14 t3_live.py statistics functions identical to I11's:", {f: inspect.getsource(getattr(L, f)).strip() in src for f in ("prep", "dem", "cv", "ols", "row", "diff")})
