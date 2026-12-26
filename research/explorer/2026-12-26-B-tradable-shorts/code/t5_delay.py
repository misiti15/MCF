"""B13 Part 5: how late can the fill be? RECENT, tradable basis (ETB stocks, usable days), 1-minute path. Port of B1 p5_fill_stress.py to the nx cost basis of build.py.
  m0 / m1 / m2 = entry at the open of the first 1-minute bar at or after signal close + 0 / 1 / 2 minutes; stop and target re-anchored on that fill, same 1R (0.25 x daily ATR at the signal);
  stop first inside a bar, a stop jumped over fills at the open, flat at the last bar before 15:55. Cost = build.py nx: production cost (cents on that day's shares) + 1.4 bp + 3 bp on EVERY stop fill incl. trailing.
  nx5 = the 5-minute nx number of trades_new. chk = nx5 rebuilt here from the same 1-minute bars (must match). All bases on identical trades.
Label: one-off simulator (B13 1-minute path). Usage: python t5_delay.py [report]. Env B13_DATA, MCF_ROOT, T5_TMP. Educational only - not financial advice."""
import os, sys, time
from multiprocessing import Pool
from pathlib import Path
import numba, numpy as np, pandas as pd
import lib
M1 = Path(os.environ["MCF_ROOT"]) / "data/cache_hist/1Min"; TMP = Path(os.environ["T5_TMP"]); BASES = ["nx5", "m0", "m1", "m2"]
GEO = {"t05s1": (.5, 1., 0.), "t1s1": (1., 1., 0.), "t1s05": (1., .5, 0.), "t05s05": (.5, .5, 0.), "hold": (0., 1., 0.), "holdtr": (0., 1., 1.)}
LO, HI = pd.Timestamp("2024-11-01", tz="America/New_York"), pd.Timestamp("2025-03-01", tz="America/New_York")

@numba.njit(cache=False)
def walk(o, h, l, c, st, en, Rv, cent, tier, mult, up, dn, tr):
    """short from the open of bar st to the close of bar en. returns gross R, full nx cost R, exit kind (0 time, 1 target, 2 any stop), entry"""
    n = len(st); G = np.full(n, np.nan); C = np.full(n, np.nan); K = np.full(n, -1, np.int8); E = np.full(n, np.nan)
    for q in range(n):
        if st[q] < 0 or st[q] > en[q] or not (Rv[q] > 0): continue
        R = Rv[q]; e = o[st[q]]; stop = e + dn[q] * R; tgt = e - up[q] * R; mfe = 0.; x = c[en[q]]; k = 0
        for j in range(st[q], en[q] + 1):
            if h[j] >= stop: x = max(stop, o[j]); k = 2; break
            if up[q] > 0 and l[j] <= tgt: x = tgt; k = 1; break
            mfe = max(mfe, (e - l[j]) / R)
            if tr[q] > 0 and mfe >= tr[q]: stop = min(stop, e - (mfe - tr[q]) * R)
        u = .01 * cent[q]; ec = (u + e * 1e-4) * mult[q]; xc = 0. if k == 1 else u + x * 1e-4 + (2 * u if k == 2 else 0.)
        G[q] = (e - x) / R; C[q] = tier[q] * (ec + xc) / R + (1.4e-4 + 3e-4 * (k == 2)) * e / R; K[q] = k; E[q] = e
    return G, C, K, E

