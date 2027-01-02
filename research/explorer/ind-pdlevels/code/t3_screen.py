"""I16 / T3, 2-year screen part: does the traded stock's position against yesterday's high / low (and a round price) at the signal bar separate winners from losers inside a setup? PREREG.md "T3. In setups".
Readings at the decision row, from the frame's own columns (t3_screen_build_signals.py), all already turned to the trade's side where that applies:
  room   (primary 1) long -> dist_pdh_atr, short -> dist_pdl_atr: room to the prior-day level AHEAD of the trade in daily ATRs (+ = not reached, - = already beyond it)
  pos    (primary 2) side x (pd_pos - 0.5), pd_pos = (close - PDL) / (PDH - PDL) = dist_pdl / (dist_pdh + dist_pdl), capped at -5 / +6 (pdlib's cap): + = the half the trade points to
  round  (described) dist_round_atr, unsigned, capped at 5 (pdlib's rn_atr cap); the code's step rule ($5 at >= $100, $1 at >= $20, $0.50 below)
  zone   (described, a category, not a slope) beyond the level ahead / near half (the half next to the level ahead) / far half / beyond the level behind: mean R and setup-centred R per zone
Source: 2-year screen (screen costs, not LR8); the label says which universe the screen was built on. Never pooled with Live or Live Graveyard.
usage: t3_screen.py SCREEN_DIR RESULTS RULES_CSV       (SCREEN_DIR/ck/*.sig; RULES_CSV = results/t3_live_rules.csv if the Live analyst's file exists, else results/t3_screen_rules.csv; both written before any R)
Statistics are I11's Live functions, imported unchanged from ../../ind-market/code/t3_live.py (prep / row / diff, as I1 / I12 / I14): 3 slope readings x USES / NOT = 6 slopes + the zone table x 2 groups
= 8 planned configurations (the screen's share of PREREG's 24). R per within-setup sd, day-clustered, best-day share, without the best day / top 2 days, day-and-ticker t, thirds.
Checks of the 4 primary slopes (as I14's screen; planned, companion fits): one signal per bet (same stock, side, 5-min bar) and I1's control = same side and 5-min bar
(setup + date x bar x side fixed effects: what is left is the choice of stock, not the day or the time).
PREREG thin rule on the screen's own counts (known before R): USES under 500 signals or 15 sessions -> its primary rows are "too thin" and the screen's Holm family is the 2 NOT tests.
[added] (counted, described only): the two primary readings inside each USES subgroup of the rules file (2 per subgroup present).
Not counted (same fits cut up): splits by side and month, thirds, per-setup slopes, USES minus NOT.
The months are ones on which many setups were selected: averages are inflated or deflated, only the within-setup separation is meaningful. Report only: no gate, switch or filter.
Educational only - not financial advice."""
import glob, importlib.util, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.simplefilter("ignore"); sys.path.insert(0, str(Path(__file__).resolve().parent)); import t3_screen_env as SE  # noqa: E402
READ = ["room", "pos", "round"]; PRIM = READ[:2]; ZN = ["beyond_ahead", "near_half", "far_half", "beyond_behind"]
_p = Path(__file__).resolve().parents[2] / "ind-market" / "code" / "t3_live.py"; sys.path.insert(0, str(_p.parent)); _s = importlib.util.spec_from_file_location("i11_t3_live", _p); L = importlib.util.module_from_spec(_s); _s.loader.exec_module(L)      # I11's statistics, unchanged
X, RES, RULES = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]); SRC = SE.label(X)
t = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(X / "ck" / "*.sig")))], ignore_index=True); t["date"] = t.date.astype(str); assert not t.date.between("2024-11-01", "2025-02-28").any() and set(t.date.str[:7]) <= set(SE.MONTHS) and t.date.max() <= SE.LAST and t.date.min() >= "2026-01-01"
R = pd.read_csv(RULES); R["subgroup"] = R.subgroup.fillna(""); t = t.merge(R[["setup", "group", "subgroup"]].drop_duplicates("setup"), on="setup", how="left", validate="m:1"); t["month"] = t.date.str[:7]; t["side"] = t.side.astype(int); t["one"] = 1
t["sig"] = (pd.to_datetime(t.date) + pd.to_timedelta(t.tod // 100 * 60 + t.tod % 100, unit="m")).dt.tz_localize("UTC"); t["cell"] = t.date + "|" + t.tod.astype(str) + "|" + t.side.astype(str)
h, l = t.dist_pdh_atr.astype(float), t.dist_pdl_atr.astype(float); rng = (h + l).where((h + l) > 0)
t["room"] = np.where(t.side == 1, h, l); t["behind"] = np.where(t.side == 1, l, h); t["pd_pos"] = (l / rng).clip(-5, 6); t["pos"] = t.side * (t.pd_pos - 0.5); t["round"] = t.dist_round_atr.astype(float).clip(0, 5)
t["zone"] = np.where(~np.isfinite(t.room) | ~np.isfinite(t.behind) | rng.isna(), None, np.where(t.room < 0, ZN[0], np.where(t.behind < 0, ZN[3], np.where(t.pos >= 0, ZN[1], ZN[2]))))
prep = lambda g, x: L.prep(g, x, side="one")      # the readings are already side-turned
n = t[np.isfinite(t.r)].groupby("setup").size()
cov = dict(source=SRC, universe=SE.universe(X), rules_file=RULES.name, live_setups=R.setup.nunique(), setups_run=t.setup.nunique(), setups_20plus=int((n >= 20).sum()), signals=len(t), sessions=t.date.nunique(), symbols=t.symbol.nunique(), no_r=int(t.r.isna().sum()),
           signals_at_0950_row=int((t.tod == 950).sum()), **{f"no_{x}": int(t[x].isna().sum()) for x in READ + ["zone"]}, room_at_or_beyond_ahead=int((t.room < 0).sum()), beyond_behind=int((t.behind < 0).sum()), pd_pos_at_cap=int(t.pd_pos.isin([-5, 6]).sum()), round_at_cap=int((t["round"] >= 5).sum()),
           uses_setups=t[t.group == "USES"].setup.nunique(), not_setups=t[t.group == "NOT"].setup.nunique(), uses_signals=int((t.group == "USES").sum()), not_signals=int((t.group == "NOT").sum()), unknown_or_unclassified_signals=int((~t.group.isin(["USES", "NOT"])).sum()),
           **{f"{g}_{x}_setups20/signals/days": "{}/{}/{}".format(u_.setup.nunique(), len(u_), u_.date.nunique()) for x in PRIM for g in ("USES", "NOT") for u_ in [prep(t[t.group == g], x)]},
           **{f"subgroup_{g}_{s or 'blank'}_setups/signals": "{}/{}".format(v.setup.nunique(), len(v)) for (g, s), v in t.groupby(["group", "subgroup"])}, uses_sessions=int(t[t.group == "USES"].date.nunique()), symbol_side_bar_cells=t.groupby(["symbol", "date", "tod", "side"]).ngroups,
           long_signals=int((t.side == 1).sum()), short_signals=int((t.side == -1).sum()), date_bar_side_cells=t.groupby(["date", "tod", "side"]).ngroups, live_setups_not_in_screen=int(R.setup.nunique() - t.setup.nunique()))
pd.Series(cov).to_csv(RES / "t3_screen_coverage.csv", header=["value"]); print(pd.Series(cov).to_string(), flush=True)
GR = pd.DataFrame([L.meanR(t[t.group == g], source=SRC, group=g) for g in ("USES", "NOT")]); GR.to_csv(RES / "t3_screen_groups.csv", index=False)
Ug = t[t.group == "USES"]; THIN = bool(len(Ug) < 500 or Ug.date.nunique() < 15); print(f"USES, screen: {len(Ug)} signals, {Ug.date.nunique()} sessions -> {'TOO THIN: the screen family is the 2 NOT tests' if THIN else 'not thin: Holm over 4'}", flush=True)
M, SP, TH, PS, DF, SG, CT, ZR = [], [], [], [], [], [], [], []
for x in READ:
    U = {}
    for g in ("USES", "NOT"):
        k = dict(source=SRC, reading=x, group=g, primary=x in PRIM); u = prep(t[t.group == g], x); U[g] = u; M.append(L.row(u, **k, config="planned"))
        if x in PRIM:
            b = L.bets(u); CT.append(L.row(b, full=False, fe=(), **k, check="one signal per bet (stock, side, 5-min bar)", config="planned", signals=len(u), share_bets_with_2plus_signals=float((b.trades > 1).mean()) if len(b) else np.nan))
            CT.append(L.row(u, full=False, fe=("setup", "cell"), **k, check="same 5-min bar and side (setup + date x bar x side fixed effects)", config="planned", cells=u.cell.nunique(), share_in_shared_bars=float((u.groupby("cell").z.transform("size") > 1).mean()) if len(u) else np.nan))
        for d in ("side", "month"):
            for lv, y in u.groupby(d): SP.append(L.row(y, full=False, **k, split=d, level={1: "long", -1: "short"}.get(lv, lv)))
        for q, y in u.groupby("third"): TH.append(dict(**k, third=["low", "mid", "high"][q], n=len(y), days=y.date.nunique(), x_median=y.x.median(), avgR=y.r.mean(), win=(y.r > 0).mean()))
        if x in PRIM:
            for s, y in u.groupby("setup"): z = y.z - y.z.mean(); PS.append(dict(reading=x, group=g, setup=s, side=int(y.side.iloc[0]), n=len(y), days=y.date.nunique(), slope=float(z @ y.r / (z @ z)), x_mean=y.x.mean(), x_sd=y.x.std(), R_low=y[y.third == 0].r.mean(), R_high=y[y.third == 2].r.mean()))
    if x in PRIM:
        for s in sorted(Ug.subgroup.unique()): SG.append(L.row(prep(Ug[Ug.subgroup == s], x), source=SRC, reading=x, subgroup=f"USES: {s or 'blank'}", config="[added]"))
    if len(U["USES"]) >= 50 and len(U["NOT"]) >= 50: a, se, tt, G = L.diff(U["USES"], U["NOT"]); DF.append(dict(source=SRC, reading=x, uses_minus_not=a, se=se, t=tt, days=G))
    print(x, flush=True)
# zone table (described): mean R and setup-centred R per zone, day-clustered t of the setup-centred mean (setups with 20+ signals that have a zone)
for g in ("USES", "NOT"):
    u = t[(t.group == g) & t.zone.notna() & np.isfinite(t.r)].copy(); gs = u.groupby("setup"); u = u[gs.r.transform("size") >= 20].copy(); u["rc"] = u.r - u.groupby("setup").r.transform("mean")
    for zn in ZN:
        y = u[u.zone == zn]; o = dict(source=SRC, reading="zone", group=g, zone=zn, config="planned", n=len(y), share=len(y) / max(len(u), 1), days=y.date.nunique(), setups=y.setup.nunique())
        if len(y) >= 50 and y.date.nunique() >= 5:
            inf = np.where(u.zone == zn, u.rc, 0) / len(y); v, G = L.cv(inf, u.date.to_numpy()); dsum = y.groupby("date").rc.sum(); s = np.sign(y.rc.mean()) or 1; bd = (dsum * s).idxmax(); y2 = y[y.date != bd]
            o.update(avgR=y.r.mean(), win=(y.r > 0).mean(), R_vs_setup_mean=y.rc.mean(), se=np.sqrt(v), t=y.rc.mean() / np.sqrt(v), best_day=bd, R_vs_setup_mean_wo_best_day=y2.rc.mean())
        ZR.append(o)
M = pd.DataFrame(M)
M["too_thin"] = M.primary & (M.group == "USES") & THIN; i = M.index[M.primary & ~M.too_thin]; M["holm_family"] = np.where(M.index.isin(i), len(i), 0); M.loc[i, "p_holm"] = L.holm(M.loc[i, "p"].fillna(1).to_numpy()) if "p" in M else np.nan      # Holm over the screen's own primary slopes (never mixed with the Live family)
C0 = pd.DataFrame(CT); b1 = C0[C0.check.str.startswith("one signal per bet")].set_index(["reading", "group"]).get("t")
def word(r):      # the Live part's wording rule
    if not r.primary: return ""
    if r.too_thin: return "too thin (PREREG: USES under 500 signals or 15 sessions)"
    if r.too_few_to_test: return "too few to test"
    tb = b1.get((r.reading, r.group), np.nan) if b1 is not None else np.nan
    return "passes" if r.p_holm < .05 and abs(tb) >= 2 and np.sign(tb) == np.sign(r.slope) else "does not survive one-per-bet" if r.p_holm < .05 else "no separation shown"
M["wording"] = M.apply(word, axis=1)
for nm, z in (("main", M), ("controls", pd.DataFrame(CT)), ("splits", pd.DataFrame(SP)), ("thirds", pd.DataFrame(TH)), ("per_setup", pd.DataFrame(PS)), ("diffs", pd.DataFrame(DF)), ("subgroups", pd.DataFrame(SG)), ("zones", pd.DataFrame(ZR))): z.to_csv(RES / f"t3_screen_{nm}.csv", index=False)
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 50); pd.set_option("display.max_rows", 500); print(GR.round(4).to_string())
c = [a for a in ["reading", "group", "config", "n", "days", "setups", "too_few_to_test", "avgR", "slope", "lo", "hi", "t", "p", "p_holm", "wording", "t_day_and_ticker", "slope_best_day", "slope_best_day_share", "slope_wo_best", "slope_wo_top2", "mde80"] if a in M]; print(M[c].round(4).to_string())
c = [a for a in ["reading", "group", "R_low", "R_mid", "R_high", "high_minus_low", "hl_lo", "hl_hi", "hl_t", "hl_best_share", "hl_wo_best", "auc", "auc_lo", "auc_hi", "setups_pos", "setups_neg", "x_low", "x_high"] if a in M]; print(M[c].round(3).to_string())
C_ = pd.DataFrame(CT); c = [a for a in ["reading", "group", "check", "n", "days", "slope", "lo", "hi", "t", "p", "slope_wo_best", "slope_wo_top2", "cells", "share_in_shared_bars", "share_bets_with_2plus_signals"] if a in C_]; print(C_[c].round(4).to_string())
print(pd.DataFrame(ZR).round(4).to_string()); print(pd.DataFrame(DF).round(4).to_string()); S_ = pd.DataFrame(SP); c = [a for a in ["reading", "group", "split", "level", "n", "days", "slope", "lo", "hi", "t", "slope_wo_best"] if a in S_]; print(S_[S_.reading.isin(PRIM)][c].round(3).to_string())
G_ = pd.DataFrame(SG); c = [a for a in ["reading", "subgroup", "n", "days", "setups", "avgR", "slope", "lo", "hi", "t", "p", "slope_wo_best", "slope_wo_top2", "R_low", "R_high"] if a in G_]; print(G_[c].round(4).to_string() if len(G_) else "no subgroup rows")
print("CONFIGS planned", len(M) + 2, "(6 slopes + the zone table x 2 groups) | companion checks of the primaries", len(C_), "| [added] subgroup rows", len(G_))
