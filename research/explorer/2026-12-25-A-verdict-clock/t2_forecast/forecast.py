"""A8 T2: verdict-clock forecast. Educational only - not financial advice.
python forecast.py dev      -> scores k on the two DEV cut-offs, writes k_frozen.json (never reads past 12-11)
python forecast.py holdout  -> scores the 12-11 hold-out with the frozen k, writes results.json, holdout.csv (then: python chart.py)
Reusable: load(upto), f3_paths(past, setup, H, k) -> (sims x H) cumulative FUTURE trades if seated every session."""
import json, os, sys, zlib
import numpy as np, pandas as pd
from scipy.stats import poisson
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "../../2026-12-24-A-seat-use/data")
SEED, SIMS, NEED, MINPOOL, KS = 20261225, 4000, 30, 100, (5, 10, 20)
DEV = [("2026-11-13", "2026-11-27"), ("2026-12-01", "2026-12-11")]
HOLD = ("2026-12-11", "2026-12-24")
MOVED = ["GEN-261019-08", "GEN-261020-08", "GEN-261023-10", "GEN-261026-04", "MF2-open-rsimidhi-flowsell"]

def load(upto):
    """One row per setup-date over ALL accounts, cut at date <= upto before anything else is built.
    seated: enabled and not benched anywhere (inferred seats are not seated days, their trades still count); testing: seated outside GY."""
    d = pd.read_csv(f"{DATA}/setup_sessions.csv.gz", usecols=["date", "account", "setup", "trades", "seat_inferred", "family"])
    d = d[d.date <= upto].copy()
    d["seated"] = (d.seat_inferred == 0).astype(int)
    d["testing"] = d.seated * (d.account != "graveyard")
    g = d.groupby(["setup", "date"], as_index=False).agg(trades=("trades", "sum"), seated=("seated", "max"), testing=("testing", "max"), family=("family", "first"))
    n = g.setup.str
    gen = g.family == "GEN"
    g.loc[gen, "family"] = np.where(n.contains("-long")[gen], "GEN-long", np.where(n.contains("-short")[gen], "GEN-short", "GEN-?"))
    return g

def pool_for(past, setup):
    s = past[past.seated == 1]; fam = past.family[past.setup == setup].iloc[0]
    oth = s[s.setup != setup]; p = oth[oth.family == fam]
    return (p.trades.to_numpy(), "family") if len(p) >= MINPOOL else (oth.trades.to_numpy(), "all")

def f3_paths(past, setup, H, k, sims=SIMS):
    """past = load(cut-off). Dirichlet over own days (weight 1) + pool (total weight k). Days with the same trade count are
    merged first, which leaves the distribution unchanged (Dirichlet weights add up)."""
    own = past[(past.setup == setup) & (past.seated == 1)].trades.to_numpy(); pool, src = pool_for(past, setup)
    v = np.unique(np.concatenate([own, pool]))
    a = np.array([(own == x).sum() + k * (pool == x).mean() for x in v])
    rng = np.random.default_rng([SEED, zlib.crc32(setup.encode())])
    c = np.cumsum(rng.standard_gamma(a, (sims, len(v))), axis=1); c /= c[:, -1:]
    idx = (rng.random((sims, H))[:, :, None] > c[:, None, :]).sum(2)
    return np.cumsum(v[np.minimum(idx, len(v) - 1)], axis=1), src

def rates(past, elig):
    """Trades per seated day: F0 all setups, F0b eligible only, F1 own lifetime, F2 own last 10 seated days."""
    s = past[past.seated == 1].sort_values("date"); g = s.groupby("setup").trades
    return dict(F0=s.trades.mean(), F0b=s[s.setup.isin(elig)].trades.mean()), g.mean(), g.apply(lambda x: x.tail(10).mean())

def rows(past, full, cut, end, k_list, drop=None):
    """Forecast + outcome per eligible setup. `past` = load(cut); `full` = load(end), used only for eligibility, h and the outcome."""
    w = full[(full.date > cut) & (full.date <= end)]
    p = past.groupby("setup").agg(days=("seated", "sum"), trades=("trades", "sum"), family=("family", "first"))
    on = set(past[(past.date == cut) & (past.testing == 1)].setup); tw = w.groupby("setup").testing.sum()
    e = [s for s in p.index if s in on and p.days[s] >= 5 and p.trades[s] < NEED and tw.get(s, 0) >= 5]
    if drop: w = w[w.date != drop]
    r0, f1, f2 = rates(past, e); out = []
    for s in e:
        ww = w[(w.setup == s) & (w.seated == 1)]; h = len(ww); need = NEED - p.trades[s]
        o = dict(cut=cut, setup=s, family=p.family[s], days=int(p.days[s]), trades=int(p.trades[s]), h=h, actual=int(ww.trades.sum()))
        o["crossed"] = int(o["actual"] >= need)
        for m, mu in (("F0", r0["F0"]), ("F0b", r0["F0b"]), ("F1", f1[s]), ("F2", f2[s])):
            o[m + "_mean"] = mu * h; o[m + "_p"] = float(poisson.sf(need - 1, mu * h))
        for k in k_list:
            x, src = f3_paths(past, s, h, k); x = x[:, -1]; q = np.quantile(x, [.1, .5, .9], method="inverted_cdf")
            t = f"F3k{k}"; o["pool"] = src
            o |= {t + "_mean": x.mean(), t + "_p": (x >= need).mean(), t + "_q10": q[0], t + "_q50": q[1], t + "_q90": q[2],
                  t + "_exp": ((x >= q[0]) & (x <= q[2])).mean()}
        out.append(o)
    return pd.DataFrame(out)

