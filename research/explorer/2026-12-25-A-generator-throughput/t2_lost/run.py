"""A10 T2 (a) lost good specs, (b) Track B description, (c) random specs as a whole. 2-year screen engine, forward days
2026-10-08..12-23 (49 clean). Env A10_PANEL. Rules: PREREG, AMENDMENTS 3-6, 11-12, 14-15, 19-22, ADDENDUM A3, A5, A6.
Educational only - not financial advice."""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/MCF")
from mcf.analytics.robust import day_t

PAN = Path(os.environ["A10_PANEL"])
f = pd.read_parquet(PAN / "specs.parquet")
W = np.load(PAN / "forward.npz")
days = W["days"]
flag = pd.read_csv(PAN / "days.csv", dtype=str, keep_default_na=False).set_index("date")["flag"]
clean = (flag.loc[days] == "").to_numpy()
days = days[clean]
assert (W["key"] == f.key.to_numpy()).all() and (W["run"] == f.run.to_numpy()).all() and len(days) == 49
A = {k: W[k][:, clean].astype(np.float64) for k in ("N", "S", "G", "C", "CG")}
N = A["N"]
Q = {"raw": A["S"], "gross": A["G"], "excess": A["S"] - A["C"], "excess_gross": A["G"] - A["CG"]}
H1, H2 = days <= "2026-11-13", days > "2026-11-13"
assert H1.sum() == 27 and H2.sum() == 22
ok = f.in_registry & ~f.lab_seed
pop = (ok & ~f.key.where(ok).duplicated()).to_numpy()   # first of each key
assert pop.sum() == 65995
f["open"] = f.geom.isin(["hold", "holdtr"])
f["cell"] = f.side + np.where(f.open, " open", " capped")
tr, va, pdx, rk = f.train_exp_r > 0, f.valid_exp_r > 0, f.per_day, f.rankable
f["stage"] = np.select([~rk, pdx < 1, pdx > 40, tr & va, ~tr & va, tr & ~va],
                       ["not rankable", "too rare", "too busy", "tier 1", "train fails", "valid fails"], "both fail")
STAGES = ["not rankable", "too rare", "too busy", "train fails", "valid fails", "both fail", "tier 1"]
f["fill"] = np.where(~rk & (pdx > 100), "over 100 a day", np.where(~rk, "too few trades", ""))
assert ((f.stage == "tier 1") & pop).sum() == 284
r4 = lambda x: None if x is None or not np.isfinite(x) else round(float(x), 4)


def record(rows, dm, q):
    """Trade-weighted group record on the days in dm: avg R, w/o best and best two days, best-day share, day t of daily mean R."""
    n, s = N[rows][:, dm].sum(0), Q[q][rows][:, dm].sum(0)
    dd = days[dm][n > 0]
    n, s = n[n > 0], s[n > 0]
    if len(n) < 3:
        return dict(days=len(n), trades=int(n.sum()), avg=r4(s.sum() / n.sum()) if n.sum() else None)
    o = np.argsort(-s)
    return dict(days=len(n), trades=int(n.sum()), avg=r4(s.sum() / n.sum()), wo1=r4(s[o[1:]].sum() / n[o[1:]].sum()),
                wo2=r4(s[o[2:]].sum() / n[o[2:]].sum()), best_day_share=r4(s.max() / s.sum()) if s.sum() > 0 else None,
                day_t=r4(day_t(s / n)), green=r4((s > 0).mean()), best_day=str(dd[o[0]]))


def smean(rows, dm, q):
    """Each spec counts once: mean over specs of its own avg R per trade; then without the 1 and 2 days that help most."""
    n, s = N[rows][:, dm], Q[q][rows][:, dm]
    nt, st = n.sum(1), s.sum(1)

    def m(nn, ss):
        k = nn > 0
        return (ss[k] / nn[k]).mean()
    out, base = [m(nt, st)], (nt, st)
    left = list(range(n.shape[1]))
    for _ in range(2):
        v = [m(base[0] - n[:, j], base[1] - s[:, j]) for j in left]
        j = left.pop(int(np.argmin(v)))
        base = (base[0] - n[:, j], base[1] - s[:, j]); out.append(min(v))
    return dict(avg=r4(out[0]), wo1=r4(out[1]), wo2=r4(out[2]))


