"""B11 tests P1-P4 exactly as in PREREG.md, Holm-corrected, on FIT + CHECK ("10-year index bars").
FIT / CHECK / RECENT (with and without the two discovery days) are shown beside, not tested. Educational only - not financial advice.
Returns are log returns in bp (the spike itself is defined in log moves), entry = open of the bar after the trigger, exit = close of the 15:50 bar.
Run: B11_DATA=<bars folder> python code/t1_primary.py    -> results/t1_primary.csv, results/t1_days.csv"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib, numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.environ.get("B11_TRUNK", lib.HERE + "/../../../../../trunk"))
from mcf import costs, config
N = 10_000; rng = np.random.default_rng(11)
model = costs.live_model(config.load_config())

# ---- one row per day and index and trigger
D = {s: lib.bars(s) for s in ("SPY", "QQQ")}; shaky = lib.shaky(D["SPY"]); rows = []
for s, d in D.items():
    O, X = lib.wide(d, "o"), lib.wide(d, "c")[lib.FLAT]
    R = -1e4 * np.log(O.div(X, axis=0))                         # entry-open-to-15:55 return for every possible entry minute
    for k in (3, 2.5):
        e = lib.events(s, 15, k, d); e["entry_min"] = e.m + 5   # first bar after the trigger bar
        e["entry"] = [O.at[a, b] for a, b in zip(e.date, e.entry_min)]; e["exit"] = X.reindex(e.date).values
        e["ret_bp"] = [R.at[a, b] for a, b in zip(e.date, e.entry_min)]; e["rev_bp"] = -e.dir * e.ret_bp
        quiet = R[~R.index.isin(e.date)]; base = quiet.groupby(quiet.index.str[:4]).mean()     # same minutes, same calendar year, non-spike days
        e["base_bp"] = [base.at[a[:4], b] for a, b in zip(e.date, e.entry_min)]; e["rev_adj_bp"] = -e.dir * (e.ret_bp - e.base_bp)
        rows.append(e)
E = pd.concat(rows, ignore_index=True); assert E[["entry", "exit", "rev_bp", "base_bp"]].notna().all().all()
E["trigger"] = "W15 k" + E.k.map("{:g}".format); E["shaky"] = E.date.map(shaky); E["mult"] = E.z.abs()
def cost_bp(r, stop=False):
    """Round trip in bp of price: LR8 entry (1 bp) + exit + fees (2026-12-23 rates), $25,000 position. lot_costs already holds the entry bp."""
    q = 25_000 / r.entry; c = costs.lot_costs(-r.dir, r.entry, q, [(q, r.exit, "stop" if stop else "flatten")], None, "2026-12-23", model)["total"]
    return 1e4 * c / (q * r.entry)
E["cost_bp"] = E.apply(cost_bp, axis=1); E["cost_stop_bp"] = E.apply(cost_bp, axis=1, stop=True)
E[["date", "sym", "split", "trigger", "dir", "z", "move", "close_min", "entry_min", "entry", "exit", "rev_bp", "base_bp", "rev_adj_bp", "shaky", "cost_bp"]]\
    .sort_values(["trigger", "date", "sym"]).round(5).to_csv(lib.RES + "/t1_days.csv", index=False)

# ---- one value per day
K3, K25 = E[E.k == 3], E[E.k == 2.5]
P1 = K3.groupby("date").agg(v=("rev_bp", "mean"), shaky=("shaky", "first"))
P2 = K3[K3.dir > 0].groupby("date").agg(v=("rev_adj_bp", "mean"), raw=("rev_bp", "mean"))
P3 = K25.groupby("date").agg(v=("rev_bp", "mean"), x=("mult", "mean"))
P4 = P1[P1.shaky.notna()]
SAMPLES = {"FIT+CHECK": lambda i: i < "2024-11-01", "FIT": lambda i: i <= "2020-12-31", "CHECK": lambda i: (i > "2020-12-31") & (i < "2024-11-01"),
           "RECENT": lambda i: i >= "2025-03-01", "RECENT w/o discovery days": lambda i: (i >= "2025-03-01") & ~i.isin(lib.DISCOVERY)}

def boot_p(b): return min(1, 2 * min((1 + (b <= 0).sum()) / (N + 1), (1 + (b >= 0).sum()) / (N + 1)))
def bmean(v): return np.concatenate([v[rng.integers(0, len(v), (1000, len(v)))].mean(1) for _ in range(N // 1000)])
def mean_test(v):
    """Mean over days: HC-robust t (one value per day, so also the day-clustered t), 95% range, one-big-day check."""
    n, m, se = len(v), v.mean(), v.std(ddof=1) / len(v) ** .5; q = stats.t.ppf(.975, n - 1); b = bmean(v); s = np.sort(v)
    return dict(n_days=n, est=m, se=se, t=m / se, p=2 * stats.t.sf(abs(m / se), n - 1), lo=m - q * se, hi=m + q * se, median=np.median(v), share_pos=(v > 0).mean(),
                wo_best_day=s[:-1].mean(), wo_worst_day=s[1:].mean(), best_day_bp=s[-1], best_day_share=s[-1] / v.sum() if v.sum() > 0 else np.nan, p_boot=boot_p(b))
def spearman_test(x, v):
    n = len(x); f = lambda i: np.corrcoef(stats.rankdata(x[i]), stats.rankdata(v[i]))[0, 1]; r = f(np.arange(n))
    b = np.array([f(rng.integers(0, n, n)) for _ in range(N)])
    return dict(n_days=n, est=r, se=b.std(), p=boot_p(b), lo=np.quantile(b, .025), hi=np.quantile(b, .975))
def diff_test(a, c):
    va, vc = a.var(ddof=1) / len(a), c.var(ddof=1) / len(c); m, se = a.mean() - c.mean(), (va + vc) ** .5
    df = (va + vc) ** 2 / (va ** 2 / (len(a) - 1) + vc ** 2 / (len(c) - 1)); q = stats.t.ppf(.975, df)
    return dict(n_days=len(a) + len(c), n_shaky=len(a), n_calm=len(c), mean_shaky=a.mean(), mean_calm=c.mean(), est=m, se=se, t=m / se,
                p=2 * stats.t.sf(abs(m / se), df), lo=m - q * se, hi=m + q * se, p_boot=boot_p(bmean(a) - bmean(c)))
out = []
for nm, f in SAMPLES.items():
    a = P1[f(P1.index)].v.values; r = mean_test(a)
    if nm == "FIT+CHECK":
        fl = np.concatenate([(rng.choice([-1., 1.], (1000, len(a))) * a).mean(1) for _ in range(N // 1000)]); r["p_signflip"] = (1 + (abs(fl) >= abs(a.mean())).sum()) / (N + 1)
    ev = K3[f(pd.Index(K3.date))]
    out.append(dict(test="P1", sample=nm, unit="bp", **r, cost_bp=ev.groupby("date").cost_bp.mean().mean(), cost_stop_bp=ev.groupby("date").cost_stop_bp.mean().mean()))
    b = P2[f(P2.index)]; out.append(dict(test="P2", sample=nm, unit="bp", **mean_test(b.v.values), unadjusted=b.raw.mean()))
    c = P3[f(P3.index)]; out.append(dict(test="P3", sample=nm, unit="rho", **spearman_test(c.x.values, c.v.values)))
    g = P4[f(P4.index)]; out.append(dict(test="P4", sample=nm, unit="bp", **diff_test(g[g.shaky == 1].v.values, g[g.shaky == 0].v.values)))
T = pd.DataFrame(out).sort_values("test", kind="stable")
i = T[T["sample"] == "FIT+CHECK"].sort_values("p").index; T.loc[i, "p_holm"] = np.minimum(1, np.maximum.accumulate(T.loc[i, "p"].values * np.arange(4, 0, -1)))
T["holm_pass_5pct"] = np.where(T.p_holm.notna(), T.p_holm < .05, None)
T.loc[T["sample"] != "FIT+CHECK", "note"] = "shown beside, not deciding"
T.round(4).to_csv(lib.RES + "/t1_primary.csv", index=False)
n = T[T["sample"] == "FIT+CHECK"].set_index("test"); assert (n.n_days == pd.Series({"P1": 598, "P2": 251, "P3": 912, "P4": 539})).all() and n.n_shaky["P4"] == 212
print(T.drop(columns="note").round(3).T.to_string())
print(P1.loc[P1.index.isin(lib.DISCOVERY)], P2.loc[P2.index.isin(lib.DISCOVERY)], E.cost_bp.describe(), sep="\n")
