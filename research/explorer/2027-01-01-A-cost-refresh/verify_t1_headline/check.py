"""Educational only - not financial advice.
A22 cost refresh: independent check of track t1_headline. Live (paper, run 1), costs in.
Own code from the raw pack (live.parquet + exitbars.parquet); nothing imported from build/ or t1_headline/.
Run: python check.py [PACK_DIR]   -> prints and writes check.json"""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/MCF")
from mcf.research.gates import tod_cost_mult
HERE = os.path.dirname(os.path.abspath(__file__))
PACK = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/-home-user-MCF/2d099b3b-c492-519d-ae2f-4a83d6a91648/scratchpad/pack"
CELLS = json.load(open("/home/user/MCF/research/primshorts_1126/cells_live.json"))
KIND = {"stop": "stop", "target": "target", "flatten": "market", "timestop": "market", "spy_exit": "market"}
EDGES = [5, 10, 20, 50, 100]; NAMES = ["5-10", "10-20", "20-50", "50-100", "100+"]


def load(keep_moved=False):
    d = pd.read_parquet(PACK + "/live.parquet")
    xb = pd.read_parquet(PACK + "/exitbars.parquet").drop_duplicates("k")
    d = d.merge(xb, on="k", how="left")
    d["kind"] = d.exit_reason.map(KIND)
    ok = d.ref_price.notna() & d.bar_time.notna() & (~d.multi_part) & d.kind.notna()
    ok &= ((d.entry - d.ref_price).abs() / d.ref_price <= 0.02) & (d.ref_price >= 5)
    ok &= (d.kind == "target") | d.x_open.notna()
    d = d[ok].copy()
    d["risk"] = (d.ref_price - d.stop).abs()
    d = d[d.risk > 0].copy()
    sm = d.kind.isin(["stop", "market"])
    bad = sm & ((d.x_open / d.exit - 1).abs() > 0.10)
    moved = (d.kind == "stop") & (d.side * (d.stop - d.exit) < -0.25 * d.risk)
    d["moved"] = moved
    d = d[~bad & (True if keep_moved else ~moved)].copy()
    s, p, n = d.side.to_numpy(), d.ref_price.to_numpy(), d.shares.abs().to_numpy()
    xo, st, ex = d.x_open.to_numpy(), d.stop.to_numpy(), d.exit.to_numpy()
    eng = np.where(s > 0, np.fmin(xo, st), np.fmax(xo, st))        # fmin/fmax: NaN open -> stop
    xs = np.select([d.kind == "stop", d.kind == "market"], [s * (eng - ex), s * (xo - ex)], 0.0)
    bor = np.where(s < 0, 1.2e-4 * p, 0.0)
    real = s * (d.entry.to_numpy() - p) + d.lr8_entry_usd.to_numpy() / n + xs + (d.lr8_usd - d.lr8_entry_usd).to_numpy() / n + bor
    d["real_R"] = real / d.risk
    d["real_bps"] = real / p * 1e4
    d["w"] = d.risk / p * 1e4
    d["pb"] = np.array(NAMES)[np.searchsorted(EDGES, p, side="right") - 1]
    d["cell"] = d.pb + "|" + d.kind
    ab = np.array([CELLS.get(c, CELLS["*|" + k])[:2] for c, k in zip(d.cell, d.kind)])
    d["pred_R"] = ab[:, 0] / d.w + ab[:, 1]
    bt = d.bar_time.astype(int); m = (bt // 100) * 60 + bt % 100 + 1
    tod = ((m // 60) * 100 + m % 60).to_numpy()
    xpx = np.select([d.kind == "target", d.kind == "stop"], [d.target.to_numpy(), st], xo)
    res = (0.01 + p * 1e-4) * tod_cost_mult(tod) + np.where(d.kind == "target", 0.0, 0.01 + xpx * 1e-4) \
        + np.where(d.kind == "stop", 0.02, 0.0) + bor
    d["lr8_R"] = res / d.risk
    d["win"] = np.where(d.date <= "2026-11-25", "FIT", np.where(d.date <= "2026-12-01", "GAP", "TEST"))
    return d


def boot_weights(dates, seed=20270101, B=2000):
    """B x D matrix of how often each session is drawn (one set of draws for everything)."""
    rng = np.random.default_rng(seed); D = len(dates)
    idx = rng.integers(0, D, size=(B, D))
    W = np.zeros((B, D)); np.add.at(W, (np.repeat(np.arange(B), D), idx.ravel()), 1)
    return W


def stat(g, err, dates, W):
    """mean error, 5/95 session-bootstrap range (ratio of sums), t of per-session means."""
    e = g[err]
    S = e.groupby(g.date).sum().reindex(dates).fillna(0).to_numpy()
    N = e.groupby(g.date).size().reindex(dates).fillna(0).to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        bs = (W @ S) / (W @ N)
    lo, hi = np.nanpercentile(bs, [5, 95])
    pm = (S / np.where(N > 0, N, np.nan)); pm = pm[~np.isnan(pm)]
    t = pm.mean() / (pm.std(ddof=1) / np.sqrt(len(pm)))
    return dict(n=int(len(g)), E=float(e.mean()), lo=float(lo), hi=float(hi), t=float(t), nsess=int(len(pm)))


def flag(r):
    if abs(r["E"]) > 0.03:
        return "MISS" if (r["lo"] > 0 or r["hi"] < 0) else "UNRESOLVED"
    return "ok"


if __name__ == "__main__":
    d = load()
    print("used rows by window:", d.win.value_counts().to_dict())
    F, G, T = d[d.win == "FIT"], d[d.win == "GAP"], d[d.win == "TEST"].copy()
    print("FIT dates", F.date.min(), F.date.max(), F.date.nunique(), "| GAP", sorted(G.date.unique()),
          "| TEST", T.date.min(), T.date.max(), T.date.nunique())
    lo, hi = F.real_R.quantile([0.01, 0.99]); print("A1 bounds from FIT: %.4f %.4f" % (lo, hi))
    for x in (F, G, T): pass
    d["y"] = d.real_R.clip(lo, hi); d["E"] = d.pred_R - d.y; d["E_lr8"] = d.lr8_R - d.y
    d["E_noclip"] = d.pred_R - d.real_R
    F, G, T = d[d.win == "FIT"], d[d.win == "GAP"], d[d.win == "TEST"].copy()
    print("FIT in-sample E %.5f ; worst cell %s" % (F.E.mean(), F.groupby("cell").E.mean().abs().sort_values().tail(2).round(4).to_dict()))
    print("clipped share TEST low/high: %.2f%% / %.2f%%" % (100 * (T.real_R < lo).mean(), 100 * (T.real_R > hi).mean()))
    dates = sorted(T.date.unique()); W = boot_weights(dates)
    out = {"rows": d.win.value_counts().to_dict(), "bounds": [float(lo), float(hi)]}
    P = stat(T, "E", dates, W); out["pooled"] = P
    print("\nPOOLED", {k: round(v, 4) for k, v in P.items()}, "real %.4f pred %.4f  bps real %.2f pred %.2f" % (
        T.y.mean(), T.pred_R.mean(), T.real_bps.mean(), (T.pred_R * T.risk / T.ref_price * 1e4).mean()))
    # primary list by count (A4)
    cnt = T.cell.value_counts()
    cells = {}
    print("\ncell               n      E      lo      hi     t   flag  E_wo_extreme(sess)")
    for c in [f"{a}|{k}" for a in NAMES for k in ("stop", "market", "target")] + ["long", "short", "all|stop", "all|market", "all|target"]:
        g = T[T.cell == c] if c in cnt.index else (T[T.side > 0] if c == "long" else T[T.side < 0] if c == "short" else T[T.kind == c[4:]])
        r = stat(g, "E", dates, W); r["primary"] = bool(len(g) >= 200 and not c.startswith("all")); r["flag"] = flag(r)
        ds = g.groupby("date").E.agg(["sum", "size"])
        loo = (ds["sum"].sum() - ds["sum"]) / (ds["size"].sum() - ds["size"])
        x = (loo - r["E"]).abs().idxmax(); r["xsess"] = x; r["E_wo"] = float(loo[x])
        r["one_day"] = bool(r["flag"] == "MISS" and abs(r["E_wo"]) <= 0.03)
        # worst case for the 1-day tag: the session whose removal brings |E| closest to zero
        r["E_wo_min_abs"] = float(loo.abs().min())
        cells[c] = r
        print("%-14s %5d %7.4f %7.4f %7.4f %6.1f %-10s %7.4f (%s) min|loo| %.4f %s" % (
            c, r["n"], r["E"], r["lo"], r["hi"], r["t"], r["flag"] + ("" if r["primary"] else "*"), r["E_wo"], x[5:], r["E_wo_min_abs"], "1 day" if r["one_day"] else ""))
    out["cells"] = cells
    prim = [c for c, r in cells.items() if r["primary"]]
    nmiss = sum(cells[c]["flag"] == "MISS" for c in prim); nunr = sum(cells[c]["flag"] == "UNRESOLVED" for c in prim)
    inside = P["lo"] >= -0.03 and P["hi"] <= 0.03
    v = "FAIL" if abs(P["E"]) > 0.03 else ("PASS" if abs(P["E"]) <= 0.015 and inside and nmiss == 0 else "PROMISING")
    print("\nprimary cells %d, MISS %d, UNRESOLVED %d -> VERDICT %s" % (len(prim), nmiss, nunr, v))
    out["verdict"] = dict(verdict=v, n_primary=len(prim), miss=nmiss, unresolved=nunr)
    # sensitivities
    S = {}
    S["LR8-research"] = stat(T, "E_lr8", dates, W)
    l2, h2 = T.real_R.quantile([0.01, 0.99]); T["E_own"] = T.pred_R - T.real_R.clip(l2, h2)
    S["own-window clip"] = stat(T, "E_own", dates, W); S["no clip"] = stat(T, "E_noclip", dates, W)
    S["without 12-24 (same draws, zero weight)"] = stat(T[T.date != "2026-12-24"], "E", dates, W)
    d20 = [x for x in dates if x != "2026-12-24"]
    S["without 12-24 (fresh 20-date resample)"] = stat(T[T.date != "2026-12-24"], "E", d20, boot_weights(d20))
    S["Testing only"] = stat(T[T.account != "graveyard"], "E", dates, W)
    S["Graveyard only"] = stat(T[T.account == "graveyard"], "E", dates, W)
    # A6(a): re-weight to FIT cell shares
    fs = F.cell.value_counts(normalize=True)
    Tw = T.copy(); ts = T.cell.value_counts(normalize=True); Tw["wt"] = Tw.cell.map(fs / ts); Tw["Ew"] = Tw.E * Tw.wt
    Sx = Tw.groupby("date").Ew.sum().reindex(dates).to_numpy(); Nx = Tw.groupby("date").wt.sum().reindex(dates).to_numpy()
    bs = (W @ Sx) / (W @ Nx)
    S["A6a FIT cell shares (fixed weights)"] = dict(n=len(T), E=float(Sx.sum() / Nx.sum()), lo=float(np.percentile(bs, 5)), hi=float(np.percentile(bs, 95)), t=float("nan"), nsess=21)
    # A9 bound
    k = load(keep_moved=True); k = k[k.win == "TEST"].copy(); k["E"] = k.pred_R - k.real_R.clip(lo, hi)
    S["A9 moved stops kept"] = stat(k, "E", dates, W)
    mv = k[k.moved]; print("A9 added rows %d, on lower clip %.1f%%" % (len(mv), 100 * (mv.real_R <= lo).mean()))
    print("moved share of stops TEST %.2f%%" % (100 * k[k.kind == "stop"].moved.mean()))
    S["GAP (no range)"] = dict(n=len(G), E=float(G.E.mean()), lo=float("nan"), hi=float("nan"), t=float("nan"), nsess=3)
    h = T.strategy.str.contains("holdtr")
    S["[added] stops w/o holdtr"] = stat(T[(T.kind == "stop") & ~h], "E", dates, W)
    S["[added] holdtr stops"] = stat(T[(T.kind == "stop") & h], "E", dates, W)
    print()
    for n_, r in S.items(): print("%-42s n %5d E %7.4f  %7.4f..%7.4f  t %5.1f" % (n_, r["n"], r["E"], r["lo"], r["hi"], r["t"]))
    out["sens"] = S
    ps = T.groupby("date").E.mean()
    print("\nsessions: neg %d of %d, median %.4f, worst %.4f (%s), best %.4f (%s); first 11 %.4f last 10 %.4f" % (
        (ps < 0).sum(), len(ps), ps.median(), ps.min(), ps.idxmin(), ps.max(), ps.idxmax(),
        T[T.date.isin(dates[:11])].E.mean(), T[T.date.isin(dates[11:])].E.mean()))
    print("GAP sessions", G.groupby("date").E.mean().round(4).to_dict())
    print("kind mix TEST", T.kind.value_counts(normalize=True).round(3).to_dict(), "FIT", F.kind.value_counts(normalize=True).round(3).to_dict())
    st_ = T[T.kind == "stop"]; print("stops real %.4f pred %.4f, E bps %.2f" % (st_.y.mean(), st_.pred_R.mean(), ((st_.pred_R - st_.y) * st_.w).mean()))
    out["sessions"] = ps.round(5).to_dict()
    json.dump(out, open(HERE + "/check.json", "w"), indent=1, default=float)
    # extra checks: another seed, clipped bps, A6(b) FIT width mix for the stop cells
    W2 = boot_weights(dates, seed=7)
    print("\nother seed (7): pooled %s ; stop cells:" % {k: round(v, 4) for k, v in stat(T, "E", dates, W2).items() if k in ("lo", "hi")},
          {c: [round(stat(T[T.cell == c], "E", dates, W2)[k], 4) for k in ("lo", "hi")] for c in prim if c.endswith("stop")})
    print("real bps with clipped R: %.2f ; pred %.2f ; diff %.2f" % ((T.y * T.w).mean(), (T.pred_R * T.w).mean(), ((T.pred_R - T.y) * T.w).mean()))
    wb = lambda x: pd.cut(x.w, [0, 50, 100, 200, 1e9], right=False).astype(str)
    out["fitwidth"] = {}
    for c in prim:
        if c in ("long", "short"): continue
        gt, gf = T[T.cell == c], F[F.cell == c]
        sh = wb(gf).value_counts(normalize=True); m = gt.groupby(wb(gt)).E.mean()
        e = float((m * sh.reindex(m.index)).sum() / sh.reindex(m.index).sum()); out["fitwidth"][c] = e
        if c.endswith("stop"): print("A6(b) %s E on FIT width mix %.4f" % (c, e))
    json.dump(out, open(HERE + "/check.json", "w"), indent=1, default=float)
    # A7 class check: do the stop cells also MISS inside each account group?
    out["a7_cells"] = {}
    for nm, g0 in (("Testing", T[T.account != "graveyard"]), ("Graveyard", T[T.account == "graveyard"])):
        for c in [x for x in prim if x.endswith("stop")] + ["all|stop"]:
            g = g0[g0.cell == c] if c != "all|stop" else g0[g0.kind == "stop"]
            r = stat(g, "E", dates, W); r["flag"] = flag(r); out["a7_cells"][nm + " " + c] = r
            print("A7 %-9s %-12s n %4d E %.4f  %.4f..%.4f  %s" % (nm, c, r["n"], r["E"], r["lo"], r["hi"], r["flag"]))
    json.dump(out, open(HERE + "/check.json", "w"), indent=1, default=float)
