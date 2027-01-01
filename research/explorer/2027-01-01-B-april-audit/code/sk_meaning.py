# Educational only - not financial advice
"""B25 skeptic check "meaning and alternative explanations". DESCRIPTION ONLY: sets no label, changes no verdict.
Source label for every pool number: 2-year screen (200 GEN-POOL-1222 rules, rebuilt per-trade table). Cost bases LR8
(primary) and the screen's production cost, side by side, never added. The locked block 2024-11-01..2025-02-28 is not
in any input and is asserted absent. No Live record is read. SPY figures come from the public-pack 1-minute SPY bars.

    PYTHONPATH=<scratch>/pylib python3 code/sk_meaning.py --scratch <scratch>

Outputs: results/sk_meaning.json, sk_meaning_days.csv, sk_meaning_rules.csv, sk_meaning_rdist.csv
"""
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "results"
WIN = ["2025-04-03", "2025-04-04", "2025-04-07", "2025-04-08", "2025-04-09", "2025-04-10", "2025-04-11"]
ap = argparse.ArgumentParser(); ap.add_argument("--scratch", required=True); a = ap.parse_args()
SC = Path(a.scratch)
T = pd.read_parquet(SC / "pool_trades.parquet")
for c in ("pool_id", "symbol", "side", "geom", "split"):
    T[c] = T[c].astype(str)
assert not T.date.between("2024-11-01", "2025-02-28").any()
panel = pd.read_csv(OUT / "panel_days.csv")
days = list(panel.date)
assert len(days) == 478 and all(d in days for d in WIN)
T["inw"] = T.date.isin(WIN)
res = {"note": "Educational only - not financial advice. Skeptic description; source 2-year screen; LR8 primary, "
               "screen cost beside it; no label changed."}
BASES = {"lr8": "r_lr8", "screen": "r_screen"}

# ---------------- SPY day table (RTH range, 09:50 -> close, open -> close) ----------------
spy = pd.read_parquet(SC / "trunk/data/cache_hist/1Min/SPY.parquet")
spy["date"] = spy.index.strftime("%Y-%m-%d"); spy["hm"] = spy.index.hour * 100 + spy.index.minute
spy = spy[(spy.hm >= 930) & (spy.hm < 1600) & spy.date.isin(days)]
assert not spy.date.between("2024-11-01", "2025-02-28").any()
g = spy.groupby("date")
sd = pd.DataFrame({"open": g.open.first(), "high": g.high.max(), "low": g.low.min(), "close": g.close.last()})
p950 = spy[spy.hm <= 949].groupby("date").close.last()
sd["range_pct"] = (sd.high - sd.low) / sd.open * 100
sd["oc_pct"] = (sd.close / sd.open - 1) * 100
sd["ret_after_950_pct"] = (sd.close / p950 - 1) * 100
sd = sd.reindex(days)
sd["range_rank"] = sd.range_pct.rank(ascending=False, method="first")
res["spy_days_found"] = int(sd.range_pct.notna().sum())

# ---------------- pool by day, by side ----------------
def byday(df, col):
    x = df.groupby("date")[col].agg(["sum", "size"]).reindex(days).fillna(0)
    return x["sum"], x["size"]
D = sd[["range_pct", "oc_pct", "ret_after_950_pct", "range_rank"]].copy()
for b, col in BASES.items():
    for s in ("short", "long"):
        D[f"{b}_{s}_R"], D[f"n_{s}"] = byday(T[T.side == s], col)
    D[f"{b}_all_R"] = D[f"{b}_short_R"] + D[f"{b}_long_R"]
D["n_all"] = D.n_short + D.n_long
D["in_window"] = D.index.isin(WIN)
D.round(4).to_csv(OUT / "sk_meaning_days.csv")

# (i) one event or several
tot = {s: float(D[f"lr8_{s}_R"].sum()) for s in ("short", "long", "all")}
res["i_window_by_day_lr8"] = {d: {s: round(float(D.loc[d, f"lr8_{s}_R"]), 1) for s in ("short", "long", "all")} |
                              {"spy_range_pct": round(float(D.loc[d, "range_pct"]), 2),
                               "spy_open_close_pct": round(float(D.loc[d, "oc_pct"]), 2),
                               "spy_range_rank_of_478": int(D.loc[d, "range_rank"]),
                               "trades": int(D.loc[d, "n_all"])} for d in WIN}
