"""I12 / T3 2-year screen, SKEPTIC step 2 (scores). Own statistics code (nothing imported from t3_live.py / t3_screen.py).
Source of every number: 2-year screen, 200 Hunch names, screen costs (not LR8). Never pooled with Live. Report only, no gate / filter (rule 26).
usage: skeptic_t3screen.py INPUTS.parquet RESULTS OUTDIR        (INPUTS from skeptic_t3screen_inputs.py; RESULTS/t3_live_rules.csv = groups; RESULTS/t3_screen_main.csv = the analyst's numbers)
writes OUTDIR/t3screen_{inputs,recompute,added,months,costs}.csv
Slope: R on z with setup fixed effects; z = side x reading, centred and scaled within setup (sd ddof 1), clipped at +-5; setups with >= 20 usable signals; se clustered by day (G/(G-1)), t with G-1 df.
Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
INP, RES, OUT = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]); OUT.mkdir(parents=True, exist_ok=True)
RD = ["clv0", "ms_streak", "ms_pos3", "ms_body3", "ms_wick3", "ms_hhll"]; PRIM = RD[:2]; rng = np.random.default_rng(12)


def prep(t, col, rcol="r", mn=20):
    u = t[np.isfinite(t[col].astype(float)) & np.isfinite(t[rcol].astype(float))].copy(); u["x"] = u[col].astype(float) * u.side; u["rr"] = u[rcol].astype(float)
    a = u.groupby("setup").x.agg(["size", "std", "mean"]); keep = a.index[(a["size"] >= mn) & (a["std"] > 0)]; u = u[u.setup.isin(keep)].copy()
    u["z"] = ((u.x - u.setup.map(a["mean"])) / u.setup.map(a["std"])).clip(-5, 5); return u
def dm(v, *keys, it=60):
    v = pd.Series(np.asarray(v, float))
    for _ in range(it if len(keys) > 1 else 1):
        for k in keys: v = v - v.groupby(np.asarray(k)).transform("mean")
    return v.to_numpy()
def fit(u, fe=("setup",), extra=None):
    """returns dict(slope, se, t, p, lo, hi, days) + per-day contribution to the slope; extra = list of control columns (already scaled)"""
    K = [u[f].to_numpy() for f in fe]; z = dm(u.z, *K); r = dm(u.rr, *K); day = u.date.to_numpy(); G = len(np.unique(day))
    if extra:
        Zm = np.column_stack([z] + [dm(u[c], *K) for c in extra]); bt = np.linalg.lstsq(Zm, r, rcond=None)[0]; e = r - Zm @ bt; A = np.linalg.inv(Zm.T @ Zm); sc = Zm * e[:, None]
        S = pd.DataFrame(sc).groupby(day).sum().to_numpy(); V = A @ (S.T @ S) @ A * G / (G - 1); b = bt[0]; se = np.sqrt(V[0, 0]); dc = None
    else:
        Q = z @ z; b = z @ r / Q; e = r - b * z; s = pd.Series(z * e).groupby(day).sum(); se = np.sqrt((s ** 2).sum() * G / (G - 1)) / Q; dc = pd.Series(z * r / Q).groupby(day).sum()
    q = stats.t.ppf(.975, G - 1); return dict(n=len(u), days=G, setups=u.setup.nunique() if "setup" in u else np.nan, slope=b, se=se, t=b / se, p=2 * stats.t.sf(abs(b / se), G - 1), lo=b - q * se, hi=b + q * se), dc
def full(u):
    o, dc = fit(u); s = np.sign(o["slope"]) or 1; top = (dc * s).nlargest(2).index; o.update(best_day=top[0], best_share=dc[top[0]] / o["slope"], wo_best=fit(u[u.date != top[0]])[0]["slope"], wo_top2=fit(u[~u.date.isin(top)])[0]["slope"])
    return o, top
def thirds(u):
    pr = u.groupby("setup").x.rank(pct=True, method="average"); th = np.where(pr <= 1 / 3, 0, np.where(pr <= 2 / 3, 1, 2)); m = [u.rr[th == k].mean() for k in range(3)]; return dict(R_low=m[0], R_mid=m[1], R_high=m[2], high_minus_low=m[2] - m[0])
def bets(u):
    K = u.setup.to_numpy(); v = u.assign(zc=dm(u.z, K), rc=dm(u.rr, K)).groupby(["symbol", "date", "tod", "side"], sort=False).agg(z=("zc", "mean"), rr=("rc", "mean")).reset_index(); v["one"] = 0; return v


t = pd.read_parquet(INP); R = pd.read_csv(RES / "t3_live_rules.csv").drop_duplicates("setup"); t = t.merge(R[["setup", "group"]], on="setup", how="left", validate="m:1"); t["month"] = t.date.str[:7]; t["side"] = t.side.astype(int); t["r"] = t.r.astype(float)
A = pd.read_csv(RES / "t3_screen_main.csv").set_index(["reading", "group"])
# ---------- 1. inputs: dates, point in time, readings, entry price, costs
I = dict(signals=len(t), sessions=t.date.nunique(), setups=t.setup.nunique(), date_min=t.date.min(), date_max=t.date.max(), months=" ".join(sorted(t.month.unique())),
         in_locked_block=int(t.date.between("2024-11-01", "2025-02-28").sum()), in_holdout_apr_jun=int(t.date.between("2026-04-01", "2026-06-30").sum()), in_holdout_0916_1005=int(t.date.between("2026-09-16", "2026-10-05").sum()), in_warmup_2025_12_or_2026_07=int(t.month.isin(["2025-12", "2026-07"]).sum()),
         tod_min=int(t.tod.min()), tod_max=int(t.tod.max()), dup_setup_symbol_day=int(t.duplicated(["setup", "symbol", "date"]).sum()), uses_signals=int((t.group == "USES").sum()), not_signals=int((t.group == "NOT").sum()), other_group=int((~t.group.isin(["USES", "NOT"])).sum()),
         uses_setups=t[t.group == "USES"].setup.nunique(), not_setups=t[t.group == "NOT"].setup.nunique(), sk_session_missing_in_1min=int(t.sk_missing.sum()),
         bar_index_b_equals_mine=int((t.b == t.bb).sum()), reading_bar_closes_after_signal=int(((t.bb + 1) * 3 > t.mins).sum()), max_minutes_reading_is_old=int((t.mins - (t.bb + 1) * 3).max()),
         entry_close_checked=int(np.isfinite(t.sk_entry).sum()), entry_close_differs_over_1c=int((np.abs(t.sk_entry - t.frame_close) > 0.011).sum()), entry_minute_missing=int(t.sk_entry.isna().sum()))
for k in RD:
    d = np.abs(t[k] - t["sk_" + k]); both = np.isfinite(t[k]) & np.isfinite(t["sk_" + k]); I[f"{k}_compared"] = int(both.sum()); I[f"{k}_differ_over_0.002"] = int((d[both] > 2e-3).sum()); I[f"{k}_mine_missing"] = int((np.isfinite(t[k]) & ~np.isfinite(t["sk_" + k])).sum()); I[f"{k}_max_abs_diff"] = float(d[both].max())
pd.Series(I).to_csv(OUT / "t3screen_inputs.csv", header=["value"]); print(pd.Series(I).to_string(), flush=True)
g = t[np.isfinite(t.sk_gross)].copy(); g["cost"] = g.sk_gross - g.r
C = g.groupby("geom").apply(lambda v: pd.Series(dict(n=len(v), screen_R=v.r.mean(), my_gross_R=v.sk_gross.mean(), gross_minus_screen=v.cost.mean(), median_gap=v.cost.median(), share_screen_above_gross_by_0_05=(v.cost < -.05).mean(), corr=np.corrcoef(v.r, v.sk_gross)[0, 1], x_slope_uses_gross="")))
C.loc["ALL rebuilt"] = [len(g), g.r.mean(), g.sk_gross.mean(), g.cost.mean(), g.cost.median(), (g.cost < -.05).mean(), np.corrcoef(g.r, g.sk_gross)[0, 1], ""]; C.to_csv(OUT / "t3screen_costs.csv"); print(C.round(4).to_string(), flush=True)
# ---------- 2. the 12 planned slopes, recomputed (a) analyst's stored readings, own statistics  (b) my own readings from 1-min bars, own statistics
M = []
for x in RD:
    for grp in ("USES", "NOT"):
        s = t[t.group == grp]; u = prep(s, x); o, top = full(u); a = A.loc[(x, grp)]; o2, _ = full(prep(s, "sk_" + x))
        M.append(dict(reading=x, group=grp, n=o["n"], setups=o["setups"], days=o["days"], analyst_slope=a.slope, my_slope=o["slope"], my_slope_own_readings=o2["slope"], analyst_t=a.t, my_t=o["t"], my_t_own_readings=o2["t"], analyst_lo=a.lo, my_lo=o["lo"], analyst_hi=a.hi, my_hi=o["hi"], analyst_p=a.p, my_p=o["p"],
                      analyst_best_day=a.slope_best_day, my_best_day=o["best_day"], analyst_best_share=a.slope_best_day_share, my_best_share=o["best_share"], analyst_wo_best=a.slope_wo_best, my_wo_best=o["wo_best"], analyst_wo_top2=a.slope_wo_top2, my_wo_top2=o["wo_top2"],
                      my_wo_best_restandardised=fit(prep(s[s.date != top[0]], x))[0]["slope"], analyst_n=a.n, analyst_high_minus_low=a.high_minus_low, **{"my_" + k: v for k, v in thirds(u).items()}))
M = pd.DataFrame(M); M["slope_diff"] = M.my_slope - M.analyst_slope; M["t_diff"] = M.my_t - M.analyst_t; M.to_csv(OUT / "t3screen_recompute.csv", index=False); pd.set_option("display.width", 300); pd.set_option("display.max_columns", 60)
print(M[["reading", "group", "n", "setups", "days", "analyst_slope", "my_slope", "my_slope_own_readings", "analyst_t", "my_t", "my_lo", "my_hi", "my_p", "my_best_day", "my_best_share", "analyst_wo_best", "my_wo_best", "my_wo_top2", "my_wo_best_restandardised", "my_R_low", "my_R_mid", "my_R_high"]].round(4).to_string(), flush=True)
# ---------- 3. [added] checks, each one counted
AD = []
def add(name, reading, grp, o, note=""): AD.append(dict(check=name, reading=reading, group=grp, **{k: o[k] for k in ("n", "days", "slope", "se", "t", "p", "lo", "hi")}, note=note))
for x in PRIM:
    for grp in ("USES", "NOT"):
        s = t[t.group == grp]; u = prep(s, x)
        add("one per bet (stock, side, bar): mean of setup-centred R on mean z", x, grp, fit(bets(u), fe=("one",))[0])                       # 4
        add("placebo: the same stock's reading at the same clock time on the PREVIOUS session", x, grp, fit(prep(s, "pv_" + x))[0])           # 4
nt = t[t.group == "NOT"].copy(); u = prep(nt, "clv0")
add("R clipped to -3..+3 (is it a few huge winners?)", "clv0", "NOT", fit(prep(nt.assign(rclip=nt.r.clip(-3, 3)), "clv0", rcol="rclip"))[0])
add("setup + date fixed effects (inside the same day)", "clv0", "NOT", fit(u, fe=("setup", "date"))[0])
add("without the 09:50 row (reading 2 min old there)", "clv0", "NOT", fit(prep(nt[nt.tod != 950], "clv0"))[0])
add("without bars that closed exactly at their high / low or had no range (|clv0| = 1 or 0)", "clv0", "NOT", fit(prep(nt[(nt.clv0.abs() < 1) & (nt.clv0 != 0)], "clv0"))[0])
for c in ("sk_ret1", "sk_ret3"):
    v = u[np.isfinite(u[c])].copy(); v["cx"] = v[c] * v.side; gg = v.groupby("setup").cx; v["cz"] = ((v.cx - gg.transform("mean")) / gg.transform("std").replace(0, np.nan)).clip(-5, 5).fillna(0)
    add(f"beyond the move itself: control = side x {c[3:]} (return of the last {'bar' if c.endswith('1') else '3 bars'})", "clv0", "NOT", fit(v, extra=["cz"])[0], note="corr(z, control) = %.3f" % np.corrcoef(v.z, v.cz)[0, 1])
add("my own gross R (no costs, 1-min path, fixed geometries only) in place of the screen R", "clv0", "NOT", fit(prep(nt, "clv0", rcol="sk_gross"))[0], note="holdtr signals not rebuilt")
o, _ = fit(prep(t[t.group.isin(["USES", "NOT"])], "clv0")); add("all setups in one row (USES + NOT)", "clv0", "ALL", o); o, _ = fit(prep(t[t.group.isin(["USES", "NOT"])], "ms_streak")); add("all setups in one row (USES + NOT)", "ms_streak", "ALL", o)
AD = pd.DataFrame(AD); AD.to_csv(OUT / "t3screen_added.csv", index=False); print(AD.round(4).to_string(), flush=True); print("ADDED CONFIGS", len(AD))
# ---------- 4. splits of the same fit (not counted): months, leave one month out, sides, day-block bootstrap, sign of the day contributions
SP = []
for x in PRIM:
    for grp in ("USES", "NOT"):
        u = prep(t[t.group == grp], x); o, dc = fit(u); s = np.sign(o["slope"]) or 1
        for m, y in u.groupby("month"): SP.append(dict(reading=x, group=grp, split="month", level=m, **{k: v for k, v in fit(y)[0].items() if k in ("n", "days", "slope", "t")}))
        for m in sorted(u.month.unique()): SP.append(dict(reading=x, group=grp, split="without month", level=m, **{k: v for k, v in fit(u[u.month != m])[0].items() if k in ("n", "days", "slope", "t")}))
        for sd, y in u.groupby("side"): SP.append(dict(reading=x, group=grp, split="side", level={1: "long", -1: "short"}[sd], **{k: v for k, v in fit(y)[0].items() if k in ("n", "days", "slope", "t")}))
        for ge, y in u.groupby("geom"):
            if len(y) >= 200 and y.date.nunique() >= 20: SP.append(dict(reading=x, group=grp, split="exit geometry", level=ge, **{k: v for k, v in fit(y)[0].items() if k in ("n", "days", "slope", "t")}))
        K = u.setup.to_numpy(); z = dm(u.z, K); r = dm(u.rr, K); D = pd.DataFrame(dict(zr=z * r, zz=z * z)).groupby(u.date.to_numpy()).sum().to_numpy(); idx = rng.integers(0, len(D), (4000, len(D))); bs = D[idx, 0].sum(1) / D[idx, 1].sum(1)
        SP.append(dict(reading=x, group=grp, split="day-block bootstrap (4000)", level="2.5%% / 97.5%% = %.4f / %.4f ; share of draws > 0 = %.3f" % (np.quantile(bs, .025), np.quantile(bs, .975), (bs > 0).mean()), n=len(u), days=len(D), slope=o["slope"], t=o["t"]))
        SP.append(dict(reading=x, group=grp, split="days with a positive contribution", level="%d of %d (sign test p = %.3f)" % ((dc > 0).sum(), len(dc), stats.binomtest(int((dc > 0).sum()), len(dc)).pvalue), n=len(u), days=len(dc), slope=o["slope"], t=o["t"]))
SP = pd.DataFrame(SP); SP.to_csv(OUT / "t3screen_months.csv", index=False); print(SP.round(4).to_string())
# ---------- 5. USES minus NOT (same fits; not counted): difference of the two slopes, day-clustered on the joint per-day scores
DF = []; AN = pd.read_csv(RES / "t3_screen_diffs.csv").set_index("reading")
for x in RD:
    S_ = {}
    for grp in ("USES", "NOT"):
        u = prep(t[t.group == grp], x); K = u.setup.to_numpy(); z = dm(u.z, K); r = dm(u.rr, K); Q = z @ z; b = z @ r / Q; S_[grp] = (b, pd.Series(z * (r - b * z) / Q).groupby(u.date.to_numpy()).sum())
    d = S_["USES"][0] - S_["NOT"][0]; s = S_["USES"][1].sub(S_["NOT"][1], fill_value=0); G = len(s); se = np.sqrt((s ** 2).sum() * G / (G - 1)); DF.append(dict(reading=x, analyst_diff=AN.uses_minus_not[x], my_diff=d, analyst_t=AN.t[x], my_t=d / se, days=G))
DF = pd.DataFrame(DF); DF.to_csv(OUT / "t3screen_diffs.csv", index=False); print(DF.round(4).to_string())
