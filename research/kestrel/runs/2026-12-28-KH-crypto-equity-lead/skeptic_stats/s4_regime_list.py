"""KH-03 stats skeptic, step 4: regime dependence (bitcoin trend / volatility) and the equity list
(survivorship, hindsight membership, cohorts). Educational only - not financial advice.
Bar study (2-year history bars / Live session bars), not Live trades. ROBUSTNESS CHECKS after the holdout run;
no new finalist. Every cut here is post-hoc and counted in SKEPTIC_STATS.md.

Usage: python s4_regime_list.py > out_s4.txt
"""
import json
import os

import numpy as np
import pandas as pd

from sk_lib import FROZEN, GROUPS, MINF, S, SETS, day_t, events, fmt, load, reg

rows = load("rows", None)
shocks = load("shocks", None)
pri = load("priors", None)
sig = load("sigma", None)
ses = pd.read_csv(f"{S}/sessions.csv")
good = ses[ses.good.astype(bool)].session.tolist()
assert min(good) >= "2025-03-01"

# ---------------------------------------------------------------- IBIT daily closes from the reduced bars
cl = {}
for d in good:
    z = np.load(f"{S}/bars/{d}.npz", allow_pickle=False)
    syms = [str(s) for s in z["syms"]]
    c = np.asarray(z["C"], float)[syms.index("IBIT")]
    c = c[np.isfinite(c)]
    cl[d] = c[-1] if len(c) else np.nan
cl = pd.Series(cl).sort_index()
tr20 = (np.log(cl.shift(1)) - np.log(cl.shift(21)))          # trailing 20-session return, known before the open
tr5 = (np.log(cl.shift(1)) - np.log(cl.shift(6)))
print("IBIT close: first", cl.index[0], round(cl.iloc[0], 2), "| DEV end 2026-05-21", round(cl.get("2026-05-21", np.nan), 2),
      "| holdout start 2026-06-01", round(cl.get("2026-06-01", np.nan), 2), "| last", cl.index[-1], round(cl.iloc[-1], 2))
mret = cl.groupby(cl.index.str[:7]).agg(["first", "last"])
mret["ret_pct"] = 100 * (mret["last"] / mret["first"].shift(1).fillna(mret["first"]) - 1)
mclose = cl.groupby(cl.index.str[:7]).last()
mret["ret_pct"] = 100 * (mclose / mclose.shift(1) - 1)
print("IBIT month-on-month % (close to close):", " ".join(f"{m}:{v:+.0f}" for m, v in mret.ret_pct.dropna().items()))
sg = sig.set_index("session")

OUT = {}
print("\n################ REGIME ################")
for split in ("dev", "holdout"):
    r_ = rows[rows.split == split]
    for key, (d, sset, h) in FROZEN.items():
        ev = events(r_, d, SETS[sset], h, MINF[sset])
        ev["tr20"] = ev.session.map(tr20)
        ev["month"] = ev.session.str[:7]
        ev["mret"] = ev.month.map(mret.ret_pct)
        hedge = d.split("_")[0]
        ev["sigma"] = ev.session.map(sg[f"sigma_{hedge}"])
        print(f"\n===== {split.upper()} {key}")
        o = {}
        for lab, sub in (("trailing 20-session bitcoin return > 0", ev[ev.tr20 > 0]), ("trailing 20-session bitcoin return <= 0", ev[ev.tr20 <= 0]),
                         ("shock WITH the 20-session trend", ev[np.sign(ev.tr20) == ev.side]),
                         ("shock AGAINST the 20-session trend", ev[np.sign(ev.tr20) == -ev.side]),
                         ("month bitcoin up (same-month return, descriptive)", ev[ev.mret > 0]),
                         ("month bitcoin down", ev[ev.mret <= 0]),
                         ("trigger sigma: lowest third of sessions", ev[ev.sigma <= ev.sigma.quantile(1 / 3)]),
                         ("trigger sigma: middle third", ev[(ev.sigma > ev.sigma.quantile(1 / 3)) & (ev.sigma <= ev.sigma.quantile(2 / 3))]),
                         ("trigger sigma: highest third", ev[ev.sigma > ev.sigma.quantile(2 / 3)]),
                         ("up shock, trend up", ev[(ev.side > 0) & (ev.tr20 > 0)]), ("up shock, trend down", ev[(ev.side > 0) & (ev.tr20 <= 0)]),
                         ("down shock, trend up", ev[(ev.side < 0) & (ev.tr20 > 0)]), ("down shock, trend down", ev[(ev.side < 0) & (ev.tr20 <= 0)])):
            s_ = reg(sub)
            o[lab] = s_
            print(f" {lab:52s}", fmt(s_))
        # monthly: correlation of the month's per-event drift with the month's bitcoin return
        mo = ev.groupby("month").agg(v=("v", "mean"), n=("v", "size"), mret=("mret", "first")).dropna()
        if len(mo) > 3:
            cc = float(np.corrcoef(mo.v, mo.mret)[0, 1])
            print(f" correlation of the month's per-event drift with the month's bitcoin return: {cc:+.2f} over {len(mo)} months")
            o["month_corr"] = cc
        OUT[f"regime_{split}_{key}"] = o

