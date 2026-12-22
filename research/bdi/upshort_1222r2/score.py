"""upshort_1222r2: score the 20 pre-registered round-2 configs (PREREG.md) on the 2-year screen with round 1's engine
(open lab frames, prod_r + 1.2 bp borrow, first hit per symbol-day, same-minute random baseline). The locked block is
never read. Adds the price-only sector map (sector_map.csv) and the CLOSE exit (15:00-15:55 bars from fetch_post.py).
    python research/bdi/upshort_1222r2/score.py <scratch>   -> results.csv, results.json, engine_check.txt (this folder)
Educational only - not financial advice."""
import json
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = Path("/home/user/MCF")
sys.path.insert(0, str(ROOT))
from mcf.research.gates import prod_r  # noqa: E402
from research.history2y import lib  # noqa: E402

S = Path(sys.argv[1]); S.mkdir(parents=True, exist_ok=True)
LOCK = (pd.Timestamp("2024-11-01").date(), pd.Timestamp("2025-02-28").date())
FIT_MONTHS = {"2024-10", "2025-03", "2025-04", "2025-05", "2025-06", "2025-07", "2025-08", "2025-09"}
GEOMS = ("t1s1", "t05s1")
BORROW = 1.2e-4
ETFS = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC", "SMH", "XBI", "KRE", "XHB", "XRT", "IGV"]
U = pd.read_csv(ROOT / "data" / "universe.csv")
ETF = re.compile(r"ETF|Trust|Fund|ProShares|Direxion|iShares|SPDR|2X|3X|Daily", re.I)
STOCKS = set(U[(U.easy_to_borrow.astype(str) == "True") & ~U.name.fillna("").str.contains(ETF)].symbol)
MAP = pd.read_csv(HERE / "sector_map.csv")[["symbol", "sector"]]
MAP = MAP[MAP.sector != "unmapped"]
COLS = ["symbol", "date", "tod", "close", "high", "adv20", "atr_d", "gap", "fromOpen", "vwapDistPct", "rsi5",
        "dist_lod_atr"] + [f"{k}_short_{g}" for g in GEOMS for k in ("r", "win")]

DLY = lib.daily().sort_values(["symbol", "date"])
g = DLY.groupby("symbol")
DLY["pret"] = (DLY.close / g.close.shift(1) - 1) * 100
DLY["pvr"] = DLY.volume / g.volume.transform(lambda v: v.shift(1).rolling(20, min_periods=10).mean())
DLY["nextdate"] = g.date.shift(-1)
PRIOR = DLY.dropna(subset=["nextdate"])[["symbol", "nextdate", "pret", "pvr"]].rename(columns={"nextdate": "date"})
PRIOR["date"] = pd.to_datetime(PRIOR["date"]).dt.date
SECP = PRIOR[PRIOR.symbol.isin(ETFS)][["symbol", "date", "pret"]].rename(columns={"symbol": "sector", "pret": "sec_pret"})
SPYC = DLY[DLY.symbol == "SPY"].set_index(pd.to_datetime(DLY[DLY.symbol == "SPY"].date).dt.date).close
POST = None


def init():
    global POST
    p = pd.read_parquet(S / "post1500.parquet")
    p["date"] = pd.to_datetime(p["date"]).dt.date
    agg = p.groupby(["symbol", "date"]).agg(post_high=("high", "max"), n_post=("tod", "size"))
    last = p[p.tod == 1555].set_index(["symbol", "date"]).close.rename("c1555")
    POST = agg.join(last).reset_index()


