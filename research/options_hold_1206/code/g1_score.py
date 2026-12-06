"""OPTIONS_HOLD_1206 scoring (real option bars): after-cost return on premium by group x window H x expiry x delta x
move bucket; decay, leverage, round-trip cost, break-even move, efficiency, sweet spot / longest sensible expiry,
timing splits (move on day 1 vs arrived last day), weekend split, earnings windows (separate).
Costs: half measured spread x1.5 per side + $0.05/contract/side (tight: x1.0). Educational only - not financial advice.
usage: python -I g1_score.py <workdir> <earnings_cal.parquet> <outdir>"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import common as C

W = Path(sys.argv[1]); E = pd.read_parquet(sys.argv[2]); OUT = Path(sys.argv[3]); OUT.mkdir(parents=True, exist_ok=True)
P = [pd.read_parquet(p) for p in sorted((W / "parts").glob("*.parquet"))]
R = pd.concat([p for p in P if len(p)], ignore_index=True)
R["group"] = R.name.map(C.GROUP); R["dir"] = np.where(R.call, 1, -1)
print("contract-entries", len(R), "name-days", R.groupby(["name", "date"]).ngroups, "entry days", R.date.nunique(), flush=True)

# ---------------------------------------------------------------- spreads (Friday 12-04 close snapshot, spreads.py)
import spreads as SPm
SP = SPm.Spreads(W / "snap_20261204.parquet")
SP.table().to_csv(OUT / "spread_by_group_type_dte_delta.csv")
FEE = 0.0005
R["db"] = R.tgt.map(lambda x: f"{x:.1f}")
for md, sfx in (("pooled", ""), ("type", "_type"), ("monthly", "_mo")):
    R["spr_e" + sfx] = [SP(n, d, b, e, md) for n, d, b, e in zip(R.name, R.dte, R.db, R.expiry)]

# ---------------------------------------------------------------- earnings reaction days
D = pd.read_parquet(W / "daily.parquet").sort_values(["sym", "date"])
D["pc"] = D.groupby(["sym", "seg"]).c.shift(1); D["gap"] = D.o / D.pc - 1
D["nd"] = D.groupby("sym").date.shift(-1)
E = E[(E.date < "2024-11-01") | (E.date > "2025-02-28")].copy(); E["date"] = E.date.dt.strftime("%Y-%m-%d")
ek = set(zip(E.symbol, E.date)); G_ = D.set_index(["sym", "date"]).gap.to_dict()
react = set()
for s, d, nd in D[[(s, d) in ek for s, d in zip(D.sym, D.date)]][["sym", "date", "nd"]].itertuples(index=False):
    a = abs(G_.get((s, d), 0) or 0); b = abs(G_.get((s, nd), 0) or 0) if isinstance(nd, str) else 0
    react.add((s, d) if a >= b else (s, nd))
D["earn"] = [(s, d) in react for s, d in zip(D.sym, D.date)]

# ---------------------------------------------------------------- long frame: one row per contract-entry x exit day k
L = []
for k in range(5):
    x = R[R[f"fb{k}"] >= 0].copy()
    x["H"] = k; x["xp"] = x[f"xp{k}"]; x["fb"] = x[f"fb{k}"]; x["Sx"] = x[f"Sx{k}"]; x["xday"] = x[f"day{k}"]; x["xmin"] = x[f"mx{k}"] if f"mx{k}" in x else np.nan
    x["cal_days"] = (pd.to_datetime(x.xday) - pd.to_datetime(x.date)).dt.days
    x["mv"] = x.dir * (x.Sx / x.S_e - 1) / x.atrp; x["mvp"] = x.dir * (x.Sx / x.S_e - 1) * 100
    if k >= 1:
        x["mv_prev"] = x.dir * (x[f"Sc{k-1}"] / x.S_e - 1) / x.atrp
        x["mv_d0"] = x.dir * (x["Sc0"] / x.S_e - 1) / x.atrp
        ein = np.zeros(len(x), bool)
        for j in range(1, k + 1):
            ein |= np.array([(n, dd) in react for n, dd in zip(x.name, x[f"day{j}"])])
        x["earn_in"] = ein
    else:
        x["mv_prev"] = np.nan; x["mv_d0"] = np.nan; x["earn_in"] = False
    L.append(x)
L = pd.concat(L, ignore_index=True)
L["rdte"] = (pd.to_datetime(L.expiry) - pd.to_datetime(L.xday)).dt.days
for md, sfx in (("pooled", ""), ("type", "_type"), ("monthly", "_mo")):
    L["spr_x" + sfx] = [SP(n, d, b, e, md) for n, d, b, e in zip(L.name, L.rdte, L.db, L.expiry)]
for nm, st, sfx in (("ret", 1.5, ""), ("ret_tight", 1.0, ""), ("ret_type", 1.5, "_type"), ("ret_mo", 1.5, "_mo")):
    he = L["spr_e" + sfx] * st / 200; hx = L["spr_x" + sfx] * st / 200
    L[nm] = (L.xp * (1 - hx) - FEE) / (L.ep * (1 + he) + FEE) - 1
L["ret_pre"] = L.xp / L.ep - 1
L["rt_cost"] = (L.ep * L.spr_e * 1.5 / 200 + L.xp * L.spr_x * 1.5 / 200 + 2 * FEE) / L.ep
for c in ("ret", "ret_tight", "ret_type", "ret_mo", "ret_pre"):
    L[c] = L[c].clip(-1, 20) * 100
L["rt_cost_mo"] = (L.ep * L.spr_e_mo * 1.5 / 200 + L.xp * L.spr_x_mo * 1.5 / 200 + 2 * FEE) / L.ep * 100
L["rt_cost"] *= 100
L["weekend"] = L.cal_days > L.H
L["bucket"] = None
for b, lo, hi in C.BUCKETS:
    m = (L.mv >= lo) & (L.mv < hi) if b != "+3 ATR" else (L.mv >= lo) & (L.mv <= hi)
    L.loc[m, "bucket"] = b
# timing splits
L["timing"] = "all"
eb = L.bucket.notna() & (L.H >= 1)
def bk(v):
    for b, lo, hi in C.BUCKETS:
        if lo <= v < hi or (b == "+3 ATR" and v == hi):
            return b
    return None
L["b_d0"] = [bk(v) if np.isfinite(v) else None for v in L.mv_d0]
L["early"] = eb & (L.b_d0 == L.bucket)
L["late"] = eb & (L.mv_prev.abs() < 0.5)
MAIN = L[~L.earn_in]
EARN = L[L.earn_in]
print("rows", len(L), "main", len(MAIN), "earnings windows", len(EARN), "fallback share", round((L.fb == 1).mean(), 3), flush=True)
L.drop(columns=[c for c in L.columns if c[:2] in ("xp", "fb", "Sx", "Sc", "da", "mx") and c[-1].isdigit()]).to_parquet(OUT / "long_rows.parquet")

# ---------------------------------------------------------------- cell stats
KEY = ["group", "tgt", "H", "T"]
def cell(x):
    return pd.Series(dict(n=len(x), med=x.ret.median(), mean=x.ret.mean(), med_tight=x.ret_tight.median(), med_type=x.ret_type.median(), med_mo=x.ret_mo.median(),
                          med_pre=x.ret_pre.median(), real_exit_share=(x.fb == 0).mean(),
                          med_real_only=x[x.fb == 0].ret.median() if (x.fb == 0).sum() >= 10 else np.nan,
                          dte_med=x.dte.median(), move_med_pct=x.mvp.median()))
cells = MAIN[MAIN.bucket.notna()].groupby(KEY + ["bucket"]).apply(cell).reset_index()
timing = []
for tname in ("early", "late"):
    t = MAIN[MAIN[tname]].groupby(KEY + ["bucket"]).apply(cell).reset_index(); t["timing"] = tname; timing.append(t)
timing = pd.concat(timing)
wk = MAIN[(MAIN.bucket == "no move")].groupby(KEY + ["weekend"]).apply(cell).reset_index()

# per (group, tgt, H, T) summary: decay, leverage, rt cost, break-even
def summ(x):
    nm = x[x.bucket == "no move"]
    z = x[x.mv.abs() <= 2]
    lev = np.polyfit(z.mvp, z.ret_pre, 1)[0] if len(z) >= 30 and z.mvp.std() > 0 else np.nan
    bins = np.arange(-1.0, 3.51, 0.25); cen = (bins[:-1] + bins[1:]) / 2
    idx = np.digitize(x.mv, bins) - 1
    def be_of(col):
        med = np.array([x[col][idx == i].median() if (idx == i).sum() >= 10 else np.nan for i in range(len(cen))])
        be = np.nan
        ok = np.flatnonzero(~np.isnan(med))
        for a, b in zip(ok[:-1], ok[1:]):
            if med[a] < 0 <= med[b] and cen[a] >= -0.5:
                be = cen[a] + (0 - med[a]) * (cen[b] - cen[a]) / (med[b] - med[a]); break
        if np.isnan(be) and len(ok) and med[ok[0]] >= 0 and cen[ok[0]] <= 0:
            be = cen[ok[0]]
        return be
    be = be_of("ret"); be_mo = be_of("ret_mo")
    return pd.Series(dict(n_all=len(x), n_nomove=len(nm), decay_pre=nm.ret_pre.median(), nomove_after=nm.ret.median(),
                          lev=lev, rt_cost=x.rt_cost.median(), rt_cost_mo=x.rt_cost_mo.median(), be_atr=be, be_pct=be * x.atrp.median() * 100 if np.isfinite(be) else np.nan, be_atr_mo=be_mo,
                          atrp_med=x.atrp.median() * 100, dte_med=x.dte.median(), iv_med=x.iv.median(),
                          prem_pct=(x.ep / x.S_e).median() * 100))
summary = MAIN.groupby(KEY).apply(summ).reset_index()
cells = cells.merge(summary[KEY + ["decay_pre", "nomove_after", "lev", "rt_cost", "rt_cost_mo", "be_atr", "be_pct", "be_atr_mo"]], on=KEY, how="left")
# efficiency vs best expiry (n >= 30) for the same group x delta x H x bucket
ok = cells[cells.n >= 30]
best = ok.groupby(["group", "tgt", "H", "bucket"]).med.max().rename("best_med")
cells = cells.merge(best, on=["group", "tgt", "H", "bucket"], how="left")
cells["eff"] = np.where(cells.best_med > 0, cells.med / cells.best_med, np.nan)
best_mo = cells[cells.n >= 30].groupby(["group", "tgt", "H", "bucket"]).med_mo.max().rename("best_med_mo")
cells = cells.merge(best_mo, on=["group", "tgt", "H", "bucket"], how="left")
cells["eff_mo"] = np.where(cells.best_med_mo > 0, cells.med_mo / cells.best_med_mo, np.nan)
cells.to_csv(OUT / "cells_real.csv", index=False, float_format="%.4g")
timing.to_csv(OUT / "cells_timing.csv", index=False, float_format="%.4g")
wk.to_csv(OUT / "nomove_weekend.csv", index=False, float_format="%.4g")
summary.to_csv(OUT / "summary_real.csv", index=False, float_format="%.4g")

# ---------------------------------------------------------------- sweet spot / longest sensible
ss = []
for col in ("med", "med_mo"):
  for (g, tgt, H, b), x in cells[cells.n >= 30].groupby(["group", "tgt", "H", "bucket"]):
    x = x.sort_values("T"); i = x[col].idxmax(); bst = x.loc[i]
    row = dict(cost=("pre-registered (pooled spreads)" if col == "med" else "monthly expiry for >= 8 DTE"),
               group=g, tgt=tgt, H=H, bucket=b, n_cells=len(x), sweet_T=int(bst["T"]), sweet_dte_med=bst.dte_med,
               sweet_med=round(bst[col], 1), sweet_n=int(bst.n))
    for thr in (0.7, 0.8, 0.9):
        if bst[col] <= 0:
            row[f"longest_{int(thr*100)}"] = None
        else:
            q = x[(x[col] >= thr * bst[col]) & (x.decay_pre >= -15)]
            row[f"longest_{int(thr*100)}"] = int(q["T"].max()) if len(q) else None
    q = x[x.decay_pre >= -15]
    row["shortest_decay_ok"] = int(q["T"].min()) if len(q) else None
    row["verdict"] = "pays" if bst[col] > 0 else f"no expiry pays; least-bad = {int(bst['T'])}"
    ss.append(row)
ss = pd.DataFrame(ss); ss.to_csv(OUT / "sweet_spot_real.csv", index=False)

# ---------------------------------------------------------------- hold-out: move day 1 sold day 1 vs slipped to day N
ho = []
for (g, tgt, T), x in MAIN[MAIN.bucket.notna()].groupby(["group", "tgt", "T"]):
    for b in ("+1 ATR", "+2 ATR"):
        d0 = x[(x.H == 0) & (x.bucket == b)]
        r = dict(group=g, tgt=tgt, T=T, bucket=b, day1_sold_day1=d0.ret.median() if len(d0) >= 15 else np.nan, n_day1=len(d0),
                 day1_sold_day1_mo=d0.ret_mo.median() if len(d0) >= 15 else np.nan)
        for N in (1, 2, 3, 4):
            sl = x[(x.H == N) & (x.bucket == b) & x.late]
            he = x[(x.H == N) & (x.bucket == b) & x.early]
            r[f"slipped_to_day{N+1}"] = sl.ret.median() if len(sl) >= 15 else np.nan; r[f"n_slip{N+1}"] = len(sl)
            r[f"move_day1_held_to_day{N+1}"] = he.ret.median() if len(he) >= 15 else np.nan
            r[f"slipped_to_day{N+1}_mo"] = sl.ret_mo.median() if len(sl) >= 15 else np.nan
            nm_ = x[(x.H == N) & (x.bucket == "no move")]
            r[f"nomove_day{N+1}"] = nm_.ret.median() if len(nm_) >= 15 else np.nan
        ho.append(r)
ho = pd.DataFrame(ho); ho.to_csv(OUT / "holdout_real.csv", index=False, float_format="%.4g")

# ---------------------------------------------------------------- overnight: gap distribution + option loss on a bad gap
D["atrp"] = (np.maximum(D.h, D.pc) - np.minimum(D.l, D.pc)) / D.c
D["atrp"] = D.groupby(["sym", "seg"]).atrp.transform(lambda s: s.shift(1).rolling(14, min_periods=5).mean())
D["gap_atr"] = D.gap / D.atrp; D["group"] = D.sym.map(C.GROUP)
Dg = D[D.gap_atr.notna() & (D.date >= "2024-01-19")]
gap = {}
for g in ("ETF", "A", "B"):
    for lab, m in (("normal", ~Dg.earn), ("earnings", Dg.earn)):
        x = Dg[(Dg.group == g) & m].gap_atr
        if len(x) < 20: continue
        a = x.abs()
        gap[f"{g}|{lab}"] = dict(n=int(len(x)), p50_abs=round(a.median(), 2), p90_abs=round(a.quantile(.9), 2),
                                 p99_abs=round(a.quantile(.99), 2), pct_abs_ge_0_5=round((a >= .5).mean() * 100, 1),
                                 pct_abs_ge_1=round((a >= 1).mean() * 100, 1), pct_abs_ge_2=round((a >= 2).mean() * 100, 1),
                                 hist_edges=[-3, -2, -1.5, -1, -0.5, -0.25, 0.25, 0.5, 1, 1.5, 2, 3],
                                 hist_pct=[round(v, 2) for v in (np.histogram(x.clip(-3, 3), [-3, -2, -1.5, -1, -0.5, -0.25, 0.25, 0.5, 1, 1.5, 2, 3])[0] / len(x) * 100)])
json.dump(gap, open(OUT / "gap_distribution.json", "w"), indent=1)
O = R[(R.fb0 == 0) & (R.fbo == 0)].copy() if "fbo" in R else R.iloc[:0]
O["gap_mv"] = O.dir * (O.So / O.Sx0 - 1) / O.atrp
O["on_ret"] = (O.xo / O.xp0 - 1).clip(-1, 20) * 100
O = O.merge(pd.DataFrame(list(react), columns=["name", "d1"]).assign(earn1=True), left_on=["name", "day1"], right_on=["name", "d1"], how="left")
O["earn1"] = O.earn1.fillna(False).astype(bool)
on = O[~O.earn1].assign(gb=pd.cut(O.gap_mv, [-9, -1.5, -0.75, -0.25, 0.25, 0.75, 1.5, 9],
                                     labels=["< -1.5", "-1.5..-0.75", "-0.75..-0.25", "flat", "+0.25..0.75", "+0.75..1.5", "> 1.5"]))
gl = on.groupby(["group", "tgt", "T", "gb"], observed=True).on_ret.agg(["median", "size"]).reset_index()
gl.to_csv(OUT / "overnight_gap_loss_real.csv", index=False, float_format="%.4g")
earn_tab = EARN[EARN.bucket.notna()].groupby(["group", "tgt", "H", "T", "bucket"]).ret.agg(["median", "size"]).reset_index()
earn_tab.to_csv(OUT / "earnings_windows_real.csv", index=False, float_format="%.4g")
json.dump(dict(contract_entries=int(len(R)), long_rows=int(len(L)), main_rows=int(len(MAIN)), earn_rows=int(len(EARN)),
               entry_days=int(R.date.nunique()), name_days=int(R.groupby(["name", "date"]).ngroups),
               names=sorted(R.name.unique()), fallback_share=float((L.fb == 1).mean()),
               fallback_by_T=L.groupby("T").fb.apply(lambda s: round(float((s == 1).mean()), 3)).to_dict(),
               cells_scored=int(len(cells)), cells_n30=int((cells.n >= 30).sum()), timing_cells=int(len(timing)),
               sweet_rows=int(len(ss))), open(OUT / "meta_real.json", "w"), indent=1, default=str)
print("cells", len(cells), "n>=30", int((cells.n >= 30).sum()), flush=True)