print("\n################ EQUITY LIST ################")
# ---- point-in-time entry dates of each listed name (builder's priors)
pr = pri.copy()
pr["ok"] = pr.pit_base.astype(bool) & np.isfinite(pr.bT_IBIT) & np.isfinite(pr.bS_IBIT)
first = pr[pr.ok].groupby("symbol").session.min()
cnt = pr[pr.ok].groupby(["symbol", "split"]).size().unstack(fill_value=0)
tab = pd.DataFrame({"group": pr.groupby("symbol").group.first(), "first_eligible": first}).join(cnt)
tot = pr.groupby("split").session.nunique()
print("Point-in-time eligibility (IBIT hedge), sessions eligible of", dict(tot))
print(tab.sort_values(["group", "first_eligible"]).to_string())
old = sorted(first[first <= "2025-03-31"].index)
new = sorted(first[first > "2025-03-31"].index)
print("eligible on the first DEV session (old cohort):", old)
print("entered later (new cohort):", new)
OUT["cohorts"] = {"old": old, "new": new}
for split in ("dev", "holdout"):
    r_ = rows[rows.split == split]
    for key, (d, sset, h) in FROZEN.items():
        names = SETS[sset]
        a = [x for x in names if x in old]
        b = [x for x in names if x in new]
        ea, eb = events(r_, d, a, h, min(MINF[sset], len(a))), events(r_, d, b, h, 2)
        print(f" {split.upper():7s} {key:4s} old cohort ({len(a)} names): {fmt(reg(ea))}")
        print(f" {split.upper():7s} {key:4s} new cohort ({len(b)} names, min 2): {fmt(reg(eb))}")
        OUT[f"cohort_{split}_{key}"] = {"old": reg(ea), "new": reg(eb)}

# ---- survivorship of the packs: do symbols ever leave a tier?
def symset(d):
    return set(pd.read_parquet(f"{S}/daily/{d}.parquet", columns=["symbol"]).symbol)


