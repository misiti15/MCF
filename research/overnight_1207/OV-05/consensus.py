"""OV-05 consensus signals (research only). Input: parquet dumps of mcf.report.c20.read_journals(since='2026-11-01')
(live.parquet with LR8 R, whatif.parquet with LIVE-L R from missed_whatif.livel_r, skipped.parquet) in DIR.
    python consensus.py DIR -> results_raw.json (this folder). Educational only - not financial advice."""
import json, re, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from mcf.research.shadow_calib import family_of  # noqa: E402

D = Path(sys.argv[1]); TZ = "America/New_York"; D0 = "2026-11-02"


def coarse(s):
    s = str(s); tok = s.split("-", 1)[0]
    for k in ("heat_fade", "exhaustion", "orb", "intraday_momentum"):
        if tok.startswith(k):
            return k
    if tok.startswith("L3"):
        return "L3"
    m = re.match(r"^([A-Za-z]+?)(?=\d|$)", tok)
    return m.group(1) if m else tok


def minute(x):
    t = pd.to_datetime(x, utc=True, errors="coerce").dt.tz_convert(TZ)
    return t.dt.strftime("%Y-%m-%d"), (t.dt.hour * 60 + t.dt.minute).astype("Int64")


live = pd.read_parquet(D / "live.parquet"); live = live[live.date >= D0].copy()
wi = pd.read_parquet(D / "whatif.parquet"); sk = pd.read_parquet(D / "skipped.parquet")
live["day"], live["m"] = minute(live.entry_time)
wi["day"], wi["m"] = minute(wi.signal_time)
sk["day"], sk["m"] = minute(sk.ts)
why = wi.meta.fillna("").str.extract(r"why=(.*)$")[0].fillna("")
wi = wi[~why.str.contains("shortab|ETB|HTB|borrow", case=False) & wi.r.notna() & (wi.day >= D0)].copy()
wi["k"] = wi.strategy + "|" + wi.symbol + "|" + wi.side.astype(str) + "|" + wi.day + "|" + wi.m.astype(str)
wi = wi.drop_duplicates("k")
pool = pd.concat([x[["strategy", "symbol", "side", "day", "m"]] for x in (live, sk, wi)], ignore_index=True)
pool = pool[(pool.day >= D0) & pool.m.notna()].copy()
pool["side"] = pool.side.astype(float).astype(int)
pool = pool.drop_duplicates()
for f in (coarse, family_of):
    pool[f.__name__] = pool.strategy.map(f)
FAMMAP = pool.drop_duplicates("strategy").set_index("strategy")[["coarse"]].coarse.to_dict()


def kcount(rows, W, fam, sym=False, opp=False):
    """distinct families (own incl.) on the same symbol/day and side (opp: other side, other family) in [t-W, t(+W)]."""
    p = pool[["symbol", "day", "side", "m", fam]].rename(columns={"m": "pm", fam: "pf", "side": "ps"})
    r = rows[["symbol", "day", "side", "m", "fam", "rid"]].merge(p, on=["symbol", "day"])
    hi = r.m + (W if sym else 0)
    r = r[(r.pm >= r.m - W) & (r.pm <= hi)]
    if opp:
        r = r[(r.ps != r.side) & (r.pf != r.fam)]
        return r.groupby("rid").size().reindex(rows.rid, fill_value=0).to_numpy()
    r = r[r.ps == r.side]
    k = r.groupby("rid").pf.nunique().reindex(rows.rid, fill_value=0).to_numpy()
    return np.maximum(k, 1)


def stats(x):
    if not len(x):
        return {"n": 0}
    d = x.groupby("day").r.agg(["sum", "mean", "size"]); n = len(x); tot = x.r.sum()
    srt = d["sum"].sort_values(ascending=False)
    t = d["mean"].mean() / (d["mean"].std(ddof=1) / np.sqrt(len(d))) if len(d) > 2 and d["mean"].std() > 0 else None
    lift = x.groupby("day").lift.mean()
    tl = lift.mean() / (lift.std(ddof=1) / np.sqrt(len(lift))) if len(lift) > 2 and lift.std() > 0 else None
    return {"n": int(n), "days": int(len(d)), "setups": int(x.strategy.nunique()), "avg_r": round(tot / n, 4),
            "total_r": round(tot, 2),
            "avg_r_wo_best_day": round((tot - srt.iloc[0]) / max(n - d.loc[srt.index[0], "size"], 1), 4),
            "avg_r_wo_top2_days": round((tot - srt.iloc[:2].sum()) / max(n - d.loc[srt.index[:2], "size"].sum(), 1), 4),
            "best_day_share": round(srt.iloc[0] / tot, 3) if tot > 0 else None,
            "day_t": None if t is None else round(t, 2),
            "within_setup_lift": round(x.lift.mean(), 4), "within_setup_lift_day_t": None if tl is None else round(tl, 2)}