def one(a):
    s, g = a; f = M1 / f"{s.replace('/', '_')}.parquet"
    b = pd.read_parquet(f, columns=["open", "high", "low", "close"], filters=[[("__index_level_0__", "<", LO)], [("__index_level_0__", ">=", HI)]])
    ix = b.index.tz_convert("America/New_York").tz_localize(None).to_numpy().astype("datetime64[m]").astype(np.int64); o, h, l, c = b.to_numpy(float).T.copy()
    day = pd.to_datetime(g.date).to_numpy().astype("datetime64[D]").astype(np.int64) * 1440; t = g.tod.to_numpy(); T = day + t // 100 * 60 + t % 100; end = np.searchsorted(ix, day + 955) - 1
    sig = np.searchsorted(ix, T) - 1; sc = c[sig]; Rv = .25 * g.atrp.to_numpy() / 100 * sc; cent = sc / g.close.to_numpy(); tier = np.where((g.gap.abs() >= 20) | (g.close < 5), 3., 1.); mult = np.where(t < 1030, 1.4, 1.)
    up, dn, tr = np.array([GEO[z] for z in g.geom]).T.copy(); r = pd.DataFrame({"row": g.row.to_numpy(), "sig_ok": (sig >= 0) & (ix[sig] >= T - 5)})
    for k in range(3):
        st = np.searchsorted(ix, T + k); r[f"m{k}_g"], r[f"m{k}_c"], r[f"m{k}_k"], e = walk(o, h, l, c, st, end, Rv, cent, tier, mult, up, dn, tr); r[f"late{k}"] = np.where(np.isfinite(e), ix[np.minimum(st, len(ix) - 1)] - T - k, np.nan); r[f"drift{k}"] = (sc - e) / Rv
    b5 = ix // 5; s5 = np.flatnonzero(np.r_[True, b5[1:] != b5[:-1]]); e5 = np.r_[s5[1:] - 1, len(ix) - 1]
    r["chk_g"], r["chk_c"], _, _ = walk(o[s5], np.maximum.reduceat(h, s5), np.minimum.reduceat(l, s5), c[e5], np.searchsorted(b5[s5], T // 5), np.searchsorted(s5, end, "right") - 1, Rv, cent, tier, mult, up, dn, tr); return r

def run():
    t0 = time.time(); d = lib.load("new"); d = d[d.trad & d.ok & d.nx.notna()].reset_index(drop=True); d["row"] = np.arange(len(d))
    with Pool(2) as p: r = pd.concat(p.imap_unordered(one, [(s, g) for s, g in d.groupby("sym")], chunksize=8))
    d = d.merge(r, on="row", validate="1:1"); d["nx5_g"], d["nx5_c"] = d.nx_g, d.nx_c; d["chk"] = d.chk_g - d.chk_c
    for b in BASES: d[b] = d[b + "_g"] - d[b + "_c"]
    assert not d.date.between("2024-11-01", "2025-02-28").any(); d.to_parquet(TMP / "t5_trades.parquet"); print(len(d), "trades", round(time.time() - t0), "s")

def pool_stats(d, col):
    """equal rule weights: Z_day = mean over rules of (rule's day total / its n), so the days sum to the mean of the rule averages (PREREG 3b form); every row must be finite"""
    n = d.groupby("id").size(); K = len(n); w = 1 / d.id.map(n).to_numpy() / K; Z = pd.Series(d[col].to_numpy() * w).groupby(d.date.to_numpy()).sum(); W = pd.Series(w).groupby(d.date.to_numpy()).sum()
    mu = Z.sum(); D = len(Z); se = np.sqrt(((Z - W * mu) ** 2).sum() * D / (D - 1)); o = Z.sort_values(ascending=False).index
    def wo(j): x = d[~d.date.isin(o[:j])]; return x.groupby("id")[col].mean().mean()
    return dict(n=len(d), days=D, avg=mu, t=mu / se, wo_best=wo(1), wo_top2=wo(2), best_share=Z[o[0]] / mu if mu > 0 else np.nan, best_day=o[0])

def report():
    d = pd.read_parquet(TMP / "t5_trades.parquet"); full = d[BASES].notna().all(axis=1); e = (d.chk - d.nx).abs()
    C = dict(trades=len(d), kept=int(full.sum()), signal_bar_found=d.sig_ok.mean(), rebuilt5_equal=float((e < 1e-6).mean()), rebuilt5_max_diff=e.max(), **{f"exact_minute_m{k}": (d[f"late{k}"] == 0).mean() for k in range(3)}, late_over5_m0=int((d.late0 > 5).sum()), m0_equals_nx5=((d.m0 - d.nx).abs() < 1e-6).mean(), m0_within_025=((d.m0 - d.nx).abs() <= .25).mean())
    pd.Series(C).to_csv(lib.RES / "t5_check.csv", header=["value"]); print(pd.Series(C).to_string()); d = d[full]; import json; ids = json.loads((lib.RES / "survivors.json").read_text())["ids"]; L, Q = [], []
    for cut, x in (("all", d), ("not_down10", d[d.chg > -10])):
        for who, g in [(i, x[x.id == i]) for i in ids] + [("POOL111", x)]:
            f = pool_stats if who == "POOL111" else lambda a, c: lib.stats(a[c], a.date); m = (lambda c: g.groupby("id")[c].mean().mean()) if who == "POOL111" else (lambda c: g[c].mean())
            for b in BASES:
                k = g.assign(**{z: (g[b + "_k"] if b != "nx5" else g.nx_k) == v for z, v in (("time", 0), ("target", 1), ("stop", 2))}); m2 = (lambda c: k.groupby("id")[c].mean().mean()) if who == "POOL111" else (lambda c: k[c].mean())
                G = f(g, b + "_g"); L.append(dict(cut=cut, who=who, basis=b, **f(g, b), gross=G["avg"], gross_t=G["t"], cost=m(b + "_c"), drift_in=m("drift" + b[1]) if b != "nx5" else np.nan, target=m2("target"), stop=m2("stop"), time=m2("time")))
            for a, b in (("m0", "nx5"), ("m1", "m0"), ("m2", "m0"), ("m2", "m1")):
                y = g.assign(dg=g[a + "_g"] - g[b + "_g"], dn=g[a] - g[b]); P, B, _ = lib.rule_boot(y, ["dg", "dn"], min_n=1); s, sn = f(y, "dg"), f(y, "dn"); q = np.nanpercentile(B, [2.5, 97.5], axis=0)
                Q.append(dict(cut=cut, who=who, step=f"{a}-{b}", n=len(y), gross_diff=P[0], g_lo=q[0, 0], g_hi=q[1, 0], g_t=s["t"], net_diff=P[1], n_lo=q[0, 1], n_hi=q[1, 1], n_t=sn["t"], same=(y.dg.abs() < 1e-9).mean()))
    L, Q = pd.DataFrame(L), pd.DataFrame(Q); L.round(4).to_csv(lib.RES / "t5_delay.csv", index=False); Q.round(4).to_csv(lib.RES / "t5_decay.csv", index=False)
    R = d.groupby("id").agg(n=("m0", "size"), days=("date", "nunique"), geom=("geom", "first"), **{b: (b, "mean") for b in BASES}, **{b + "_g": (b + "_g", "mean") for b in BASES}); R.round(4).to_csv(lib.RES / "t5_rules.csv")
    print(L.round(3).to_string()); print(Q.round(4).to_string()); print("rules with avg>0 / gross>0", {b: (int((R[b] > 0).sum()), int((R[b + "_g"] > 0).sum())) for b in BASES}); print("gross falls m0->m2 in", int((R.m2_g < R.m0_g).sum()), "of", len(R))
    v = R.assign(rules=1).groupby("geom").agg({"rules": "sum", "n": "sum", **{b + "_g": "mean" for b in BASES}, **{b: "mean" for b in BASES}}); v.round(4).to_csv(lib.RES / "t5_geom.csv"); print(v.round(3).to_string())

if __name__ == "__main__":
    pd.set_option("display.width", 280, "display.max_columns", 40)
    if "report" not in sys.argv: run()
    report()