def month(m):
    d = lib.load_month(m, COLS)
    assert not ((d.date >= LOCK[0]) & (d.date <= LOCK[1])).any()
    spy = d[d.symbol == "SPY"][["date", "tod", "fromOpen", "close"]].rename(columns={"fromOpen": "spy_fo", "close": "spy_px"})
    etf = d[d.symbol.isin(ETFS)][["symbol", "date", "tod", "fromOpen"]].rename(columns={"symbol": "sector", "fromOpen": "sec_fo"})
    d = d[(d.adv20 >= 95e6) & (d.close >= 5) & (d.atr_d > 0) & d.symbol.isin(STOCKS)].reset_index(drop=True)
    d = d.merge(spy[["date", "tod", "spy_fo"]], on=["date", "tod"], how="left")
    d = d.merge(MAP, on="symbol", how="left").merge(etf, on=["sector", "date", "tod"], how="left")
    d = d.merge(PRIOR, on=["symbol", "date"], how="left").merge(SECP, on=["sector", "date"], how="left")
    d = d.merge(POST, on=["symbol", "date"], how="left")
    d = d.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    key = (d.symbol.astype(str) + "|" + d.date.astype(str)).to_numpy()
    gg = d.groupby(key, sort=False)
    d["rs"] = d.fromOpen - d.spy_fo
    d["rs_sec"] = d.fromOpen - d.sec_fo
    d["p_vw"] = gg.vwapDistPct.shift(1)
    d["prevbar_close"] = gg.close.shift(1)
    vw10 = d.vwapDistPct.where(d.tod >= 1000)
    d["_vm"] = vw10.groupby(key, sort=False).cummax()
    d["vwmax_prev"] = d.groupby(key, sort=False)["_vm"].shift(1)
    orl = (d.close - d.dist_lod_atr * d.atr_d).where(d.tod == 950)
    d["orl"] = orl.groupby(key, sort=False).transform("max")
    # CLOSE exit: 1R stop on every later 5-min high (frame bars to 15:00, then the fetched 15:00-15:55 bars), else the 15:55 close
    rev = d.high[::-1].groupby(key[::-1], sort=False).cummax()[::-1]
    d["fut_high"] = pd.Series(rev.to_numpy(), index=d.index).groupby(key, sort=False).shift(-1)
    fh = np.fmax(d.fut_high.to_numpy(float), d.post_high.to_numpy(float))
    R = 0.25 * d.atr_d.to_numpy(float)
    c = d.close.to_numpy(float)
    stop = c + R
    have = (d.n_post.to_numpy(float) >= 11) & np.isfinite(d.c1555.to_numpy(float))
    stopped = fh >= stop
    val = np.where(stopped, -1.0, (c - d.c1555.to_numpy(float)) / R)
    lab = np.where(have, val - 2 * 0.01 / R, np.nan)
    d["r_short_close"], d["win_short_close"] = lab, 0.0
    # engine check: timed-exit t1s1 rows -> implied 15:55 close vs fetched; frame stop vs CLOSE "no stop"
    lr = d.r_short_t1s1.to_numpy(float) + 2 * 0.01 / R
    timed = have & np.isfinite(lr) & (np.abs(np.abs(lr) - 1) > 1e-3)
    imp = c - lr * R
    chk = dict(month=m, timed=int(timed.sum()),
               close_match=int((np.abs(imp[timed] - d.c1555.to_numpy(float)[timed]) <= 0.011 + 1e-4 * c[timed]).sum()),
               frame_stop=int((have & (np.abs(lr + 1) < 1e-3)).sum()),
               frame_stop_but_no_close_stop=int((have & (np.abs(lr + 1) < 1e-3) & ~stopped).sum()),
               rows=int(len(d)), rows_no_post=int((~have).sum()))
    for geo in GEOMS + ("close",):
        r = d[f"r_short_{geo}"].to_numpy(float)
        ok = np.isfinite(r)
        pr = np.full(len(d), np.nan)
        pr[ok] = prod_r(r[ok], d[f"win_short_{geo}"].to_numpy(float)[ok], c[ok], d.atr_d.to_numpy(float)[ok],
                        "t1s1" if geo == "close" else geo, tod=d.tod.to_numpy(float)[ok])
        pr[ok] -= BORROW * c[ok] / R[ok]
        d[f"p_{geo}"] = pr
        d[f"b_{geo}"] = d.groupby(["date", "tod"])[f"p_{geo}"].transform("mean")
    s950 = spy[spy.tod == 950].set_index("date").spy_px
    tod, rs, vw, pvw = d.tod, d.rs, d.vwapDistPct, d.p_vw
    h3base = (d.pvr >= 2) & (tod >= 1000) & (tod <= 1300)
    masks = {"REF H3 prior<=-4.0": (["t05s1"], h3base & (d.pret <= -4) & (rs <= 0) & (vw < 0) & (d.rsi5 >= 60))}
    for Z in (-4.0, -7.0):
        b = h3base & (d.pret <= Z) & (rs <= 0)
        masks[f"A1 FB prior<={Z}"] = (["t05s1", "close"], b & (d.vwmax_prev >= 0) & (vw < 0))
        masks[f"A1 ORB prior<={Z}"] = (["t05s1", "close"], b & (d.prevbar_close >= d.orl) & (d.close < d.orl))
    for X in (1.5, 3.0):
        masks[f"A2 SECLAG rs_sec<=-{X}"] = (list(GEOMS), (tod >= 1030) & (tod <= 1130) & (d.rs_sec <= -X) & (d.gap > -1.0)
                                            & (pvw > 0) & (vw <= 0))
        masks[f"A2P SECLAG-NEWS rs_sec<=-{X}"] = (list(GEOMS), h3base & (d.pret <= -4) & (d.rs_sec <= -X) & (pvw > 0) & (vw <= 0))
    for Y in (3, 5):
        masks[f"A3 SECREL-H3 vs_sector<=-{Y}"] = (["t05s1", "t1s1"], h3base & (d.pret <= -4) & (rs <= 0) & (vw < 0)
                                                  & (d.rsi5 >= 60) & (d.pret - d.sec_pret <= -Y))
    out = []
    for name, (geos, mk) in masks.items():
        for geo in geos:
            sel = mk.fillna(False).to_numpy() & np.isfinite(d[f"p_{geo}"].to_numpy())
            x = d.loc[sel, ["symbol", "date", "tod", "sector", f"p_{geo}", f"b_{geo}"]].drop_duplicates(["symbol", "date"])
            x = x.rename(columns={f"p_{geo}": "r", f"b_{geo}": "base"})
            x["cfg"] = f"{name} {geo}"
            out.append(x)
    t = pd.concat(out, ignore_index=True)
    t["month"] = m
    t["spy950c"] = t.date.map(lambda z: (SPYC.get(z, np.nan) / s950.get(z, np.nan) - 1) * 100)
    rnd = d[(tod >= 1000) & (tod <= 1500)].groupby("date")[[f"p_{g}" for g in GEOMS + ("close",)]].mean().reset_index()
    rnd["month"] = m
    print(m, len(d), len(t), chk, flush=True)
    return t, rnd, chk