def pin(d, k):
    return np.mean([np.maximum(t * (d.actual - d[f"F3k{k}_q{q}"]), (t - 1) * (d.actual - d[f"F3k{k}_q{q}"])) for t, q in ((.1, 10), (.5, 50), (.9, 90))])

def brier(d, m): return (d[m + "_p"] - d.crossed) ** 2

def score(d, f3):
    cov = lambda x: round(float(((x.actual >= x[f3 + "_q10"]) & (x.actual <= x[f3 + "_q90"])).mean()), 3) if len(x) else None
    M = ["F0", "F0b", "F1", "F2", f3]; tot = int(d.actual.sum()); big = d[d[f3 + "_mean"] >= 3]; near = d[d.trades >= 15]
    r = dict(n=len(d), crossers=int(d.crossed.sum()), actual_trades=tot, coverage80=cov(d), coverage_expected_by_F3=round(d[f3 + "_exp"].mean(), 3),
             median_width=float((d[f3 + "_q90"] - d[f3 + "_q10"]).median()), below=int((d.actual < d[f3 + "_q10"]).sum()), above=int((d.actual > d[f3 + "_q90"]).sum()),
             coverage_mean_ge3=dict(n=len(big), cov=cov(big)), coverage_family_pool=dict(n=int((d.pool == "family").sum()), cov=cov(d[d.pool == "family"])),
             coverage_all_pool=dict(n=int((d.pool == "all").sum()), cov=cov(d[d.pool == "all"])),
             total_ratio_mean={m: round(d[m + "_mean"].sum() / tot, 3) for m in M}, total_ratio_F3_medians=round(d[f3 + "_q50"].sum() / tot, 3),
             top5_share_of_trades=round(d.actual.nlargest(5).sum() / tot, 3), forecast_crossers={m: round(d[m + "_p"].sum(), 1) for m in M},
             brier={m: round(brier(d, m).mean(), 4) for m in M}, brier_15to29=dict(n=len(near), crossers=int(near.crossed.sum()), **{m: round(brier(near, m).mean(), 4) for m in M}))
    rng = np.random.default_rng(SEED); n = len(d); cl = d.family.astype("category").cat.codes.to_numpy(); C = cl.max() + 1
    W = rng.multinomial(n, np.ones(n) / n, 10000); Wc = rng.multinomial(C, np.ones(C) / C, 10000)[:, cl]; r["brier_diff_F3_minus"] = {}
    for m in M[:4]:
        x = (brier(d, f3) - brier(d, m)).to_numpy(); a, b = W @ x / n, Wc @ x / Wc.sum(1)
        r["brier_diff_F3_minus"][m] = dict(diff=round(x.mean(), 4), upper95_setups=round(np.quantile(a, .975), 4), upper95_families=round(np.quantile(b, .975), 4))
    b1 = .70 <= r["coverage80"] <= .90; b2 = .8 <= r["total_ratio_mean"][f3] <= 1.2; D = r["brier_diff_F3_minus"]
    pt = all(v["diff"] < 0 for v in D.values()); b3 = pt and max(D["F1"]["upper95_setups"], D["F1"]["upper95_families"]) < 0
    capped = not (big.shape[0] and .60 <= r["coverage_mean_ge3"]["cov"] <= .90)
    v = "CANNOT BE JUDGED" if r["crossers"] < 5 else "PASS" if b1 and b2 and b3 and not capped else "PROMISING" if b1 and b2 and pt else "FAIL"
    return r | dict(bar1=b1, bar2=b2, bar3=b3, brier_point_beats_all4=pt, capped_by_item5=capped, verdict=v)

