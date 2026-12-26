"""B14 Part 2: the three events on the quiet tape (PREREG Part 2). Label: 5-minute event study, returns not a simulator. python t2_events.py. Writes results/t2_*.csv and the observed SE into results/counts.csv.
Choices PREREG leaves open, fixed before the first run: quiet minus loud uses event-weighted means inside each c (loud re-weighted to the quiet count per c; all days, no 3-event floor), 5,000 single-day redraws, p from diff / bootstrap SE; blocks of 10 sessions
and a day-averaged version are printed as post hoc checks. Cost in the verdict = day-averaged cost_h over the same days as the score. Visible effect = 3.25 x SE. Educational only - not financial advice."""
import numpy as np, pandas as pd, lib
from scipy import stats as ss
Z = 3.25; FC = ["FIT", "CHECK"]; B = 5000
def load():
    out = []
    for rg in ("old", "new"):
        e = lib.events(rg); n = len(e); d = lib.attach(e, rg, opened=True); print(rg, "events", n, "without a 60-minute outcome", n - len(d)); z = np.load(lib.D / f"out_{rg}.npz", allow_pickle=True); d["flat"] = np.abs(z["spy_950_close"][d.t]) <= .003; d["didx"] = d.t + (10000 if rg == "new" else 0); out.append(d)
    d = pd.concat(out, ignore_index=True); assert not d.date.between("2024-11-01", "2025-02-28").any(); assert (d.b60.notna()).all() and (d.cost_h.notna()).all()
    d["n60"] = d.h60 - d.cost_h; d["u60"] = d.side * d.r60 * 1e4; d["nu60"] = d.u60 - d.cost_u; return d
def row(d, col="h60", mn=3, **k):
    if d.empty or len(lib.daily(d, col, mn)) < 3: return k | dict(col=col, n=len(d))
    r = lib.score(d, col, mn); return k | dict(col=col) | r | dict(se=r["mean"] / r["t"], p=2 * ss.t.sf(abs(r["t"]), r["days"] - 1), cost=lib.daily(d, "cost_h", mn)["mean"].mean())