def dstat(x):
    r = x.r.to_numpy()
    n = len(r)
    if n < 2:
        return dict(n=n, avg=float(r.mean()) if n else np.nan)
    day = x.groupby("date").r.agg(["sum", "size"])
    mu = r.mean()
    se = np.sqrt(((day["sum"] - day["size"] * mu) ** 2).sum()) / n
    top = day["sum"].sort_values(ascending=False).index
    wo = x[x.date != top[0]].r
    wo2 = x[~x.date.isin(top[:2])].r
    ex = (x.r - x.base)
    exd = x.assign(e=ex).groupby("date").e.agg(["sum", "size"])
    xse = np.sqrt(((exd["sum"] - exd["size"] * ex.mean()) ** 2).sum()) / n
    return dict(n=n, sess=int(len(day)), avg=round(mu, 4), wo_best=round(float(wo.mean()), 4),
                wo_top2=round(float(wo2.mean()), 4) if len(wo2) else np.nan, t=round(mu / se, 2) if se else np.nan,
                tot=round(float(r.sum()), 1), best_share=round(float(day["sum"].max() / r.sum()), 2) if r.sum() > 0 else None,
                excess=round(float(ex.mean()), 4), excess_t=round(float(ex.mean() / xse), 2) if xse else np.nan,
                win=round(float((r > 0).mean()), 3))


