"""B14 Part 1: can a flat rest of day be known at the decision (1a, 1b), and do stocks shrink with SPY on quiet tapes (1c)? Definitions = PREREG.md; rows marked post hoc are not in it.
Outcome = SPY open of bar kc+1 -> 15:55 open (r55 row 0). Writes results/t1_*.csv. B14_DATA=<scratch> python t1_known.py . Educational only - not financial advice."""
import numpy as np, pandas as pd, lib
from scipy.optimize import minimize
from scipy.stats import rankdata
assert (lib.RES / "frozen.json").exists(); FLAT, BL, NBOOT = .003, 10, 5000; rng = np.random.default_rng(14)
def load(rg):
    z = np.load(lib.D / f"sig_{rg}.npz", allow_pickle=True); q = np.load(lib.D / f"out_{rg}.npz", allow_pickle=True); M = pd.read_pickle(lib.D / f"meta_{rg}.pkl"); U = z["U"]; days = z["days"]; assert (days == q["days"]).all()
    assert not ((days >= "2024-11-01") & (days <= "2025-02-28")).any(), "locked block"
    per = lib.period(days); tape = z["tape"].astype(int); r60, r55, entry = q["r60"], q["r55"], q["entry"]; o, h, l, c = (np.array(np.load(lib.D / f"cube_{rg}_{n}.npy", mmap_mode="r")[0, U], float) for n in "ohlc")
    op = (np.nanmax(h[:, :4], 1) - np.nanmin(l[:, :4], 1)) / o[:, 0]; dr = pd.Series((np.nanmax(h, 1) - np.nanmin(l, 1)) / o[:, 0]); prev = dr.shift(1).to_numpy(); rat = (dr.shift(1).rolling(5).mean() / dr.shift(1).rolling(20).mean()).to_numpy()
    e = z["elig"].copy(); e[0] = False; beta = z["beta"][:, :, None]; with_ = np.isfinite(r60); e &= with_ & np.isfinite(beta)
    res = np.where(e, np.abs(r60 - beta * r60[0][None]) * 1e4, np.nan); raw = np.where(e, np.abs(r60) * 1e4, np.nan); tier = np.where(np.abs(z["gap"]) >= .2, 3, 1)[:, :, None]
    cu = np.where(e, tier * 2 * (1 / z["pf"][:, :, None] / entry + 1) + 1.4, np.nan); ch = cu + 2.2 * beta; big = np.where(e, res > ch, np.nan)
    T, K = tape.shape; d = pd.DataFrame(dict(t=np.repeat(np.arange(T), K), k=np.tile(np.arange(K), T), tape=tape.ravel(), y55=r55[0].ravel(), spy60=np.abs(r60[0]).ravel() * 1e4, move=z["spy_mv"].ravel(), rng=z["spy_rng"].ravel(), open20=np.repeat(op, K), prev=np.repeat(prev, K), ratio=np.repeat(rat, K), full=np.repeat(q["spy_950_close"], K)))
    with np.errstate(all="ignore"):
        import warnings; warnings.simplefilter("ignore")
        for n, x in dict(res60=res, raw60=raw, cost_u=cu, cost_h=ch, clears=big).items(): d[n] = np.nanmean(x, 0).ravel()
    d["nst"] = e.sum(0).ravel(); d["date"] = days[d.t]; d["per"] = per[d.t]; return d[(d.per != "") & (d.tape >= 0) & d.y55.notna()]
