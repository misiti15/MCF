"""B14 skeptic 2 (statistics), Part 2: serial correlation, block ranges, Holm, robust versions, power, quiet-loud with controls, placebos. Everything but the plain rebuild is POST HOC. Educational only - not financial advice."""
import numpy as np, pandas as pd, lib, warnings
from scipy import stats as ss
warnings.filterwarnings("ignore"); RG = {}; out = []
def load():
    P = []
    for rg in ("old", "new"):
        e = lib.events(rg); d = lib.attach(e, rg, opened=True); s = lib.sig(rg); z = np.load(lib.D / f"out_{rg}.npz", allow_pickle=True); h = (z["r60"] - s["beta"][:, :, None] * z["r60"][0][None]) * 1e4; RG[rg] = dict(h=h, elig=s["elig"], T=len(s["days"]), per=lib.period(s["days"]), days=s["days"])
        r = np.array(np.load(lib.D / f"cube_{rg}_h.npy", mmap_mode="r")[0, s["U"]], float); l = np.array(np.load(lib.D / f"cube_{rg}_l.npy", mmap_mode="r")[0, s["U"]], float); v = pd.Series(np.log(np.nanmax(r, 1) / np.nanmin(l, 1))); d["yv"] = v.shift(1).to_numpy()[d.t]; d["v20"] = v.shift(1).rolling(20).mean().to_numpy()[d.t]; d["pc"] = s["pc"][d.i, d.t]; d["rvol"] = s["rvol"][d.i, d.t, d.k]; P.append(d)
    d = pd.concat(P, ignore_index=True); assert not d.date.between("2024-11-01", "2025-02-28").any(); return d
d = load(); d["n60"] = d.h60 - d.cost_h; d["SP"] = np.where(d.per == "RECENT", "RECENT", "FIT+CHECK")
def nw(x, L):
    e = x - x.mean(); n = len(x); return np.sqrt((e @ e + 2 * sum((1 - j / (L + 1)) * (e[j:] @ e[:-j]) for j in range(1, L + 1))) / n / n)
