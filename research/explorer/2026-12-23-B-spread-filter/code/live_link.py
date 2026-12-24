"""B3 task 5 (descriptive, no config): does the FIT spread of a generator rule (2-year screen, to 2025-12-31) go with its Live avg R?
Live = arena journals (no Graveyard), run 1 'paper', closed lots, LR8 R, identical signals across accounts once (as upshort_1222/live_fetch.py),
sessions to 2026-12-22. Screen and Live are shown side by side, never blended.
    B3_PANEL=<panel> MCF_ROOT=<trunk> python live_link.py <dir with <branch>.db> <results dir>
Educational only - not financial advice."""
import json, os, sqlite3, sys, glob
import yaml
from common import *                                                              # Panel, SC, day_stats, Spec
from scipy.stats import spearmanr, rankdata
from mcf.config import load_config
from mcf.costs import cost_r_lr8
from mcf.research.generator.apply import spec_from_cfg
from mcf.research.shadow_calib import BRANCHES

J, OUT, ROOT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(os.environ.get("MCF_ROOT", "/home/user/trunk"))
LAST, ARENA, TZ = "2026-12-22", "2026-12-02", "America/New_York"
B = 4000; rng = np.random.default_rng(20261223); info = {}
os.chdir(ROOT)

# ---------- live lots
parts = []
for acct, br in BRANCHES.items():
    if acct == "graveyard": continue
    con = sqlite3.connect(f"file:{J / (br + '.db')}?mode=ro", uri=True)
    x = pd.read_sql("SELECT t.id, strategy, symbol, side, date, entry_time, exit_time, entry, stop, target, exit, exit_reason, shares, pnl, pnl_adj,"
                    " r_multiple FROM trades t JOIN runs r ON r.id=t.run_id WHERE t.run_id=1 AND r.kind='paper' AND exit_time IS NOT NULL", con)
    con.close(); x["acct"] = acct; parts.append(x)
T = pd.concat(parts, ignore_index=True)
T["entry_time"] = pd.to_datetime(T.entry_time, utc=True, format="mixed").dt.tz_convert(TZ); T["date"] = T.entry_time.dt.strftime("%Y-%m-%d")
T = T[T.date <= LAST].reset_index(drop=True); T["r"] = cost_r_lr8(T, load_config()).astype(float); T = T[T.r.notna()]
T["k"] = T.strategy + "|" + T.symbol + "|" + T.date + "|" + T.entry_time.dt.strftime("%H:%M")
order = {a: i for i, a in enumerate(BRANCHES)}
T = T.sort_values("acct", key=lambda s: s.map(order), kind="stable").drop_duplicates("k").reset_index(drop=True)
info["live"] = dict(lots=len(T), first=T.date.min(), last=T.date.max(), sessions=int(T.date.nunique()), setups=int(T.strategy.nunique()), avg=float(T.r.mean()))

# ---------- specs (latest config of every account)
specs, stored = {}, {}
for f in sorted(glob.glob("config/account_*.yaml")) + ["config/default.yaml"]:
    for k, v in ((yaml.safe_load(open(f)) or {}).get("strategies") or {}).items():
        s = spec_from_cfg(v) if isinstance(v, dict) else None
        if s is None: continue
        assert k not in specs or specs[k].key() == s.key(), k
        specs[k] = s; stored[k] = (v["gen"].get("screen") or {}).get("train") or {}
info["specs_in_config"] = len(specs)
info["GEN_live_without_spec"] = int(sum(k.startswith("GEN-") and k not in specs for k in T.strategy.unique()))

# ---------- live per setup; excess = lot R minus the same-day mean of all OTHER setups' lots (all, and same side)
ld = np.array(sorted(T.date.unique())); di = {d: i for i, d in enumerate(ld)}; T["d"] = T.date.map(di); nd = len(ld)
def daysum(q): return np.bincount(q.d, minlength=nd).astype(float), np.bincount(q.d, q.r, minlength=nd)
TOT = {0: daysum(T), 1: daysum(T[T.side > 0]), -1: daysum(T[T.side < 0])}
rows, LN, LS, LX, LXS = [], [], [], [], []
for k, q in T.groupby("strategy"):
    if k not in specs: continue
    n, s = daysum(q); sd = 1 if specs[k].side == "long" else -1; assert (np.sign(q.side) == sd).all(), k
    x = []
    for w in (0, sd):
        a, b = TOT[w]; oth = np.where(a - n > 0, (b - s) / np.where(a - n > 0, a - n, 1), 0); x.append(s - n * oth)
    rows.append(k); LN.append(n); LS.append(s); LX.append(x[0]); LXS.append(x[1])
