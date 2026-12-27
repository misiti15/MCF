"""B16 scoring (PREREG.md). python score.py counts | main | recent   env B16_DATA. `recent` refuses to run until results/survivors.json is committed to git. Educational only - not financial advice."""
import json, os, pickle, subprocess, sys
from pathlib import Path
import numpy as np, pandas as pd
D = Path(os.environ["B16_DATA"]); RES = Path(__file__).resolve().parents[1] / "results"; HZ = (15, 30, 60, 120); NB = 2000; BLOCK = 10
NAME = dict(zip(range(17), "placebo|opening-range break|day-high break|yesterday's-high break|coil break|1 ATR day|10% day|gap 3%+ at 09:55|gap filled|VWAP cross|VWAP stretch|thrust bar|volume, no move|RSI exit|six-bar run|own news (z 2)|pullback in trend".split("|")))
def load(rg, per):
    e = pd.read_parquet(D / f"ev_{rg}.parquet"); x = pd.read_parquet(D / f"OUT_{rg}.parquet"); k = ~e.ev.isin([4, 16]) & (e.ter >= 0) & x[[f"h{h}" for h in HZ]].notna().all(axis=1)
    if per == "MAIN": k &= (e.date >= "2021-04-01") & (e.date <= "2024-09-30")
    else:
        from panel import HALF, BAD
        cal = [d for d in pickle.load(open(D / f"meta_{rg}.pkl", "rb"))["days"] if d not in HALF | BAD]; assert cal[60] == "2025-05-28", cal[60]; k &= e.date >= cal[60]
    e, x = e[k].reset_index(drop=True), x[k].reset_index(drop=True)
    e["cost"] = np.where(e.gap.abs() >= .2, 3, 1) * (1 + np.where(e.k < 11, 1.4, 1)) * (100 / (e.pf * e.entry_ref) + 1) + 1.4                # entry_ref = last close known at the decision; pf = raw / split-adjusted, so 1 raw cent
    for h in HZ:
        for a, b in (("h", x[f"h{h}"]), ("x", x[f"h{h}"] - x[f"b{h}"]), ("d", x[f"d{h}"]), ("r", x[f"r{h}"])): e[f"{a}{h}"] = (e.dir * b).astype("f8")
    return e
def days(e, col):
    """day averages of days with >= 3 events; columns (event, direction)"""
    g = e.groupby(["date", "ev", "dir"])[col].agg(["mean", "size"]); return g["mean"].where(g["size"] >= 3).unstack(["ev", "dir"])