res["i_totals_lr8"] = {k: round(v, 1) for k, v in tot.items()}

# per-rule per-day matrices
def mats(col):
    s = T.pivot_table(index="pool_id", columns="date", values=col, aggfunc="sum", fill_value=0.0).reindex(columns=days, fill_value=0.0)
    n = T.pivot_table(index="pool_id", columns="date", values=col, aggfunc="size", fill_value=0).reindex(columns=days, fill_value=0)
    return s, n
M = {b: mats(col) for b, col in BASES.items()}
side = T.groupby("pool_id").side.first()

def drop_stats(b, dropdays):
    s, n = M[b]
    keep = [d for d in days if d not in set(dropdays)]
    full = s.sum(1) / n.sum(1)
    wo = s[keep].sum(1) / n[keep].sum(1)
    pos0 = full > 0
    aff = n[[d for d in dropdays]].sum(1) > 0
    keeps = pos0 & aff & (wo > 0) & (wo >= 0.5 * full)
    return {"rules_pos_with": int(pos0.sum()), "rules_pos_without": int((wo > 0).sum()),
            "shorts_pos_without": int(((wo > 0) & (side == "short")).sum()),
            "longs_pos_without": int(((wo > 0) & (side == "long")).sum()),
            "pool_mean_avg_without": round(float(wo.mean()), 4),
            "KEEPS": int(keeps.sum()), "affected_pos": int((pos0 & aff).sum()),
            "keep_rate_affected": round(float(keeps.sum() / max(1, (pos0 & aff).sum())), 3),
            "R_dropped": round(float(s[list(dropdays)].sum().sum()), 1), "n_days_dropped": len(dropdays)}

variants = {
    "primary_7": WIN,
    "only_0408": ["2025-04-08"], "only_0409": ["2025-04-09"],
    "two_days_0408_0409": ["2025-04-08", "2025-04-09"],
    "four_days_0404_0407_0408_0409": ["2025-04-04", "2025-04-07", "2025-04-08", "2025-04-09"],
    "crash_0403_0404": ["2025-04-03", "2025-04-04"],
    "0407_only": ["2025-04-07"], "0410_0411": ["2025-04-10", "2025-04-11"],
    "S1_knowable_0407_0411": WIN[2:],
    "after_shock_start_0408_0411": WIN[3:],
}
res["i_drop_variants"] = {b: {k: drop_stats(b, v) for k, v in variants.items()} for b in BASES}
# placebo for the 2-day variant: every pair of consecutive sessions (segments never span the locked gap)
seg = [[d for d in days if d < "2024-11-01"], [d for d in days if d > "2025-02-28"]]
for b in BASES:
    s, n = M[b]; S_, N_ = s.sum(1), n.sum(1)
    out = []
    for sg in seg:
        for i in range(len(sg) - 1):
            dd = sg[i:i + 2]
            wo = (S_ - s[dd].sum(1)) / (N_ - n[dd].sum(1))
            out.append((dd[0], int((wo > 0).sum())))
    o = pd.DataFrame(out, columns=["start", "pos"]).sort_values("pos")
    res.setdefault("i_two_day_placebo", {})[b] = {"runs": len(o), "lowest5": o.head(5).values.tolist(),
                                                    "median": float(o.pos.median()),
                                                    "lowest_not_touching_window": o[~o.start.isin(["2025-04-02"] + WIN)].head(3).values.tolist()}

# (ii) April effect or "biggest-range days pay"
top = sd.sort_values("range_pct", ascending=False)
res["ii_top20_range_days"] = [{"date": d, "range_pct": round(float(r.range_pct), 2), "oc_pct": round(float(r.oc_pct), 2),
                               "in_window": d in WIN,
                               "lr8_short_R": round(float(D.loc[d, "lr8_short_R"]), 1),
                               "lr8_long_R": round(float(D.loc[d, "lr8_long_R"]), 1),
                               "lr8_all_R": round(float(D.loc[d, "lr8_all_R"]), 1),
                               "trades": int(D.loc[d, "n_all"]),
                               "lr8_avg_R": round(float(D.loc[d, "lr8_all_R"] / max(1, D.loc[d, "n_all"])), 4)}
                              for d, r in top.head(20).iterrows()]