def boot(x, L, B=5000):
    n = len(x); g = np.random.default_rng(L); i = (g.integers(0, n, (B, -(-n // L)))[:, :, None] + np.arange(L)).reshape(B, -1)[:, :n] % n; return x[i].mean(1)
print("== primary score, day means (quiet)"); H = {}
for (p, v), x in d[d.tape == 0].groupby(["SP", "ev"]):
    g = lib.daily(x, "h60"); m = g["mean"].to_numpy(); n = len(m); mu = m.mean(); se = m.std(ddof=1) / n ** .5; c = lib.daily(x, "cost_h")["mean"].mean(); ac = [np.corrcoef(m[j:], m[:-j])[0, 1] for j in (1, 2, 5)]; lb = n * (n + 2) * sum(np.corrcoef(m[j:], m[:-j])[0, 1] ** 2 / (n - j) for j in range(1, 11)); bs = {L: boot(m, L) for L in (5, 10, 20)}; smax = max(se, nw(m, 10), *(b.std() for b in bs.values()))
    s = x.groupby("date").h60.agg(["sum", "size"]); tw = s["sum"].sum() / s["size"].sum(); twse = np.sqrt(((s["sum"] - tw * s["size"]) ** 2).sum()) / s["size"].sum(); w = x.assign(w=x.h60.clip(*x.h60.quantile([.01, .99]))); w5 = x.assign(w=x.h60.clip(*x.h60.quantile([.05, .95]))); a, b5 = lib.score(w, "w"), lib.score(w5, "w")
    md = x.groupby("date").h60.agg(["median", "size"]); md = md[md["size"] >= 3]["median"]; dw = np.clip(m, *np.quantile(m, [.01, .99])); q = np.sort(m)[::-1]; z975 = 1.96
    sr = ss.wilcoxon(m).pvalue; f = g.assign(yr=g.index.str[:4])
    H[p, v] = 2 * ss.norm.sf(mu / smax if mu > 0 else -mu / smax)
    out.append(dict(period=p, event=v, n=int(g["size"].sum()), days=n, mean=mu, t=mu / se, wo_best=q[1:].mean(), wo_worst=q[:-1].mean(), best_share=q[0] / q.sum() if mu > 0 else np.nan, ac1=ac[0], ac2=ac[1], ac5=ac[2], LB10_p=ss.chi2.sf(lb, 10), se=se, se_nw10=nw(m, 10), se_b5=bs[5].std(), se_b10=bs[10].std(), se_b20=bs[20].std(), hi95=mu + z975 * se, hi95_worst_se=mu + z975 * smax, hi95_holm3=mu + 2.394 * smax, cost=c, tw=tw, tw_t=tw / twse, tw_hi=tw + 1.96 * twse, wins1=a["mean"], wins1_t=a["t"], wins5=b5["mean"], wins5_t=b5["t"], median_event=x.h60.median(), day_median=md.mean(), day_median_t=lib.tstat(md)[1], day_wins=dw.mean(), day_wins_t=lib.tstat(dw)[1], med_of_days=np.median(m), wilcoxon_p=sr, tw_minus_day=tw - mu, power_true_eq_cost=ss.norm.cdf(c / smax - 1.96), visible80=3.25 * smax / 1.0))
o = pd.DataFrame(out); print(o.set_index(["period", "event"]).T.round(3).to_string()); o.round(4).to_csv(lib.RES / "sk2_events.csv", index=False)
for p in ("FIT+CHECK", "RECENT"): print("Holm with the largest SE", p, {k: round(v, 3) for k, v in lib.holm({v: H[p, v] for v in "ABC"}).items()})
# concentration of events: effective number of days, corr day size and day mean
for (p, v), x in d[d.tape == 0].groupby(["SP", "ev"]): g = x.groupby("date").h60.agg(["size", "mean"]); print("size", p, v, "effective days", round(g["size"].sum() ** 2 / (g["size"] ** 2).sum()), "of", len(g), "| top 10% days hold", round(g["size"].nlargest(len(g) // 10).sum() / g["size"].sum(), 2), "| corr(size, mean)", round(g["size"].corr(g["mean"]), 3))
print("== quiet minus loud with controls (weighted day-clustered OLS)"); QL = []
def ols(y, X, cl, W=None):
    X = np.asarray(X, float); w = np.ones(len(y)) if W is None else W; XtX = np.linalg.pinv((X * w[:, None]).T @ X); b = XtX @ (X.T @ (w * y)); e = (y - X @ b) * w; u, c = np.unique(cl, return_inverse=True); S = np.zeros((len(u), X.shape[1])); np.add.at(S, c, X * e[:, None]); return b[0], np.sqrt((XtX @ S.T @ S @ XtX)[0, 0])
for (p, v), x in d[d.tape.isin([0, 2])].groupby(["SP", "ev"]):
    q = (x.tape == 0).to_numpy(float); D = lambda s: pd.get_dummies(s).to_numpy(float); y = x.h60.to_numpy(); zc = lambda s: ((s - s.mean()) / s.std()).fillna(0).to_numpy(); yc = x.h60.clip(*x.h60.quantile([.01, .99])).to_numpy(); cnt = x.groupby(["date", "tape"]).h60.transform("size").to_numpy()
    base = D(x.k.astype(str) + x.side.astype(str)); ctl = np.c_[zc(x.beta), zc(x.atr / x.pc), zc(np.log(x.adv)), zc(x.rvol.clip(0, 10)), zc(x.yv), zc(x.v20)]; mon = D(x.date.str[:7])
    for nm, X, yy, W in (("slot x side", base, y, None), ("+ month", np.c_[base, mon[:, 1:]], y, None), ("+ month + stock + past vol", np.c_[base, mon[:, 1:], ctl], y, None), ("same, clipped 1/99", np.c_[base, mon[:, 1:], ctl], yc, None), ("slot x side, day-weighted", base, y, 1 / cnt)): b, s = ols(yy, np.c_[q, X], x.date.to_numpy(), W); QL.append(dict(period=p, event=v, spec=nm, diff=b, se=s, t=b / s, lo=b - 1.96 * s, hi=b + 1.96 * s))
    u = x.groupby("tape").agg(short=("side", lambda s: (s < 0).mean()), beta=("beta", "mean"), rvol=("rvol", "median"), yv=("yv", "mean"), v20=("v20", "mean"), absmove=("h60", lambda s: s.abs().mean()), abs_med=("h60", lambda s: s.abs().median()), cost=("cost_h", "mean"), k=("k", "mean")); print(p, v, u.round(4).to_dict("index"))
ql = pd.DataFrame(QL); print(ql.round(2).to_string()); ql.round(3).to_csv(lib.RES / "sk2_quiet_loud.csv", index=False)
print("== placebos on quiet cells"); PL = []; g0 = np.random.default_rng(5)
for sp, rgs in (("FIT+CHECK", "old"), ("RECENT", "new")):
    G = RG[rgs]; x = d[(d.SP == sp) & (d.tape == 0)]; qd = np.sort(x.t.unique())
    # A: shift days: same stocks, sides and slot, outcome of another quiet-label day j quiet days away
    for v in "ABC":
        y = x[x.ev == v]; obs = lib.score(y)["mean"]; sh = []; pos = {t: n for n, t in enumerate(qd)}; n0 = y.t.map(pos).to_numpy()
        for j in [*range(-25, 0), *range(1, 26)]: r = y.side.to_numpy() * G["h"][y.i.to_numpy(), qd[(n0 + j) % len(qd)], y.k.to_numpy()]; sh.append(lib.score(y.assign(h60=r).dropna(subset=["h60"]))["mean"])
        # B: sides shuffled inside day x slot; C: a random eligible stock of the same day, slot and side
        f = y.sort_values(["t", "k"]); cell = f.groupby(["t", "k"]).ngroup().to_numpy(); raw = (f.side * f.h60).to_numpy(); sd = f.side.to_numpy(); sf, rs = [], []
        el = {c: np.flatnonzero(G["elig"][:, a, b] & np.isfinite(G["h"][:, a, b])) for c, a, b in f.assign(c=cell).drop_duplicates("c")[["c", "t", "k"]].itertuples(index=False)}
        for _ in range(200): o_ = np.lexsort((g0.random(len(f)), cell)); sf.append(lib.score(f.assign(h60=sd[o_] * raw))["mean"])
        for _ in range(100): ii = np.empty(len(f), int); b = np.r_[0, np.flatnonzero(np.diff(cell)) + 1, len(f)]; [ii.__setitem__(slice(b[c], b[c + 1]), g0.choice(el[c], b[c + 1] - b[c])) for c in range(len(b) - 1)]; rs.append(lib.score(f.assign(h60=sd * G["h"][ii, f.t.to_numpy(), f.k.to_numpy()]))["mean"])
        for nm, z in (("days shifted 1-25 quiet days", sh), ("sides shuffled in day x slot", sf), ("random eligible stock", rs)): z = np.array(z); PL.append(dict(period=sp, event=v, placebo=nm, observed=obs, placebo_mean=z.mean(), placebo_sd=z.std(), p_two_sided=(1 + (abs(z - z.mean()) >= abs(obs - z.mean())).sum()) / (1 + len(z))))
pl = pd.DataFrame(PL); print(pl.round(3).to_string()); pl.round(4).to_csv(lib.RES / "sk2_placebo.csv", index=False)
# the largest-t cells: day-sign flips, max |t| over the 6 side cells (and x 2 columns)
x = d[(d.tape == 0) & (d.SP == "FIT+CHECK")]; M = {}
for (v, s), y in x.groupby(["ev", "side"]):
    for c in ("h60", "h55", "x60"): M[f"{v}{'L' if s > 0 else 'S'} {c}"] = lib.daily(y.dropna(subset=[c]), c)["mean"]
M = pd.DataFrame(M).sort_index(); t = M.mean() / (M.std() / M.notna().sum() ** .5); X = np.nan_to_num((M - M.mean()).to_numpy()); n = M.notna().sum().to_numpy(); sdv = M.std().to_numpy()
W = g0.choice([-1, 1], (5000, len(M))); mx = np.abs(W @ X / np.sqrt(n) / sdv); C60 = [i for i, c in enumerate(M) if "h60" in c]; C2 = [i for i, c in enumerate(M) if "x60" not in c]; print("side cells t", t.round(2).to_dict()); print("family-wise p of A short h60 over the 6 side cells", (mx[:, C60].max(1) >= abs(t["AS h60"])).mean(), "| over 12 (60m and 15:55)", (mx[:, C2].max(1) >= abs(t["AS h60"])).mean(), "| A short 15:55 over 12", (mx[:, C2].max(1) >= abs(t["AS h55"])).mean())