def dev():
    d = pd.concat([rows(load(c), load(e), c, e, KS) for c, e in DEV])
    n = d.groupby("cut").size().tolist(); assert n == [78, 79], n
    L = {k: float(pin(d, k)) for k in KS}; best = min(L.values()); k = 10 if L[10] <= best * 1.005 else min(L, key=L.get)
    j = dict(k=k, dev_rows=n, pinball={str(a): round(b, 5) for a, b in L.items()},
             pinball_by_cut={c: {str(a): round(float(pin(x, a)), 4) for a in KS} for c, x in d.groupby("cut")}, rule="lowest mean pinball 10/50/90 over all DEV rows; within 0.5% = k 10",
             dev_score_exploratory_free={c: score(x, f"F3k{k}") for c, x in d.groupby("cut")})
    for f in ("k_frozen.json", "frozen.json"): json.dump(j, open(f"{HERE}/{f}", "w"), indent=1, default=lambda v: v.item())
    print(json.dumps(j, indent=1, default=lambda v: v.item()))

def ready():
    """12-24 status counts, arena_reps mismatches and the once-per-symbol-day check (amendment 1). Descriptive."""
    g = load(HOLD[1]); p = g.groupby("setup").agg(d=("seated", "sum"), t=("trades", "sum")); now = g[(g.date == HOLD[1]) & (g.testing == 1)].setup
    q = p.loc[now]; t = pd.read_csv(f"{DATA}/trades.csv.gz", usecols=["setup", "date", "symbol"]).drop_duplicates().groupby("setup").size().reindex(p.index).fillna(0)
    R = (p.d >= 15) & (p.t >= NEED); R1 = (p.d >= 15) & (t >= NEED)
    o = dict(seated=len(q), d15=int((q.d >= 15).sum()), t30=int((q.t >= NEED).sum()), both=int(R[now].sum()),
             ready_changes_if_symbol_day_counts_once=[f"{s} ({p.t[s]}->{int(t[s])})" for s in now if R[s] != R1[s]])
    f = os.path.join(HERE, "../../../../docs/live/arena_reps.json")
    if os.path.exists(f):
        a = json.load(open(f)); u = next(v for k, v in a.items() if isinstance(v, dict) and len(v) > 50)
        o["arena_reps_asof"] = {k: v for k, v in a.items() if isinstance(v, str) and k != "note"}
        o["mismatch_trades"] = {s: [int(p.t[s]), u[s]["trades"]] for s in p.index if s in u and p.t[s] != u[s]["trades"]}
        o["mismatch_days"] = {s: [int(p.d[s]), u[s]["active_days"]] for s in p.index if s in u and p.d[s] != u[s]["active_days"]}
    return o

def holdout():
    k = json.load(open(f"{HERE}/k_frozen.json"))["k"]; f3 = f"F3k{k}"; past, full = load(HOLD[0]), load(HOLD[1])
    d, x = rows(past, full, *HOLD, [k]), rows(past, full, *HOLD, [k], drop="2026-12-24"); assert len(d) == 94, len(d)
    mv = lambda z: z[~(z.setup.isin(MOVED) | z.setup.str.startswith(tuple(m + "-" for m in MOVED if m[:3] == "GEN")))]
    assert len(mv(d)) == 89, len(mv(d))
    r = {"full": score(d, f3), "without_1224": score(x, f3), "without_5_movers": score(mv(d), f3), "without_5_movers_and_1224": score(mv(x), f3)}
    cuts = [-.01, .05, .2, .5, .8, 1]; d["bin"] = pd.cut(d[f3 + "_p"], cuts, labels=["0-5%", "5-20%", "20-50%", "50-80%", "80-100%"])
    cal = d.groupby("bin", observed=False).agg(n=("setup", "size"), forecast=(f3 + "_p", "mean"), actual=("crossed", "mean"), crossed=("crossed", "sum")).reset_index()
    order = ["FAIL", "CANNOT BE JUDGED", "PROMISING", "PASS"]; V = [r["full"]["verdict"], r["without_1224"]["verdict"]]
    out = dict(label="Live outcomes, FORECAST methods; if it stays seated", configs_tried=7, k=k, verdict=min(V, key=order.index), scores=r,
               h_values=d.h.value_counts().to_dict(), calibration_F3=cal.round(3).to_dict("records"), status_1224=ready())
    json.dump(out, open(f"{HERE}/results.json", "w"), indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v))
    d = d.merge(x[["setup", "h", "actual", "crossed", f3 + "_mean", f3 + "_p", f3 + "_q10", f3 + "_q90"]], on="setup", suffixes=("", "_no1224"))
    d.round(4).to_csv(f"{HERE}/holdout.csv", index=False); print(out["verdict"], {a: b["verdict"] for a, b in r.items()})

if __name__ == "__main__": {"dev": dev, "holdout": holdout}[sys.argv[1]]()