LN, LS, LX, LXS = map(np.array, (LN, LS, LX, LXS)); L = day_stats(LN, LS).add_prefix("live_"); L.insert(0, "setup", rows)
L["live_x_all"], L["live_x_side"] = LX.sum(1) / LN.sum(1), LXS.sum(1) / LN.sum(1)
info["gen_with_any_live"] = len(L); g = ((L.live_n >= 30) & (L.live_days >= 8)).to_numpy(); info["gen_30x8"] = int(g.sum())
info["dropped_thin"] = {"setups": int((~g).sum()), "lots": int(L.live_n[~g].sum()), "avg_lot": float(LS[~g].sum() / LN[~g].sum())}
L = L[g].reset_index(drop=True); LN, LS, LX, LXS = LN[g], LS[g], LX[g], LXS[g]

# ---------- 2-year screen FIT
P = Panel(); fi = np.flatnonzero(P.fit); N, S = np.zeros((len(L), len(fi))), np.zeros((len(L), len(fi))); chk = []
for i, k in enumerate(L.setup):
    s = specs[k]; ix = SC.first_rows(P.sd, SC.spec_mask_idx(P, s)); r = P.r(s.side, s.geom, ix).astype(float); ok = np.isfinite(r); r0 = P.r(s.side, s.geom, ix, lr8=False)
    N[i] = np.bincount(P.day[ix[ok]], minlength=P.n_days)[fi]; S[i] = np.bincount(P.day[ix[ok]], r[ok], minlength=P.n_days)[fi]
    w = ok & P.fit[P.day[ix]]; chk.append((stored[k].get("n"), int(w.sum()), stored[k].get("exp_r"), float(r0[w].mean())))
F = day_stats(N, S).add_prefix("fit_"); D = pd.concat([L[["setup"]], F, L.drop(columns="setup")], axis=1)
D.insert(1, "side", [specs[k].side for k in D.setup]); D.insert(2, "geom", [specs[k].geom for k in D.setup]); D["fit_per_day"] = D.fit_n / len(fi)
c = pd.DataFrame(chk, columns=["n0", "n1", "e0", "e1"]).astype(float); D["stored_train_n"], D["stored_train_exp"] = c.n0, c.e0
info["parity_vs_stored_train"] = dict(n_ratio_median=float((c.n1 / c.n0).median()), n_ratio_q=[float(x) for x in (c.n1 / c.n0).quantile([.1, .9])], exp_rho=float(spearmanr(c.e0, c.e1, nan_policy="omit")[0]), exp_mean_diff=float((c.e1 - c.e0).mean()))
el = (D.fit_n >= 60) & (D.fit_days >= 20) & D.fit_per_day.between(1, 40); D["prereg_eligible"] = el

# ---------- Spearman
ME = {"best-day share (FIT total>0 only)": "fit_share", "eff days": "fit_eff", "equal-day avg": "fit_eq", "avg w/o top 2 days": "fit_wo2", "day t": "fit_t", "avg R (reference)": "fit_avg", "trades (reference)": "fit_n"}
YS = {"live avg R": "live_avg", "live - same-day arena": "live_x_all", "live - same-day same-side arena": "live_x_side", "live avg w/o best day": "live_wo1"}
rho = lambda a, b: float(np.corrcoef(rankdata(a), rankdata(b))[0, 1])
def one(a, b, idx):
    n = len(a); d = np.array([rho(a[j], b[j]) for j in rng.integers(0, n, (B, n))]); return dict(n=n, rho=rho(a, b), lo=float(np.nanpercentile(d, 2.5)), hi=float(np.nanpercentile(d, 97.5)))
post = ld >= ARENA; res = []
W = np.stack([np.bincount(rng.integers(0, nd, nd), minlength=nd) for _ in range(1000)]).astype(float)       # live days drawn jointly
da, db = W @ LN.T, W @ LS.T; DR = np.where(da > 0, db / np.where(da > 0, da, 1), np.nan)
for grp, m in (("all", np.ones(len(D), bool)), ("long", (D.side == "long").to_numpy()), ("short", (D.side == "short").to_numpy())):
    for a, x in ME.items():
        for b, y in YS.items():
            j = np.flatnonzero(m & D[x].notna().to_numpy() & D[y].notna().to_numpy())
            r = one(D[x].to_numpy()[j], D[y].to_numpy()[j], j); r.update(group=grp, measure=a, live=b)
            if y == "live_avg":                                                    # day noise: sd of rho when live days are redrawn
                r["sd_live_days"] = float(np.nanstd([rho(D[x].to_numpy()[j][f], v[f]) for v in DR[:, j] for f in [np.isfinite(v)]]))
                if x not in ("fit_t",):                                           # beyond FIT day t (rank residuals)
                    R = [rankdata(D[q].to_numpy()[j]) for q in (x, y, "fit_t")]; A = np.c_[np.ones(len(j)), R[2]]
                    e = [v - A @ np.linalg.lstsq(A, v, rcond=None)[0] for v in R[:2]]; r["partial_t"] = float(np.corrcoef(*e)[0, 1])
            res.append(r)
