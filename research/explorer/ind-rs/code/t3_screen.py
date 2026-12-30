"""I5 / T3, 2-year screen part: does the relative-strength reading at the signal bar separate winners from losers inside a setup? PREREG.md T3. Source: 2-year screen (screen costs, not LR8),
labelled "200 Hunch names" when built on Hunch's universe (the pre-registered form). Never pooled with Live.
usage: t3_screen.py SCREEN_DIR RESULTS        (SCREEN_DIR/ck/*.sig from t3_screen_build_signals.py; RESULTS/t3_live_rules.csv = the groups, written before any R was loaded)
Statistics are the Live part's own functions (t3_live.prep / row), so the tables are built the same way: 5 readings x USES / NOT = 10 slopes, R per within-setup sd, day-clustered,
with best-day share, without the best day / top 2 days, the day-and-ticker t, thirds; splits by side and month. EXTRA=1 adds, marked [added] and counted: one signal per (stock, side, bar) and the same-bar control.
The months are ones on which many setups were selected: averages are inflated, only the within-setup separation is meaningful. Report only. Educational only - not financial advice."""
import glob, os, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.simplefilter("ignore"); sys.path.insert(0, str(Path(__file__).resolve().parent)); import screen_env as SE, t3_live as L  # noqa: E402
X, RES = Path(sys.argv[1]), Path(sys.argv[2]); SRC = SE.label(X); READ, PRIM = L.READ, L.PRIM
t = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(X / "ck" / "*.sig")))], ignore_index=True); t["date"] = t.date.astype(str); assert not t.date.between("2024-11-01", "2025-02-28").any() and set(t.date.str[:7]) <= set(SE.MONTHS) and t.date.max() <= SE.LAST
R = pd.read_csv(RES / "t3_live_rules.csv").rename(columns={"class": "cls"}); t = t.merge(R[["setup", "cls", "rs_kind"]], on="setup", how="left"); t["group"] = t.cls.map({"USES_RS": "USES", "NOT": "NOT", "MARKET_ONLY": "NOT"}).fillna("left out"); t["month"] = t.date.str[:7]
t["side"] = t.side.astype(int); t["bar"] = t.date + "_" + t.side.astype(str) + "_" + t.tod.astype(str); t["sig"] = pd.to_datetime(t.date) + pd.to_timedelta(t.tod // 100 * 60 + t.tod % 100, unit="m"); t["sig"] = t.sig.dt.tz_localize("UTC")      # clock label only (for the 5-min bet key)
n = t[np.isfinite(t.r)].groupby("setup").size()
cov = dict(source=SRC, universe=SE.universe(X), live_setups=R.setup.nunique(), setups_run=t.setup.nunique(), setups_20plus=int((n >= 20).sum()), signals=len(t), sessions=t.date.nunique(), symbols=t.symbol.nunique(), no_r=int(t.r.isna().sum()), close_mismatch=int((t.cdiff > .011).sum()),
           signals_at_0950_row=int((t.tod == 950).sum()), **{f"no_{x}": int(t[x].isna().sum()) for x in READ}, uses_setups=t[t.group == "USES"].setup.nunique(), uses_explicit_setups=t[t.rs_kind == "explicit"].setup.nunique(), not_setups=t[t.group == "NOT"].setup.nunique(),
           left_out_setups=t[t.group == "left out"].setup.nunique(), uses_signals=int((t.group == "USES").sum()), not_signals=int((t.group == "NOT").sum()), live_setups_not_in_screen=int(R.setup.nunique() - t.setup.nunique()))
pd.Series(cov).to_csv(RES / "t3_screen_coverage.csv", header=["value"]); print(pd.Series(cov).to_string(), flush=True)
M, SP, TH, PS = [], [], [], []
for x in READ:
    for g in ("USES", "NOT"):
        k = dict(source=SRC, reading=x, group=g); u = L.prep(t[t.group == g], x); M.append(L.row(u, **k, config="planned"))
        for d in ("side", "month"):
            for lv, y in u.groupby(d): SP.append(L.row(y, full=False, **k, split=d, level={1: "long", -1: "short"}.get(lv, lv)))
        for q, y in u.groupby("third"): TH.append(dict(**k, third=["low", "mid", "high"][q], n=len(y), days=y.date.nunique(), x_median=y.x.median(), avgR=y.r.mean(), win=(y.r > 0).mean()))
        if x in PRIM:
            for s, y in u.groupby("setup"): z = y.z - y.z.mean(); PS.append(dict(reading=x, group=g, setup=s, side=int(y.side.iloc[0]), n=len(y), days=y.date.nunique(), slope=float(z @ y.r / (z @ z)), R_low=y[y.third == 0].r.mean(), R_high=y[y.third == 2].r.mean()))
            if os.environ.get("EXTRA") == "1":
                M.append(L.row(L.bets(u), full=False, fe=(), **k, config="[added] one signal per stock, side, 5-min bar")); M.append(L.row(u, full=False, fe=("setup", "bar"), **k, config="[added] same 5-min bar and side"))
    print(x, flush=True)
M = pd.DataFrame(M)
for nm, z in (("main", M), ("splits", pd.DataFrame(SP)), ("thirds", pd.DataFrame(TH)), ("per_setup", pd.DataFrame(PS))): z.to_csv(RES / f"t3_screen_{nm}.csv", index=False)
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 50); pd.set_option("display.max_rows", 500)
c = [a for a in ["source", "reading", "group", "config", "n", "days", "setups", "too_few_to_test", "avgR", "slope", "lo", "hi", "t", "p", "t_day_and_ticker", "slope_best_day", "slope_best_day_share", "slope_wo_best", "slope_wo_top2", "mde80"] if a in M]; print(M[c].round(4).to_string())
c = [a for a in ["reading", "group", "config", "R_low", "R_mid", "R_high", "high_minus_low", "hl_lo", "hl_hi", "hl_t", "hl_best_share", "hl_wo_best", "auc", "auc_lo", "auc_hi", "setups_pos", "setups_neg", "x_low", "x_high"] if a in M]; print(M[c].round(3).to_string())
S_ = pd.DataFrame(SP); c = [a for a in ["reading", "group", "split", "level", "n", "days", "slope", "lo", "hi", "t", "slope_wo_best"] if a in S_]; print(S_[S_.reading.isin(PRIM)][c].round(3).to_string()); print("CONFIGS planned", int((M.config == "planned").sum()), "added", int((M.config != "planned").sum()))
