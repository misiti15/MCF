"""COMPASS2 step 3/4: score the 3 pre-registered variants vs W60 (PREREG.md), the gate effect on the forward record
(SEEN data), per-setup direction tags and the named on/off cases.
    python c2_score.py <datadir>   -> results.json, score_days.csv, gate_effect.csv, gate_setups.csv, tags.csv (this folder)
Engines: market metrics = 2-year history bars (Alpaca SIP GET) with the live W60 recompute; R = Live (LR8 basis).
Educational only - not financial advice."""
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1]))
import c2_lib as L  # noqa: E402
import c2_diag as DG  # noqa: E402  (reads sys.argv[1]: the panel)

D = Path(sys.argv[1])
FWD = HERE.parents[0] / "forward" / "compass_gate" / "forward.csv"
HALF = {"2026-11-27"}
READS = {"W60": L.w60, **L.VARIANTS}


def tstat(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 2 and x.std(ddof=1) > 0 else float("nan")


def robust(per_day: pd.Series) -> dict:
    """per-day sums -> total, day t, best-day share of the total, avg w/o best day / top 2 days (per day)."""
    s = per_day.dropna()
    tot = float(s.sum())
    best = float(s.max()) if len(s) else np.nan
    srt = s.sort_values(ascending=False)
    return dict(days=int(len(s)), total=round(tot, 2), mean=round(float(s.mean()), 3) if len(s) else None,
                day_t=round(tstat(s), 2), best_day=str(s.idxmax()) if len(s) else None,
                best_share=round(best / tot, 2) if tot > 0 else None,
                mean_wo_best=round(float(srt.iloc[1:].mean()), 3) if len(s) > 1 else None,
                mean_wo_top2=round(float(srt.iloc[2:].mean()), 3) if len(s) > 2 else None)


# --------------------------------------------------------------------------------------------- 1. market scoring
R = {k: DG.readings(fn) for k, fn in READS.items()}
M = {k: DG.mark_table(v) for k, v in R.items()}
T = {k: DG.day_table(v) for k, v in R.items()}
U = {k: DG.turns(v) for k, v in R.items()}
cap = pd.DataFrame({k: m.groupby("date").cap_bp.mean() for k, m in M.items()})
cap["period"] = [DG.per(d) for d in cap.index]
cap.to_csv(HERE / "score_days.csv")
out = {"cut": DG.cut, "market": {}, "choose": {}, "score_pass": {}}
for P in ("CHOOSE", "SCORE", "LIVE"):
    sel = cap.period == "CHOOSE" if P == "CHOOSE" else (cap.period != "CHOOSE" if P == "SCORE" else cap.period == "LIVE")
    blk = {}
    for k in READS:
        d = cap.loc[sel, k] - cap.loc[sel, "W60"]
        mm = M[k][M[k].date.isin(cap.index[sel])]
        tt = T[k][T[k].index.isin(cap.index[sel])]
        uu = U[k][U[k].date.isin(cap.index[sel])] if len(U[k]) else U[k]
        er = tt[tt.early_rev]
        blk[k] = dict(cap_bp=round(float(cap.loc[sel, k].mean()), 2), delta_bp=round(float(d.mean()), 2),
                      delta_t=round(tstat(d), 2), delta_robust=robust(d) if k != "W60" else None,
                      mark_hit=round(float(mm.hit.mean()), 3), coverage=round(float(mm.conf.mean()), 3),
                      first_hit=round(float(tt.first_hit.mean()), 3), first_median_T=float(tt.first_T.median()),
                      hit1000=round(float(tt[tt.l1000.abs() == 2].hit1000.mean()), 3),
                      early_rev_days=int(len(er)), early_rev_first_hit=round(float(er.first_hit.mean()), 3),
                      early_rev_mark_hit=round(float(mm[mm.date.isin(er.index)].hit.mean()), 3),
                      turns=int(len(uu)), turns_flipped=int(uu.lag.notna().sum()) if len(uu) else 0,
                      turn_lag_median=float(uu.lag.median()) if len(uu) and uu.lag.notna().any() else None,
                      flips_per_day=round(float(tt.flips.mean()), 3))
    out["market"][P] = blk
ch = {k: v["delta_bp"] for k, v in out["market"]["CHOOSE"].items() if k != "W60"}
chosen = max(ch, key=ch.get)
out["choose"] = dict(deltas=ch, chosen=chosen if ch[chosen] > 0 else None)
if out["choose"]["chosen"]:
    s = out["market"]["SCORE"][chosen]; w = out["market"]["SCORE"]["W60"]; rb = s["delta_robust"]
    checks = dict(delta_pos_t2=bool(s["delta_bp"] > 0 and s["delta_t"] >= 2.0), hit_ge_w60=bool(s["mark_hit"] >= w["mark_hit"]),
                  best_share_lt_50=bool(rb["best_share"] is not None and rb["best_share"] < 0.5),
                  wo_top2_pos=bool((rb["mean_wo_top2"] or 0) > 0))
    out["score_pass"] = dict(variant=chosen, checks=checks, verdict="PASS" if all(checks.values()) else "FAIL")
else:
    out["score_pass"] = dict(variant=None, verdict="no variant chosen (none beat W60 on CHOOSE)")

# --------------------------------------------------------------------------------------------- 2. gate effect (SEEN)
def timelines(reading):
    return {d: DG.gate_tl(g["T"].tolist(), lv) for d, (g, lv) in reading.items()}


def side_at(tl, minute):
    s = 0
    for m, x, _ in tl:
        if minute >= m:
            s = x
    return s


TL = {k: timelines(v) for k, v in R.items()}
f = pd.read_csv(FWD)
f = f[(f.date >= "2026-11-20") & ~f.date.isin(HALF) & f.R.notna()].copy()
f["minute"] = f.entry_et.str[:2].astype(int) * 60 + f.entry_et.str[3:5].astype(int) + f.entry_et.str[6:8].astype(int) / 60
ge, gs = {}, []
for k in READS:
    side = [side_at(TL[k].get(d, []), m) for d, m in zip(f.date, f.minute)]
    f[f"blk_{k}"] = ((np.array(side) != 0) & (f.exposure.values == -np.array(side))).astype(int)
    b = f[f[f"blk_{k}"] == 1]
    per = b.groupby("date").R.sum().reindex(sorted(f.date.unique()), fill_value=0.0)
    saved = -per
    st = b.groupby(["account", "setup"]).R.sum()
    fam = b.groupby("family").R.sum()
    prim = f[f.account == "primary"]
    ge[k] = dict(sessions=int(f.date.nunique()), trades=int(len(f)), blocked=int(len(b)),
                 blocked_avg=round(float(b.R.mean()), 3), blocked_R=round(float(b.R.sum()), 1),
                 ungated_R=round(float(f.R.sum()), 1), gated_R=round(float(f.R.sum() - b.R.sum()), 1),
                 primary_ungated=round(float(prim.R.sum()), 1), primary_gated=round(float(prim[prim[f"blk_{k}"] == 0].R.sum()), 1),
                 saved_by_session=robust(saved), sessions_saved=int((saved > 0).sum()), sessions_cost=int((saved < 0).sum()),
                 last6_saved=[round(float(x), 1) for x in saved.iloc[-6:]],
                 setups_better=int((st < 0).sum()), setups_worse=int((st > 0).sum()),
                 families_better=int((fam < 0).sum()), families_worse=int((fam > 0).sum()),
                 family_better_R=round(float(-fam[fam < 0].sum()), 1), family_worse_R=round(float(fam[fam > 0].sum()), 1))
    gs.append(saved.rename(k))
pd.concat(gs, axis=1).round(2).to_csv(HERE / "gate_effect.csv")
f.groupby(["account", "setup"])[[f"blk_{k}" for k in READS]].sum().join(
    pd.DataFrame({k: f[f[f"blk_{k}"] == 1].groupby(["account", "setup"]).R.sum() for k in READS}).add_prefix("blockedR_")
).fillna(0).round(2).to_csv(HERE / "gate_setups.csv")
out["gate_effect_seen"] = ge
# check: recomputed W60 gate reproduces the frozen gate's own blocked flags
fz = f[f.blocked.isin([0, 1, "0", "1"])]
out["gate_parity_w60_vs_frozen"] = round(float((fz.blocked.astype(int) == fz.blk_W60).mean()), 4)

# --------------------------------------------------------------------------------------------- 3. per-setup tags
tr = pd.read_parquet(D / "trades.parquet")
tr = tr[tr.account != "graveyard"].copy()
reps = json.loads((HERE.parents[1] / "docs/live/arena_reps.json").read_text())["setups"]
recent = set(tr[tr.date >= "2026-12-02"].strategy)
keep = [s for s in recent if reps.get(s, {}).get("active_days", 0) >= 15]
tr = tr[tr.strategy.isin(keep)].copy()
dd = pd.read_parquet(D / "days.parquet").set_index("date")
post950 = (dd.close / dd.p950 - 1)
for k in READS:
    tr[f"side_{k}"] = [side_at(TL[k].get(d, []), m) if d in TL[k] else np.nan for d, m in zip(tr.date, tr.entry_min)]
tr = tr[tr.side_W60.notna()]
rows = []
for s, g in tr.groupby("strategy"):
    r = dict(setup=s, accounts=",".join(sorted(g.account.unique())), trades=len(g), active_days=reps[s]["active_days"],
             traded_days=g.date.nunique(), total_R=round(g.R.sum(), 1), avg_R=round(g.R.mean(), 3),
             long_market_share=round(float((g.exposure > 0).mean()), 2))
    daily = g.groupby("date").R.sum()
    rb = robust(daily)
    r.update(day_t=rb["day_t"], best_share=rb["best_share"],
             avg_wo_best=round(float(g[g.date != rb["best_day"]].R.mean()), 3) if rb["best_day"] else None)
    srt = daily.sort_values(ascending=False).index[:2]
    r["avg_wo_top2"] = round(float(g[~g.date.isin(srt)].R.mean()), 3)
    for lab, v in (("UP", 1), ("DOWN", -1), ("none", 0)):
        h = g[g.side_W60 == v]
        r[f"{lab}_n"] = len(h); r[f"{lab}_days"] = h.date.nunique()
        r[f"{lab}_avg"] = round(h.R.mean(), 3) if len(h) else None; r[f"{lab}_R"] = round(h.R.sum(), 1)
    if r["UP_n"] >= 5 and r["DOWN_n"] >= 5:
        dlt = r["UP_avg"] - r["DOWN_avg"]
        r["tag"] = "long-market" if dlt >= 0.05 else ("short-market" if dlt <= -0.05 else "neutral")
        r["up_minus_down"] = round(dlt, 3)
    else:
        r["tag"] = "too few"; r["up_minus_down"] = None
    r["usable_for_switch"] = bool(r["UP_days"] >= 15 and r["DOWN_days"] >= 15 and r["UP_n"] >= 60 and r["DOWN_n"] >= 60)
    x = pd.concat([daily, post950.reindex(daily.index)], axis=1).dropna()
    r["corr_dailyR_spy_post950_hindsight"] = round(float(x.iloc[:, 0].corr(x.iloc[:, 1])), 2) if len(x) > 4 else None
    tod = pd.cut(g.entry_min, [0, 630, 720, 840, 999], labels=["<=10:30", "10:30-12", "12-14", ">=14"])
    for b, h in g.groupby(tod, observed=False):
        r[f"R_{b}"] = round(h.R.sum(), 1)
    # on/off as the gate would do it (W60): R removed by blocking entries against the decision-time side
    blk = g.side_W60.values * g.exposure.values < 0
    rb2 = g[blk].groupby("date").R.sum()
    r["gateW60_blocked_n"] = int(blk.sum()); r["gateW60_blocked_R"] = round(float(g[blk].R.sum()), 1)
    r["gateW60_days_better"] = int((rb2 < 0).sum()); r["gateW60_days_worse"] = int((rb2 > 0).sum())
    rows.append(r)
tags = pd.DataFrame(rows).sort_values("total_R", ascending=False)
tags.to_csv(HERE / "tags.csv", index=False)
out["tags"] = dict(n=len(tags), counts=tags.tag.value_counts().to_dict(),
                   usable=int(tags.usable_for_switch.sum()),
                   counts_usable=tags[tags.usable_for_switch].tag.value_counts().to_dict())

# named on/off cases (coordinator / consultant 12-16)
named = {}
for s in ("GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long",
          "GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long"):
    g = tr[tr.strategy == s]
    if not len(g):
        g0 = pd.read_parquet(D / "trades.parquet"); g = g0[(g0.strategy == s) & (g0.account != "graveyard")].copy()
        for k in READS:
            g[f"side_{k}"] = [side_at(TL[k].get(d, []), m) for d, m in zip(g.date, g.entry_min)]
    daily = g.groupby("date").R.sum()
    c = dict(trades=len(g), days=int(g.date.nunique()), total_R=round(g.R.sum(), 1), record=robust(daily),
             long_market_share=round(float((g.exposure > 0).mean()), 2))
    for k in READS:
        blk = g[f"side_{k}"].values * g.exposure.values < 0
        kept = g[~blk].groupby("date").R.sum().reindex(daily.index, fill_value=0)
        diff = kept - daily
        c[k] = dict(blocked=int(blk.sum()), blocked_R=round(float(g[blk].R.sum()), 1), kept_R=round(float(kept.sum()), 1),
                    days_better=int((diff > 0).sum()), days_worse=int((diff < 0).sum()), diff_robust=robust(diff),
                    R_by_side={str(v): [int((g[f"side_{k}"] == v).sum()), round(float(g[g[f"side_{k}"] == v].R.sum()), 1)] for v in (1, -1, 0)})
    named[s[:13]] = c
out["named_cases"] = named

# book balance: net market exposure of entries by W60 side, all non-Graveyard live trades 10-06..12-16
t0 = pd.read_parquet(D / "trades.parquet"); t0 = t0[t0.account != "graveyard"].copy()
t0["side_W60"] = [side_at(TL["W60"].get(d, []), m) if d in TL["W60"] else np.nan for d, m in zip(t0.date, t0.entry_min)]
bb = {}
for v, lab in ((1, "UP"), (-1, "DOWN"), (0, "none")):
    h = t0[t0.side_W60 == v]
    bb[lab] = dict(entries=len(h), long_mkt=int((h.exposure > 0).sum()), short_mkt=int((h.exposure < 0).sum()),
                   long_mkt_R=round(float(h[h.exposure > 0].R.sum()), 1), short_mkt_R=round(float(h[h.exposure < 0].R.sum()), 1),
                   long_mkt_avg=round(float(h[h.exposure > 0].R.mean()), 3), short_mkt_avg=round(float(h[h.exposure < 0].R.mean()), 3))
out["book_balance"] = bb
json.dump(out, open(HERE / "results.json", "w"), indent=1, default=str)
print(json.dumps({k: out[k] for k in ("choose", "score_pass", "gate_parity_w60_vs_frozen", "tags", "book_balance")}, indent=1, default=str))