R = pd.DataFrame(res)[["group", "measure", "live", "n", "rho", "lo", "hi", "sd_live_days", "partial_t"]]
# windows around ARENA-U2 (12-02): live avg by period, >= 30 lots on >= 8 sessions inside the period
per = []
for lab, w in (("before 12-02", ~post), ("from 12-02", post)):
    n, s = LN[:, w], LS[:, w]; a = n.sum(1); ok = (a >= 30) & ((n > 0).sum(1) >= 8)
    for x in ("fit_share", "fit_eff", "fit_eq", "fit_wo2", "fit_t"):
        j = np.flatnonzero(ok & D[x].notna().to_numpy())
        if len(j) >= 8: per.append(dict(window=lab, measure=x, **one(D[x].to_numpy()[j], (s.sum(1)[j] / a[j]), j), live_mean=float((s.sum(1)[j] / a[j]).mean())))
# groups
def grp(j):
    j = np.flatnonzero(j)
    if not len(j): return dict(setups=0)
    p = day_stats(LN[j].sum(0)[None], LS[j].sum(0)[None]).iloc[0]; q = day_stats(N[j].sum(0)[None], S[j].sum(0)[None]).iloc[0]
    o = dict(setups=len(j), live_mean_of_setups=float(D.live_avg.iloc[j].mean()), live_pos=float((D.live_avg.iloc[j] > 0).mean()), fit_mean_of_setups=float(D.fit_avg.iloc[j].mean()))
    for l, z in (("live", p), ("fit", q)): o.update({f"{l}_pooled_{a}": float(z[a]) for a in ("n", "days", "avg", "t", "wo1", "share")})
    return o
sh = D.fit_share; G = {"all": grp(D.setup.notna()), "long": grp(D.side == "long"), "short": grp(D.side == "short"), "FIT avg>0": grp(D.fit_avg > 0), "FIT avg<=0": grp(D.fit_avg <= 0)}
for sd in ("long", "short"):
    med = sh[D.side == sd].median(); G[f"{sd}: share below median {med:.2f}"] = grp((D.side == sd) & (sh <= med)); G[f"{sd}: share above median"] = grp((D.side == sd) & (sh > med))
G.update({"F1 share<50%": grp(sh < .5), "F1 fail (FIT total>0)": grp(sh >= .5), "F2 share<20%": grp(sh < .2), "F3 wo2>0": grp(D.fit_wo2 > 0), "F4 eq>0": grp(D.fit_eq > 0), "F5 eff>=60": grp(D.fit_eff >= 60)})
info["n_share_defined"] = int(sh.notna().sum()); info["prereg_eligible"] = int(el.sum())
info["fit_measure_median"] = {x: D.groupby("side")[x].median().round(4).to_dict() for x in ("fit_share", "fit_eff", "fit_eq", "fit_wo2", "fit_t", "fit_avg", "fit_n")}
info["lots_by_window"] = {l: dict(lots=int(LN[:, a].sum()), avg=float(LS[:, a].sum() / LN[:, a].sum())) for l, a in (("to 11-11", ld < "2026-11-12"), ("11-12..11-20", (ld >= "2026-11-12") & (ld < "2026-11-23")), ("11-23..12-01", (ld >= "2026-11-23") & ~post), ("12-02..12-22", post))}
se = np.sqrt(((LS - LN * D.live_avg.to_numpy()[:, None]) ** 2).sum(1)) / LN.sum(1); v = D.live_avg.var(ddof=1); info["live_noise"] = dict(sd_between=float(v ** .5), median_se=float(np.median(se)), reliability_est=float(max(0, 1 - (se ** 2).mean() / v)))
D.round(4).to_csv(OUT / "live_link_setups.csv", index=False); R.round(4).to_csv(OUT / "live_link_spearman.csv", index=False)
json.dump(dict(info=info, windows=per, groups=G), open(OUT / "live_link.json", "w"), indent=1)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
print(json.dumps(info, indent=0)); print(R.round(3).to_string()); print(pd.DataFrame(per).round(3).to_string()); print(pd.DataFrame(G).T.round(3).to_string())
