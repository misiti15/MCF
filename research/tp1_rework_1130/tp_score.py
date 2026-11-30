"""TP1-REWORK-1130 bench scoring (PREREG.md, engine 1): gap-down family candidate lots from tp_bench.py, entry >= $5,
shorts ETB >= 0.9, LIVE-L costs; the 4 pre-registered skip configs vs same-day random (500 draws, matched per setup-day)
and a constant cut; per split FIT / CHECK / T2. Locked block never read (asserted).
Usage (repo root): python research/tp1_rework_1130/tp_score.py WORK DATA.  Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research/ultimate_1119/top10")); sys.path.insert(0, str(ROOT / "research/primshorts_1126"))
sys.path.insert(0, str(HERE))
import bench10 as B  # noqa: E402
import calib_live as CL  # noqa: E402
from gaps import CONFIGS, gap_table, skip_masks  # noqa: E402

W, D = Path(sys.argv[1]), Path(sys.argv[2]); LOCK = ("2024-11-01", "2025-02-28")
FAM = ["L3-gap-slope-fromopen-FD", "RW3-gapdn-rsi5pop-flowsell-short-FD", "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD",
       "L3-gap-slope-lowdist-FD", "L3-gap-slope-rsi5hi-FD", "RW1-gapdn-bounce-flowsell-short-FD", "RW7-gapdn-bounce-early-short-FD",
       "RW3S-gapdn-flowsell-short-FD", "NM-MF3-qqqdn-gapdn-FD"]
SHORT = {s: s.split("-gap")[0].replace("-heat30-flowsell-rsi5pop", "").replace("-qqqdn", "") for s in FAM}
SHORT.update({"L3-gap-slope-fromopen-FD": "L3-fromopen", "L3-gap-slope-lowdist-FD": "L3-lowdist", "L3-gap-slope-rsi5hi-FD": "L3-rsi5hi"})


def period(d):
    if ("2024-10-01" <= d <= "2024-10-31") or ("2025-03-01" <= d <= "2025-09-30"): return "FIT"
    if "2025-10-01" <= d <= "2026-11-04": return "CHECK"
    if "2023-01-03" <= d <= "2024-09-13": return "T2"
    return "none"


def nolock(ds):
    d = pd.Series(list(ds)).astype(str); assert not ((d >= LOCK[0]) & (d <= LOCK[1])).any(), "locked block row found"


def load_lots():
    x = pd.concat([pd.read_parquet(W / f) for f in ("trades_t1.parquet", "trades_t2.parquet")], ignore_index=True)
    x["date"] = x.date.astype(str); x = B.add_r(x); x["per"] = x.date.map(period); x = x[x.per != "none"]; nolock(x.date.unique())
    etb = pd.read_parquet(W / "etb_rate.parquet").rate
    x = x[(x.entry >= 5) & ((x.side > 0) | x.symbol.map(etb).fillna(0).ge(0.9))].copy()
    cells = json.load(open(ROOT / "research/primshorts_1126/cells_live.json"))
    kd = np.where(x.kind == 2, "target", np.where(x.kind == 1, "stop", "market"))
    x["r_lr8"] = x.r
    x["r_live"] = np.where(x.side < 0, x.r_gross - CL.predict_R(cells, x.entry.to_numpy(), x.risk.to_numpy(), kd), x.r)
    return x.reset_index(drop=True)


def attach(x, K):
    x = x.merge(K, on=["symbol", "date"], how="left", validate="many_to_one")
    S = skip_masks(x)
    for c in CONFIGS:
        x[c] = S[c] & x.setup.isin(FAM).to_numpy()
    return x


def rand_ctl(r, gid, k_by_g, draws, rng):
    """same count per group (setup-day) removed at random; returns array of dR for each draw."""
    n = len(r); order0 = np.argsort(gid, kind="stable"); g_sorted = gid[order0]
    starts = np.r_[0, np.flatnonzero(np.diff(g_sorted)) + 1]; sizes = np.diff(np.r_[starts, n])
    kk = np.zeros(len(starts), int)
    ug = g_sorted[starts]
    kk = np.array([k_by_g.get(int(g), 0) for g in ug])
    rank_base = np.repeat(starts, sizes); kmax = np.repeat(kk, sizes)
    out = np.empty(draws)
    for i in range(draws):
        u = rng.random(n)
        o = np.lexsort((u, gid))          # grouped by gid, random within
        pos = np.arange(n) - rank_base     # rank within group (o is grouped the same way as order0)
        sel = o[pos < kmax]
        out[i] = -r[sel].sum()
    return out


def stats(x, per, cfg, rng, sessions):
    y = x[(x.per == per) & x.setup.isin(FAM)]
    r = y.r_live.to_numpy(); rm = y[cfg].to_numpy()
    dR = -r[rm].sum(); f = rm.mean()
    daily_d = (-y.r_live.where(y[cfg], 0.0)).groupby(y.date).sum().reindex(sessions, fill_value=0.0)
    t = daily_d.mean() / (daily_d.std(ddof=1) / np.sqrt(len(daily_d))) if daily_d.std() > 0 else np.nan
    best = daily_d.max(); dd_pos = daily_d[daily_d != 0]
    base_day = y.groupby("date").r_live.sum().reindex(sessions, fill_value=0.0)
    after_day = y[~y[cfg]].groupby("date").r_live.sum().reindex(sessions, fill_value=0.0)
    gid = pd.factorize(y.setup + "|" + y.date)[0]
    kg = pd.Series(rm).groupby(gid).sum(); kg = kg[kg > 0].astype(int).to_dict()
    sims = rand_ctl(r, gid, kg, 500, rng)
    ps = []
    for s in FAM:
        z = y[y.setup == s]
        if not len(z): continue
        zr = z[z[cfg]]
        ps.append(dict(setup=SHORT[s], n=len(z), removed=len(zr), rm_avg=zr.r_live.mean() if len(zr) else np.nan,
                       kept_avg=z[~z[cfg]].r_live.mean(), dR=-zr.r_live.sum(), dR25=-zr.r_live.sum() * 25 / len(sessions)))
    ps = pd.DataFrame(ps)
    hit = ps[ps.removed > 0]
    return dict(cfg=cfg, per=per, sessions=len(sessions), lots=len(y), removed=int(rm.sum()), share=f,
                rm_avg=r[rm].mean() if rm.any() else np.nan, kept_avg=r[~rm].mean(), dR=dR, dR_per_sess=dR / len(sessions), t_day=t,
                best_share=best / dR if dR > 0 else np.nan, dR_wo_best=dR - best, sess_pos=f"{int((dd_pos > 0).sum())}/{len(dd_pos)}",
                rand_mean=sims.mean(), rand_p95=np.percentile(sims, 95), pct=(sims < dR).mean() * 100, const=-f * r.sum(),
                better=int((hit.dR > 0).sum()), better_R=hit.loc[hit.dR > 0, "dR"].sum(), worse=int((hit.dR < 0).sum()),
                worse_R=hit.loc[hit.dR < 0, "dR"].sum(), worst_setup=hit.loc[hit.dR.idxmin(), "setup"] if len(hit) else "",
                worst_dR=hit.dR.min() if len(hit) else 0.0, worst_dR25=hit.dR25.min() if len(hit) else 0.0,
                red_before=int((base_day < 0).sum()), red_after=int((after_day < 0).sum()),
                worst5_before=base_day.nsmallest(5).sum(), worst5_after=after_day.nsmallest(5).sum()), ps.assign(cfg=cfg, per=per)


if __name__ == "__main__":
    x = load_lots()
    K = gap_table(D)
    x = attach(x, K)
    fam = x[x.setup.isin(FAM)]
    print(f"lots after filters {len(x)} (family {len(fam)}); by setup/split:")
    print(fam.groupby(["setup", "per"]).size().unstack().to_string())
    cov = fam.gP.notna() & fam.gV.notna()
    print(f"gap coverage (pc + 09:30 bar): {cov.mean():.1%}; missing kept as is: {int((~cov).sum())}")
    print(f"first print vs official (daily) open differ by > 0.1 pp on {((fam.gP - fam.gO).abs() > 0.1).mean():.1%} of family lots; "
          f"|gP - gV| > 1 pp on {(fam.d.abs() > 1).mean():.1%}; sign differs on {((fam.gP < 0) != (fam.gV < 0))[cov].mean():.1%}")
    print(f"lab gap (cache print) vs Alpaca first-print gap: median |diff| {(fam.gap - fam.gP).abs().median():.3f} pp")
    rng = np.random.default_rng(1130)
    cal = sorted(x.date.unique())
    S, P = [], []
    for per in ("CHECK", "T2", "FIT"):
        ses = [d for d in cal if period(d) == per]
        for c in CONFIGS:
            s, p = stats(x, per, c, rng, ses); S.append(s); P.append(p)
            print(f"{per} {c}: removed {s['removed']} ({s['share']:.1%}) dR {s['dR']:+.1f} t {s['t_day']:.2f} pct {s['pct']:.0f} "
                  f"const {s['const']:+.1f} worst {s['worst_setup']} {s['worst_dR']:+.1f}", flush=True)
    S = pd.DataFrame(S); P = pd.concat(P)
    S.round(4).to_csv(HERE / "bench_results.csv", index=False); P.round(4).to_csv(HERE / "bench_setups.csv", index=False)
    pd.set_option("display.width", 300); pd.set_option("display.max_columns", 50)
    txt = S.round(3).to_string(index=False) + "\n\nper setup:\n" + P.round(3).to_string(index=False)
    (HERE / "bench_out.txt").write_text(txt + "\n\nEducational only - not financial advice.\n")
    x[x.setup.isin(FAM + ["NM-ETF-late-dip-di-long"])][["setup", "symbol", "date", "per", "tod", "side", "entry", "risk", "px", "kind",
                                                       "em", "xm", "r_gross", "r_lr8", "r_live"] + CONFIGS].to_parquet(W / "lots_tp.parquet")
    print(txt[:3000])