t2y = ses[(ses.tier == "2y") & ses.good.astype(bool)].session.tolist()
tlv = ses[(ses.tier == "live") & ses.good.astype(bool)].session.tolist()
for lab, tl in (("2-year history bars", t2y), ("Live session bars", tlv)):
    a, m, b = symset(tl[0]), symset(tl[len(tl) // 2]), symset(tl[-1])
    print(f"\n{lab}: {tl[0]} has {len(a)} symbols, {tl[-1]} has {len(b)}; in the first pack but not the last: {len(a - b)} "
          f"({100 * len(a - b) / len(a):.1f}%); new by the last pack: {len(b - a)}")
    OUT[f"attrition_{lab}"] = {"first": tl[0], "last": tl[-1], "n_first": len(a), "n_last": len(b), "gone": len(a - b), "new": len(b - a)}
a, b = symset(t2y[-1]), symset(tlv[0])
print(f"tier seam {t2y[-1]} -> {tlv[0]}: {len(a)} -> {len(b)} symbols; dropped {len(a - b)}, added {len(b - a)}")

# is the attrition spread over time (names really leave) or only an end effect?
a0 = symset(t2y[0])
step = [t2y[i] for i in range(0, len(t2y), 42)] + [t2y[-1]]
print("share of the first pack's symbols still present, 2-year tier: " + ", ".join(f"{d_} {100 * len(a0 & symset(d_)) / len(a0):.1f}%" for d_ in step))
lowpx = pd.read_parquet(f"{S}/daily/{t2y[0]}.parquet", columns=["symbol", "close", "dv"])
print(f"first pack: {int((lowpx.close < 5).sum())} symbols under $5, {int((lowpx.close < 1).sum())} under $1, lowest dollar volume ${lowpx.dv.min():,.0f}")

# ---- crypto-linked names NOT on the list: would the point-in-time rule have admitted them? (liquidity facts only)
OMIT = ["BITF", "BTBT", "CAN", "SMLR", "ETQ", "HIVE", "BTCS", "GEMI", "ETOR", "ABTC", "NAKA", "ASST", "CEP", "XXI", "UPXI", "DFDV",
        "FWDI", "ETHZ", "BTCM", "BTOG", "SQNS", "BKKT", "BTGO", "SLNH", "BTCT", "GREE", "ARBK", "SDIG", "DGXX", "APLD", "GME", "DJT",
        "XYZ", "PYPL", "SOFI", "CME", "CBOE", "IBKR", "MSTY", "CONY", "BITU", "BITB", "ARKB", "ETHE", "ETHT", "WGMI", "BITQ", "MTPLF",
        "STRK", "STRF", "STRC", "STRD", "EXOD", "FLD", "ANY", "WULF", "LMFA", "SUIG", "HYPD", "BNC", "PURR", "AVX", "TLGY", "ALTS",
        "TRON", "GLXY", "MIAX", "BULL", "CRWV"]
LISTED = set(sum(GROUPS.values(), [])) | {"ETHU", "IBIT", "ETHA", "SPY", "QQQ"}
OMIT = [x for x in dict.fromkeys(OMIT) if x not in LISTED]
scored = ses[ses.scored.astype(bool)].session.tolist()
allg = good
dv, px = {}, {}
for d in allg:
    t = pd.read_parquet(f"{S}/daily/{d}.parquet", columns=["symbol", "close", "dv"])
    t = t[t.symbol.isin(OMIT)].set_index("symbol")
    dv[d], px[d] = t.dv, t.close
dv, px = pd.DataFrame(dv).T.sort_index(), pd.DataFrame(px).T.sort_index()
res = []
for sym in OMIT:
    if sym not in dv.columns:
        res.append((sym, 0, None, 0, 0, None))
        continue
    present = dv[sym].notna()
    n20 = present.rolling(20).sum().shift(1) == 20
    med = dv[sym].rolling(20).median().shift(1)
    pc = px[sym].shift(1)
    ok = (n20 & (med >= 50e6) & (pc >= 5) & present).reindex(scored).fillna(False)
    dev_ok = int(ok[[s for s in scored if s <= "2026-05-21"]].sum())
    ho_ok = int(ok[[s for s in scored if s >= "2026-06-01"]].sum())
    res.append((sym, int(present.sum()), present[present].index.min(), dev_ok, ho_ok, float(dv[sym].median() / 1e6)))
res = pd.DataFrame(res, columns=["symbol", "days_in_packs", "first_seen", "dev_sessions_pass_rule", "holdout_sessions_pass_rule", "median_dv_m"])
print("\nCrypto-linked or crypto-adjacent tickers NOT on the list (my own hindsight list; liquidity rule only, beta not checked):")
print(res.sort_values("dev_sessions_pass_rule", ascending=False).to_string(index=False))
OUT["omitted"] = res.to_dict("records")
json.dump(OUT, open("out_s4.json", "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
