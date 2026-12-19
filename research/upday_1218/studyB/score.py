"""Score PREREG configs. Educational only - not financial advice."""
import numpy as np, pandas as pd
W = "<scratch>/work/studyB"
D = pd.read_csv(f"{W}/daytime.csv"); S = pd.read_csv(f"{W}/states.csv")
DEC = dict(S1=1000, S2=950, S3=950, S4=1000, S5=1030, S6=950)
def split(d):
    return np.where(d < "2026-01-01", "TRAIN", np.where(d <= "2026-10-05", "VALID", "FWD"))
def wt(a, b):
    if len(a) < 3 or len(b) < 3: return np.nan
    return (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
def dt(a): return a.mean() / (a.std(ddof=1) / np.sqrt(len(a))) if len(a) > 2 else np.nan
rng = np.random.default_rng(20261219)
res = []
cfgs = [(s, tm, g) for s in DEC for tm in (1000, 1030, 1100, 1300) if tm >= DEC[s] for g in ("g1", "g2")]
N = len(cfgs); bar = np.sqrt(2 * np.log(N))
for sym in ("SPY", "QQQ"):
    st = S[S.sym == sym][["date"] + list(DEC)]
    for s, tm, g in cfgs:
        x = D[D.tod == tm].merge(st, on="date"); x["sp"] = split(x.date)
        on, off = x[x[s]], x[~x[s]]
        r = dict(sym=sym, state=s, time=tm, geom=g, days_on=len(on), days_off=len(off),
                 on_avg=on[g].mean(), off_avg=off[g].mean(), diff=on[g].mean() - off[g].mean(), t_diff=wt(on[g], off[g]),
                 on_day_t=dt(on[g]))
        b = on[g].idxmax() if len(on) else None
        r["on_wo_best"] = on[g].drop(b).mean() if b is not None else np.nan
        r["on_best_share"] = on[g].max() / on[g].sum() if on[g].sum() > 0 else np.nan
        for sp in ("TRAIN", "VALID", "FWD"):
            a, c = on[on.sp == sp][g], off[off.sp == sp][g]
            r[f"{sp}_on"] = a.mean(); r[f"{sp}_off"] = c.mean(); r[f"{sp}_diff"] = a.mean() - c.mean(); r[f"{sp}_n"] = len(a)
        # base rate: random day subsets of the same size
        allv = x[g].values; k = len(on)
        sims = np.array([rng.choice(allv, k, replace=False).mean() for _ in range(2000)])
        r["perm_p"] = (sims >= on[g].mean()).mean()
        r["pass"] = bool(r["on_avg"] > 0 and r["TRAIN_diff"] > 0 and r["VALID_diff"] > 0 and r["TRAIN_on"] > 0 and r["VALID_on"] > 0 and abs(r["t_diff"]) >= bar)
        res.append(r)
R = pd.DataFrame(res); R["configs"] = N; R["t_bar"] = round(bar, 2)
R.to_csv(f"{W}/results_backtest.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(N, bar)
print(R[R.sym == "SPY"][["state","time","geom","days_on","on_avg","off_avg","diff","t_diff","on_day_t","on_wo_best","TRAIN_diff","VALID_diff","FWD_diff","FWD_n","perm_p","pass"]].round(3).to_string())
print(R[R.sym == "QQQ"][["state","time","geom","diff","t_diff","TRAIN_diff","VALID_diff","FWD_diff","pass"]].round(3).to_string())
# unconditional
D["sp"] = split(D.date)
print(D.groupby(["tod"])[["g1","g2","n"]].mean().round(4))
