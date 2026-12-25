"""Skeptic 1, second step (after reading t2_gates and t3_live code): decompose differences, and check forward.npz with own code
straight from the panel columns. 2-year screen. Educational only - not financial advice."""
import contextlib, io, json
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()): import gates as Z
P, OUT, cell, N, S, E, G, EG, h1, kept, el, k5, e5 = (getattr(Z, k) for k in "P OUT cell N S E G EG h1 kept el k5 e5".split())
out = {}


def cw(X, N, a, wt, d=slice(None)):
    """mean of spec averages, cells weighted by wt (kept) spec counts"""
    x = Z.score(X, N, d); return float(sum((wt & (cell == c)).sum() * np.nanmean(x[a & (cell == c)]) for c in range(4)) / wt.sum())


def cellrec(X, N, a, wt):
    D = N.shape[1]; o = np.argsort([cw(X, N, a, wt, np.arange(D) != q) for q in range(D)])
    v = np.zeros(len(N))
    for c in range(4): v[a & (cell == c)] = (wt & (cell == c)).sum() / (a & (cell == c)).sum() / wt.sum()
    dm = (v @ X) / (v @ N)
    return dict(avg=cw(X, N, a, wt), wo_best=cw(X, N, a, wt, np.setdiff1d(np.arange(D), o[:1])), wo_top2=cw(X, N, a, wt, np.setdiff1d(np.arange(D), o[:2])), day_t=float(dm.mean() / dm.std(ddof=1) * np.sqrt(D)))


def perday(X, N, a, b):
    """rule 19 no floor: per day and cell, total excess / trades, kept - rejected, then mean over days"""
    n = d = 0
    for c in range(4):
        i, j = a & (cell == c), b & (cell == c); q = X[i].sum(0) / np.maximum(N[i].sum(0), 1) - X[j].sum(0) / np.maximum(N[j].sum(0), 1); ok = (N[i].sum(0) > 0) & (N[j].sum(0) > 0)
        n = n + i.sum() * np.where(ok, q, 0); d = d + i.sum() * ok
    return float((n / d).mean())


all_ = np.ones(len(N), bool)
out["G1a_raw_cell_weighted"] = dict(kept=cellrec(S, N, kept & el, kept & el), rejected=cellrec(S, N, ~kept & el, kept & el), H1_kept=cw(S, N, kept & el, kept & el, h1), H2_kept=cw(S, N, kept & el, kept & el, ~h1))
out["G1a_no_floor_per_day"] = perday(E, N, kept, ~kept); out["G1a_no_floor_per_day_gross"] = perday(EG, N, kept, ~kept)
N1, N2, E2, S2 = N[:, h1], N[:, ~h1], E[:, ~h1], S[:, ~h1]
out["G5_raw_cell_weighted"] = dict(kept=cellrec(S2, N2, k5, k5), rejected=cellrec(S2, N2, ~k5 & e5, k5))
ef = Z.floor(N1, 8, 3); kf = Z.fifth(Z.score(E, N, h1), ef)      # rank with the H1 floor only
out["G5_no_floor"] = dict(per_day=perday(E2, N2, kf, ef & ~kf), pooled=float(sum((kf & (cell == c)).sum() * (E2[kf & (cell == c)].sum() / N2[kf & (cell == c)].sum() - E2[ef & ~kf & (cell == c)].sum() / N2[ef & ~kf & (cell == c)].sum()) for c in range(4)) / kf.sum()),
                          any_H1_trade_per_day=perday(E2, N2, Z.k0, Z.e1 & ~Z.k0))
# trade-weighted kept group, whole window: what one trade of a kept spec made
out["trade_weighted_gap_note"] = dict(G1a_kept_raw=float(S[kept & el].sum() / N[kept & el].sum()), G1a_kept_raw_H1=float(S[kept & el][:, h1].sum() / N[kept & el][:, h1].sum()), G1a_kept_raw_H2=float(S[kept & el][:, ~h1].sum() / N[kept & el][:, ~h1].sum()))
# spread of the bootstrap SE over seeds
sd = []
for s in range(6):
    W = Z.weights(49, 1, 4000, np.random.default_rng(900 + s)); r = [Z.gap((E @ W[:, b:b+250]) / (N @ W[:, b:b+250]), kept, el) for b in range(0, 4000, 250)]; sd.append(np.concatenate(r).std(ddof=1))
