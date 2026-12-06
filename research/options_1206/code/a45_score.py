"""A4 (0DTE decay, IV by time of day, premium buy vs sell S1-S3) and A5 (which 09:50 readings carry information; does
context pick the structure) on SPY / QQQ. Costs for S1-S3: full spread per leg = max($0.02, 1.5% of mid) capped at $0.10 (the 12-02 midday
0DTE snapshot shows $0.01-0.015 near the money), x1.0 and x1.5 (decides), + $0.05/contract/side. Educational only - not financial advice.
usage: python -I a45_score.py <a4 dir> <live.parquet> <compass dir> <out dir>"""
import sys, json, glob, math
from pathlib import Path
import numpy as np, pandas as pd
A = Path(sys.argv[1]); live = pd.read_parquet(sys.argv[2]); CD = Path(sys.argv[3]); OUT = Path(sys.argv[4])
CK = [5, 20, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330, 360, 385]
CKL = ["09:35", "09:50", "10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "13:00", "13:30", "14:00", "14:30", "15:00", "15:30", "15:55"]
FEE = 0.0005
res = {}
# ------------------------------------------------------------------ daily frame from 1-minute bars
U = pd.read_parquet(A / "spyqqq_1m.parquet")
U = U.sort_values(["sym", "date", "m"])
g = U.groupby(["sym", "date"])
Dd = pd.DataFrame({"o": g.o.first(), "h": g.h.max(), "l": g.l.min(), "c": g.c.last()}).reset_index()
def at(m):
    return U[U.m == m].set_index(["sym", "date"]).c
Dd = Dd.set_index(["sym", "date"])
Dd["c949"] = U[U.m == 19].set_index(["sym", "date"]).c
Dd["c1555"] = U[U.m == 385].set_index(["sym", "date"]).c
post = U[(U.m >= 20) & (U.m <= 385)].groupby(["sym", "date"])
Dd["hi_p"] = post.h.max(); Dd["lo_p"] = post.l.min()
pre = U[U.m < 20].groupby(["sym", "date"])
Dd["or_w"] = pre.h.max() - pre.l.min()
Dd = Dd.reset_index().sort_values(["sym", "date"])
Dd["pc"] = Dd.groupby("sym").c.shift(1); Dd["pdate"] = Dd.groupby("sym").date.shift(1)
Dd = Dd[~((Dd.pdate < "2024-11-01") & (Dd.date > "2025-02-28"))]
tr = np.maximum(Dd.h - Dd.l, np.maximum((Dd.h - Dd.pc).abs(), (Dd.l - Dd.pc).abs()))
Dd["atr"] = tr.groupby(Dd.sym).transform(lambda s: s.rolling(14, min_periods=10).mean().shift(1))
Dd["atrp"] = Dd.atr / Dd.pc * 100
Dd = Dd[(Dd.date >= "2021-01-01") & Dd.pc.notna() & Dd.atr.notna() & Dd.c949.notna() & Dd.c1555.notna()]
Dd["gap"] = (Dd.o / Dd.pc - 1) * 100; Dd["drift"] = (Dd.c949 / Dd.o - 1) * 100
Dd["ret"] = (Dd.c1555 / Dd.c949 - 1) * 100; Dd["absret_atr"] = Dd.ret.abs() / Dd.atrp
Dd["range_atr"] = (Dd.hi_p - Dd.lo_p) / Dd.c949 * 100 / Dd.atrp
Dd["orw_atr"] = Dd.or_w / Dd.atr; Dd["gap_atr"] = Dd.gap.abs() / Dd.atrp
gt = np.where(Dd.gap >= 0.30, "gap-up", np.where(Dd.gap <= -0.30, "gap-down", "flat-open"))
dr = np.where(Dd.drift >= 0.20, "up", np.where(Dd.drift <= -0.20, "down", "flat"))
Dd["daytype"] = [f"{a} / 0950 {b}" for a, b in zip(gt, dr)]
Dd["flat950"] = np.where(Dd.drift.abs() < 0.10, "flat vs open (<0.10%)", "moved")
Dd["win"] = np.where(Dd.date <= "2022-12-31", "T3", np.where(Dd.date <= "2024-10-31", "T2", "R"))
# fixed tercile cut points from T3 (no look-ahead into later windows)
for col in ("orw_atr", "gap_atr"):
    q = Dd[(Dd.win == "T3") & (Dd.sym == "SPY")][col].quantile([1 / 3, 2 / 3]).to_numpy()
    Dd[col + "_t"] = np.where(Dd[col] <= q[0], "low", np.where(Dd[col] <= q[1], "mid", "high"))
    res[f"cuts_{col}"] = [round(float(v), 3) for v in q]
# ------------------------------------------------------------------ A4 option-era session rows
rows = []
for f in glob.glob(str(A / "days" / "*.json")):
    j = json.load(open(f)); rows.append(j)
O = pd.DataFrame(rows)
res["a4_sessions"] = {n: int(((O.n == n) & O.strad0.notna()).sum()) for n in ("SPY", "QQQ")} if "strad0" in O else {}
def legret(legs, stress):
    if not isinstance(legs, list): return np.nan
    if any((l["ep"] is None) or (l["ep"] != l["ep"]) for l in legs): return np.nan
    hs = lambda p: min(max(0.02, 0.015 * p), 0.10) * stress / 2   # fix 2 (disclosed): capped at $0.10, the measured 12-02 0DTE SPY/QQQ spreads run $0.01-0.07
    fee = FEE if stress > 0 else 0.0
    # no-arbitrage clamp (fix 1, disclosed): legs print at different seconds of the exit window, so each call / put
    # vertical (short + long wing) is valued inside [0, wing width] before costs.
    def side_val(px):
        v = 0.0
        for c in (True, False):
            L_ = [l for l in legs if l["call"] == c]
            raw = sum(l["sgn"] * l[px] for l in L_)
            if len(L_) == 2:
                w = abs(L_[0]["K"] - L_[1]["K"])
                raw = -min(max(-raw, 0.0), w) if sum(l["sgn"] for l in L_) == 0 and any(l["sgn"] < 0 for l in L_) else raw
            v += raw
        return v
    adj_e = side_val("ep") - sum(l["sgn"] * l["ep"] for l in legs)
    adj_x = side_val("xp") - sum(l["sgn"] * l["xp"] for l in legs)
    entry = sum(l["sgn"] * (l["ep"] + l["sgn"] * hs(l["ep"])) for l in legs) + fee * len(legs) + adj_e   # >0 debit, <0 credit
    exitv = sum(l["sgn"] * (l["xp"] - l["sgn"] * hs(l["xp"])) for l in legs) - fee * len(legs) + adj_x
    pnl = exitv - entry
    if entry > 0:
        return pnl / entry
    calls = sorted([l["K"] for l in legs if l["call"]]); puts = sorted([l["K"] for l in legs if not l["call"]])
    width = max(calls[-1] - calls[0], puts[-1] - puts[0])
    risk = width + entry   # entry negative = credit
    return pnl / risk if risk > 0 else np.nan
for sname in ("S1", "S2", "S3"):
    for s in (0.0, 0.5, 1.0, 1.5):
        O[f"{sname}_{s}"] = [legret((st or {}).get(sname) if isinstance(st, dict) else None, s) for st in O.get("structs", pd.Series([None] * len(O)))]
    O[f"{sname}_fb"] = [max(l["fb"] for l in st[sname]) if isinstance(st, dict) and sname in st else np.nan for st in O.get("structs", pd.Series([None] * len(O)))]
O["split"] = np.where(O.d <= "2024-10-31", np.where(O.d < "2024-10-01", "T2opt", "FIT"), np.where(O.d <= "2025-09-30", "FIT", "CHECK"))
# decay curve
dec = {}
for n in ("SPY", "QQQ"):
    x = O[(O.n == n) & O.strad0.notna()]
    M = np.array([v for v in x.strad0 if isinstance(v, list)], float)
    base = M[:, 1:2]
    rel = M / base
    dec[n] = {"times": CKL, "median_pct_of_0950": [round(float(np.nanmedian(rel[:, i])) * 100, 1) for i in range(len(CK))],
              "p25": [round(float(np.nanpercentile(rel[:, i], 25)) * 100, 1) for i in range(len(CK))],
              "p75": [round(float(np.nanpercentile(rel[:, i], 75)) * 100, 1) for i in range(len(CK))],
              "median_0950_straddle_pct_of_price": round(float(np.nanmedian(M[:, 1] / x.s950.to_numpy())) * 100, 3), "n": int(len(M))}
    S_k = np.array([v for v in x.S], float); K_ = x.K0.to_numpy(float)[:, None]
    ext = M - np.abs(S_k - K_)
    rele = ext / ext[:, 1:2]
    dec[n]["extrinsic_median_pct_of_0950"] = [round(float(np.nanmedian(rele[:, i])) * 100, 1) for i in range(len(CK))]
    dec[n]["extrinsic_mean_pct_of_0950"] = [round(float(np.nanmean(np.clip(rele[:, i], -1, 3))) * 100, 1) for i in range(len(CK))]
    W = x[x.W.notna()]
    MW = np.array([w["strad"] for w in W.W], float); relw = MW / MW[:, 1:2]
    dec[n]["W_median_pct_of_0950"] = [round(float(np.nanmedian(relw[:, i])) * 100, 1) for i in range(len(CK))]
    dec[n]["W_median_dte"] = float(np.median([w["dte"] for w in W.W]))
    IVW = np.array([w["iv"] for w in W.W], float)
    dec[n]["W_iv_median"] = [round(float(np.nanmedian(IVW[:, i])) * 100, 1) for i in range(len(CK))]
    dec[n]["W_iv_change_vs_0935_median_pct"] = [round(float(np.nanmedian(IVW[:, i] / IVW[:, 0] - 1)) * 100, 1) for i in range(len(CK))]
    IV0 = np.array([v for v in x.iv0], float)
    dec[n]["0D_iv_median"] = [round(float(np.nanmedian(IV0[:, i])) * 100, 1) for i in range(len(CK))]
    # realised: SPY move 09:50->15:55 vs the 09:50 straddle (implied move)
    S_ = np.array([v for v in x.S], float)
    real = np.abs(S_[:, -1] - S_[:, 1])
    dec[n]["realised_over_implied_median"] = round(float(np.nanmedian(real / M[:, 1])), 3)
    dec[n]["share_days_move_exceeds_straddle"] = round(float(np.nanmean(real > M[:, 1])) * 100, 1)
res["a4_decay"] = dec
# S1-S3 results
def ct(x, cl=None):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    if len(x) < 5: return np.nan
    return x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))
