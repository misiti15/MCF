"""GW16 part 2 scoring (PREREG part 2 bars). python -I score.py <workdir> <outdir>. Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
WK, O = Path(sys.argv[1]), Path(sys.argv[2])
T = pd.read_parquet(WK / "trades.parquet"); RD = pd.read_parquet(WK / "rand.parquet")
S = pd.read_csv(WK / "spy_days.csv").set_index("date")
full = S[~S.half]
q1, q2 = np.percentile(full.rng950, [100 / 3, 200 / 3])
T["terc"] = pd.cut(T.day.map(S.rng950), [-1, q1, q2, 99], labels=["low", "mid", "high"])
T["Qd"] = T.day.map(S.rng950 <= 0.89)
T["split"] = np.where(T.day >= "2026-01-01", "HOLDOUT", "DEV")
ses = {"DEV": int(((S.index < "2026-01-01") & ~S.half).sum()), "HOLDOUT": int(((S.index >= "2026-01-01") & (S.index < "2026-12-04") & ~S.half).sum())}

def st(x, col="R"):
    if not len(x): return dict(n=0)
    g = x.groupby("day")[col].agg(["sum", "size", "mean"]); tot, n = g["sum"].sum(), g["size"].sum()
    b = g["sum"].idxmax(); top2 = g["sum"].nlargest(2).index; dm = g["mean"]
    t = dm.mean() / (dm.std(ddof=1) / np.sqrt(len(dm))) if len(dm) > 2 and dm.std(ddof=1) > 0 else np.nan
    return dict(n=int(n), days=len(g), avg=tot / n, wob=(tot - g.loc[b, "sum"]) / max(1, n - g.loc[b, "size"]),
                best_share=g.loc[b, "sum"] / tot if tot > 0 else np.nan,
                wot2=(tot - g.loc[top2, "sum"].sum()) / max(1, n - g.loc[top2, "size"].sum()), t=t, win=(x[col] > 0).mean(), tot=tot)

# short book (Live, Part 1 lots) daily R 10-06..12-03
L = pd.read_parquet(WK / "lots.parquet"); sb = L[(L.side == -1) & (L.date <= "2026-12-03")].groupby("date").r.sum()
rows, lines = [], []
for cfg, x in T.groupby("cfg"):
    rec = dict(cfg=cfg)
    for sp in ("DEV", "HOLDOUT"):
        y = x[x.split == sp]; s = st(y); s["per_session"] = s.get("n", 0) / ses[sp]
        rec.update({f"{sp}_{k}": v for k, v in s.items()})
        rec[f"{sp}_strict"] = y.Rs.mean() if len(y) else np.nan
        for sd, nm in ((1, "long"), (-1, "short")):
            z = y[y.side == sd]; rec[f"{sp}_{nm}_n"] = len(z); rec[f"{sp}_{nm}_avg"] = z.R.mean() if len(z) else np.nan
        for tc in ("low", "mid", "high"):
            z = y[y.terc == tc]; rec[f"{sp}_{tc}_n"] = len(z); rec[f"{sp}_{tc}_avg"] = z.R.mean() if len(z) else np.nan
        z = y[y.Qd]; rec[f"{sp}_Q_n"] = len(z); rec[f"{sp}_Q_avg"] = z.R.mean() if len(z) else np.nan
        z = y[y.Qd]; rec[f"{sp}_Q_wob"] = st(z).get("wob", np.nan) if len(z) else np.nan
    # random control on HOLDOUT
    h = x[x.split == "HOLDOUT"]
    r = RD[RD.tid.isin(h.tid)].groupby("draw").R.mean()
    rec["rand_mean"] = r.mean() if len(r) else np.nan; rec["rand_p95"] = np.percentile(r, 95) if len(r) else np.nan
    rd = RD[RD.tid.isin(x[x.split == "DEV"].tid)].groupby("draw").R.mean(); rec["rand_dev_mean"] = rd.mean() if len(rd) else np.nan
    # correlations
    dly = x.groupby("day").R.sum()
    j = pd.concat([dly, sb], axis=1, keys=["c", "s"]).dropna(subset=["s"]).fillna(0.0)
    j = j[(j.index >= "2026-10-06") & (j.index <= "2026-12-03")]
    rec["corr_short_live"] = j.c.corr(j.s) if len(j) > 5 and j.c.std() > 0 else np.nan; rec["corr_n"] = len(j)
    a = pd.concat([dly, S.ret950], axis=1, keys=["c", "spy"]).dropna(subset=["spy"]).fillna(0.0)
    a = a[a.index < "2026-12-04"]; rec["corr_spy_ret"] = a.c.corr(a.spy)
    # bars
    pas = (rec["DEV_avg"] > 0 and rec["HOLDOUT_avg"] > 0 and rec["HOLDOUT_wob"] > 0 and rec["HOLDOUT_wot2"] > 0
           and (rec["HOLDOUT_best_share"] < 0.5 if np.isfinite(rec["HOLDOUT_best_share"]) else False)
           and rec["HOLDOUT_t"] >= 2.64 and rec["HOLDOUT_avg"] > rec["rand_p95"] and rec["DEV_low_avg"] > 0 and rec["HOLDOUT_low_avg"] > 0
           and rec["HOLDOUT_n"] >= 100 and (rec["corr_short_live"] <= 0.20 if np.isfinite(rec["corr_short_live"]) else True))
    prom = rec["HOLDOUT_avg"] > 0 and rec["HOLDOUT_wob"] > 0 and rec["HOLDOUT_low_avg"] > 0 and rec["HOLDOUT_t"] >= 1.5
    both = st(x); rec["pooled_avg"], rec["pooled_t"] = both["avg"], both["t"]
    bad = (both["avg"] <= -0.05 and both["t"] <= -2) or (rec["DEV_avg"] < -0.03 and rec["HOLDOUT_avg"] < -0.03)
    rec["really_bad"] = bad
    rec["admissible_derived"] = cfg.startswith("Q3") and not bad and rec["HOLDOUT_low_avg"] > 0
    rec["verdict"] = "PASS" if pas else ("PROMISING" if prom else "FAIL")
    rows.append(rec)
R = pd.DataFrame(rows); R.to_csv(O / "part2_results.csv", index=False, float_format="%.4f")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 200)
print(f"SPY 09:50->15:55 range terciles (2-year open record, full sessions n={len(full)}): low <= {q1:.3f}% < mid <= {q2:.3f}% < high; sessions DEV {ses['DEV']} HOLDOUT {ses['HOLDOUT']}")
print(R.T.to_string())
