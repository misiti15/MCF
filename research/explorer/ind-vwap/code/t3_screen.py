"""I1 / T3, 2-year screen part: does the VWAP reading at the signal bar separate winners from losers inside a setup? PREREG.md T3. Source: 2-year screen (screen costs, not LR8).
usage: t3_screen.py SCREEN_DIR RESULTS     (SCREEN_DIR/ck/<month>_<part>.sig + .uni from t3_screen_build_signals.py; RESULTS/t3_live_rules.csv = the USES list, written before any R was loaded)
Statistics are the Live part's own functions (t3_live.prep / slope / row), so the two tables are built the same way. Months are ones on which many setups were selected: averages are inflated, only the
within-setup separation is meaningful. Report only: no gate, no filter. Educational only - not financial advice."""
import glob, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.simplefilter("ignore"); SC, RES = Path(sys.argv[1]), Path(sys.argv[2]); _a = sys.argv; sys.argv = ["t3_live.py", "none", ".", ".", ".", "."]
sys.path.insert(0, str(Path(__file__).resolve().parent)); import t3_live as L  # noqa: E402
sys.argv = _a; VARS, SIGNED, PRIM = L.VARS, L.SIGNED, L.VARS[:2]; SRC = "2-year screen"; K = ["date", "tod"]; NC = 5
def cc(P): return pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(SC / "ck" / P)))], ignore_index=True)
t = cc("*.sig"); U = cc("*.uni"); assert not t.date.between("2024-11-01", "2025-02-28").any() and set(t.date.str[:7]) <= {"2026-01", "2026-02", "2026-03", "2026-08", "2026-09"} and t.date.max() <= "2026-09-15"
R = pd.read_csv(RES / "t3_live_rules.csv"); t = t.merge(R[["setup", "group", "reads", "composite"]], on="setup", how="left"); t["group"] = t.group.fillna("unknown"); t["month"] = t.date.str[:7]; t["sg"] = np.where(t.side == 1, "long_", "short_") + t.geom.astype(str)
n = t[np.isfinite(t.v_sd) & np.isfinite(t.r)].groupby("setup").size(); al = pd.read_csv(SC / "live_setups.csv").setup.nunique()
cov = dict(live_setups=al, setups_run=t.setup.nunique(), setups_20plus=int((n >= 20).sum()), signals=len(t), sessions=t.date.nunique(), symbols=t.symbol.nunique(), symbol_days=t.groupby(["symbol", "date"]).ngroups, no_reading=int(t.v_sd.isna().sum()), no_r=int(t.r.isna().sum()), close_mismatch=int((t.cdiff > .011).sum()),
           corr_vdatr_1min_vs_frame=np.corrcoef(*t[["v_datr", "fr_datr"]].dropna().to_numpy().T)[0, 1], uses_setups=t[t.group == "USES"].setup.nunique(), not_setups=t[t.group == "NOT"].setup.nunique(), unknown_setups=t[t.group == "unknown"].setup.nunique(), uses_signals=int((t.group == "USES").sum()), not_signals=int((t.group == "NOT").sum()), universe_rows=len(U))
pd.Series(cov).to_csv(RES / "t3_screen_coverage.csv", header=["value"]); print(pd.Series(cov).to_string(), flush=True)
# same-date same-minute control: (a) subtract the mean of every eligible stock at that bar (R at the same side and exit geometry, and the reading); (b) 5 random other stocks at that bar
SGS = sorted(t.sg.unique()); G = U.groupby(K, sort=True); mu = G[VARS + SGS].mean(); ky = pd.MultiIndex.from_frame(t[K]); m = mu.reindex(ky); code = {c: i for i, c in enumerate(m.columns)}; mv = m.to_numpy()
a = t.copy()
for x in VARS: a[x] = t[x].to_numpy() - mv[:, code[x]]
a["r"] = t.r.to_numpy() - mv[np.arange(len(t)), t.sg.map(code).to_numpy()]
U = U.sort_values(K, kind="mergesort").reset_index(drop=True); sz = U.groupby(K, sort=True).size(); st = pd.Series(np.r_[0, sz.cumsum().to_numpy()[:-1]], index=sz.index); s0 = st.reindex(ky).to_numpy(); n0 = sz.reindex(ky).to_numpy(); ok = np.isfinite(s0); rng = np.random.default_rng(0); b = []
UV, US, UR = U[VARS].to_numpy(), U.symbol.astype(str).to_numpy(), U[SGS].to_numpy(); si = {c: i for i, c in enumerate(SGS)}; base = t[ok]
for _ in range(NC):
    j = (s0[ok] + np.floor(rng.random(ok.sum()) * n0[ok])).astype(int); q = base[["setup", "side", "date", "group", "month"]].copy(); q[VARS] = UV[j]; q["r"] = UR[j, base.sg.map(si).to_numpy()]; q["row"] = base.index; b.append(q[US[j] != base.symbol.astype(str).to_numpy()])