def st_(x, d):
    ok = x.notna(); x = x[ok]; d = d[ok]
    if len(x) < 5: return None
    b = x.idxmax(); tot = x.sum()
    return dict(n=int(len(x)), avg=round(x.mean() * 100, 1), median=round(x.median() * 100, 1), win=round((x > 0).mean() * 100, 0),
                avg_win=round(x[x > 0].mean() * 100, 1), avg_loss=round(x[x <= 0].mean() * 100, 1), worst_day=round(x.min() * 100, 1),
                wobd=round(x.drop(b).mean() * 100, 1), best_day_share=round(x.max() / tot * 100, 0) if tot > 0 else None, day_t=round(ct(x), 2))
s13 = []
for n in ("SPY", "QQQ"):
    for sname, lab in (("S1", "long 0DTE straddle"), ("S2", "short 0DTE iron butterfly"), ("S3", "short 0DTE iron condor")):
        x = O[O.n == n]
        r = dict(under=n, structure=f"{sname} {lab}"); a = st_(x[f"{sname}_1.5"], x.d)
        if a is None: continue
        r.update(a); r["avg_x1.0"] = round(x[f"{sname}_1.0"].mean() * 100, 1); r["avg_gross_no_costs"] = round(x[f"{sname}_0.0"].mean() * 100, 1); r["avg_x0.5_tight"] = round(x[f"{sname}_0.5"].mean() * 100, 1); r["wobd_x0.5"] = round(x[f"{sname}_0.5"].drop(x[f"{sname}_0.5"].idxmax()).mean() * 100, 1) if x[f"{sname}_0.5"].notna().any() else None; r["t_x0.5"] = round(ct(x[f"{sname}_0.5"]), 2); r.update({f"x0.5_{sp}": round(x[x.split == sp][f"{sname}_0.5"].mean() * 100, 1) for sp in ("T2opt", "FIT", "CHECK")}); r["fallback_pct"] = round(x[f"{sname}_fb"].mean() * 100, 0)
        for sp in ("T2opt", "FIT", "CHECK"):
            y = x[x.split == sp][f"{sname}_1.5"]; r[f"avg_{sp}"] = round(y.mean() * 100, 1); r[f"n_{sp}"] = int(y.notna().sum())
        r["verdict"] = "WORKS" if (a["avg"] > 0 and a["wobd"] > 0 and (a["best_day_share"] or 100) < 50 and a["day_t"] >= 2 and all(r[f"avg_{s}"] > 0 for s in ("T2opt", "FIT", "CHECK"))) else "FAIL"
        s13.append(r)