def floor(dm, n, d):
    return (N[:, dm].sum(1) >= n) & ((N[:, dm] > 0).sum(1) >= d)


# ------------------------------------------------------------------ (a) lost good specs
def good_stats(n, s, w):
    """w: days x draws multiplicity. Good = avg > 0, > 0 w/o its best day (one copy), day t >= 1.5 (>= 3 distinct days)."""
    a = n > 0
    m = np.divide(s, n, out=np.zeros_like(s), where=a)
    tot, k = s @ w, a.astype(float) @ w
    mu = np.divide(m @ w, k, out=np.zeros_like(k), where=k > 0)
    ss = np.maximum((m * m) @ w - k * mu * mu, 0)
    se = np.sqrt(np.divide(ss, np.maximum(k - 1, 1)) / np.maximum(k, 1))
    t = np.divide(mu, se, out=np.zeros_like(se), where=se > 1e-12)
    g = np.empty(tot.shape, bool)
    for j in range(w.shape[1]):
        c = w[:, j] > 0
        best = np.where(a[:, c], s[:, c], -np.inf).max(1)
        g[:, j] = (tot[:, j] > 0) & (tot[:, j] - best > 0) & (t[:, j] >= 1.5) & (a[:, c].sum(1) >= 3)
    return g


e1, e2 = floor(H1, 8, 3) & pop, floor(H2, 8, 3) & pop
ix = np.flatnonzero(e1)
n1, s1 = N[ix][:, H1], Q["raw"][ix][:, H1]
own = s1.sum(1) / n1.sum(1)
g = f.iloc[ix].reset_index(drop=True)
isgood = good_stats(n1, s1, np.ones((27, 1)))[:, 0]
# check against the plain library definition on a sample
for i in np.random.default_rng(1).choice(len(ix), 300, replace=False):
    x = s1[i][n1[i] > 0]; m = x / n1[i][n1[i] > 0]
    assert isgood[i] == (x.sum() > 0 and x.sum() - x.max() > 0 and day_t(m) >= 1.5)
nofloor = good_stats(N[pop][:, H1], Q["raw"][pop][:, H1], np.ones((27, 1)))[:, 0]
NOFLOOR = pd.Series(nofloor).groupby(f.stage[pop].to_numpy()).sum().astype(int).to_dict()
rng = np.random.default_rng(20261225)
w = np.zeros((27, 500))
for j in range(500):
    st = rng.integers(0, 27, 6)
    np.add.at(w[:, j], ((st[:, None] + np.arange(5)) % 27).ravel()[:27], 1)


def null(level):
    c = good_stats(n1, s1 - n1 * (own - level)[:, None], w)
    return {k: c[(g.stage == k).to_numpy()].sum(0) for k in STAGES} | {"all": c.sum(0), "died": c[(g.stage != "tier 1").to_numpy()].sum(0)}


o = pd.Series(own)
lev = {"main": o.groupby(g.cell).transform("mean").to_numpy(),
       "cell_level_trade_weighted": (pd.Series(s1.sum(1)).groupby(g.cell).transform("sum") / pd.Series(n1.sum(1)).groupby(g.cell).transform("sum")).to_numpy(),
       "twelve_exit_cells": o.groupby([g.side, g.geom]).transform("mean").to_numpy(),
       "own_stage_cell_level": o.groupby([g.stage, g.cell]).transform("mean").to_numpy()}
sm = lambda c: dict(mean=round(float(c.mean()), 1), median=float(np.median(c)), lo=float(np.percentile(c, 2.5)), hi=float(np.percentile(c, 97.5)))
nul = {k: {s: sm(c) for s, c in null(v).items()} for k, v in lev.items()}
res = {"note": "Educational only - not financial advice. 2-year screen engine, 49 clean forward days 2026-10-08..12-23.",
       "h1_cell_levels_raw": {k: r4(v) for k, v in o.groupby(g.cell).mean().items()}, "a_good_no_trade_floor": NOFLOOR, "a_stages": {}}
good = np.zeros(len(f), bool); good[ix[isgood]] = True
sg = f.stage.to_numpy()
cell = f.cell.to_numpy()


