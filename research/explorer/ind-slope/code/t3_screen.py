"""I9 / T3, 2-year screen part: does the slope / trend reading at the signal bar, on the trade's own side, separate winners from losers inside a setup? PREREG.md "T3. In setups".
Source: 2-year screen (screen costs, not LR8), built on Hunch's 200 names: every number is labelled "2-year screen, 200 Hunch names". Never pooled with Live or Live Graveyard.
usage: t3_screen.py SCREEN_DIR RESULTS       SCREEN_DIR/ck/*.sig from t3_screen_build_signals.py; RESULTS/t3_live_rules.csv (or env RULES) = USES / NOT, written before any R was loaded
       DRY=1 t3_screen.py SCREEN_DIR RESULTS  dry folder only; R is shuffled within day again here; writes RESULTS/t3_screen_DRY_*.csv; every score printed is meaningless
Readings (x = side x reading, the frame's own columns = what the rules see): primary-form x1 = slope6_atr, x2 = emaDiff; described: emaDiff_chg3, sma20_slope_pct, fromOpen_atr, a950_datr.
Test = the Live part's: R on x, both centred within setup, setups with >= 20 signals, x in within-setup sd clipped at 5 -> slope in R per 1 sd, DAY-CLUSTERED standard error ("day t"),
p from t with (days - 1) df, day-and-ticker t, best day's share, without the best day / top 2 days, top minus bottom within-setup third, AUC, setups leaning each way; splits by side and month.
The statistics are ../../ind-rs/code/t3_live.py's functions (prep / row / bets; its selftest recovers a planted slope), loaded from that file; ielib has no regression slope.
Planned configurations: 6 readings x USES / NOT = 12. EXTRA=1 adds, marked [added] and counted: one signal per (stock, side, 5-min bar) and the same-bar same-side control for x1, x2 (8).
The screen has no Holm family (the 4 primary slopes are Live); "too few to test" is flagged on counts. The scored months are ones on which many setups were selected: averages are
inflated, only the within-setup separation is meaningful. Report only: no gate, no filter, no vote. Educational only - not financial advice."""
import glob, importlib.util, os, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.simplefilter("ignore"); HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import t3_screen_env as SE  # noqa: E402
_s = importlib.util.spec_from_file_location("i5_t3_live_stats", os.environ.get("T3_STATS", str(HERE.parents[1] / "ind-rs" / "code" / "t3_live.py"))); L = importlib.util.module_from_spec(_s); _s.loader.exec_module(L)
X, RES = SE.claim(sys.argv[1]), Path(sys.argv[2]); assert not (SE.DRY and HERE.parents[3] in RES.resolve().parents), "DRY=1 needs a scratch RESULTS dir outside the repo (give the rule list with env RULES)"; RES.mkdir(parents=True, exist_ok=True); SRC, READ, PRIM = SE.LABEL, SE.READ, SE.PRIM; PRE = "t3_screen_DRY_" if SE.DRY else "t3_screen_"
if SE.DRY: print(SE.BANNER)
t = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(X / "ck" / "*.sig")))], ignore_index=True); t["date"] = t.date.astype(str); assert bool(t.dry.all()) == SE.DRY and bool(t.dry.any()) == SE.DRY, "dry and real signal files are mixed"
assert not t.date.between("2024-11-01", "2025-02-28").any() and set(t.date.str[:7]) <= set(SE.MONTHS) and t.date.max() <= SE.LAST
if SE.DRY: rng = np.random.default_rng(0); t["r"] = t.groupby("date").r.transform(lambda s: rng.permutation(s.to_numpy()))
R, RF = SE.rules(RES); t = t.merge(R[["setup", "grp"] + [c for c in ("kind", "direction") if c in R]], on="setup", how="left"); t["group"] = t.grp.fillna("left out"); t["month"] = t.date.str[:7]
t["side"] = t.side.astype(int); t["bar"] = t.date + "_" + t.side.astype(str) + "_" + t.tod.astype(str); t["sig"] = (pd.to_datetime(t.date) + pd.to_timedelta(t.tod // 100 * 60 + t.tod % 100, unit="m")).dt.tz_localize("UTC")      # clock label only (5-min bet key)
n = t[np.isfinite(t.r)].groupby("setup").size(); bk = t.groupby(["symbol", "side", "bar"]).r.transform("size")
cov = dict(source=SRC, rules_file=str(RF), live_setups_in_rules=R.setup.nunique(), setups_with_signals=t.setup.nunique(), setups_20plus=int((n >= 20).sum()), live_setups_not_in_screen=int(R.setup.nunique() - t.setup.nunique()), signals=len(t), sessions=t.date.nunique(),
           first=t.date.min(), last=t.date.max(), symbols=t.symbol.nunique(), symbol_days=t.groupby(["symbol", "date"]).ngroups, no_r=int(t.r.isna().sum()), share_signals_sharing_a_bet=float((bk > 1).mean()), signals_at_0950_row=int((t.tod == 950).sum()),
           signals_before_1015_row=int((t.tod < 1015).sum()), **{f"no_{x}": int(t[x].isna().sum()) for x in READ}, uses_setups=t[t.group == "USES"].setup.nunique(), not_setups=t[t.group == "NOT"].setup.nunique(), left_out_setups=t[t.group == "left out"].setup.nunique(),
           uses_signals=int((t.group == "USES").sum()), not_signals=int((t.group == "NOT").sum()), left_out_signals=int((t.group == "left out").sum()))
for x in PRIM:
    for g in ("USES", "NOT"): u = L.prep(t[t.group == g], x); cov[f"{g}_{x}_setups20/signals/days"] = f"{u.setup.nunique()}/{len(u)}/{u.date.nunique()}"
pd.Series(cov).to_csv(RES / f"{PRE}coverage.csv", header=["value"]); print(pd.Series(cov).to_string(), flush=True)
M, SP, TH, PS = [], [], [], []
for x in READ:
    for g in ("USES", "NOT"):
        k = dict(source=SRC, reading=x, group=g); u = L.prep(t[t.group == g], x); M.append(L.row(u, **k, config="planned"))
        for d in ("side", "month"):
            for lv, y in u.groupby(d): SP.append(L.row(y, full=False, **k, split=d, level={1: "long", -1: "short"}.get(lv, lv)))
        for q, y in u.groupby("third"): TH.append(dict(**k, third=["low", "mid", "high"][q], n=len(y), days=y.date.nunique(), x_median=y.x.median(), avgR=y.r.mean(), win=(y.r > 0).mean()))
        if x in PRIM:
            for s, y in u.groupby("setup"): z = y.z - y.z.mean(); PS.append(dict(source=SRC, reading=x, group=g, setup=s, side=int(y.side.iloc[0]), n=len(y), days=y.date.nunique(), slope=float(z @ y.r / (z @ z)), R_low=y[y.third == 0].r.mean(), R_high=y[y.third == 2].r.mean()))
            if os.environ.get("EXTRA") == "1":
                M.append(L.row(L.bets(u), full=False, fe=(), **k, config="[added] one signal per stock, side, 5-min bar")); M.append(L.row(u, full=False, fe=("setup", "bar"), **k, config="[added] same 5-min bar and side"))
    print(x, flush=True)
M = pd.DataFrame(M).drop(columns=["slope_wo_1125", "mde80_holm4"], errors="ignore")
for nm, z in (("main", M), ("splits", pd.DataFrame(SP)), ("thirds", pd.DataFrame(TH)), ("per_setup", pd.DataFrame(PS))): z.to_csv(RES / f"{PRE}{nm}.csv", index=False)
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 50); pd.set_option("display.max_rows", 500); print("\nSOURCE:", SRC, "(screen costs, not LR8; day-clustered t; slope = R per 1 within-setup sd of side x reading)")
c = [a for a in ["reading", "group", "config", "n", "days", "setups", "too_few_to_test", "avgR", "slope", "lo", "hi", "t", "p", "t_day_and_ticker", "slope_best_day", "slope_best_day_share", "slope_wo_best", "slope_wo_top2", "mde80"] if a in M]; print(M[c].round(4).to_string())
c = [a for a in ["reading", "group", "config", "R_low", "R_mid", "R_high", "high_minus_low", "hl_lo", "hl_hi", "hl_t", "hl_best_share", "hl_wo_best", "auc", "auc_lo", "auc_hi", "setups_pos", "setups_neg", "x_low", "x_high"] if a in M]; print(M[c].round(3).to_string())
S_ = pd.DataFrame(SP); c = [a for a in ["reading", "group", "split", "level", "n", "days", "slope", "lo", "hi", "t", "slope_wo_best"] if a in S_]
if len(S_): print(S_[S_.reading.isin(PRIM)][c].round(3).to_string())
if SE.DRY: print(SE.BANNER)
print("CONFIGS scored (", SRC, "): planned", int((M.config == "planned").sum()), "(6 readings x USES / NOT) | [added]", int((M.config != "planned").sum()), "| splits of the same samples (not counted):", len(S_))