res["a4_structures"] = s13
# ------------------------------------------------------------------ A5 readings
def tdiff(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 5 or len(b) < 5: return np.nan
    return (a.mean() - b.mean()) / math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
cells = []
OUTC = {"ret": "signed return 09:50-15:55 (%)", "absret_atr": "|return| / ATR", "range_atr": "range after 09:50 / ATR"}
for n in ("SPY", "QQQ"):
    x = Dd[Dd.sym == n]
    for fam, col in (("a day type", "daytype"), ("b flat vs open", "flat950"), ("d opening range / ATR", "orw_atr_t"), ("e |gap| / ATR", "gap_atr_t")):
        for cat in sorted(x[col].unique()):
            for oc in OUTC:
                r = dict(under=n, reading=fam, category=cat, outcome=OUTC[oc])
                signs, ns = [], 0
                for w in ("T3", "T2", "R"):
                    y = x[x.win == w]; i = y[col] == cat
                    eff = y.loc[i, oc].mean() - y.loc[~i, oc].mean()
                    r[f"eff_{w}"] = round(eff, 3); r[f"n_{w}"] = int(i.sum()); signs.append(np.sign(eff))
                i = x[col] == cat
                r["eff_pooled"] = round(x.loc[i, oc].mean() - x.loc[~i, oc].mean(), 3); r["mean_in"] = round(x.loc[i, oc].mean(), 3)
                r["t_pooled"] = round(tdiff(x.loc[i, oc], x.loc[~i, oc]), 2)
                r["info"] = bool(len(set(signs)) == 1 and abs(r["t_pooled"]) >= 2.0)
                cells.append(r)
    # (c) continuation of the 09:50 drift
    for w in ("T3", "T2", "R", "all"):
        y = x if w == "all" else x[x.win == w]
        y = y[y.drift.abs() >= 0.20]
        cont = (np.sign(y.ret) == np.sign(y.drift)).mean()
        cells.append(dict(under=n, reading="c 09:50 drift continuation", category=w, outcome="share of days the rest of the day goes the drift's way",
                          mean_in=round(cont * 100, 1), n_T3=int(len(y)), info=None))
C = pd.DataFrame(cells); C.to_csv(OUT / "a5_cells.csv", index=False)
res["a5_info_cells"] = C[C["info"] == True][["under", "reading", "category", "outcome", "eff_T3", "eff_T2", "eff_R", "eff_pooled", "mean_in", "t_pooled"]].to_dict("records")
res["a5_n_cells_scored"] = int(C["info"].notna().sum())
res["a5_continuation"] = C[C.reading.str.startswith("c ")][["under", "category", "mean_in", "n_T3"]].to_dict("records")
# day-type table (pooled, both windows), the owner-facing table
dt_tab = []
for n in ("SPY", "QQQ"):
    x = Dd[Dd.sym == n]
    for cat, y in x.groupby("daytype"):
        dt_tab.append(dict(under=n, daytype=cat, days=int(len(y)), pct_days=round(len(y) / len(x) * 100, 1), avg_ret=round(y.ret.mean(), 3),
                           up_share=round((y.ret > 0).mean() * 100, 1), absret_atr=round(y.absret_atr.mean(), 3), range_atr=round(y.range_atr.mean(), 3)))
res["a5_daytype_table"] = dt_tab
# structure choice: S2/S3 minus S1 by reading category and split (option era)
O2 = O.merge(Dd[["sym", "date", "flat950", "orw_atr_t", "gap_atr_t", "daytype"]], left_on=["n", "d"], right_on=["sym", "date"], how="left")
sc = []
for n in ("SPY", "QQQ"):
    x = O2[O2.n == n]
    for fam, col in (("b flat vs open", "flat950"), ("d opening range / ATR", "orw_atr_t"), ("e |gap| / ATR", "gap_atr_t")):
        for cat in sorted(x[col].dropna().unique()):
            for sname in ("S1", "S2", "S3"):
                r = dict(under=n, reading=fam, category=cat, structure=sname)
                signs = []
                for sp in ("T2opt", "FIT", "CHECK"):
                    y = x[x.split == sp]; i = y[col] == cat
                    eff = y.loc[i, f"{sname}_1.5"].mean() - y.loc[~i, f"{sname}_1.5"].mean()
                    r[f"avg_in_{sp}"] = round(y.loc[i, f"{sname}_1.5"].mean() * 100, 1); r[f"eff_{sp}"] = round(eff * 100, 1); r[f"n_{sp}"] = int(i.sum()); signs.append(np.sign(eff))
                i = x[col] == cat
                r["avg_in"] = round(x.loc[i, f"{sname}_1.5"].mean() * 100, 1); r["avg_out"] = round(x.loc[~i, f"{sname}_1.5"].mean() * 100, 1)
                r["t"] = round(tdiff(x.loc[i, f"{sname}_1.5"].dropna(), x.loc[~i, f"{sname}_1.5"].dropna()), 2)
                r["consistent"] = bool(len(set(signs)) == 1)
                sc.append(r)
SC = pd.DataFrame(sc); SC.to_csv(OUT / "a5_structure_choice.csv", index=False)
res["a5_structure_choice_consistent"] = SC[SC.consistent].to_dict("records")
# live tie-in: live LR8 R by SPY day type of the session; compass at 10:00 vs SPY 10:00 -> 15:55
L1 = live.drop_duplicates("k")
spy = Dd[Dd.sym == "SPY"].set_index("date")
L1 = L1[L1.date.isin(spy.index)]
L1["daytype"] = L1.date.map(spy.daytype)
lt = L1.groupby("daytype").agg(trades=("r_lr8", "size"), sessions=("date", "nunique"), avg_R=("r_lr8", "mean")).round(3).reset_index()
res["live_by_daytype"] = lt.to_dict("records")
L1["flat950"] = L1.date.map(spy.flat950)
res["live_by_flat950"] = L1.groupby("flat950").agg(trades=("r_lr8", "size"), sessions=("date", "nunique"), avg_R=("r_lr8", "mean")).round(3).reset_index().to_dict("records")
L1["side_s"] = np.where(L1.side > 0, "long", "short")
res["live_by_daytype_side"] = L1.groupby(["daytype", "side_s"]).agg(trades=("r_lr8", "size"), avg_R=("r_lr8", "mean")).round(3).reset_index().to_dict("records")
cp = []
for f in sorted(CD.glob("*.csv")):
    c = pd.read_csv(f); c = c[c["T"] == "10:00"]
    if not len(c): continue
    d = f.stem
    if d not in spy.index: continue
    y = U[(U.sym == "SPY") & (U.date == d)].set_index("m").c
    if 29 not in y.index or 385 not in y.index: continue
    r = (y[385] / y[29] - 1) * 100
    cp.append(dict(date=d, w60=c.w60.iloc[0], gate=c.gate1_state.iloc[0] if "gate1_state" in c else None, spy_ret_1000_1555=round(r, 3), daytype=spy.loc[d, "daytype"]))
CP = pd.DataFrame(cp)
res["compass_live"] = CP.to_dict("records")
if len(CP):
    res["compass_live_summary"] = CP.groupby("w60").spy_ret_1000_1555.agg(["size", "mean", lambda s: (s > 0).mean() * 100]).round(3).reset_index().rename(columns={"<lambda_0>": "up_share"}).to_dict("records")
json.dump(res, open(OUT / "a45_results.json", "w"), indent=1, default=str)
O.drop(columns=[c for c in ("structs",) if c in O]).to_parquet(OUT / "a4_sessions.parquet")
print(json.dumps({k: res[k] for k in ("a4_sessions", "a4_structures")}, indent=1, default=str))
for n in dec: print(n, dec[n]["extrinsic_median_pct_of_0950"], dec[n]["median_pct_of_0950"], dec[n]["W_iv_change_vs_0935_median_pct"], dec[n]["realised_over_implied_median"], dec[n]["share_days_move_exceeds_straddle"])
print("info cells", len(res["a5_info_cells"]), "of", res["a5_n_cells_scored"])
for c in res["a5_info_cells"]: print(c)
print(res["a5_continuation"])
print(pd.DataFrame(dt_tab).to_string())
print(SC[SC.consistent].to_string())
print(lt.to_string()); print(res["live_by_flat950"]); print(res.get("compass_live_summary"))
