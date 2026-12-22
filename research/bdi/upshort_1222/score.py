"""upshort_1222 step 3: score the 18 pre-registered configs (PREREG.md) on the 2-year screen (open lab frames, prod_r
costs + 1.2 bp borrow, first hit per symbol-day, same-minute random baseline). The locked block is never read.
    python research/bdi/upshort_1222/score.py <scratch>   -> results.csv, results.json (this folder); trades in <scratch>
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
U = pd.read_csv(ROOT / "data" / "universe.csv")
ETF = re.compile(r"ETF|Trust|Fund|ProShares|Direxion|iShares|SPDR|2X|3X|Daily", re.I)
STOCKS = set(U[(U.easy_to_borrow.astype(str) == "True") & ~U.name.fillna("").str.contains(ETF)].symbol)
COLS = ["symbol", "date", "tod", "close", "adv20", "atr_d", "gap", "fromOpen", "vwapDistPct", "rsi5", "dist_pdh_atr",
        "dist_lod_atr"] + [f"{k}_short_{g}" for g in GEOMS for k in ("r", "win")]

DLY = lib.daily()
DLY = DLY.sort_values(["symbol", "date"])
g = DLY.groupby("symbol")
DLY["pret"] = (DLY.close / g.close.shift(1) - 1) * 100          # that session's close-to-close
DLY["pvr"] = DLY.volume / g.volume.transform(lambda v: v.shift(1).rolling(20, min_periods=10).mean())
DLY["nextdate"] = g.date.shift(-1)                               # the row describes the PRIOR session of nextdate
PRIOR = DLY.dropna(subset=["nextdate"])[["symbol", "nextdate", "pret", "pvr"]].rename(columns={"nextdate": "date"})
PRIOR["date"] = pd.to_datetime(PRIOR["date"]).dt.date
SPYC = DLY[DLY.symbol == "SPY"].set_index(pd.to_datetime(DLY[DLY.symbol == "SPY"].date).dt.date).close


def month(m):
    d = lib.load_month(m, COLS)
    assert not ((d.date >= LOCK[0]) & (d.date <= LOCK[1])).any()
    spy = d[d.symbol == "SPY"][["date", "tod", "fromOpen", "close"]].rename(columns={"fromOpen": "spy_fo", "close": "spy_px"})
    d = d[(d.adv20 >= 95e6) & (d.close >= 5) & (d.atr_d > 0) & d.symbol.isin(STOCKS)].reset_index(drop=True)
    d = d.merge(spy[["date", "tod", "spy_fo"]], on=["date", "tod"], how="left")
    d = d.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    key = d.symbol.astype(str) + "|" + d.date.astype(str)
    gg = d.groupby(key.to_numpy(), sort=False)
    d["p_vw"] = gg.vwapDistPct.shift(1)
    d["_cm"] = gg.dist_pdh_atr.cummin()
    d["pdh_min_prev"] = d.groupby(key.to_numpy(), sort=False)["_cm"].shift(1)
    d = d.merge(PRIOR, on=["symbol", "date"], how="left")
    d = d.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    d["rs"] = d.fromOpen - d.spy_fo
    for geo in GEOMS:
        r = d[f"r_short_{geo}"].to_numpy(float)
        ok = np.isfinite(r)
        pr = np.full(len(d), np.nan)
        pr[ok] = prod_r(r[ok], d[f"win_short_{geo}"].to_numpy(float)[ok], d.close.to_numpy(float)[ok],
                        d.atr_d.to_numpy(float)[ok], geo, tod=d.tod.to_numpy(float)[ok])
        pr[ok] -= BORROW * d.close.to_numpy(float)[ok] / (0.25 * d.atr_d.to_numpy(float)[ok])
        d[f"p_{geo}"] = pr
        d[f"b_{geo}"] = d.groupby(["date", "tod"])[f"p_{geo}"].transform("mean")
    s950 = spy[spy.tod == 950].set_index("date").spy_px
    tod, rs, gap, vw, pvw = d.tod, d.rs, d.gap, d.vwapDistPct, d.p_vw
    masks = {}
    for X in (-1.0, -1.5, -2.5):
        masks[f"H1 RSLAG-VWAPFAIL rs<={X}"] = (tod >= 1030) & (tod <= 1300) & (rs <= X) & (gap > -1.0) & (pvw > 0) & (vw <= 0)
    for Y in (0.10, 0.25):
        masks[f"H2 PDH-FAIL back>={Y}"] = ((tod >= 1000) & (tod <= 1400) & (d.pdh_min_prev <= -0.10) & (d.dist_pdh_atr >= Y)
                                           & (vw < 0))
    for Z in (-4.0, -7.0):
        masks[f"H3 NEWS-DRIFT prior<={Z}"] = ((d.pret <= Z) & (d.pvr >= 2) & (tod >= 1000) & (tod <= 1300) & (rs <= 0)
                                              & (vw < 0) & (d.rsi5 >= 60))
    for W in (-1.5, -3.0):
        masks[f"H4 LATE-LAGGARD rs<={W}"] = (tod >= 1400) & (tod <= 1500) & (rs <= W) & (d.dist_lod_atr <= 0.25) & (vw < 0)
    out = []
    for name, mk in masks.items():
        for geo in GEOMS:
            sel = mk.fillna(False).to_numpy() & np.isfinite(d[f"p_{geo}"].to_numpy())
            x = d.loc[sel, ["symbol", "date", "tod", f"p_{geo}", f"b_{geo}"]].drop_duplicates(["symbol", "date"])
            x = x.rename(columns={f"p_{geo}": "r", f"b_{geo}": "base"})
            x["cfg"] = f"{name} {geo}"
            out.append(x)
    t = pd.concat(out, ignore_index=True)
    t["month"] = m
    t["spy950c"] = t.date.map(lambda z: (SPYC.get(z, np.nan) / s950.get(z, np.nan) - 1) * 100)
    # random universe, all bars in each hypothesis window, for the per-day-type reference
    rnd = d[(tod >= 1000) & (tod <= 1500)].groupby("date")[[f"p_{g}" for g in GEOMS]].mean().reset_index()
    rnd["month"] = m
    print(m, len(d), len(t), flush=True)
    return t, rnd


def dstat(x):
    r = x.r.to_numpy()
    n = len(r)
    if n < 2:
        return dict(n=n, avg=float(r.mean()) if n else np.nan)
    day = x.groupby("date").r.agg(["sum", "size"])
    mu = r.mean()
    se = np.sqrt(((day["sum"] - day["size"] * mu) ** 2).sum()) / n
    best = day["sum"].idxmax()
    wo = x[x.date != best].r
    ex = (x.r - x.base)
    exd = x.assign(e=ex).groupby("date").e.agg(["sum", "size"])
    xse = np.sqrt(((exd["sum"] - exd["size"] * ex.mean()) ** 2).sum()) / n
    return dict(n=n, sess=int(len(day)), avg=round(mu, 4), wo_best=round(float(wo.mean()), 4), t=round(mu / se, 2) if se else np.nan,
                tot=round(float(r.sum()), 1), best_share=round(float(day["sum"].max() / r.sum()), 2) if r.sum() > 0 else None,
                excess=round(float(ex.mean()), 4), excess_t=round(float(ex.mean() / xse), 2) if xse else np.nan,
                win=round(float((r > 0).mean()), 3))


def main():
    ms = lib.months()
    with Pool(3) as p:
        res = p.map(month, ms)
    T = pd.concat([a for a, _ in res], ignore_index=True)
    RND = pd.concat([b for _, b in res], ignore_index=True)
    T["period"] = np.where(T.month.isin(FIT_MONTHS), "fit", "check")
    T["day"] = np.select([T.spy950c > 0.3, T.spy950c < -0.3], ["up", "down"], "flat")
    T.to_parquet(S / "trades_screen.parquet")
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
    R["hyp"] = R.cfg.str.split().str[0]
    fin = R.loc[R.groupby("hyp").fit_avg.idxmax(), "cfg"].tolist()
    R["finalist"] = R.cfg.isin(fin)
    R.to_csv(HERE / "results.csv", index=False)
    # random reference per day type (same universe, every bar 10:00-15:00, cost-R short)
    T2 = T[["date", "day"]].drop_duplicates()
    RND = RND.merge(T2, on="date", how="left")
    ref = RND.groupby("day")[["p_t1s1", "p_t05s1"]].mean().round(4).to_dict()
    (HERE / "results.json").write_text(json.dumps({"note": "Educational only - not financial advice. 2-year screen (lab frames, "
                                                   "prod_r + 1.2 bp borrow), locked block never read.", "configs": len(R),
                                                   "sessions": {k: int(v) for k, v in T2.day.value_counts().items()},
                                                   "random_short_by_daytype": ref, "finalists": fin}, indent=1))
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    print(R[["cfg", "all_n", "all_avg", "all_wo_best", "all_t", "all_excess", "all_excess_t", "fit_avg", "check_avg",
             "up_n", "up_avg", "up_wo_best", "up_t", "flat_avg", "down_avg", "up_check_avg", "verdict", "finalist"]].to_string(index=False))
    print("random short by day type:", ref)


if __name__ == "__main__":
    main()
