"""ARENA-1130 parts 1-3: reps per account, per-setup true metrics, and the effect of candidate uniform rules on reps
and R, from the live journals (run_id=1, closed lots, LR8 R after costs; extract.py). Descriptive what-ifs only:
removing lots a rule would have blocked (a blocked lot frees nothing; no new lots are invented). Research only.
Writes research/arena_1130/out/*.json|csv. Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "research" / "arena_1130" / "out"
OUT.mkdir(parents=True, exist_ok=True)
t = pd.read_pickle(sys.argv[1])
NON_GY = t["account"] != "graveyard"
W0, W1 = "2026-10-23", "2026-11-27"          # since ST-A (no per-setup stop in the arena) to the last full session
T0 = "2026-11-17"                            # since TSZ1 (half lots in Testing A-F)
w = t[NON_GY & (t["date"] >= W0) & (t["date"] <= W1)].copy()
asg = json.load(open(ROOT / "docs/live/assignments.json"))
home = {k: (v["accounts"][0] if v["accounts"] else None) for k, v in asg["setups"].items()}
res = {"window": [W0, W1], "tsz_window": [T0, W1], "lots_window": int(len(w))}

# ---------------------------------------------------------------- 1. reps per account
acc = {}
for a, g in t[(t["date"] >= T0) & (t["date"] <= W1)].groupby("account"):
    days = g["date"].nunique()
    per = g.groupby("date").agg(n=("r", "size"), s=("strategy", "nunique"), R=("r", "sum"))
    acc[a] = {"sessions": int(days), "lots": int(len(g)), "lots_per_day": round(len(g) / days, 1),
              "setups_traded_per_day": round(per["s"].mean(), 1), "R_per_day": round(per["R"].mean(), 1),
              "worst_day_R": round(per["R"].min(), 1), "lots_per_setup_day": round(len(g) / per["s"].sum(), 2)}
res["accounts_tsz"] = acc

# ---------------------------------------------------------------- 2. per-setup true metrics (window, all non-GY accounts merged)
sd = w.groupby(["strategy", "date"]).agg(n=("r", "size"), R=("r", "sum")).reset_index()
med = sd.groupby("strategy")["n"].median()
sd["pile"] = (sd["n"] > 3 * sd["strategy"].map(med)) | (sd["n"] > 20)
rows = []
for s, g in sd.groupby("strategy"):
    n, R = int(g["n"].sum()), float(g["R"].sum())
    best = g.loc[g["R"].idxmax()]
    exb = (R - best["R"]) / (n - best["n"]) if n - best["n"] > 0 else None
    np_ = g[~g["pile"]]
    sdr = g["R"].values
    tday = float(sdr.mean() / (sdr.std(ddof=1) / np.sqrt(len(sdr)))) if len(sdr) > 2 and sdr.std(ddof=1) > 0 else None
    rows.append({"setup": s, "home_now": home.get(s), "accounts": ",".join(sorted(w.loc[w["strategy"] == s, "account"].unique())),
                 "trades": n, "sessions": int(len(g)), "total_r": round(R, 2), "avg_r": round(R / n, 3),
                 "r_per_setup_day": round(R / len(g), 3), "avg_r_wo_best_day": None if exb is None else round(exb, 3),
                 "best_day_share": round(float(best["R"]) / R, 2) if R > 0 else None,
                 "one_day": bool(R > 0 and best["R"] / R >= 0.5),
                 "pileup_days": int(g["pile"].sum()), "r_wo_pileup": round(float(np_["R"].sum()), 2),
                 "avg_r_wo_pileup": round(float(np_["R"].sum() / np_["n"].sum()), 3) if np_["n"].sum() else None,
                 "day_t": None if tday is None else round(tday, 2),
                 "first": g["date"].min(), "last": g["date"].max()})
ps = pd.DataFrame(rows).sort_values("total_r", ascending=False)
ps.to_csv(OUT / "per_setup_window.csv", index=False)
res["pileup"] = {"setup_days": int(len(sd)), "pile_days": int(sd["pile"].sum()), "lots_in_pile_frac": round(float(sd.loc[sd["pile"], "n"].sum() / sd["n"].sum()), 3),
                 "R_total": round(float(sd["R"].sum()), 1), "R_in_pile": round(float(sd.loc[sd["pile"], "R"].sum()), 1)}
top = ps.head(20)
res["top20_by_total_r"] = {"n_one_day": int(top["one_day"].sum()), "n_neg_wo_pileup": int((top["r_wo_pileup"] <= 0).sum()),
                           "n_pos_wo_best": int((top["avg_r_wo_best_day"] > 0).sum())}

# ---------------------------------------------------------------- 3. rule what-ifs (per setup per account per day)
def sim(df, latch=None, cap=None, latch_open=False):
    keep = np.ones(len(df), bool)
    df = df.sort_values("et")
    idx = {i: k for k, i in enumerate(df.index)}
    for _, g in df.groupby(["account", "strategy", "date"], sort=False):
        kept_x, kept_r, n = [], [], 0
        for i, row in g.iterrows():
            if cap is not None and n >= cap:
                keep[idx[i]] = False
                continue
            if latch is not None:
                closed = sum(r for x, r in zip(kept_x, kept_r) if x <= row["et"])
                if closed <= -latch:
                    keep[idx[i]] = False
                    continue
            kept_x.append(row["xt"]); kept_r.append(row["r"]); n += 1
    return df[keep]


def score(name, kept, base):
    b = base.groupby("strategy")["r"].sum()
    k = kept.groupby("strategy")["r"].sum().reindex(b.index).fillna(0)
    d = k - b
    bn = base.groupby("strategy").size()
    kn = kept.groupby("strategy").size().reindex(bn.index).fillna(0)
    sessions_b = base.groupby("strategy")["date"].nunique()
    sessions_k = kept.groupby("strategy")["date"].nunique().reindex(sessions_b.index).fillna(0)
    dd = kept.groupby("date")["r"].sum() - base.groupby("date")["r"].sum()
    return {"rule": name, "lots_kept": int(len(kept)), "lots_removed": int(len(base) - len(kept)),
            "removed_frac": round(1 - len(kept) / len(base), 3), "dR": round(float(d.sum()), 1),
            "dR_wo_best_day": round(float(dd.sum() - dd.max()), 1), "best_day_share_of_dR": round(float(dd.max() / dd.sum()), 2) if dd.sum() > 0 else None,
            "dR_wo_1125": round(float(dd.drop("2026-11-25", errors="ignore").sum()), 1),
            "setups_better": int((d > 0.05).sum()), "setups_worse": int((d < -0.05).sum()),
            "worst_setup": [d.idxmin(), round(float(d.min()), 1)], "best_setup": [d.idxmax(), round(float(d.max()), 1)],
            "setups_losing_20pct_reps": int(((bn - kn) / bn > 0.2).sum()),
            "median_rep_loss_frac": round(float(((bn - kn) / bn).median()), 3),
            "sessions_lost": int((sessions_b - sessions_k).sum()),
            "removed_avg_r": round(float((base["r"].sum() - kept["r"].sum()) / max(1, len(base) - len(kept))), 3)}


rules = [("none (arena today)", {}), ("latch -2R closed (Primary/GY today)", {"latch": 2}),
         ("latch -3R closed", {"latch": 3}), ("latch -4R closed", {"latch": 4}), ("latch -5R closed", {"latch": 5}),
         ("cap 10 lots/setup/day", {"cap": 10}), ("cap 20 lots/setup/day", {"cap": 20}), ("cap 30 lots/setup/day", {"cap": 30}),
         ("latch -4R + cap 20", {"latch": 4, "cap": 20}), ("latch -2R + cap 20", {"latch": 2, "cap": 20})]
res["whatif_window"] = [score(n, sim(w, **kw), w) for n, kw in rules]
wt = w[w["date"] >= T0]
res["whatif_tsz"] = [score(n, sim(wt, **kw), wt) for n, kw in rules]

# account-day halts (closed R; current account composition)
ad = w.groupby(["account", "date"])["r"].sum()
res["account_days"] = {"n": int(len(ad)), "le_-20": int((ad <= -20).sum()), "le_-60": int((ad <= -60).sum()),
                       "le_-100": int((ad <= -100).sum()), "le_-150": int((ad <= -150).sum()), "le_-300": int((ad <= -300).sum()),
                       "worst": [list(ad.idxmin()), round(float(ad.min()), 1)]}

# ---------------------------------------------------------------- 4. pair conflicts among setups live now (non-GY)
live_now = [s for s, a in home.items() if a and a != "graveyard"]
x = w[w["strategy"].isin(live_now)]
dr = x.groupby(["date", "strategy"])["r"].sum().unstack()
cnt = dr.notna().astype(int)
shared = cnt.T @ cnt
corr = dr.corr(min_periods=6)
sym = x.groupby(["strategy"]).apply(lambda g: set(zip(g["symbol"], g["date"])), include_groups=False)
side = x.groupby(["strategy"])["side"].agg(lambda s: int(np.sign(s.mean())))
pairs = []
names = list(dr.columns)
for i, a in enumerate(names):
    for b in names[i + 1:]:
        c = corr.loc[a, b]
        ov = len(sym[a] & sym[b]) / max(1, min(len(sym[a]), len(sym[b])))
        opp = side[a] != side[b]
        if (pd.notna(c) and c >= 0.75 and shared.loc[a, b] >= 6) or (ov >= 0.25 and min(len(sym[a]), len(sym[b])) >= 10):
            pairs.append({"a": a, "b": b, "corr": None if pd.isna(c) else round(float(c), 2), "shared_days": int(shared.loc[a, b]),
                          "symday_overlap": round(ov, 2), "opposite_sides": bool(opp), "home_a": home.get(a), "home_b": home.get(b),
                          "same_account_now": home.get(a) == home.get(b)})
pd.DataFrame(pairs).to_csv(OUT / "conflict_pairs.csv", index=False)
res["conflicts"] = {"pairs_flagged": len(pairs), "same_account_now": sum(p["same_account_now"] for p in pairs),
                    "opposite_side_flagged": sum(p["opposite_sides"] for p in pairs)}

# ---------------------------------------------------------------- 5. reps per setup now (for the map): trades per traded week
x2 = t[NON_GY & (t["date"] >= T0) & (t["date"] <= W1)]
rate = x2.groupby("strategy").agg(lots=("r", "size"), days=("date", "nunique"))
SESS = x2["date"].nunique()
rate["lots_per_week"] = (rate["lots"] / SESS * 5).round(1)
rate.to_csv(OUT / "rate_tsz.csv")
lv = pd.Series({s: rate["lots_per_week"].get(s, 0.0) for s in live_now})
res["reps_now"] = {"sessions": int(SESS), "live_non_gy_setups": len(live_now), "with_0_lots": int((lv == 0).sum()),
                   "lt_1_per_week": int((lv < 1).sum()), "1_to_5": int(((lv >= 1) & (lv < 5)).sum()),
                   "5_to_25": int(((lv >= 5) & (lv < 25)).sum()), "ge_25": int((lv >= 25).sum()),
                   "median_lots_per_week": float(lv.median())}
(OUT / "analysis.json").write_text(json.dumps(res, indent=1, default=str))
print(json.dumps(res, indent=1, default=str))
