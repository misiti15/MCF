"""Part 2a: SPY's move after entry for the 111 pool shorts, and up-day R = window baseline + timing + selection.
Source: 2-year screen, R after LR8 top-up. Educational only - not financial advice."""
import json, sys, time
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr, mannwhitneyu
sys.path[:0] = [str(Path(__file__).parent), "/home/user/MCF"]
from common import Panel, stats
from mcf.research.generator.spec import WINDOWS, CONTEXT
from mcf.research.generator.screen import _cmp
T0 = time.time(); OUT = Path(__file__).parents[1] / "results"
SIX = [f"POOL1222-{k}" for k in ("006", "117", "128", "144", "166", "188")]
APR7 = "2025-04-07"
P = Panel(); a = P.a; res = {}
day, tod = np.asarray(P.day), np.asarray(a["tod"]).astype(np.int32)
slot = (tod // 100) * 12 + (tod % 100) // 5; S0 = slot.min(); slot -= S0; NS = int(slot.max()) + 1
cell = day.astype(np.int64) * NS + slot; NC = P.n_days * NS                       # one id per (date, bar)
# --- SPY 1-minute path -> % move per cell
b = pd.read_parquet("/home/user/MCF/data/cache_hist/1Min/SPY.parquet", columns=["close"])
b = b[b.index.strftime("%Y-%m-%d").isin(P.days)]                                   # panel days only: never the locked block
bd = b.index.strftime("%Y-%m-%d").to_numpy(object); hm = (b.index.hour * 100 + b.index.minute).to_numpy()
HALF = {"2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27"}; TRUNC = {"2026-12-02", "2026-12-15"}
bars = [int((s + S0) // 12 * 100 + (s + S0) % 12 * 5) for s in range(NS)]
before, after = np.full((2, P.n_days, NS), np.nan); full = np.full(P.n_days, np.nan)
for i, d in enumerate(P.days):
    k = (bd == d) & (hm < (1300 if d in HALF else 1600)); c, h = b.close.to_numpy()[k], hm[k]
    px = c[np.searchsorted(h, bars) - 1]                                          # last 1-min close before the bar close
    before[i], after[i] = (px / px[bars.index(950)] - 1) * 100, (c[-1] / px - 1) * 100
    if d in HALF: before[i, np.array(bars) >= 1300] = after[i, np.array(bars) >= 1300] = np.nan
    if d in TRUNC: after[i] = np.nan
    full[i] = after[i, bars.index(950)]
dt = pd.read_csv(Path(P.a["tod"].filename).parent / "spy_daytypes.csv").set_index("date").spy_950_close_pct.reindex(P.days).to_numpy()
ok = np.isfinite(full); res["my_950_close_vs_daytype_file_max_abs_diff_normal_days"] = float(np.nanmax(np.abs(full - dt)[ok & ~np.isin(P.days, list(HALF))]))
relab = lambda x: np.where(x > .3, "up", np.where(x < -.3, "down", "flat"))
res["odd_days"] = {d: [str(P.daytype[i]), None if not ok[i] else round(float(full[i]), 3), round(float(dt[i]), 3)] for i, d in enumerate(P.days) if d in HALF | TRUNC}
BADDAY = np.isin(P.days, list(HALF | TRUNC)); before, after = before.ravel(), after.ravel()
UP = P.daytype == "up"; IAPR = int(np.flatnonzero(P.days == APR7)[0])
# --- control table per (exit, floor): mean short R of the whole universe at that date and bar
adv = np.asarray(a["adv20"]); C = {}
def ctrl(g, f):
    if (g, f) not in C:
        s = n = 0
        for lo in range(0, P.n, 4_000_000):
            k = lo + np.flatnonzero(adv[lo:lo + 4_000_000] >= f); v = P.r(g, k); o = np.isfinite(v)
            s = s + np.bincount(cell[k[o]], v[o], NC); n = n + np.bincount(cell[k[o]], minlength=NC)
        C[g, f] = np.where(n > 0, s / np.maximum(n, 1), np.nan)
    return C[g, f]
ctxc = {}
def picks(s):
    lo, hi = WINDOWS[s["window"]]; m = (tod >= lo) & (tod <= hi)
    for c in s["conds"]:
        if c[0] in CONTEXT:
            if tuple(c) not in ctxc: ctxc[tuple(c)] = np.packbits(_cmp(a[c[0]], c[1], np.float16(c[2])))
            m &= np.unpackbits(ctxc[tuple(c)], count=P.n).astype(bool)
    k = np.flatnonzero(m); k = k[adv[k] >= s["min_adv"]]
    for c in s["conds"]:
        if c[0] not in CONTEXT: k = k[_cmp(a[c[0]][k].astype(np.float32), c[1], np.float32(np.float16(c[2])))]
    return P.first(k)

pool = pd.read_csv(Path(__file__).parents[3] / "gen_pool_1222/pool.csv"); pool = pool[pool.side == "short"]
rows, tr = [], []
for q in pool.itertuples():
    s = json.loads(q.spec_json); k = picks(s); r = P.r(q.geom, k); o = np.isfinite(r); k, r = k[o], r[o]
    ce, d = cell[k], day[k]; ct = ctrl(q.geom, s["min_adv"])
    upctx = any(c[0] in CONTEXT and c[1] == ">" for c in s["conds"])
    grp = "six" if q.pool_id in SIX else ("upctx22" if upctx else "other83")
    t = pd.DataFrame(dict(d=d, cell=ce, r=r, c=ct[ce], after=after[ce], before=before[ce])); t["pid"], t["grp"] = q.pool_id, grp
    w = np.array([lo_ok for lo_ok in [(np.array(bars) >= WINDOWS[s["window"]][0]) & (np.array(bars) <= WINDOWS[s["window"]][1])]])[0]
    T = ct.reshape(P.n_days, NS)[:, w]; A = after.reshape(P.n_days, NS)[:, w]
    row = dict(pool_id=q.pool_id, grp=grp, window=q.window, geom=q.geom, min_adv=s["min_adv"], pool_n=q.all_n)
    row.update({f"all_{x}": y for x, y in stats(r, d).items()})
    row["all_after"], row["all_before"] = t.after.mean(), t.before.mean()
    for tag, dm in (("up", UP), ("upx", UP & (np.arange(P.n_days) != IAPR))):       # upx = up days without 2025-04-07
        u = t[dm[t.d]]; x = stats(u.r, u.d); e = stats(u.r - u.c, u.d)
        row.update({f"{tag}_{m}": x.get(m) for m in ("n", "days", "avg", "t", "wo_best", "best_share")})
        base = np.nanmean(T[dm])                                                 # random short, any up day, any bar of the window
        row.update({f"{tag}_after": u.after.mean(), f"{tag}_before": u.before.mean(), f"{tag}_after_dayeq": u.groupby("d").after.mean().mean(),
                    f"{tag}_after_base": np.nanmean(A[dm]), f"{tag}_ctrl": u.c.mean(), f"{tag}_ctrl_t": stats(u.c, u.d).get("t"), f"{tag}_excess": e.get("avg"),
                    f"{tag}_excess_t": e.get("t"), f"{tag}_excess_wo_best": e.get("wo_best"), f"{tag}_base": base, f"{tag}_timing": u.c.mean() - base})
    rows.append(row); t = t[UP[t.d]]; tr.append(t)
S = pd.DataFrame(rows); S.round(4).to_csv(OUT / "p2a_by_setup.csv", index=False)
T = pd.concat(tr); res["n_repro_mismatch_vs_pool(new day adds a few)"] = int((S.all_n - S.pool_n).abs().gt(0.02 * S.pool_n + 5).sum())
# --- groups
G = []
num = ["avg", "after", "before", "after_dayeq", "after_base", "base", "timing", "ctrl", "excess"]
for tag in ("up", "upx"):
    for g in ("six", "upctx22", "other83", "rest105"):
        x = S[S.grp != "six"] if g == "rest105" else S[S.grp == g]; x = x[x[f"{tag}_n"] > 0]
        y = T[(T.grp != "six") if g == "rest105" else (T.grp == g)]; y = y[y.d != IAPR] if tag == "upx" else y
        e = stats(y.r - y.c, y.d); p = stats(y.r, y.d)
        G.append(dict(days=tag, grp=g, setups=len(x), **{f"mean_{m}": x[f"{tag}_{m}"].mean() for m in num}, median_after=x[f"{tag}_after"].median(),
            median_ctrl=x[f"{tag}_ctrl"].median(), median_excess=x[f"{tag}_excess"].median(), excess_pos=int((x[f"{tag}_excess"] > 0).sum()), ctrl_pos=int((x[f"{tag}_ctrl"] > 0).sum()),
            trades=len(y), pooled_avg=p["avg"], pooled_t=p["t"], pooled_ctrl=y.c.mean(), pooled_ctrl_t=stats(y.c, y.d)["t"], pooled_excess=e["avg"], pooled_excess_t=e["t"], pooled_excess_wo_best=e["wo_best"]))
G = pd.DataFrame(G); G.round(4).to_csv(OUT / "p2a_groups.csv", index=False)
# --- regressions across setups (>= 30 up-day trades), equal weight; OLS with HC1 t
def ols(y, X):
    X = np.column_stack([np.ones(len(y)), *X]); I = np.linalg.inv(X.T @ X); b_ = I @ X.T @ y; e = y - X @ b_
    V = I @ (X.T * e**2) @ X @ I * len(y) / (len(y) - X.shape[1])
    return dict(b=b_.round(4).tolist(), t=(b_ / np.sqrt(np.diag(V))).round(2).tolist(), r2=round(float(1 - (e**2).sum() / ((y - y.mean())**2).sum()), 3))
reg = {}
for tag in ("up", "upx"):
    x = S[S[f"{tag}_n"] >= 30]; y, A = x[f"{tag}_avg"].to_numpy(), x[f"{tag}_after"].to_numpy()
    def sp(u, v): z = spearmanr(u, v); return [round(float(z[0]), 3), float(f"{z[1]:.2g}")]
    z = x[x.grp != "other83"]; z1, z2 = z[z.grp == "six"], z[z.grp == "upctx22"]
    reg[tag] = dict(setups=len(x), avg_on_after=ols(y, [A]), avg_on_after_plus_six_dummy=ols(y, [A, (x.grp == "six").to_numpy(float)]),
        spearman_avg_after=sp(y, A), spearman_avg_after_without_six=sp(x[x.grp != "six"][f"{tag}_avg"], x[x.grp != "six"][f"{tag}_after"]),
        spearman_avg_after_within_28=sp(z[f"{tag}_avg"], z[f"{tag}_after"]), spearman_ctrl_after=sp(x[f"{tag}_ctrl"], A), spearman_excess_after=sp(x[f"{tag}_excess"], A),
        spearman_avg_ctrl=sp(y, x[f"{tag}_ctrl"]), spearman_avg_excess=sp(y, x[f"{tag}_excess"]),
        var_share_of_avg={m: round(float(np.cov(y, x[f"{tag}_{m}"])[0, 1] / y.var(ddof=1)), 3) for m in ("base", "timing", "excess")},
        **{f"p_six_vs_22_{m}": float(f"{mannwhitneyu(z1[f'{tag}_{m}'], z2[f'{tag}_{m}'])[1]:.2g}") for m in ("after", "ctrl", "excess")},
        **{f"p_28_vs_83_{m}": float(f"{mannwhitneyu(z[f'{tag}_{m}'], x[x.grp == 'other83'][f'{tag}_{m}'])[1]:.2g}") for m in ("after", "ctrl", "excess")})
res["regressions"] = reg
# --- six without half days / truncated days
sx = []
for i in SIX + ["group six", "group upctx22", "group other83"]:
    y = T[T.pid == i] if i in SIX else T[T.grp == i[6:]]; y = y[~BADDAY[y.d]]; x = stats(y.r, y.d)
    sx.append(dict(id=i, n=len(y), avg=x["avg"], after=y.after.mean(), ctrl=y.c.mean(), excess=(y.r - y.c).mean()))
res["up_days_without_6_odd_days"] = pd.DataFrame(sx).round(4).to_dict("records")
res["odd_day_share_of_up_trades"] = round(float(BADDAY[T.d].mean()), 4)
# --- check of my control table against common.control
j = np.random.default_rng(0).choice(P.n, 200); res["ctrl_check_max_err"] = float(np.nanmax(np.abs(P.control("t1s1", j) - ctrl("t1s1", 95e6)[cell[j]])))
res["seconds"] = round(time.time() - T0); (OUT / "p2a_summary.json").write_text(json.dumps(res, indent=1, default=float))
pd.to_pickle(T, sys.argv[1]) if len(sys.argv) > 1 else None
pd.set_option("display.width", 250); print(json.dumps(res, indent=1, default=float)); print(G.round(3).T.to_string())
print(S[S.grp != "other83"].sort_values("grp").round(3)[["pool_id", "grp"] + [f"{t}_{m}" for t in ("up", "upx") for m in ("n", "avg", "t", "after", "before", "ctrl", "excess", "excess_t")]].to_string())