nonw = [d for d in top.index if d not in WIN]
for k in (5, 7, 10, 20):
    dd = nonw[:k]
    res.setdefault("ii_drop_top_range_days_outside_window", {})[f"top{k}"] = {
        "dates": dd if k <= 10 else "see sk_meaning_days.csv",
        **{b: drop_stats(b, dd) for b in BASES}}
# range deciles outside the window
Dn = D[~D.in_window].copy()
Dn["dec"] = pd.qcut(Dn.range_pct, 10, labels=False)
dec = Dn.groupby("dec").agg(days=("range_pct", "size"), range_lo=("range_pct", "min"), range_hi=("range_pct", "max"),
                            n=("n_all", "sum"), lr8_R=("lr8_all_R", "sum"), scr_R=("screen_all_R", "sum"),
                            lr8_short_R=("lr8_short_R", "sum"), lr8_long_R=("lr8_long_R", "sum"),
                            n_short=("n_short", "sum"), n_long=("n_long", "sum"))
dec["lr8_avg"] = dec.lr8_R / dec.n; dec["scr_avg"] = dec.scr_R / dec.n
dec["lr8_short_avg"] = dec.lr8_short_R / dec.n_short; dec["lr8_long_avg"] = dec.lr8_long_R / dec.n_long
res["ii_range_deciles_outside_window"] = dec.round(4).reset_index().to_dict("records")
# direction: shorts vs SPY move after 09:50, longs likewise (day level, outside the window and inside)
for s in ("short", "long"):
    x = D[D[f"n_{s}"] > 0]
    avg = x[f"lr8_{s}_R"] / x[f"n_{s}"]
    for nm, m in (("all", x.index == x.index), ("outside_window", ~x.in_window)):
        res.setdefault("ii_direction_corr", {})[f"{s}_{nm}"] = {
            "corr_dayavgR_vs_spy_ret_after_950": round(float(np.corrcoef(avg[m], x.ret_after_950_pct[m])[0, 1]), 3),
            "corr_dayavgR_vs_spy_range": round(float(np.corrcoef(avg[m], x.range_pct[m])[0, 1]), 3),
            "corr_daySumR_vs_spy_range": round(float(np.corrcoef(x[f"lr8_{s}_R"][m], x.range_pct[m])[0, 1]), 3)}
# per-rule: do the FLIPS lean on the other big-range days?
s, n = M["lr8"]
full = s.sum(1) / n.sum(1)
kw = [d for d in days if d not in WIN]
wo = s[kw].sum(1) / n[kw].sum(1)
lab = pd.Series("NEVER POSITIVE", index=s.index)
aff = n[WIN].sum(1) > 0
lab[(full > 0) & ~aff] = "NOT AFFECTED"
lab[(full > 0) & aff & (wo <= 0)] = "FLIPS"
lab[(full > 0) & aff & (wo > 0) & (wo < 0.5 * full)] = "SHRINKS"
lab[(full > 0) & aff & (wo > 0) & (wo >= 0.5 * full)] = "KEEPS"
R = pd.DataFrame({"side": side, "label_lr8": lab, "avg_full": full, "avg_wo_window": wo, "n": n.sum(1),
                  "R_window": s[WIN].sum(1), "n_window": n[WIN].sum(1)})
for k in (5, 10, 20):
    dd = nonw[:k]
    R[f"R_top{k}_range_out"] = s[dd].sum(1); R[f"n_top{k}_range_out"] = n[dd].sum(1)
    R[f"avg_top{k}_range_out"] = R[f"R_top{k}_range_out"] / R[f"n_top{k}_range_out"].replace(0, np.nan)