def main():
    ms = lib.months()
    with Pool(3, initializer=init) as p:
        res = p.map(month, ms)
    T = pd.concat([a for a, _, _ in res], ignore_index=True)
    RND = pd.concat([b for _, b, _ in res], ignore_index=True)
    CHK = pd.DataFrame([c for _, _, c in res])
    T["period"] = np.where(T.month.isin(FIT_MONTHS), "fit", "check")
    T["day"] = np.select([T.spy950c > 0.3, T.spy950c < -0.3], ["up", "down"], "flat")
    T.to_parquet(S / "trades_r2.parquet")
    rows = []
    for c, x in T.groupby("cfg", sort=False):
        row = {"cfg": c}
        for lab, y in (("all", x), ("fit", x[x.period == "fit"]), ("check", x[x.period == "check"]),
                       ("up", x[x.day == "up"]), ("flat", x[x.day == "flat"]), ("down", x[x.day == "down"]),
                       ("up_check", x[(x.day == "up") & (x.period == "check")])):
            row.update({f"{lab}_{k}": v for k, v in dstat(y).items()})
        rb = (row["all_avg"] <= -0.05 and row["all_t"] <= -2) or (row["fit_avg"] < -0.03 and row["check_avg"] < -0.03)
        c1 = row["all_avg"] > 0 and row["check_avg"] > 0
        c2 = row["up_n"] >= 40 and row["up_avg"] > 0 and row["up_wo_best"] > 0
        c3 = row["all_t"] >= 2.0
        c4 = row["all_excess"] > 0 and row["all_excess_t"] >= 2.0
        c5 = row["all_n"] >= 150
        row.update(c1=c1, c2=c2, c3=c3, c4=c4, c5=c5, really_bad=rb,
                   verdict="PROMISING" if all((c1, c2, c3, c4, c5)) and not rb else
                   "NEAR-MISS" if c1 and c2 and not rb else "REALLY BAD" if rb else "FAIL")
        rows.append(row)
    R = pd.DataFrame(rows)
    R["idea"] = R.cfg.str.split().str[0]
    C = R[R.idea != "REF"]
    fin = C.loc[C.groupby("idea").fit_avg.idxmax(), "cfg"].tolist()
    R["finalist"] = R.cfg.isin(fin)
    R.to_csv(HERE / "results.csv", index=False)
    T2 = T[["date", "day"]].drop_duplicates()
    RND = RND.merge(T2, on="date", how="left")
    ref = RND.groupby("day")[["p_t1s1", "p_t05s1", "p_close"]].mean().round(4).to_dict()
    ck = CHK.sum(numeric_only=True)
    eng = (f"Educational only - not financial advice.\nengine check (CLOSE exit join), all open months:\n"
           f"timed-exit t1s1 rows {int(ck.timed)}: implied 15:55 close matches the fetched one within 1c+1bp in "
           f"{ck.close_match / ck.timed:.2%}\nframe t1s1 stop-outs {int(ck.frame_stop)}: CLOSE engine also sees the stop "
           f"in {1 - ck.frame_stop_but_no_close_stop / ck.frame_stop:.2%}\nuniverse rows {int(ck.rows)}, rows without the "
           f"15:00-15:55 bars (CLOSE not scored) {int(ck.rows_no_post)}\n")
    (HERE / "engine_check.txt").write_text(eng)
    (HERE / "results.json").write_text(json.dumps({"note": "Educational only - not financial advice. 2-year screen (lab frames, "
                                                   "prod_r + 1.2 bp borrow), locked block never read.", "configs": int(len(C)),
                                                   "cumulative_configs_with_round1": int(len(C)) + 18,
                                                   "sessions": {k: int(v) for k, v in T2.day.value_counts().items()},
                                                   "random_short_by_daytype": ref, "finalists": fin}, indent=1) + "\n")
    print(eng)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    print(R[["cfg", "all_n", "all_avg", "all_wo_best", "all_wo_top2", "all_t", "all_best_share", "all_excess", "all_excess_t",
             "fit_avg", "check_avg", "up_n", "up_avg", "up_wo_best", "up_excess", "up_excess_t", "flat_avg", "down_avg",
             "verdict", "finalist"]].to_string(index=False))
    print("random short by day type:", ref)


if __name__ == "__main__":
    main()
