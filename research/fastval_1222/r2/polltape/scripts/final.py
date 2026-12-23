"""Score one configuration with the full PREREG metric set (all 4 bars, both scopes). Usage:
final.py '<cfg json [T,E,Q,B,const]>' <which> <tag>. Hold-out is run ONCE with the chosen config. Educational only."""
import sys, json
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import method as MT
from common import *

cfg = json.loads(sys.argv[1]); which = sys.argv[2]; tag = sys.argv[3]
SPS = float(sys.argv[4]) if len(sys.argv) > 4 else None
pr = MT.build(*cfg[:4], const=cfg[4] if len(cfg) > 4 else 0.0)
pr.to_parquet(f"{HERE}/out/pred_{tag}.parquet")
ceil = json.load(open(HERE + "/out/ceiling.json"))
rng = np.random.default_rng(7)
res = {"config": cfg, "which": which}
for scope in ("all", "clean"):
    m = SM.score(pr, cover=MT.COVER, which=which, scope=scope, live=MT.LIVE, seconds_per_setup_session=SPS)
    # rebuild the in-scope frames for the extra metrics
    names = SM.setups_for(which)
    L = MT.LIVE[MT.LIVE.setup.isin(names)]; P = pr[pr.setup.isin(names)].copy()
    L = L[SM._cover_mask(L, MT.COVER)]; P = P[SM._cover_mask(P, MT.COVER)]
    if scope == "clean":
        bad = SM.bound_setup_days()
        L = L[[(s, d) not in bad for s, d in zip(L.setup, L.date)]]; P = P[[(s, d) not in bad for s, d in zip(P.setup, P.date)]]
    days = sorted(set(L.date) | set(P.date))
    Lg = {d: g for d, g in L.groupby("date")}; Pg = {d: g for d, g in P.groupby("date")}
    ok = [s for s in names if (L.setup == s).sum() >= SM.MIN_N and (P.setup == s).sum() >= SM.MIN_N]

    def lev(Ls, Ps):
        tw = Ps.r.mean() - Ls.r.mean()
        a = Ls.groupby("setup").r.mean(); b = Ps.groupby("setup").r.mean()
        j = pd.concat([a, b], axis=1, keys=["l", "p"]).reindex(ok).dropna()
        return tw, float((j.p - j.l).mean()) if len(j) else np.nan
    tw0, sl0 = lev(L, P)
    bt = []
    for _ in range(1000):
        ds = rng.choice(days, len(days))
        Ls = pd.concat([Lg[d] for d in ds if d in Lg]); Ps = pd.concat([Pg[d] for d in ds if d in Pg])
        bt.append(lev(Ls, Ps))
    bt = np.array(bt)
    lvl = {"trade_weighted": tw0, "tw_ci": np.nanpercentile(bt[:, 0], [2.5, 97.5]).tolist(),
           "setup_level": sl0, "sl_ci": np.nanpercentile(bt[:, 1], [2.5, 97.5]).tolist()}
    lvl["B2_alltrade_pass"] = bool(abs(tw0) <= 0.01 and abs(sl0) <= 0.01 and lvl["tw_ci"][0] <= 0 and lvl["sl_ci"][0] <= 0)
    # B3 extras
    a = L[L.setup.isin(ok)].groupby("setup").r.mean(); b = P[P.setup.isin(ok)].groupby("setup").r.mean()
    se = {}
    for s in ok:
        dd = L[L.setup == s].groupby("date").r.agg(["sum", "count"])
        nn = dd["count"].sum(); mu = dd["sum"].sum() / nn
        resid = (dd["sum"] - mu * dd["count"])
        G = len(dd); se[s] = float(np.sqrt((resid ** 2).sum() * G / max(G - 1, 1)) / nn)
    sp = []
    for _ in range(2000):
        ix = rng.choice(len(ok), len(ok))
        x = a.iloc[ix].values; y = b.reindex(a.index).iloc[ix].values
        sp.append(pd.Series(x).rank().corr(pd.Series(y).rank()))
    big = [s for s in ok if abs(a[s]) > se[s]]
    b3 = {"spearman": float(a.rank().corr(b.reindex(a.index).rank())), "spearman_ci": np.nanpercentile(sp, [2.5, 97.5]).tolist(),
          "sign_agree_all": float((np.sign(a) == np.sign(b.reindex(a.index))).mean()),
          "setups_abs_live_gt_1se": len(big),
          "sign_agree_gt_1se": float((np.sign(a[big]) == np.sign(b.reindex(big))).mean()) if big else None,
          "per_setup": {s: {"live": round(float(a[s]), 4), "pred": round(float(b.get(s, np.nan)), 4), "live_se": round(se[s], 4),
                            "n_live": int((L.setup == s).sum()), "n_pred": int((P.setup == s).sum())} for s in ok}}
    ref = ceil[f"a_shadow_of_live_vs_live/baseline24/{scope}"]
    b1 = {"match": m["match"], "extra": m["extra"], "ceiling_match": ref["match"], "ceiling_extra": ref["extra"],
          "match_frac_of_ceiling": m["match"] / ref["match"], "extra_minus_ceiling": m["extra"] - ref["extra"]}
    res[scope] = {"score_method": {k: v for k, v in m.items() if k != "per_setup"}, "B1": b1, "B2_alltrade": lvl, "B3": b3}
json.dump(res, open(f"{HERE}/out/score_{tag}.json", "w"), indent=1, default=float)
for scope in ("all", "clean"):
    r = res[scope]; s = r["score_method"]
    print(scope, "match %.4f extra %.4f | matched bias %.4f %s | level tw %.4f %s sl %.4f %s pass %s | pearson %.3f sign %.3f spearman %.3f %s sign>1se %s/%d | bars %s" % (
        s["match"], s["extra"], s["r_bias"], [round(x, 4) for x in s["r_bias_ci"]], r["B2_alltrade"]["trade_weighted"],
        [round(x, 4) for x in r["B2_alltrade"]["tw_ci"]], r["B2_alltrade"]["setup_level"], [round(x, 4) for x in r["B2_alltrade"]["sl_ci"]],
        r["B2_alltrade"]["B2_alltrade_pass"], s["setup_pearson"], s["setup_sign_agree"], r["B3"]["spearman"],
        [round(x, 3) for x in r["B3"]["spearman_ci"]], r["B3"]["sign_agree_gt_1se"], r["B3"]["setups_abs_live_gt_1se"], s["bars"]))