def block_se(d, col, L=10, seed=2):
    """10-session block redraw of the primary score (post hoc check)"""
    x = lib.daily(d, col)["mean"].to_numpy(); g = np.random.default_rng(seed); n = len(x); st = g.integers(0, n, (B, n // L + 1)); i = (st[:, :, None] + np.arange(L)) % n; return x[i.reshape(B, -1)[:, :n]].mean(1).std()
def qml(d, L=1, seed=3):
    """quiet minus loud inside the same c. Per day and c: sum and count for both tapes; days (or blocks of L sessions) redrawn together"""
    d = d[d.tape.isin([0, 2])]; days, t = np.unique(d.didx, return_inverse=True); T = len(days); A = np.zeros((T, 2, 9, 2)); q = (d.tape.to_numpy() == 2).astype(int); np.add.at(A, (t, q, d.k.to_numpy(), 0), d.h60.to_numpy()); np.add.at(A, (t, q, d.k.to_numpy(), 1), 1)
    def f(S):
        w = S[..., 0, :, 1]; m = S[..., 0] / np.where(S[..., 1] > 0, S[..., 1], np.nan); D = m[..., 0, :] - m[..., 1, :]; ok = np.isfinite(D); w = np.where(ok, w, 0); return (np.where(ok, D, 0) * w).sum(-1) / w.sum(-1), D
    m, D = f(A.sum(0)); g = np.random.default_rng(seed); F = A.reshape(T, -1); bs = []
    for _ in range(B // 500):
        if L == 1: c = g.multinomial(T, np.full(T, 1 / T), 500).astype(float)
        else:
            i = (g.integers(0, T, (500, T // L + 1))[:, :, None] + np.arange(L)).reshape(500, -1)[:, :T] % T; c = np.stack([np.bincount(x, minlength=T) for x in i]).astype(float)
        bs.append(f((c @ F).reshape(500, 2, 9, 2))[0])
    bs = np.concatenate(bs); se = np.nanstd(bs); S = A.sum(0); return dict(n_quiet=int(S[0, :, 1].sum()), n_loud=int(S[1, :, 1].sum()), days=T, days_quiet=int((A[:, 0, :, 1].sum(1) > 0).sum()), days_loud=int((A[:, 1, :, 1].sum(1) > 0).sum()), diff=m, se=se, z=m / se, p=2 * ss.norm.sf(abs(m / se)), lo=np.nanpercentile(bs, 2.5), hi=np.nanpercentile(bs, 97.5), visible80=Z * se), D
def qml_day(d):
    """post hoc: same comparison with day averages inside each day-c cell"""
    g = d[d.tape.isin([0, 2])].groupby(["didx", "tape", "k"], as_index=False).h60.mean(); return qml(g)[0]
if __name__ == "__main__":
    d = load(); fc = d[d.per.isin(FC)]; rc = d[d.per == "RECENT"]; W = {"FIT+CHECK": fc, "FIT": d[d.per == "FIT"], "CHECK": d[d.per == "CHECK"], "RECENT": rc}; out = []; ev = "ABC"
    for v in ev:
        for w, x in W.items():
            x = x[x.ev == v]
            for tp, nm in lib.TAPE.items():
                y = x[x.tape == tp]
                for sd, sn in ((0, "both"), (1, "long"), (-1, "short")):
                    s = y if sd == 0 else y[y.side == sd]
                    for col in ("h60", "x60", "n60", "h55", "u60", "nu60"): out.append(row(s, col, event=v, period=w, tape=nm, side=sn))
    o = pd.DataFrame(out); o.round(4).to_csv(lib.RES / "t2_scores.csv", index=False)
    get = lambda v, w="FIT+CHECK", col="h60", tp="quiet", sd="both": o[(o.event == v) & (o.period == w) & (o.col == col) & (o.tape == tp) & (o.side == sd)].iloc[0]
    # by year, by slot, hindsight-flat
    yr = pd.DataFrame([row(g, event=v, year=y) | dict(net=row(g, "n60")["mean"], x60=row(g, "x60")["mean"], x60_t=row(g, "x60")["t"]) for (v, y), g in d[d.tape == 0].assign(y=d.date.str[:4]).groupby(["ev", "y"])]); yr.round(4).to_csv(lib.RES / "t2_years.csv", index=False)
    sl = pd.DataFrame([row(g, event=v, slot=y) for (v, y), g in fc[fc.tape == 0].groupby(["ev", "slot"])]); sl.round(4).to_csv(lib.RES / "t2_slots.csv", index=False)
    fl = pd.DataFrame([row(g[k], c, event=v, period=w, days_used=nm) for w, x in (("FIT+CHECK", fc), ("RECENT", rc)) for v, a in x.groupby("ev") for nm, g, k in (("HINDSIGHT flat, quiet label", a[a.tape == 0], a[a.tape == 0].flat), ("HINDSIGHT not flat, quiet label", a[a.tape == 0], ~a[a.tape == 0].flat), ("HINDSIGHT flat, any label", a, a.flat)) for c in ("h60", "h55", "n60")]); fl.round(4).to_csv(lib.RES / "t2_hindsight.csv", index=False)
    # quiet minus loud
    ql, cells = [], []
    for w, x in (("FIT+CHECK", fc), ("RECENT", rc)):
        r = {}
        for v in ev:
            y = x[x.ev == v]; r[v], D = qml(y); r[v] |= dict(se_block10=qml(y, 10)[0]["se"], daymean_diff_posthoc=(q := qml_day(y))["diff"], daymean_se_posthoc=q["se"]); cells += [dict(event=v, period=w, slot=lib.SLOT[k], diff=D[k]) for k in range(9)]
        h = lib.holm({v: r[v]["p"] for v in ev}); ql += [dict(event=v, period=w) | r[v] | dict(p_holm=h[v]) for v in ev]
    ql = pd.DataFrame(ql); ql.round(4).to_csv(lib.RES / "t2_quiet_loud.csv", index=False); pd.DataFrame(cells).round(3).to_csv(lib.RES / "t2_quiet_loud_slots.csv", index=False)
    # verdict, first line that fits
    H = lib.holm({v: get(v).p for v in ev}); ver = []
    for v in ev:
        a, x, n, r, rn = get(v), get(v, col="x60"), get(v, col="n60"), get(v, "RECENT"), get(v, "RECENT", "n60"); sig = a["mean"] > 0 and H[v] < .05; gate = x["mean"] > 0 and x.t >= 1.5; tw = a.tw > 0; ls = get(v, sd="long"), get(v, sd="short")
        size = sig and gate and tw and n["mean"] > 0 and rn["mean"] > 0 and n.wo_best > 0 and rn.wo_best > 0; base = sig and gate and tw and r["mean"] > 0
        vd = "SIZE-PASS" if size else "PROMISING" if base and a.hi >= a.cost else "REAL BUT TOO SMALL" if base else "UNDERPOWERED" if a.hi >= a.cost + 5 else "FAIL"
        if vd == "SIZE-PASS" and ls[1]["mean"] <= 0: vd = "PROMISING (longs alone)"
        if vd == "FAIL" and sig and tw and r["mean"] > 0 and not gate: vd = "FAIL (market drift, not the event)"
        q = ql[(ql.event == v) & (ql.period == "FIT+CHECK")].iloc[0]; tag = "QUIET-SPECIFIC" if q["diff"] > 0 and q.p_holm < .05 else "not shown to be specific to quiet tapes"
        ver.append(dict(event=v, verdict=vd, tag=tag, n=a.n, days=a.days, mean=a["mean"], t=a.t, p=a.p, p_holm=H[v], lo=a.lo, hi=a.hi, cost=a.cost, cost_plus5=a.cost + 5, wo_best=a.wo_best, best_share=a.best_share, trade_weighted=a.tw, drift_x60=x["mean"], drift_t=x.t, net=n["mean"], net_t=n.t, RECENT_n=r.n, RECENT_days=r.days, RECENT_mean=r["mean"], RECENT_t=r.t, RECENT_wo_best=r.wo_best, RECENT_best_share=r.best_share, RECENT_net=rn["mean"], se=a.se, se_block10_posthoc=block_se(fc[(fc.ev == v) & (fc.tape == 0)], "h60")))
    ver = pd.DataFrame(ver); ver.round(4).to_csv(lib.RES / "t2_verdict.csv", index=False)
    c = pd.read_csv(lib.RES / "counts.csv"); c["SE_observed_bp"] = [round(get(e, tp=t).se, 3) for e, t in zip(c.event, c.tape)]; c["visible_observed_bp"] = (Z * c.SE_observed_bp).round(3); c.to_csv(lib.RES / "counts.csv", index=False)
    pd.set_option("display.width", 250, "display.max_columns", 50); print(ver.T.to_string()); print(ql.round(3).T.to_string()); print(c.to_string()); K = ["n", "days", "mean", "t", "lo", "hi", "tw", "wo_best", "best_share", "cost"]
    q = o[o.tape == "quiet"]; print(q[q.period.isin(["FIT+CHECK", "RECENT"])][["event", "period", "side", "col"] + K].round(2).to_string()); print(q[q.period.isin(["FIT", "CHECK"]) & (q.side == "both") & q.col.isin(["h60", "x60"])][["event", "period", "col"] + K].round(2).to_string()); print(o[(o.side == "both") & (o.tape != "quiet") & o.col.isin(["h60", "x60"]) & o.period.isin(["FIT+CHECK", "RECENT"])][["event", "period", "tape", "col"] + K].round(2).to_string())
    print(yr[["event", "year", "net", "x60", "x60_t"] + K].round(2).to_string()); print(fl[["event", "period", "days_used", "col"] + K].round(2).to_string()); print(sl[["event", "slot"] + K].round(2).to_string())
    # post hoc data checks: extreme moves, median, 1% / 99% clipped
    for (v, w), g in d[d.tape == 0].groupby(["ev", d.per.eq("RECENT")]): lo, hi = g.h60.quantile([.01, .99]); print("check", v, "RECENT" if w else "FIT+CHECK", "min/max", g.h60.min().round(0), g.h60.max().round(0), "median", g.h60.median().round(2), "clipped score", {k: round(float(x), 3) for k, x in lib.score(g.assign(h60=g.h60.clip(lo, hi))).items() if k in ("mean", "t")})