def diff_t(a, b):
    """day-paired difference of within-setup lift (a - b) on days with both."""
    da, db = a.groupby("day").lift.mean(), b.groupby("day").lift.mean()
    j = pd.concat([da, db], axis=1, keys=["a", "b"]).dropna(); dd = j.a - j.b
    if len(dd) < 3:
        return None, None
    return round(dd.mean(), 4), round(dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))), 2)


def prep(x):
    x = x[x.m.notna()].copy()
    x["side"] = x.side.astype(float).astype(int); x["rid"] = np.arange(len(x)); x["m"] = x.m.astype(int)
    x["lift"] = x.r - x.groupby("strategy").r.transform("mean")
    return x


out = {"sources": {}, "configs": 0}
src = {"Live": prep(live), "What-if (simulated)": prep(wi)}
for name, x in src.items():
    res = {"all": stats(x)}
    for famkey in ("coarse", "family_of"):
        x["fam"] = x.strategy.map(coarse if famkey == "coarse" else family_of)
        for W in (5, 15, 30):
            k = kcount(x, W, famkey)
            cls = np.where(k >= 3, "3+", np.where(k == 2, "2", "lone"))
            cell = {c: stats(x[cls == c]) for c in ("lone", "2", "3+")}
            for th in (2, 3):
                a, b = x[k >= th], x[k < th]
                cell[f"th{th}"] = {"consensus": stats(a), "rest": stats(b), "lift_diff": round(a.lift.mean() - b.lift.mean(), 4),
                                   "paired_day_diff": diff_t(a, b)}
                out["configs"] += 1
            res[f"{famkey}_W{W}"] = cell
    x["fam"] = x.strategy.map(coarse)
    for W in (5, 15, 30):
        o = kcount(x, W, "coarse", opp=True)
        res[f"conflict_W{W}"] = {"conflict": stats(x[o > 0]), "no_conflict": stats(x[o == 0]),
                                 "share": round(float((o > 0).mean()), 4)}
        out["configs"] += 1
        k = kcount(x, W, "coarse", sym=True)
        res[f"symmetric_W{W}"] = {c: stats(x[(np.where(k >= 3, "3+", np.where(k == 2, "2", "lone")) == c)]) for c in ("lone", "2", "3+")}
        out["configs"] += 1
    # rule-change split and stacked-exposure for the primary cell
    k = kcount(x, 15, "coarse"); x["k15"] = k
    res["split_primary"] = {p: {"lone": stats(x[(k == 1) & m]), "consensus": stats(x[(k >= 2) & m])}
                            for p, m in (("pre_1202", x.day < "2026-12-02"), ("from_1202", x.day >= "2026-12-02"))}
    res["primary_by_family"] = {}
    for f, g in x.groupby("fam"):
        a, b = g[g.k15 >= 2], g[g.k15 == 1]
        if len(a) >= 20 and len(b) >= 20:
            res["primary_by_family"][f] = {"n_cons": len(a), "n_lone": len(b), "lift_diff": round(a.lift.mean() - b.lift.mean(), 4)}
    if name == "Live":
        # multi-family same-name stacks: symbol-side-day clusters where >= 2 families traded live
        g = x.groupby(["symbol", "side", "day"]).agg(fams=("fam", "nunique"), lots=("r", "size"), R=("r", "sum"))
        st = g[g.fams >= 2]
        res["stacks"] = {"clusters": int(len(st)), "lots": int(st.lots.sum()), "R": round(st.R.sum(), 2),
                         "share_of_lots": round(st.lots.sum() / len(x), 4), "worst5": st.R.nsmallest(5).round(2).reset_index().astype(str).values.tolist(),
                         "best5": st.R.nlargest(5).round(2).reset_index().astype(str).values.tolist()}
    out["sources"][name] = res
out["family_map"] = {k: v for k, v in sorted(FAMMAP.items())}
out["family_counts"] = pool.coarse.value_counts().to_dict()
json.dump(out, open(HERE / "results_raw.json", "w"), indent=1, default=str)
print(out["configs"])