out["G1a_1day_boot_SE_six_seeds"] = [float(min(sd)), float(max(sd))]

# ---- forward.npz from the raw columns, own code (own windows, comparisons, first bar, LR8, control)
info = pd.read_csv(P / "days.csv", dtype=str, keep_default_na=False); day = np.load(P / "day.npy", mmap_mode="r"); dn = info.date.to_numpy(str)
rows = np.flatnonzero((dn > "2026-10-07")[np.asarray(day)]); D = np.asarray(day[rows]).astype(int); g0 = int(np.load(P / "gross_first_row.npy")[0])
col = lambda k, o=0: np.asarray(np.load(P / f"{k}.npy", mmap_mode="r")[rows - o])
z = np.load(P / "forward.npz"); zd = z["days"]; pos = {d: i for i, d in enumerate(zd)}; J = np.array([pos.get(x, -1) for x in dn])[D]
tod, adv, atr, sym = col("a_tod").astype(int), col("a_adv20"), col("a_atr_d_pct").astype(np.float32), col("sym_codes").astype(int)
WIN = dict(OPEN=(950, 1030), AM=(950, 1100), LAM=(1030, 1200), MID=(1100, 1300), LUNCH=(1130, 1400), PM=(1300, 1500), LATE=(1400, 1500))
OPS = {"<=": np.less_equal, "<": np.less, ">=": np.greater_equal, ">": np.greater, "==": np.equal, "=": np.equal}
kid = np.flatnonzero(Z.sel)[kept]; oth = np.random.default_rng(3).choice(np.flatnonzero(Z.sel)[~kept], 200, replace=False); ids = np.r_[kid, oth]
F = Z.f; geo = {}; cols = {}; bad = 0; mx = dict(S=0., G=0., C=0., CG=0.); trades = 0; full = {k: z[k] for k in ("N", "S", "G", "C", "CG")}
slot = D * 2400 + tod
def ctl(v):
    ok = np.isfinite(v); n = np.bincount(slot[ok], minlength=len(dn) * 2400); s = np.bincount(slot[ok], v[ok].astype(float), minlength=len(dn) * 2400); return (s / np.maximum(n, 1))[slot]
for (side, geom), grp in F.iloc[ids].groupby(["side", "geom"]):
    r = col(f"a_r_{side}_{geom}").astype(np.float32); stop = {"t05s1": 1, "t1s1": 1, "t1s05": .5, "t05s05": .5, "hold": 1}.get(geom)
    hit = np.ones(len(r), bool) if stop is None else r <= -stop
    net = r - ((1.4 if side == "short" else .2) + 3. * hit) / (25. * atr); gr = col(f"g_{side}_{geom}", g0).astype(np.float32); cn, cg = ctl(net), ctl(gr)
    for i, s in grp.iterrows():
        m = (tod >= WIN[s.window][0]) & (tod <= WIN[s.window][1]) & (adv >= s.min_adv)
        for k, o, v in json.loads(s.conds):
            if k not in cols: cols[k] = col("a_" + k).astype(np.float32)
            m &= OPS[o](cols[k], np.float32(np.float16(v)))
        q = np.flatnonzero(m); q = q[np.lexsort((tod[q], D[q], sym[q]))]; q = q[np.r_[True, (np.diff(sym[q]) != 0) | (np.diff(D[q]) != 0)]] if len(q) else q
        q = q[np.isfinite(net[q])]; a = lambda v=None: np.bincount(J[q], None if v is None else v[q].astype(float), minlength=len(zd))
        j = F.index.get_loc(i); bad += int((a() != full["N"][j]).sum()); trades += len(q)
        for k, v in (("S", net), ("G", gr), ("C", cn), ("CG", cg)): mx[k] = max(mx[k], float(np.abs(a(v) - full[k][j]).max()))
    del r, net, gr, cn, cg
out["forward_npz_rebuilt"] = dict(specs=len(ids), of_which_G1a_kept=len(kid), trades=trades, spec_days_with_different_trade_count=bad, largest_difference_in_daily_R_sum=mx)
j = OUT / "results.json"; old = json.loads(j.read_text()); old["explain"] = out; j.write_text(json.dumps(old, indent=1, default=float)); print(json.dumps(out, indent=1, default=float))