d = pd.concat([load("old"), load("new")], ignore_index=True); d["flat"] = (d.y55.abs() <= FLAT).astype(float); d["full_flat"] = (d.full.abs() <= FLAT).astype(float); d["q"] = (d.tape == 0).astype(float)
SETS = {"FIT": ["FIT"], "CHECK": ["CHECK"], "FIT+CHECK": ["FIT", "CHECK"], "RECENT": ["RECENT"]}
def cubes(x, cols): days = sorted(x.date.unique()); return {c: x.pivot(index="date", columns="k", values=c).reindex(days).to_numpy(float) for c in cols}, np.array(days)
def weights(T):
    """how often each day is drawn when consecutive 10-session blocks are redrawn"""
    nb = -(-T // BL); id_ = np.arange(T) // BL; w = np.stack([np.bincount(rng.integers(0, nb, nb), minlength=nb) for _ in range(NBOOT)]); return w[:, id_].astype(float)
def slotmean(w, v, m): m = m & np.isfinite(v); return (w @ np.where(m, v, 0)) / (w @ m.astype(float))
def ci(b): return np.nanpercentile(b, [2.5, 97.5])
# 1a
rows, slots = [], []
for name, P in SETS.items():
    A, days = cubes(d[d.per.isin(P)], ["tape", "flat", "y55"]); T = len(days); y, tp = A["flat"], A["tape"]; W = weights(T); one = np.ones((1, T))
    for lab, alt in (("quiet - not quiet (1a)", tp >= 1), ("quiet - loud (post hoc)", tp == 2)):
        f = lambda w: slotmean(w, y, tp == 0) - slotmean(w, y, alt); s = f(one)[0]; est = s.mean(); b = f(W).mean(1); lo, hi = ci(b); jk = f(1 - np.eye(T)).mean(1); best = jk.argmin()
        rows.append(dict(period=name, test=lab, n=int(np.isfinite(y).sum()), n_quiet=int((tp == 0).sum()), days=T, days_with_quiet=int((tp == 0).any(1).sum()), p_base=np.nanmean(y), p_quiet=slotmean(one, y, tp == 0).mean(), p_other=slotmean(one, y, alt).mean(), diff=est, lo=lo, hi=hi, t_block=est / b.std(ddof=1), wo_best_day=jk.min(), best_day=days[best], best_day_share=(est - jk.min()) / est, slots_positive=int((s > 0).sum())))
        if "1a" in lab:
            sb = f(W)
            for k in range(9): slots.append(dict(period=name, slot=lib.SLOT[k], n=int(np.isfinite(y[:, k]).sum()), n_quiet=int((tp[:, k] == 0).sum()), p_base=np.nanmean(y[:, k]), p_quiet=y[tp[:, k] == 0, k].mean(), p_not=y[tp[:, k] >= 1, k].mean(), p_loud=y[tp[:, k] == 2, k].mean(), diff=s[k], lo=ci(sb[:, k])[0], hi=ci(sb[:, k])[1], abs_move_quiet_bp=np.abs(A["y55"][tp[:, k] == 0, k]).mean() * 1e4, abs_move_not_bp=np.abs(A["y55"][tp[:, k] >= 1, k]).mean() * 1e4))
a = pd.DataFrame(rows); a.round(4).to_csv(lib.RES / "t1_a_flat.csv", index=False); print(a.round(3).to_string()); s = pd.DataFrame(slots); s.round(4).to_csv(lib.RES / "t1_a_slots.csv", index=False); print(s.round(3).to_string())
# 1b
X = ["move", "rng", "open20", "prev", "ratio", "k"]; m = d.dropna(subset=X).copy(); tr = m[m.per == "FIT"]; mu, sd = tr[X].mean(), tr[X].std(); Z = lambda x: np.c_[np.ones(len(x)), ((x[X] - mu) / sd).to_numpy()]
A_, y = Z(tr), tr["flat"].to_numpy(); nll = lambda b: (np.logaddexp(0, A_ @ b) - y * (A_ @ b)).sum(); g = lambda b: A_.T @ (1 / (1 + np.exp(-A_ @ b)) - y); r = minimize(nll, np.zeros(7), jac=g, method="BFGS"); assert np.abs(g(r.x)).max() < .1; m["p"] = 1 / (1 + np.exp(-Z(m) @ r.x))
print("logit, standardised:", dict(zip(["const"] + X, r.x.round(3)))); pd.DataFrame(dict(input=["const"] + X, coef=r.x, mean=[0, *mu], sd=[1, *sd])).round(5).to_csv(lib.RES / "t1_b_coef.csv", index=False)
def auc(s, y): n1 = y.sum(); n0 = len(y) - n1; return (rankdata(s)[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0) if n1 and n0 else np.nan
def inslot(x, c): return np.mean([auc(z_[c].to_numpy(), z_["flat"].to_numpy()) for _, z_ in x.groupby("k")])
out = []
for name in ("FIT", "CHECK", "RECENT"):
    x = m[m.per == name].reset_index(drop=True); D_ = sorted(x.date.unique()); bl = pd.Series(x.date.map({v: i // BL for i, v in enumerate(D_)})); G = [np.flatnonzero(bl == j) for j in range(bl.max() + 1)]; y_, p_, q_, k_ = (x[c].to_numpy(float) for c in ("flat", "p", "q", "k")); B = []
    for _ in range(1000): i = np.concatenate([G[j] for j in rng.integers(0, len(G), len(G))]); B.append((auc(p_[i], y_[i]), auc(q_[i], y_[i])))
    B = np.array(B); c1, c2, c3 = ci(B[:, 0]), ci(B[:, 1]), ci(B[:, 0] - B[:, 1])
    out.append(dict(period=name, n=len(x), days=len(D_), auc_model=auc(p_, y_), m_lo=c1[0], m_hi=c1[1], auc_quiet=auc(q_, y_), q_lo=c2[0], q_hi=c2[1], diff=auc(p_, y_) - auc(q_, y_), d_lo=c3[0], d_hi=c3[1], auc_clock_only_posthoc=auc(k_, y_), inslot_model_posthoc=inslot(x, "p"), inslot_quiet_posthoc=inslot(x, "q"), mean_p=p_.mean(), mean_flat=y_.mean()))
b = pd.DataFrame(out); b.round(4).to_csv(lib.RES / "t1_b_auc.csv", index=False); print(b.round(3).to_string())
e = np.quantile(m[m.per == "FIT"].p, [.2, .4, .6, .8]); m["bin"] = np.digitize(m.p, e) + 1; cal = m.groupby(["per", "bin"]).agg(n=("p", "size"), days=("date", "nunique"), predicted=("p", "mean"), flat=("flat", "mean")).reset_index(); cal.round(4).to_csv(lib.RES / "t1_b_calibration_posthoc.csv", index=False); print(cal.pivot(index="bin", columns="per", values=["n", "predicted", "flat"]).round(3).to_string())
# 1c
rows, slots = [], []; V = ["res60", "raw60", "spy60", "cost_u", "cost_h", "clears", "nst"]
for name, P in SETS.items():
    A, days = cubes(d[d.per.isin(P)], V + ["tape"]); T = len(days); tp = A["tape"]; W = weights(T); one = np.ones((1, T)); Q = {}
    for w, tag in ((one, "e"), (W, "b"), (1 - np.eye(T), "j")):
        for v in V:
            for lab, k in (("quiet", tp == 0), ("mixed", tp == 1), ("loud", tp == 2)): Q[tag, v, lab] = slotmean(w, A[v], k)
    def stat(tag):
        f = lambda v, l: Q[tag, v, l].mean(1); rs, rp, rw = (f(v, "quiet") / f(v, "loud") for v in ("res60", "spy60", "raw60")); return dict(stock_ratio=rs, spy_ratio=rp, raw_ratio=rw, elasticity=np.log(rs) / np.log(rp), gap=rs - rp, share_quiet=f("cost_h", "quiet") / f("res60", "quiet"), share_loud=f("cost_h", "loud") / f("res60", "loud"), share_diff=f("cost_h", "quiet") / f("res60", "quiet") - f("cost_h", "loud") / f("res60", "loud"))
    E_, B_, J_ = stat("e"), stat("b"), stat("j"); row = dict(period=name, days=T, slots_quiet=int((tp == 0).sum()), slots_loud=int((tp == 2).sum()), stock_slots_quiet=int(A["nst"][tp == 0].sum()), stock_slots_loud=int(A["nst"][tp == 2].sum()))
    for v in V[:-1]:
        for lab in ("quiet", "mixed", "loud"): row[f"{v}_{lab}"] = Q["e", v, lab].mean()
    for k in E_: row[k] = E_[k][0]; row[k + "_lo"], row[k + "_hi"] = ci(B_[k])
    row["t_stock_shrink"] = (E_["stock_ratio"][0] - 1) / B_["stock_ratio"].std(ddof=1); row["stock_ratio_wo_best_day"] = J_["stock_ratio"].max(); row["best_day_share"] = (J_["stock_ratio"].max() - E_["stock_ratio"][0]) / (1 - E_["stock_ratio"][0]); rows.append(row)
    for k in range(9): slots.append(dict(period=name, slot=lib.SLOT[k], n_quiet=int((tp[:, k] == 0).sum()), n_loud=int((tp[:, k] == 2).sum()), **{f"{v}_{l}": Q["e", v, l][0, k] for v in ("res60", "spy60", "cost_h") for l in ("quiet", "loud")}, stock_ratio=Q["e", "res60", "quiet"][0, k] / Q["e", "res60", "loud"][0, k], spy_ratio=Q["e", "spy60", "quiet"][0, k] / Q["e", "spy60", "loud"][0, k], share_quiet=Q["e", "cost_h", "quiet"][0, k] / Q["e", "res60", "quiet"][0, k], share_loud=Q["e", "cost_h", "loud"][0, k] / Q["e", "res60", "loud"][0, k]))
c = pd.DataFrame(rows); c.round(4).to_csv(lib.RES / "t1_c_shrink.csv", index=False); print(c.set_index("period").T.round(3).to_string()); s = pd.DataFrame(slots); s.round(4).to_csv(lib.RES / "t1_c_slots.csv", index=False); print(s.round(3).to_string())
# full-day flat (partly mechanical: the 09:50 -> c part is already inside the outcome) - description asked for by the lead, outside PREREG
rows = []
for name, P in SETS.items():
    for sl in ("10:30", "11:30", "13:00"):
        x = d[d.per.isin(P) & (d.k == lib.SLOT.index(sl))]; q = x[x.tape == 0]; o = x[x.tape != 0]; L = x[x.tape == 2]; p, pn = q.full_flat.mean(), o.full_flat.mean(); se = (p * (1 - p) / len(q) + pn * (1 - pn) / len(o)) ** .5
        rows.append(dict(period=name, slot=sl, days=len(x), quiet_days=len(q), base=x.full_flat.mean(), quiet=p, not_quiet=pn, loud=L.full_flat.mean(), lift_vs_base=p - x.full_flat.mean(), quiet_minus_not=p - pn, day_t=(p - pn) / se, rest_base=x["flat"].mean(), rest_quiet=q["flat"].mean(), recall_of_flat_days=q.full_flat.sum() / x.full_flat.sum()))
f = pd.DataFrame(rows); f.round(4).to_csv(lib.RES / "t1_fullday_posthoc.csv", index=False); print(f.round(3).to_string())