rest = [d for d in kw if d not in nonw[:20]]
R["avg_rest_calm"] = s[rest].sum(1) / n[rest].sum(1)
R["avg_wo_window_and_top5"] = s[[d for d in kw if d not in nonw[:5]]].sum(1) / n[[d for d in kw if d not in nonw[:5]]].sum(1)
R["avg_window"] = R.R_window / R.n_window.replace(0, np.nan)
R.round(5).to_csv(OUT / "sk_meaning_rules.csv")
res["ii_labels_rebuilt_lr8"] = lab.value_counts().to_dict()
res["ii_by_label_next_big_days"] = {
    L: {"rules": int(len(x)),
        "sum_R_window": round(float(x.R_window.sum()), 1),
        "sum_R_top5_range_out": round(float(x.R_top5_range_out.sum()), 1),
        "sum_R_top10_range_out": round(float(x.R_top10_range_out.sum()), 1),
        "sum_R_top20_range_out": round(float(x.R_top20_range_out.sum()), 1),
        "rules_pos_on_top5": int((x.R_top5_range_out > 0).sum()),
        "rules_pos_on_top20": int((x.R_top20_range_out > 0).sum()),
        "pooled_avg_top20": round(float(x.R_top20_range_out.sum() / max(1, x.n_top20_range_out.sum())), 4),
        "pooled_avg_window": round(float(x.R_window.sum() / max(1, x.n_window.sum())), 4),
        "mean_avg_rest_calm": round(float(x.avg_rest_calm.mean()), 4)}
    for L, x in R.groupby("label_lr8")}
m = R.n_window > 0
res["ii_rule_corr_window_vs_top20"] = {
    "spearman_avg_window_vs_avg_top20": round(float(R[m][["avg_window", "avg_top20_range_out"]].corr(method="spearman").iloc[0, 1]), 3),
    "spearman_R_window_vs_R_top20": round(float(R[m][["R_window", "R_top20_range_out"]].corr(method="spearman").iloc[0, 1]), 3)}

# (iii) is April's R "real"? per-trade distribution inside the window vs the rest
def dist(x, col):
    r = x[col].to_numpy()
    return {"trades": int(len(r)), "avg": round(float(r.mean()), 4), "median": round(float(np.median(r)), 4),
            "sd": round(float(r.std()), 3), "win_rate": round(float((r > 0).mean()), 4),
            "share_absR_gt3": round(float((np.abs(r) > 3).mean()), 5), "share_absR_gt5": round(float((np.abs(r) > 5).mean()), 5),
            "share_R_gt5": round(float((r > 5).mean()), 5), "share_R_lt_m1p5": round(float((r < -1.5).mean()), 5),
            "max": round(float(r.max()), 2), "min": round(float(r.min()), 2),
            "p99": round(float(np.quantile(r, .99)), 3), "p999": round(float(np.quantile(r, .999)), 3),
            "sumR": round(float(r.sum()), 1), "sumR_from_R_gt3": round(float(r[r > 3].sum()), 1),
            "sumR_from_R_gt5": round(float(r[r > 5].sum()), 1),
            "sumR_capped_at_3": round(float(np.minimum(r, 3).sum()), 1), "sumR_capped_at_2": round(float(np.minimum(r, 2).sum()), 1),
            "median_atr_d_pct": round(float(x.atr_d_pct.median()), 3),
            "median_1R_bp": round(float((x.atr_d_pct * 25).median()), 1)}
rows = []
for b, col in BASES.items():
    for nm, x in (("window", T[T.inw]), ("rest", T[~T.inw]), ("0408_shorts", T[(T.date == "2025-04-08") & (T.side == "short")]),
                  ("0409_longs", T[(T.date == "2025-04-09") & (T.side == "long")])):
        rows.append({"basis": b, "scope": nm, "geom": "all", **dist(x, col)})
        for gm, y in x.groupby("geom"):
            rows.append({"basis": b, "scope": nm, "geom": gm, **dist(y, col)})
pd.DataFrame(rows).to_csv(OUT / "sk_meaning_rdist.csv", index=False)
res["iii_rdist"] = {f"{r['basis']}_{r['scope']}": {k: v for k, v in r.items() if k not in ("basis", "scope", "geom")}
                    for r in rows if r["geom"] == "all"}
# capped labels: cap each trade's R at +3 (winners only) -> rules positive with / without window (LR8)
for cap in (2.0, 3.0, 5.0):
    T["_c"] = np.minimum(T.r_lr8, cap)
    gs = T.groupby("pool_id")["_c"].agg(["sum", "size"]); gw = T[~T.inw].groupby("pool_id")["_c"].agg(["sum", "size"])
    f = gs["sum"] / gs["size"]; w = (gw["sum"] / gw["size"]).reindex(f.index)
    res.setdefault("iii_winner_cap_lr8", {})[f"cap_{cap}"] = {
        "rules_pos_with": int((f > 0).sum()), "rules_pos_without": int((w > 0).sum()),
        "pool_mean_with": round(float(f.mean()), 4), "pool_mean_without": round(float(w.mean()), 4),
        "window_R": round(float(T[T.inw]._c.sum()), 1), "total_R": round(float(T._c.sum()), 1)}