def h2_block(gd, rest):
    """Good specs beside the rest of the same stage(s) and cell in H2 (both sides meet the H1 and H2 floors)."""
    b = dict(good_eligible_h2=int(gd.sum()), rest_eligible_h2=int(rest.sum()))
    for q in Q:
        b[q] = dict(good_spec_mean=smean(gd, H2, q), good_trades=record(gd, H2, q), rest_trades=record(rest, H2, q))
        v = np.full(len(f), np.nan); k = gd | rest
        v[k] = Q[q][k][:, H2].sum(1) / N[k][:, H2].sum(1)
        tab = {}
        for key in sorted(set(zip(sg[gd], cell[gd]))):
            z = (sg == key[0]) & (cell == key[1])
            tab[" / ".join(key)] = (int((gd & z).sum()), int((rest & z).sum()), v[gd & z].mean(), v[rest & z].mean() if (rest & z).any() else np.nan)
        use = [x for x in tab.values() if x[0] >= 10 and x[1] >= 10]
        nn = sum(x[0] for x in use)
        b[q].update(good_in_used_cells=nn, good_dropped_small_cells=int(gd.sum()) - nn,
                    good_matched=r4(sum(x[0] * x[2] for x in use) / nn) if nn else None,
                    rest_matched=r4(sum(x[0] * x[3] for x in use) / nn) if nn else None)
        b[q]["gap"] = r4(b[q]["good_matched"] - b[q]["rest_matched"]) if nn else None
        b[q]["cells"] = {a: [x[0], x[1], r4(x[2]), r4(x[3])] for a, x in tab.items()}
        b[q]["share_good_above_0"] = r4((v[gd] > 0).mean())
    return b


for s in STAGES + ["died", "all"]:
    z = pop & ((sg == s) if s in STAGES else (sg != "tier 1") if s == "died" else True)
    gd = good & z
    r = dict(specs=int(z.sum()), eligible_h1=int((z & e1).sum()), good_h1=int(gd.sum()), good_share=r4(gd.sum() / (z & e1).sum()),
             good_by_cell=f[gd].cell.value_counts().to_dict(), null=nul["main"][s], null_sensitivity={k: v[s] for k, v in nul.items() if k != "main"})
    if s == "not rankable":
        r["specs_by_reason"] = f[z].fill.value_counts().to_dict(); r["good_by_reason"] = f[gd].fill.value_counts().to_dict()
    if gd.sum() >= 30:
        r["h1_good_trades_raw"] = record(gd & e2, H1, "raw")
        r["h2"] = h2_block(gd & e2, z & e1 & e2 & ~good)
        x = r["h2"]["raw"]
        r["wording"] = "died good" if x["good_spec_mean"]["avg"] > 0 else "looked good, did not last"
        r["wording_same_if_trade_weighted"] = (x["good_trades"]["avg"] > 0) == (x["good_spec_mean"]["avg"] > 0)
    else:
        r["wording"] = "under 30 good specs: counts only"
    res["a_stages"][s] = r