def ts(x): x = x[np.isfinite(x)]; return x.mean(), x.mean() / (x.std(ddof=1) / len(x) ** .5), len(x)
def tband(M, seed=16):
    """critical |t| (95% of the max over all columns), blocks of 10 sessions, centred day averages"""
    X = M - np.nanmean(M, 0); T = len(X); g = np.random.default_rng(seed); out = []
    for _ in range(NB):
        s = g.integers(0, T, T // BLOCK + 1); i = ((s[:, None] + np.arange(BLOCK)) % T).ravel()[:T]; Y = X[i]; n = np.isfinite(Y).sum(0); m = np.nanmean(Y, 0); out.append(np.nanmax(np.abs(m / (np.nanstd(Y, 0, ddof=1) / np.sqrt(n)))))
    return float(np.quantile(out, .95)), np.array(out)
def table(e, band=True):
    cal = sorted(e.date.unique()); ok = lambda y: np.isfinite(y).sum() >= 60; H = {(a, h): days(e, f"{a}{h}").reindex(cal) for a in "hxdr" for h in HZ}; cols = [c for c in H["h", 60].columns if c[0] > 0]; cols.sort(); M = np.column_stack([H["h", h][c].to_numpy() for c in cols for h in HZ if ok(H["h", h][c].to_numpy())]); crit = tband(M)[0] if band else np.nan; assert not band or np.isfinite(crit);  g = e.groupby(["ev", "dir"]); R = []
    for c in [k for k in [(0, 1), (0, -1)] if k in H["h", 60].columns] + cols:
        d = g.get_group(c)
        for h in HZ:
            y = H["h", h][c].to_numpy(); m, t, n = ts(y); sg = np.sign(m); q = np.sort(sg * y[np.isfinite(y)])[::-1]; xm, xt, _ = ts(H["x", h][c].to_numpy()); se = abs(m / t); gd = d.groupby("date").cost.agg(["mean", "size"]); cd = gd["mean"][gd["size"] >= 3].mean()
            R.append(dict(ev=c[0], name=NAME[c[0]], dir="up" if c[1] > 0 else "down", min=h, n=len(d), days=n, move=m, t=t, lo=m - crit * se, hi=m + crit * se, trade_avg=d[f"h{h}"].mean(), excess=xm, excess_t=xt, excess_lo=xm - crit * abs(xm / xt), excess_hi=xm + crit * abs(xm / xt), wo_best=sg * q[1:].mean(), wo_top2=sg * q[2:].mean(), best_share=q[0] / q.sum(), best_day=sg * q[0], late=ts(H["d", h][c].to_numpy())[0], unhedged=ts(H["r", h][c].to_numpy())[0], cost=d.cost.mean(), cost_day=cd))
    o = pd.DataFrame(R); o["crit"] = crit; return o
def boot_p(y, side, seed=16):
    """one-sided p of side x mean > 0: centred 10-session block bootstrap of the t (days without a value stay in the calendar)"""
    t = side * ts(y)[1]; return float((side * _boot(y, seed) >= t).mean())
def _boot(y, seed):
    X = y - np.nanmean(y); T = len(X); g = np.random.default_rng(seed); s = g.integers(0, T, (10000, T // BLOCK + 1)); i = ((s[:, :, None] + np.arange(BLOCK)) % T).reshape(10000, -1)[:, :T]; Y = X[i]; return np.nanmean(Y, 1) / (np.nanstd(Y, 1, ddof=1) / np.sqrt(np.isfinite(Y).sum(1)))
def verdict(m, r=None, surv=(), pv=None):
    """label per MAIN row. r = RECENT table, surv = survivors.json, pv = {(ev, dir, min): one-sided p}. Caps (quotes, plunge, short-sale rule) are applied by hand from their own scores and stated in NOTES.md"""
    S = {(x["ev"], x["dir"], x["min"]): 1 if x["side"] == "follow" else -1 for x in surv}; holm = {}; run = 0.
    for i, k in enumerate(sorted(pv or {}, key=(pv or {}).get)): run = max(run, min(1., pv[k] * (len(pv) - i))); holm[k] = run
    R = {} if r is None else {(a.ev, a.dir, a.min): a for a in r.itertuples()}; out = []
    for a in m.itertuples():
        k = (a.ev, a.dir, a.min); c = a.cost_day; real = a.days >= 60 and abs(a.t) > a.crit
        if k in S and k in R:
            q, s = R[k], S[k]; base = s * q.move > q.cost_day and s * q.trade_avg > q.cost and s * q.excess > q.cost_day and s * q.late > q.cost_day; wb = s * (q.move * q.days - q.best_day) / (q.days - 1)
            out.append("PASS" if base and holm[k] < .05 and wb > q.cost_day and q.best_day / (q.move * q.days) < .5 else "PROMISING" if base else "DID NOT REPEAT")
        elif k in S: out.append("SURVIVES MAIN")
        elif a.days >= 60 and max(abs(a.lo), abs(a.hi), abs(a.excess_lo), abs(a.excess_hi)) < c and abs(a.trade_avg) < a.cost: out.append("RULED OUT" + (" (real but too small)" if real else ""))
        else: out.append("UNDECIDED")
    return out, holm
def counts(e):
    """smallest visible move = (luck line about 3.6 + 0.84) x SE; SE from the DAY SPREAD of the event's own moves with every day's sign flipped at random, so no average is revealed"""
    g = np.random.default_rng(7); R = []
    for h in HZ:
        M = days(e, f"h{h}")
        for c in sorted(M.columns): y = M[c].dropna().to_numpy(); y = y * g.choice([-1, 1], len(y)); R.append(dict(ev=c[0], name=NAME[c[0]], dir=c[1], min=h, days=len(y), visible=4.44 * y.std(ddof=1) / len(y) ** .5))
    v = pd.DataFrame(R).pivot(index=["ev", "name", "dir"], columns="min", values="visible").add_prefix("visible_"); n = e.groupby(["ev", "dir"]).agg(events=("i", "size"), days_any=("date", "nunique"), cost=("cost", "mean")); return v.reset_index().merge(n.reset_index()).round(2)
if __name__ == "__main__":
    w = sys.argv[1]; pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_rows", 200)
    if w == "counts": o = counts(load("old", "MAIN")); o.to_csv(RES / "counts.csv", index=False); print(o.to_string())
    if w == "main":
        o = table(load("old", "MAIN")); s = np.sign(o.move); o["survives"] = (o.ev > 0) & (o.days >= 60) & (o.t.abs() > o.crit) & (o.move.abs() > o.cost_day) & (s * o.trade_avg > o.cost) & (s * o.excess_t >= 2) & (s * o.excess > o.cost_day); o["verdict"] = verdict(o, surv=[dict(ev=r.ev, dir=r["dir"], min=r["min"], side="follow" if r.move > 0 else "fade") for _, r in o[o.survives].iterrows()])[0]; o.to_csv(RES / "main.csv", index=False, float_format="%.4f")
        json.dump([dict(ev=int(r.ev), name=r["name"], dir=r["dir"], min=int(r["min"]), side="follow" if r.move > 0 else "fade") for _, r in o[o.survives].iterrows()], open(RES / "survivors.json", "w"), indent=1); print(o.round(2).drop(columns=["wo_top2"]).to_string())
    if w == "recent":
        subprocess.run(["git", "ls-files", "--error-unmatch", str(RES / "survivors.json")], check=True, cwd=RES); assert not subprocess.run(["git", "status", "--porcelain", str(RES / "survivors.json")], capture_output=True, text=True, cwd=RES).stdout, "push survivors first"
        e = load("new", "RECENT"); o = table(e); S = json.load(open(RES / "survivors.json")); cal = sorted(e.date.unique()); pv = {(x["ev"], x["dir"], x["min"]): boot_p(days(e, f"h{x['min']}")[(x["ev"], 1 if x["dir"] == "up" else -1)].reindex(cal).to_numpy(), 1 if x["side"] == "follow" else -1) for x in S}
        m = pd.read_csv(RES / "main.csv"); m["verdict"], holm = verdict(m, o, S, pv); m.to_csv(RES / "verdicts.csv", index=False, float_format="%.4f"); print(m.verdict.value_counts(), pv, holm); o.to_csv(RES / "recent.csv", index=False, float_format="%.4f"); print(o.round(2).to_string())
