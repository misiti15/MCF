"""B12 smoke tests for lib.py: made-up numbers, days WITHOUT a pile, or shuffled dates only; no return after a real pile is computed. Educational only - not financial advice."""
import numpy as np, pandas as pd, lib
E, B = lib.load(); V = lib.with_match_vars(lib.events(E), B); Q = lib.pool(E, B); rng = np.random.default_rng(0); ix, O, P = lib.grid()
# events
assert V.date.is_unique and V.minute.max() <= 890 and set(V.period) == {"FIT", "CHECK"} and V.date.max() < "2024-10-01"; S = lib.events(E, unit="side"); assert not S.duplicated(["date", "side"]).any() and set(V.date) <= set(S.date)
toy = pd.DataFrame(dict(kind="fresh", minute=[600, 600, 600, 600, 895], period="FIT", n=[60, 80, 70, 70, 99], s=range(5), date=["2021-01-05"] * 2 + ["2021-01-06"] * 2 + ["2021-01-07"], bar=[2, 2, 2, 2, 61], side=[1, -1, 1, -1, 1], rg="old", day=0, share=.1, id="x", mech="")); t = lib.events(toy); assert t.date.tolist() == ["2021-01-05"] and t.side.tolist() == [-1]
# paths against the raw file
raw = pd.read_parquet(lib.DATA / "1Min_old/SPY.parquet"); r = raw[raw.ts.dt.strftime("%Y-%m-%d") == "2021-03-10"]; r = r.set_index(r.ts.dt.strftime("%H:%M")); q = lambda k, m: float(r[k][m])
assert abs(lib.fwd(["2021-03-10"], [600])[0] - 1e4 * (q("open", "11:02") / q("open", "10:02") - 1)) < 1e-2 and abs(lib.fwd(["2021-03-10"], [890], 120)[0] - 1e4 * (q("open", "15:55") / q("open", "14:52") - 1)) < 1e-2
assert abs(lib.l30(["2021-03-10"], [590])[0] - 1e4 * (q("close", "09:49") / q("open", "09:30") - 1)) < 1e-2 and abs(lib.l30(["2021-03-10"], [660])[0] - 1e4 * (q("close", "10:59") / q("close", "10:29") - 1)) < 1e-2
z = B[B.minute <= 890]; g = 100 * (P[lib._rows(z.date, "SPY"), z.minute - 570] / P[lib._rows(z.date, "SPY"), 0] - 1); print("SPY since open, 1-minute file against the signal data: largest gap", round(np.abs(g - z.spy_fo).max(), 4), "% pts, median", round(np.median(np.abs(g - z.spy_fo)), 5))
# statistics
x = rng.normal(1, 2, 300); d = np.arange(300); m = lib.day_mean(x, d); assert abs(m["t"] - x.mean() / (x.std(ddof=1) / 300 ** .5)) < 1e-9; m2 = lib.day_mean(np.repeat(x, 2), np.repeat(d, 2)); assert abs(m2["t"] - m["t"]) < 1e-9
assert {k: round(v, 6) for k, v in lib.holm(dict(a=.01, b=.04)).items()} == dict(a=.02, b=.04) and lib.holm(dict(a=.03, b=.03)) == dict(a=.06, b=.06)
# pool and controls use nothing from later in the day
f = E[(E.n >= 50) & (E.kind == "fresh")].groupby("date").bar.min(); assert (Q.bar < Q.date.map(f).fillna(99)).all() and Q.date.isin(f.index).any(); h = E[E.n >= 50].groupby("date").bar.apply(set).to_dict(); assert not any(any(b - 12 <= y <= b for y in h.get(d, ())) for d, b in zip(Q.date[::37], Q.bar[::37]))
# pile-free days only from here
free = Q[~Q.date.isin(E[E.n >= 50].date)]; FQ = free.copy(); FQ.attrs = Q.attrs; a = free.sample(frac=1, random_state=1).drop_duplicates("date").head(250).sort_values("date"); F = a.assign(side=rng.choice([-1, 1], len(a)), n=50)[["date", "day", "bar", "minute", "period", "rg", "year", "side", "n"] + lib.MATCH].reset_index(drop=True)
C, G = lib.controls(F, FQ); assert C.groupby("ev").date.nunique().eq(5).all() and (C.date.to_numpy() != F.date.to_numpy()[C.ev]).all() and (abs(C.minute.to_numpy() - F.minute.to_numpy()[C.ev]) <= 10).all()
r, X = lib.excess(F, C, G); print("P2 on", r["n"], "random pile-free bars (must be near 0): ", {k: round(float(v), 2) for k, v in r.items()}); print("P3 same bars", {k: round(float(v), 2) for k, v in lib.excess(F, C, G, by="side")[0].items()})
ts = []                                                                     # size of the test: 60 random draws, share with |t| > 1.96
for s in range(60):
    a = free.sample(frac=1, random_state=s + 9).drop_duplicates("date").head(150); y = a.assign(side=rng.choice([-1, 1], len(a)), n=50).reset_index(drop=True); y = y[["date", "bar", "minute", "period", "year", "side", "n"] + lib.MATCH]; c, g = lib.controls(y, FQ); ts.append(lib.excess(y, c, g)[0]["t"])
print("P2 t on 60 random draws: mean", np.mean(ts).round(2), "spread", np.std(ts).round(2), "share beyond 1.96", np.mean(np.abs(ts) > 1.96))
J = lib.placebo(F, FQ, 50); nz = F.l30.to_numpy() != 0; assert nz.mean() > .97 and (np.sign(FQ.l30.to_numpy()[J]) == np.sign(F.l30.to_numpy()))[:, nz].all() and (FQ.year.to_numpy()[J] == F.year.to_numpy()).all()
T = lib.trades(F.date, F.minute, F.side); w = T.reason.eq("time").to_numpy(); u = F.side * lib.fwd(F.date, F.minute); assert np.allclose((T.gross_R * T.dist / T.entry * 1e4)[w], u[w], atol=.05); print("engine trades: stopped", (~w).mean().round(2), "R when stopped", T.gross_R[~w].mean().round(3), "cost bp time / stop", T.cost_bp[w].mean().round(2), T.cost_bp[~w].mean().round(2), "1R in bp", (1e4 * T.dist / T.entry).median().round(1))
if (lib.DATA / "close5_old_meta.npz").exists():
    mem = lib.members(V, E); print("members per event", np.median([len(m) for m in mem]), "of rule count", V.n.median()); assert all(len(m) >= n for m, n in zip(mem, V.n))
    k = F.rg.eq("old").to_numpy(); M = [rng.choice(1100, 60, replace=False) for _ in F.index]; print("stock excess, random stocks on pile-free bars (%):", {a: round(float(b), 3) for a, b in lib.day_mean(lib.stock_excess(F, M), F.date).items() if a in ("mean", "t", "n")})
    z = B[(B.rg == "old") & (B.minute <= 890) & B.date.isin(free.date)].sample(300, random_state=3).reset_index(drop=True); K = np.load(lib.DATA / "close5_old.npy", mmap_mode="r"); Y = np.load(lib.DATA / "close5_old_meta.npz"); D = {d: i for i, d in enumerate(Y["days"])}
    y = [100 * np.nanmean((K[D[d], b + 12] / K[D[d], b] - 1)[Y["adv"][D[d]] >= 20e6]) for d, b in zip(z.day, z.bar)]; print("average stock's 60 min: largest gap between stocks.py and fires.py", np.abs(y - z.all_f60).max().round(4))
print("all checks passed")