# ------------------------------------------------------------------ (b) Track B, as logged
t1 = (f.file_tier1 & ~f.lab_seed).to_numpy()
st = np.where(f.picked, "picked", np.where(f.overlap_skipped, "skipped", "never examined"))
end = f.screen_end_inferred.to_numpy()
own_day = days[None, :] > end[:, None]
ENDS = sorted(set(end))
nd = {e: int((days > e).sum()) for e in ENDS}
assert list(nd.values()) == [49, 29, 12]
B = {"days_scored": nd, "logged_tier1_random": int(t1.sum()), "lab_seeds_dropped": int((f.file_tier1 & f.lab_seed).sum())}
for name, other in (("G2", "skipped"), ("G3", "never examined")):
    runs = [r for r, x in pd.Series(st[t1]).groupby(f.run[t1].to_numpy()) if {"picked", other} <= set(x)]
    inr = t1 & f.run.isin(runs).to_numpy()
    out = {"runs": len(runs)}
    for e in ENDS + ["all"]:
        ge = inr & ((end == e) if e != "all" else True)
        d = {}
        for lab in ("picked", other):
            z = ge & (st == lab)
            if not z.any():
                continue
            nm, sav = N, dict(Q)
            # blank every day the run's own screen saw
            n_, q_ = N * own_day, None
            elig = z & (n_.sum(1) >= 15) & ((n_ > 0).sum(1) >= 5)
            dm = days > (e if e != "all" else ENDS[0])
            N = n_
            for q in Q:
                Q[q] = Q[q] * own_day
            d[lab] = dict(specs=int(z.sum()), with_a_trade=int((z & (n_.sum(1) > 0)).sum()), eligible=int(elig.sum()),
                          longs=int((z & (f.side == "long")).sum()), **{q: dict(trades=record(z, dm, q), spec_mean_eligible=smean(elig, dm, q) if elig.sum() >= 5 else None) for q in Q})
            cc = {}
            for c in sorted(set(cell)):
                y = elig & (cell == c)
                if y.any():
                    cc[c] = [int(y.sum())] + [r4((Q[q][y].sum(1) / N[y].sum(1)).mean()) for q in ("raw", "excess", "excess_gross")]
            d[lab]["cells_n_raw_excess_excessgross"] = cc
            N, Q = nm, sav
        # same-cell gap with ADDENDUM A6 weights (cells with < 10 on either side dropped); description only
        if len(d) == 2:
            a, b = (d[k]["cells_n_raw_excess_excessgross"] for k in ("picked", other))
            u = [c for c in a if c in b and min(a[c][0], b[c][0]) >= 10]
            nn = sum(a[c][0] for c in u)
            d["matched_gap_picked_minus_other"] = dict(cells=u, picked_used=nn, **({q: r4(sum(a[c][0] * (a[c][i] - b[c][i]) for c in u) / nn) for i, q in ((1, "raw"), (2, "excess"), (3, "excess_gross"))} if nn else {}))
        out[e] = d
    B[name] = out
sk = t1 & (st == "skipped")
B["skip_partner_one_etf_index_setup"] = int(f[sk].overlap_with.fillna("").str.contains("spxl|tqqq|upro|qqq|spy-dip").sum())
etf = sk & f.overlap_with.fillna("").str.contains("spxl|tqqq|upro|qqq|spy-dip").to_numpy()
for lab, z in (("skips_partner_etf", etf), ("skips_partner_other", sk & ~etf)):
    sav, svq = N, dict(Q)
    N = N * own_day
    for q in Q:
        Q[q] = Q[q] * own_day
    B[lab] = dict(specs=int(z.sum()), **{q: record(z, np.ones(49, bool), q) for q in Q})
    N, Q = sav, svq
B["skip_max_overlap_median"] = r4(f[sk].max_overlap.median())
res["b_track_b"] = B

# ------------------------------------------------------------------ (c) all random specs
C = {}
act = f.rankable & (pdx >= 1) & (pdx <= 40)
for pname, pm in (("all screened", pop), ("rankable", pop & rk.to_numpy()), ("active 1-40 a day", pop & act.to_numpy())):
    grp = {"all": pm} | {s: pm & (f.side == s).to_numpy() for s in ("long", "short")}
    grp |= {c: pm & (cell == c) for c in sorted(set(cell))}
    if pname == "all screened":
        grp |= {f"{s} {x}": pm & ((f.side == s) & (f.geom == x)).to_numpy() for s in ("long", "short") for x in sorted(set(f.geom))}
    C[pname] = {}
    fl = floor(np.ones(49, bool), 15, 5)
    for k, z in grp.items():
        C[pname][k] = dict(specs=int(z.sum()), eligible=int((z & fl).sum()),
                           **{q: dict(record(z, np.ones(49, bool), q), h1=record(z, H1, q)["avg"], h2=record(z, H2, q)["avg"],
                                      spec_mean=smean(z & fl, np.ones(49, bool), q)) for q in Q})
        x = C[pname][k]; x["cost"] = r4(x["gross"]["avg"] - x["raw"]["avg"])
        v = Q["raw"][z & fl].sum(1) / N[z & fl].sum(1); x["share_specs_raw_above_0"] = r4((v > 0).mean())
res["c_random"] = C
p = Path(__file__).with_name("results.json")
p.write_text(json.dumps(res, indent=1, default=float))
print("ok", p.stat().st_size)