# overlap / independence inside the window
W = T[T.inw]
u = W.groupby(["date", "symbol", "side"]).agg(k=("r_lr8", "size"), R=("r_lr8", "sum"), rmean=("r_lr8", "mean"))
res["iii_overlap_window"] = {
    "trades": int(len(W)), "unique_symbol_day_side": int(len(u)), "unique_symbols": int(W.symbol.nunique()),
    "mean_rules_per_symbol_day_side": round(float(u.k.mean()), 2), "max_rules_on_one": int(u.k.max()),
    "avg_R_one_vote_per_symbol_day_side": round(float(u.rmean.mean()), 4),
    "top10_symbol_days_share_of_window_R": round(float(u.R.sort_values(ascending=False).head(10).sum() / W.r_lr8.sum()), 3),
    "top10_symbol_days": [[*i, int(r.k), round(float(r.R), 1)] for i, r in u.sort_values("R", ascending=False).head(10).iterrows()]}
ur = T[~T.inw].groupby(["date", "symbol", "side"]).r_lr8.agg(["size", "mean"])
res["iii_overlap_rest"] = {"unique_symbol_day_side": int(len(ur)), "mean_rules_per": round(float(ur["size"].mean()), 2),
                           "avg_R_one_vote": round(float(ur["mean"].mean()), 4)}
for d in ("2025-04-08", "2025-04-09"):
    x = W[W.date == d]
    sym = x.groupby(["symbol", "side"]).r_lr8.agg(["size", "sum"]).sort_values("sum", ascending=False)
    res.setdefault("iii_symbol_concentration", {})[d] = {
        "symbols": int(x.symbol.nunique()),
        "top10_share_of_day_R": round(float(sym["sum"].head(10).sum() / x.r_lr8.sum()), 3),
        "top10": [[*i, int(r["size"]), round(float(r["sum"]), 1)] for i, r in sym.head(10).iterrows()]}
# timing: 04-09 longs before / after the 13:18 ET headline; 04-08 shorts by entry time
for d, s_ in (("2025-04-09", "long"), ("2025-04-08", "short"), ("2025-04-07", "short"), ("2025-04-07", "long"),
              ("2025-04-04", "short"), ("2025-04-10", "short")):
    x = W[(W.date == d) & (W.side == s_)].copy()
    x["bucket"] = pd.cut(x.tod, [0, 1000, 1130, 1315, 1400, 1600], labels=["<10:00", "10:00-11:30", "11:30-13:15", "13:15-14:00", ">=14:00"], right=False)
    o = x.groupby("bucket", observed=True).r_lr8.agg(["size", "sum", "mean"]).round(3)
    res.setdefault("iii_timing", {})[f"{d}_{s_}"] = {str(k): [int(v["size"]), float(v["sum"]), float(v["mean"])] for k, v in o.iterrows()}
# extra-cost breakeven inside the window: c bp per trade (round trip) -> R cost = c / (25 * atr_d_pct)
bp = (W.atr_d_pct.astype(float) * 25).to_numpy()
inv = (1 / bp)
res["iii_extra_cost_breakeven_bp"] = {
    "window_all_trades_to_zero_window_R": round(float(W.r_lr8.sum() / inv.sum()), 1),
    "to_make_pool_total_zero": round(float(T.r_lr8.sum() / inv.sum()), 1),
    "0408_shorts": round(float(W[(W.date == "2025-04-08") & (W.side == "short")].r_lr8.sum() /
                               (1 / (W[(W.date == "2025-04-08") & (W.side == "short")].atr_d_pct.astype(float) * 25)).sum()), 1),
    "0409_longs": round(float(W[(W.date == "2025-04-09") & (W.side == "long")].r_lr8.sum() /
                              (1 / (W[(W.date == "2025-04-09") & (W.side == "long")].atr_d_pct.astype(float) * 25)).sum()), 1),
    "note": "extra round-trip cost in bp of price, on top of LR8, that would erase the stated R; description"}
