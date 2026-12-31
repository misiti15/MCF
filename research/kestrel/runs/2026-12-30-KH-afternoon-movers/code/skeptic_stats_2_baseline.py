"""Educational only — not financial advice.
KH-05 statistics skeptic, part 2: is the 12:00 ranker beating a properly fitted "volatility + morning facts"
baseline, or only strawmen? EVERY row here is POST-HOC (counted in SKEPTIC_STATS.md): it can downgrade a wording,
never upgrade a verdict. Bar study (2-year history bars + Live session bars). 0 Alpaca requests.
Baselines are fitted exactly like the registered rankers (logistic, L2, C = 1.0, percentile features, same rows,
same target): DEV-fit for the DEV-score column, all 280 DEV sessions for the HOLDOUT column."""
import sys, json
sys.path.insert(0, __import__("os").path.dirname(__file__))
from skeptic_stats_common import *

dev = load("dev"); hold = load("holdout")
RNG = ["rng_am", "rrng_am", "rng_60", "rng_30"]                    # today's realised range, four forms
POS = ["mv_open", "mv_950", "mv_pc", "dist_ext", "vwap_dist"]      # where the price sits
VOL = ["rvol_am", "rvol_60", "vshare_60"]                          # volume against the name's norm
SETS = {"R1200": F9 + F12, "R950": F9,
        "S1 F9+rng_am": F9 + ["rng_am"],
        "S2 3 ranges only": ["rng_am", "rng_60", "rng_30"],
        "S3 F9+4 ranges": F9 + RNG,
        "S4 all but volume": F9 + RNG + POS,
        "S6 F12 only": F12}
KH04 = json.load(open(os.path.join(RUN, "..", "2026-12-30-KH-repeat-movers", "frozen", "ranker_coefs.json")))["holdout"]["main"]["B"]


def tree_fit(df, feats, ycol="y"):
    from sklearn.ensemble import HistGradientBoostingClassifier
    m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=200, random_state=0)
    m.fit(df[[f + "_pr" for f in feats]].values, df[ycol].values.astype(int)); return m


rows = []; per = {}
for blk, fitdf, df in (("DEV-score", dev[dev.dev_part == "fit"], dev[dev.dev_part == "score"].reset_index(drop=True)),
                       ("HOLDOUT", dev, hold)):
    rk = {k: rank(df, score(df, fit(fitdf, v))) for k, v in SETS.items()}
    rk["BMOV"] = rank(df, df.rng_am.values)
    rk["S5 best morning-list move"] = rank(df, np.maximum(df.am_mv_u_atr.values, df.am_mv_d_atr.values))
    rk["S7 KH-04 frozen 09:50 weights"] = rank(df, score(df, (list(KH04["coef"].keys()), np.array(list(KH04["coef"].values())), KH04["intercept"])))
    # oracle-free hybrid: morning-list members by range first, then the 09:50 score (no fit on the afternoon target)
    r95 = score(df, fit(fitdf, F9)); hyb = np.where(df.am_y.values, 1e6 + df.rng_am.values, r95)
    rk["S8 morning list by range, then R950"] = rank(df, hyb)
    for nm, fs in (("S9 trees on F9+4 ranges", F9 + RNG), ("S10 trees on all 21", F9 + F12)):
        m = tree_fit(fitdf, fs); rk[nm] = rank(df, m.predict_proba(df[[f + "_pr" for f in fs]].values)[:, 1])
    R = {k: rec(df, v)[0] for k, v in rk.items()}
    RF = {k: rec(df, v, within="fresh")[0] for k, v in rk.items()}
    RC = {k: rec(df, v, within="carried")[0] for k, v in rk.items()}
    for k in rk:
        if k == "R1200":
            continue
        rows.append(full(R["R1200"] - R[k], f"R1200 − {k}", block=blk, target="all movers", lhs=float(R["R1200"].mean()), rhs=float(R[k].mean())))
        rows.append(full(RF["R1200"] - RF[k], f"R1200 − {k}", block=blk, target="FRESH movers", lhs=float(RF["R1200"].mean()), rhs=float(RF[k].mean())))
        d = (RC["R1200"] - RC[k]).dropna()
        rows.append(full(d, f"R1200 − {k}", block=blk, target="CARRIED movers", lhs=float(RC["R1200"].reindex(d.index).mean()), rhs=float(RC[k].reindex(d.index).mean())))
    rows.append(full(R["S10 trees on all 21"] - R["S9 trees on F9+4 ranges"], "S10 trees on all 21 − S9 trees on F9+4 ranges", block=blk, target="all movers",
                     lhs=float(R["S10 trees on all 21"].mean()), rhs=float(R["S9 trees on F9+4 ranges"].mean())))
    rows.append(full(R["S3 F9+4 ranges"] - R["R950"], "S3 F9+4 ranges − R950 (the part of A1 that is range alone)", block=blk, target="all movers",
                     lhs=float(R["S3 F9+4 ranges"].mean()), rhs=float(R["R950"].mean())))
    # the % label (A4) against the range baseline and against BMOV in % units
    mp = {k: rank(df, score(df, fit(fitdf, SETS[k], "y_pct"))) for k in ("R1200", "R950", "S3 F9+4 ranges")}
    rng_pct = (df.hi_am.values - df.lo_am.values) / df.c1159.values
    mp["morning range in % of price"] = rank(df, rng_pct)
    P = {k: rec(df, v, ycol="y_pct")[0] for k, v in mp.items()}
    for k in ("R950", "S3 F9+4 ranges", "morning range in % of price"):
        rows.append(full(P["R1200"] - P[k], f"% label: R1200 − {k}", block=blk, target="y_pct", lhs=float(P["R1200"].mean()), rhs=float(P[k].mean())))
    # decomposition of A1 and A2 extra hits per session into carried and fresh
    y = df.y.values; t1 = rk["R1200"] < 50
    for c, other in (("A1", "R950"), ("A2", "BMOV"), ("vs S3", "S3 F9+4 ranges")):
        t2 = rk[other] < 50
        dh = pd.DataFrame(dict(s=df.session.values, car=(y & df.carried.values) * (t1.astype(int) - t2), fr=(y & df.fresh.values) * (t1.astype(int) - t2))).groupby("s").sum()
        rows.append(dict(row=f"{c}: extra movers a session, carried / fresh", block=blk, target="decomposition", lhs=float(dh.car.mean()), rhs=float(dh.fr.mean()),
                         avg=float(dh.car.mean() / (dh.car.mean() + dh.fr.mean())), sessions=len(dh)))
    # overlap of the two top-50 lists
    for other in ("R950", "BMOV", "S3 F9+4 ranges"):
        ov = pd.Series(t1 & (rk[other] < 50)).groupby(df.session.values).sum()
        rows.append(dict(row=f"names shared by the top 50 of R1200 and {other} (a session)", block=blk, target="overlap", avg=float(ov.mean()), sessions=len(ov)))
    per[blk] = pd.DataFrame({k: v for k, v in R.items()})
    write_indexed(per[blk], f"baseline_recall_by_session_{'dev' if blk != 'HOLDOUT' else 'holdout'}.csv")

d = write(rows, "baseline_rows.csv")
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40); pd.set_option("display.max_colwidth", 70)
print(d[["block", "target", "row", "sessions", "lhs", "rhs", "avg", "wo_best", "wo_top2", "best_share", "day_t", "carry_t5", "boot_t", "pos", "neg", "sign_p"]].to_string())