b = pd.concat(b, ignore_index=True); del U, UV, UR
def onscale(c, u, x):
    """random-stock rows on the setup's own scale (same mean and sd as the signals), so the two slopes are in the same unit"""
    v = c[c.setup.isin(u.setup.unique()) & np.isfinite(c[x]) & np.isfinite(c.r)].copy(); g = u.groupby("setup").x.agg(["mean", "std"]); v["x"] = v[x] * (v.side if x in SIGNED else 1); v["z"] = ((v.x - v.setup.map(g["mean"])) / v.setup.map(g["std"])).clip(-5, 5); return v
M, SP, TH, DF, PS = [], [], [], [], []
for x in VARS:
    keep = {}
    for g in ("USES", "NOT"):
        k = dict(source=SRC, reading=x, group=g); u = L.prep(t[t.group == g], x); keep[g] = u; M.append(L.row(u, **k, test="as traded", config="planned")); v = L.prep(a[a.group == g], x); M.append(L.row(v, **k, test="minus same-minute average stock", config="[added]"))
        for nm, w in (("as traded", u), ("minus same-minute average stock", v)):
            for d in ("side", "month"):
                for lv, y in w.groupby(d): SP.append(L.row(y, **k, test=nm, split=d, level={1: "long", -1: "short"}.get(lv, lv)))
            for q, y in w.groupby("third"): TH.append(dict(**k, test=nm, third=["low", "mid", "high"][q], n=len(y), days=y.date.nunique(), x_median=y.x.median(), avgR=y.r.mean(), win=(y.r > 0).mean()))
        if x in PRIM:
            c = onscale(b[b.group == g], u, x); bs, se, G_, _, ic = L.slope(c); b0, _, _, _, iu = L.slope(u); sd, G2 = L.clus(np.r_[iu, -ic], np.r_[u.date, c.date]); M.append(dict(**k, test="random stocks, same bars", config="[added]", n=len(c), days=G_, setups=c.setup.nunique(), avgR=c.r.mean(), slope=bs, se=se, t=bs / se, lo=bs - 1.99 * se, hi=bs + 1.99 * se)); DF.append(dict(reading=x, group=g, what="setup slope minus random-stock slope", diff=b0 - bs, se=sd, t=(b0 - bs) / sd, days=G2))
            for s, y in u.groupby("setup"): z = y.z - y.z.mean(); PS.append(dict(reading=x, group=g, setup=s, side=int(y.side.iloc[0]), n=len(y), days=y.date.nunique(), slope=float(z @ y.r / (z @ z)), R_low=y[y.third == 0].r.mean(), R_high=y[y.third == 2].r.mean()))
    d, se, tt, G_ = L.diff(keep["USES"], keep["NOT"]); DF.append(dict(reading=x, group="USES - NOT", what="slope difference", diff=d, se=se, t=tt, days=G_)); print(x, flush=True)
M = pd.DataFrame(M); i = M.index[(M.config == "planned") & M.reading.isin(PRIM)]; pv = M.loc[i, "p"].to_numpy(); o = np.argsort(pv); h = np.empty(len(i)); h[o] = np.minimum(1, np.maximum.accumulate(pv[o] * (len(i) - np.arange(len(i))))); M.loc[i, "p_holm4"] = h
for nm, z in (("main", M), ("splits", pd.DataFrame(SP)), ("thirds", pd.DataFrame(TH)), ("diffs", pd.DataFrame(DF)), ("per_setup", pd.DataFrame(PS))): z.round(6).to_csv(RES / f"t3_screen_{nm}.csv", index=False)
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 50); c = ["reading", "group", "test", "n", "days", "setups", "avgR", "slope", "lo", "hi", "t", "p_holm4", "slope_wo_best", "slope_best_day", "slope_best_day_share", "mde80"]; print(M[c].round(4).to_string())
print(M[["reading", "group", "test", "R_low", "R_mid", "R_high", "high_minus_low", "hl_lo", "hl_hi", "hl_t", "hl_best_share", "hl_wo_best", "auc", "auc_lo", "auc_hi", "setups_pos", "setups_neg", "x_low", "x_high"]].round(3).to_string()); print(pd.DataFrame(DF).round(4).to_string())
print(pd.DataFrame(SP)[lambda z: z.reading.isin(PRIM)][["reading", "group", "test", "split", "level", "n", "days", "avgR", "slope", "lo", "hi", "t", "high_minus_low", "slope_wo_best"]].round(3).to_string()); print("CONFIGS planned", int((M.config == "planned").sum()), "added", int((M.config == "[added]").sum()))