# how big was the day's move relative to the pre-shock 1R? use the daily table (range / (0.25*ATR))
try:
    dl = pd.read_parquet(SC / "trunk/research/history2y/data/daily.parquet")
    dl["date"] = dl.date.astype(str)
    assert not dl.date.between("2024-11-01", "2025-02-28").any()
    dl["rng_pct"] = (dl.high - dl.low) / dl.open * 100
    x = T.drop_duplicates(["date", "symbol"]).merge(dl[["symbol", "date", "rng_pct", "close", "volume"]], on=["symbol", "date"], how="left")
    x["range_in_R"] = x.rng_pct / (0.25 * x.atr_d_pct)
    res["iii_day_range_in_R_units"] = {
        "window_median": round(float(x[x.inw].range_in_R.median()), 2), "rest_median": round(float(x[~x.inw].range_in_R.median()), 2),
        "by_window_day": {d: round(float(x[x.date == d].range_in_R.median()), 2) for d in WIN},
        "window_median_price": round(float(x[x.inw].close.median()), 2),
        "window_share_price_lt5": round(float((x[x.inw].close < 5).mean()), 4),
        "matched": round(float(x.rng_pct.notna().mean()), 4)}
except Exception as e:  # noqa
    res["iii_day_range_in_R_units"] = {"error": str(e)}

(OUT / "sk_meaning.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
print(json.dumps(res, indent=1, default=str))

# ---- added block: KEEPS rules against the other big-range days; the 9 calm deciles; studies tally ----
s, n = M["lr8"]
calm = [d for d in kw if d not in nonw[:47]]                      # outside the window and outside its top range decile
R["avg_wo_window_and_top20"] = s[rest].sum(1) / n[rest].sum(1)
R["avg_wo_window_and_topdecile"] = s[calm].sum(1) / n[calm].sum(1)
R.round(5).to_csv(OUT / "sk_meaning_rules.csv")
res["ii_keeps_vs_other_big_days"] = {
    L: {"rules": int(len(x)), "pos_wo_window": int((x.avg_wo_window > 0).sum()),
        "pos_wo_window_and_top5": int((x.avg_wo_window_and_top5 > 0).sum()),
        "pos_wo_window_and_top20": int((x.avg_wo_window_and_top20 > 0).sum()),
        "pos_wo_window_and_topdecile47": int((x.avg_wo_window_and_topdecile > 0).sum())}
    for L, x in list(R.groupby("label_lr8")) + [("ALL200", R)]}
res["ii_R_split_lr8"] = {"window_7": round(float(s[WIN].sum().sum()), 1),
                         "top20_range_days_outside": round(float(s[nonw[:20]].sum().sum()), 1),
                         "top_decile_47_outside": round(float(s[nonw[:47]].sum().sum()), 1),
                         "other_424_days": round(float(s[calm].sum().sum()), 1),
                         "other_424_days_trades": int(n[calm].sum().sum()),
                         "window_days_in_top7_range": int(sum(sd.loc[d, "range_rank"] <= 7 for d in WIN))}
def tally(f, flag):
    x = pd.read_csv(OUT / f)
    x = x[x[flag].astype(str).isin(["True", "1", "yes"])]
    x = x[x.label.isin(["KEEPS", "SHRINKS", "FLIPS"])]
    wob = "wo_window_wo_best_day"
    k = x[x.label == "KEEPS"]
    return {"scored_pos": int(len(x)), "KEEPS": int(len(k)), "SHRINKS": int((x.label == "SHRINKS").sum()),
            "FLIPS": int((x.label == "FLIPS").sum()),
            "KEEPS_day_t_wo_window_ge2": int((k.day_t_wo_window >= 2).sum()),
            "KEEPS_wo_window_wo_best_day_gt0": int((k[wob] > 0).sum()),
            "KEEPS_in_window_total_le0": int(((k["sum_in_window"] if "sum_in_window" in k else k["total_in_window"]) <= 0).sum()),
            "KEEPS_ids": (k.id + " | " + k.rule).tolist()}
res["iv_studies_tally"] = {"a3": tally("studies_a3.csv", "counts_as_item"), "a4": tally("studies_a4.csv", "primary")}
(OUT / "sk_meaning.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
print(json.dumps({k: res[k] for k in ("ii_keeps_vs_other_big_days", "ii_R_split_lr8", "iv_studies_tally")}, indent=1))
