# Educational only - not financial advice
"""B25 April-2025 audit, task A4 (studies, batch 2).

Re-scores, from each item's COMMITTED per-day / per-trade file, with the item's own measure and cost basis:
SEAT-LD, SEAT-L3-FROMOPEN, GUILD-LATEDIP, GUILD-HKS950-1530, BDI-LATCH-CLOSE, BDI-ST7-DAYS, BDI-IDXDIP1015,
BDI-1015-PCDIP, MOVEHUNT1209-LEADS.

For every rule: reproduce the published number first, then the same measure without the primary window
(7 sessions 2025-04-03..04-11), without S1 (04-07..04-11) and without S2 (all April 2025); fixed PREREG labels.
No new window, threshold or filter. Numbers from different engines are never added.
The locked block 2024-11-01..2025-02-28 is not read (an assert checks no row of any file is inside it; the files
were written without it).  No market-data, Alpaca or MarcoFlow call.

Output: results/studies_a4.csv (one row per item / rule / sample; `primary`=1 marks the row the label is taken from)
        results/studies_a4_desc.csv (description only: share of with-window-positive configs per file that stay positive)
Run: python research/explorer/2027-01-01-B-april-audit/code/a4_studies.py
"""
import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
R = ROOT / "research"
OUT = Path(__file__).resolve().parents[1] / "results"
WIN = ["2025-04-03", "2025-04-04", "2025-04-07", "2025-04-08", "2025-04-09", "2025-04-10", "2025-04-11"]
S1 = WIN[2:]
rows, desc = [], []


def in_s2(d):
    return d.str.startswith("2025-04")


def guard(dates):
    d = pd.Series(dates).astype(str).str[:10]
    assert not ((d >= "2024-11-01") & (d <= "2025-02-28")).any(), "locked-block row found"
    return d


def day_table(df, date="date", val="r"):
    """per-trade table -> per-day (n, sum)."""
    d = df.assign(_d=guard(df[date]).values)
    g = d.groupby("_d")[val].agg(["size", "sum"])
    g.columns = ["n", "sum"]
    return g


def tstat(x):
    x = np.asarray(x, float)
    if len(x) < 3 or x.std(ddof=1) == 0:  # no t on fewer than 3 sessions
        return np.nan
    return x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))


def stats(g):
    """g: per-day table indexed by date with n, sum. Returns the PREREG measures."""
    if len(g) == 0 or g.n.sum() == 0:
        return dict(n=0, days=0, avg=np.nan, eqday=np.nan, total=0.0, wo_best=np.nan, wo_top2=np.nan,
                    best_share=np.nan, best_day="", day_t=np.nan)
    tot, n = g["sum"].sum(), g.n.sum()
    o = g.sort_values("sum", ascending=False)
    b1, b2 = o.iloc[1:], o.iloc[2:]
    return dict(n=int(n), days=len(g), avg=tot / n, eqday=(g["sum"] / g.n).mean(), total=tot,
                wo_best=b1["sum"].sum() / b1.n.sum() if len(b1) else np.nan,
                wo_top2=b2["sum"].sum() / b2.n.sum() if len(b2) else np.nan,
                best_share=o["sum"].iloc[0] / tot if tot > 0 else np.nan, best_day=o.index[0],
                day_t=tstat(g["sum"] / g.n))


def label(w, x, n_in):
    if n_in == 0:
        return "NOT AFFECTED"
    if not (w > 0):
        return "NEVER POSITIVE"
    if not (x > 0):
        return "FLIPS"
    return "KEEPS" if x >= 0.5 * w else "SHRINKS"


def score(item, rule, engine, unit, cost, sample, g, group, primary=1, repro=None, note="", day_unit=False):
    """repro: list of (what, published, computed, tolerance). day_unit: the record has one value per day (no trade count)."""
    idx = pd.Series(g.index, index=g.index)
    gx, g1, g2, gin = g[~idx.isin(WIN)], g[~idx.isin(S1)], g[~in_s2(idx)], g[idx.isin(WIN)]
    a, x, s1, s2 = stats(g), stats(gx), stats(g1), stats(g2)
    ok, rtxt = "", ""
    if repro is not None:
        bad = [(w, p, c) for w, p, c, tol in repro if not (abs(p - c) <= tol)]
        ok = "no" if bad else "yes"
        rtxt = "; ".join(f"{w}: pub {p:g} / file {c:.4g}" for w, p, c, tol in repro)
    lab = label(a["avg"], x["avg"], int(gin.n.sum()))
    if ok == "no":
        lab = "NOT REPRODUCED"
    rows.append(dict(
        id=item, rule=rule, engine=engine, unit=unit, cost_basis=cost, sample=sample, primary=primary,
        n_trades="" if day_unit else a["n"], n_days=a["days"], avg_with=a["avg"], avg_wo_window=x["avg"],
        avg_wo_S1=s1["avg"], avg_wo_S2=s2["avg"], eqday_with=a["eqday"], eqday_wo_window=x["eqday"],
        total_with=a["total"], total_wo_window=x["total"],
        wo_best_day=a["wo_best"], wo_top2=a["wo_top2"], best_day_share=a["best_share"], best_day=a["best_day"],
        wo_window_wo_best_day=x["wo_best"], wo_window_wo_top2=x["wo_top2"], wo_window_best_day_share=x["best_share"],
        wo_window_best_day=x["best_day"],
        day_t_with=a["day_t"], day_t_wo_window=x["day_t"], day_t_wo_S1=s1["day_t"], day_t_wo_S2=s2["day_t"],
        n_trades_wo_window="" if day_unit else x["n"], n_days_wo_window=x["days"],
        trades_in_window="" if day_unit else int(gin.n.sum()), days_in_window=len(gin), total_in_window=gin["sum"].sum(),
        kept_pct=(100 * x["avg"] / a["avg"]) if a["avg"] > 0 else np.nan,
        label=lab, reproduced=ok, repro_detail=rtxt, verdict_group=group, note=note))
    return a, x


def not_checked(item, rule, engine, why, group, label_="NOT CHECKED"):
    rows.append(dict(id=item, rule=rule, engine=engine, sample="", primary=1, label=label_, reproduced="",
                     verdict_group=group, note=why))


def describe(item, file, sample, tabs, engine):
    """tabs: {cfg: per-day table}. Description only."""
    pos = keep = stay = n = 0
    for c, g in tabs.items():
        n += 1
        idx = pd.Series(g.index, index=g.index)
        a, x = stats(g)["avg"], stats(g[~idx.isin(WIN)])["avg"]
        if a > 0:
            pos += 1
            stay += x > 0
            keep += (x > 0) and (x >= 0.5 * a)
    desc.append(dict(id=item, file=file, engine=engine, sample=sample, configs=n, positive_with_window=pos,
                     still_positive_wo_window=stay, keeps=keep,
                     share_still_positive=round(stay / pos, 3) if pos else np.nan, kind="description"))


# ------------------------------------------------------------------ SEAT-LD (2-year backtest, production cost)
E_LD = "2-year backtest (lab frames; Part A exits from a 1-minute simulator)"
ld = pd.read_csv(R / "bdi/longs1020/trades_A.csv.gz")
resA = pd.read_csv(R / "bdi/longs1020/results_A.csv").set_index("cfg")
LDS = {"LD2 (TQQQ)": "A-QQQ-abs015-brd-t05s1", "LD6 (SPXL)": "A-SPY-rel020-brd-holdtr", "LD8 (SPXL)": "A-SPY-abs030-brd-holdtr"}
for nm, cfg in LDS.items():
    t = ld[ld.cfg == cfg]
    p = resA.loc[cfg]
    rep = [("train n", p.train_n, (t.split == "train").sum(), 0), ("train avg", p.train_exp, t[t.split == "train"].r.mean(), 6e-4),
           ("valid n", p.valid_n, (t.split == "valid").sum(), 0), ("valid avg", p.valid_exp, t[t.split == "valid"].r.mean(), 6e-4),
           ("all avg", p.all_exp, t.r.mean(), 6e-4)]
    score("SEAT-LD", f"{nm} = {cfg}", E_LD, "R per trade", "production cost", "TRAIN (to 2025-12)",
          day_table(t[t.split == "train"]), "b", 1, rep, "headline is train/valid; the window sits in TRAIN")
    score("SEAT-LD", f"{nm} = {cfg}", E_LD, "R per trade", "production cost", "ALL (train+valid)", day_table(t), "b", 0, rep)
for nm in ["LD1 ns1-breadthup", "LD3 st2-idxturn", "LD4 st4-breadthup", "LD5 st2-breadthup", "LD7 ns1-idxturn"]:
    not_checked("SEAT-LD", nm, E_LD, "Part B stock LD: only results_B.csv / nearmiss.json aggregates committed "
                "(b_trades.parquet was scratch); rebuild not done", "b")
describe("SEAT-LD", "bdi/longs1020/trades_A.csv.gz", "ALL", {c: day_table(t) for c, t in ld.groupby("cfg")}, E_LD)
describe("SEAT-LD", "bdi/longs1020/trades_A.csv.gz", "TRAIN", {c: day_table(t) for c, t in ld[ld.split == "train"].groupby("cfg")}, E_LD)

# ------------------------------------------------------------------ SEAT-L3-FROMOPEN (2-year backtest, production cost)
E_L3 = "2-year backtest (lab frames, refire as run live)"
vd = pd.read_csv(R / "bdi/l3_1022/variants_days.csv")
vv = pd.read_csv(R / "bdi/l3_1022/variants.csv").set_index("id")
guard(vd.date)


def l3tab(x):
    return x.set_index("date")[["size", "sum"]].rename(columns={"size": "n"})


for vid, why in [("P0", "seated parent as run"), ("X2", "only variant positive in both periods (write-up)"),
                 ("X1", "positive on the whole record only (+0.0002)")]:
    x = vd[vd.id == vid]
    p = vv.loc[vid]
    rep = [("all n", p.all_n, x["size"].sum(), 0), ("all avg", p.all_avg_r, x["sum"].sum() / x["size"].sum(), 6e-5),
           ("all total R", p.all_total_r, x["sum"].sum(), 0.01),
           ("train avg", p.train_avg_r, x[x.split == "train"]["sum"].sum() / x[x.split == "train"]["size"].sum(), 6e-5),
           ("valid avg", p.valid_avg_r, x[x.split == "valid"]["sum"].sum() / x[x.split == "valid"]["size"].sum(), 6e-5)]
    score("SEAT-L3-FROMOPEN", f"{vid}: {p.variant} [{why}]", E_L3, "R per trade", "production cost", "ALL (2024-10..2026-10-07)",
          l3tab(x), "negative verdict (0 of 22 pass)", 1, rep)
    score("SEAT-L3-FROMOPEN", f"{vid}: {p.variant}", E_L3, "R per trade", "production cost", "TRAIN (to 2025-12)",
          l3tab(x[x.split == "train"]), "negative verdict (0 of 22 pass)", 0, rep)
describe("SEAT-L3-FROMOPEN", "bdi/l3_1022/variants_days.csv", "ALL", {c: l3tab(x) for c, x in vd.groupby("id")}, E_L3)
lb = pd.read_csv(R / "l3leash/l3_base_days.csv")
guard(lb.date)
sp = lb.groupby("split").R.sum()
g = lb.set_index("date").assign(n=1)[["n", "R"]].rename(columns={"R": "sum"})
score("SEAT-L3-FROMOPEN", "l3leash base (lab version with live caps and the -2R latch)",
      "2-year backtest (lab lists, live caps + latch; l3leash)", "R per day (day total; trade counts not in file)",
      "production cost", "ALL (TRAIN+VALID+FWD)", g, "negative verdict (0 of 12 leashes pass)", 1,
      [("TRAIN total R", -355, sp["TRAIN"], 0.5), ("VALID total R", -167, sp["VALID"], 0.5), ("FWD total R", -39, sp["FWD"], 0.5)],
      "different engine from variants_days.csv; not added to it", day_unit=True)

# ------------------------------------------------------------------ GUILD-LATEDIP (2-year backtest, production cost)
E_GL = "2-year backtest (guild lab engine)"
lt = pd.read_csv(R / "guild/1114/latedip/latedip_trades.csv")
tr = lt[lt.per == "TRAIN"]
dt_tr = day_table(tr)
rep = [("TRAIN n", 282, len(tr), 0), ("TRAIN avg", 0.257, tr.r.mean(), 6e-4), ("TRAIN days", 57, len(dt_tr), 0),
       ("TRAIN day t (item's method: t of the daily SUM)", 2.513, tstat(dt_tr["sum"]), 6e-3),
       ("VALID avg", 0.057, lt[lt.per == "VALID"].r.mean(), 6e-4), ("FWD avg", 0.142, lt[lt.per == "FWD"].r.mean(), 6e-4)]
score("GUILD-LATEDIP", "NM-ETF-late-dip-di-long, net R", E_GL, "R per trade", "production cost", "TRAIN", dt_tr, "a", 1, rep,
      "headline is by period; the window sits in TRAIN. Item's own day t (t of the daily SUM): with "
      f"{tstat(dt_tr['sum']):.2f}, w/o window {tstat(dt_tr[~pd.Series(dt_tr.index, index=dt_tr.index).isin(WIN)]['sum']):.2f}")
score("GUILD-LATEDIP", "NM-ETF-late-dip-di-long, net R", E_GL, "R per trade", "production cost", "ALL (TRAIN+VALID+FWD)",
      day_table(lt), "a", 0, rep)
for col, pub in (("exA", 0.149), ("exB", 0.044)):
    score("GUILD-LATEDIP", f"same, {col} = R minus same-minute high-vol ETF control ({'all' if col == 'exA' else 'also dipping'})",
          E_GL, "excess R per trade", "production cost (both legs)", "TRAIN", day_table(tr[np.isfinite(tr[col])], val=col), "a", 0,
          [(f"TRAIN {col}", pub, tr[col].mean(), 6e-4)], "the study's own question (index effect?); secondary measure")

# ------------------------------------------------------------------ GUILD-HKS950-1530 (event study, gross bps)
E_HK = "event study (30-minute bars, cross-sectional long-short)"
for L, pubs in (("L20", dict(TRAIN=(215, 0.58, 0.77), VALID=(219, 1.82, 2.18), ALL=(434, 1.21, 2.14))),
                ("L40", dict(TRAIN=(199, 1.29, 1.85), VALID=(219, -0.23, -0.28), ALL=(418, 0.50, 0.94)))):
    h = pd.read_csv(R / f"guild/1117/hks950/hks950_{L}_days.csv")
    guard(h.day)
    h["sp"] = np.where(h.day >= "2026-01-01", "VALID", "TRAIN")
    for smp, prim in (("VALID", 1), ("TRAIN", 0), ("ALL", 0)):
        x = h if smp == "ALL" else h[h.sp == smp]
        g = x.set_index("day").assign(n=1)[["n", "ls"]].rename(columns={"ls": "sum"})
        d, m, t = pubs[smp]
        score("GUILD-HKS950-1530", f"{L} main rule, L-S gross (11 slots 10:00-15:00)", E_HK, "bps per day, GROSS (net of the 6 bps/leg cost it is negative: "
              f"{'-10.18' if L == 'L20' else '-12.23'} VALID)", "gross (published measure); cost 6 bps RT per leg not in", smp, g,
              "b", prim, [(f"{smp} days", d, len(g), 0), (f"{smp} L-S bps", m, g["sum"].mean(), 6e-3), (f"{smp} t", t, tstat(g["sum"]), 6e-3)],
              "published headline sample = VALID (2026): the window is not in it" if smp == "VALID" else "secondary sample holding the window",
              day_unit=True)
not_checked("GUILD-HKS950-1530", "15:30-15:55 slot re-cut lead, VALID +9.91 bps gross (t 4.45)", E_HK,
            "headline sample VALID = 2026, window not in it; no per-day file for the re-cut (recut.py needs 1-minute SIP bars, "
            "not fetched). TRAIN +3.64 bps (t 1.83) holds the window and could not be re-scored: NOT CHECKED for TRAIN", "b",
            "NOT AFFECTED")

# ------------------------------------------------------------------ BDI-LATCH-CLOSE (2-year backtest, measure = rule minus actual, 'd')
E_LC = "2-year backtest (bt_lab1104 lab lists)"
lc = pd.read_csv(R / "bdi/1111/latch_close_lots.csv.gz", usecols=["setup", "date", "d", "r", "fam", "split"])
for smp, pub, prim in (("TRAIN", (54380, 234, 3241.0, 0.060, 6.33, 3113.0), 1), ("VALID", (53783, 190, 1684.1, 0.031, 3.89, 1557.0), 0),
                       ("ALL (TRAIN+VALID+LATE)", None, 0)):
    x = lc if pub is None else lc[lc.split == smp]
    g = day_table(x, val="d")
    gx = g[~pd.Series(g.index, index=g.index).isin(WIN)]
    rep = None
    if pub:
        rep = [("lots", pub[0], len(x), 0), ("days", pub[1], len(g), 0), ("delta R", pub[2], g["sum"].sum(), 0.06),
               ("delta/lot", pub[3], g["sum"].sum() / g.n.sum(), 6e-4), ("day-t of daily delta", pub[4], tstat(g["sum"]), 6e-3),
               ("delta w/o best day", pub[5], g["sum"].sum() - g["sum"].max(), 0.06)]
    note = (f"item's own day-t (t of the DAILY SUM of d): with {tstat(g['sum']):.2f}, w/o window {tstat(gx['sum']):.2f}; "
            f"delta total with {g['sum'].sum():+.1f}R, w/o window {gx['sum'].sum():+.1f}R; days better with "
            f"{100 * (g['sum'] > 0).mean():.0f}%, w/o {100 * (gx['sum'] > 0).mean():.0f}%")
    if smp == "VALID":
        note += "; VALID (2026) is where the PASS test (t 3.89 vs 2.89, families 7 of 9) was scored: window not in it"
    score("BDI-LATCH-CLOSE", "LATCH-CLOSE (swing1111-L13): d = with the rule minus as traded", E_LC,
          "delta R per affected lot (costs in both legs)", "production cost + exit-side 1c + 1bp", smp, g, "a", prim, rep, note)
# description: families on TRAIN with and without the window
ft = lc[lc.split == "TRAIN"]
fa = ft.groupby("fam").d.agg(["size", "sum"])
fb = ft[~ft.date.isin(WIN)].groupby("fam").d.agg(["size", "sum"])
fq = fa[fa["size"] >= 30]
desc.append(dict(id="BDI-LATCH-CLOSE", file="bdi/1111/latch_close_lots.csv.gz", engine=E_LC,
                 sample="TRAIN families with >= 30 affected lots (the item's own family cut, applied to TRAIN)",
                 configs=len(fq), positive_with_window=int((fq["sum"] > 0).sum()),
                 still_positive_wo_window=int((fb.loc[fq.index[fq["sum"] > 0], "sum"] > 0).sum()), keeps=np.nan,
                 share_still_positive=round(float((fb.loc[fq.index[fq["sum"] > 0], "sum"] > 0).mean()), 3), kind="description"))

# ------------------------------------------------------------------ BDI-ST7-DAYS (2-year backtest, production cost)
E_ST = "2-year backtest (history2y lab frames)"
sd = pd.read_csv(R / "bdi/st7_1022/days.csv")
guard(sd.date)
g = sd.set_index("date")[["n", "r"]].rename(columns={"r": "sum"})
tr_, va_ = sd[sd.split == "train"], sd[sd.split == "valid"]
rep = [("all n", 1035, sd.n.sum(), 0), ("all avg", 0.0236, sd.r.sum() / sd.n.sum(), 6e-5), ("all total R", 24.38, sd.r.sum(), 0.006),
       ("train n", 371, tr_.n.sum(), 0), ("train avg", -0.0616, tr_.r.sum() / tr_.n.sum(), 6e-5),
       ("valid n", 664, va_.n.sum(), 0), ("valid avg", 0.0712, va_.r.sum() / va_.n.sum(), 6e-5), ("days", 322, len(sd), 0)]
score("BDI-ST7-DAYS", "P0 parent ST7-rsi50dn-long-pm-t1s1-FD (as run)", E_ST, "R per trade", "production cost",
      "ALL (2024-10..2026-10-07)", g, "a", 1, rep, "the committed per-day record is the PARENT's; published t(2y) 0.50 is not the per-session-mean t")
score("BDI-ST7-DAYS", "P0 parent ST7-rsi50dn-long-pm-t1s1-FD (as run)", E_ST, "R per trade", "production cost",
      "TRAIN (to 2025-12)", g[g.index <= "2025-12-31"], "a", 0, rep, "train is negative with the window in")
not_checked("BDI-ST7-DAYS", "S1 = H1 'QQQ at/below VWAP only' (train +0.092 n 183 / valid +0.141 n 351, t 2.27)", E_ST,
            "the 'meets near-miss merit' variant has no per-day or per-trade file (variants.csv / robust.csv are aggregates); "
            "rebuild on history2y frames not done. robust.csv gives 2025Q2 +0.07 for it (description, published)", "a")

# ------------------------------------------------------------------ BDI-IDXDIP1015 (2-year backtest, one-off SIP 1-minute simulator)
E_ID = "2-year backtest (one-off SIP 1-minute simulator, scripts/grid.py + pick3x.py)"
pk = pd.read_csv(R / "bdi/idxdip1015/pick3x_trades.csv")
pr = pd.read_csv(R / "bdi/idxdip1015/pick3x_results.csv")
CH = [("IDX1 trail", "V1", "TRAIL", "tqqq"), ("IDX1 hold", "V1", "HOLD", "tqqq"), ("IDX2", "V2", "TRAIL", "today"),
      ("IDX3", "V3", "TRAIL", "today"), ("IDX5", "V5", "TRAIL", "today")]
for nm, v, ex, rule in CH:
    t = pk[(pk.variant == v) & (pk.trigger == "rec20") & (pk.exit == ex) & (pk.rule == rule) & (pk["sample"] == "DEV")]
    p = pr[(pr.variant == v) & (pr.trigger == "rec20") & (pr.exit == ex) & (pr.rule == rule)].iloc[0]
    rep = [("n", p.n, len(t), 0), ("mean R", p.mean_R, t.R.mean(), 6e-5), ("ex-best", p.mean_R_ex_best, (t.R.sum() - t.R.max()) / (len(t) - 1), 6e-5)]
    score("BDI-IDXDIP1015", f"{nm}: {v} rec20 {ex} 3x pick ({rule})", E_ID, "R per trade", "costs in (study's own)", "DEV (359 sessions)",
          day_table(t, val="R"), "b", 1, rep, "5-14 dip days; one trade per day")
key = ["variant", "trigger", "exit", "rule"]
describe("BDI-IDXDIP1015", "bdi/idxdip1015/pick3x_trades.csv", "DEV", {c: day_table(t, val="R") for c, t in pk[pk["sample"] == "DEV"].groupby(key)}, E_ID)
tg = pd.read_csv(R / "bdi/idxdip1015/trades.csv")
describe("BDI-IDXDIP1015", "bdi/idxdip1015/trades.csv (per-instrument grid, superseded)", "DEV",
         {c: day_table(t, val="R") for c, t in tg[tg["sample"] == "DEV"].groupby(["variant", "trigger", "exit", "symbol"])}, E_ID)

# ------------------------------------------------------------------ BDI-1015-PCDIP (2-year backtest, one-off simulator)
E_PC = "2-year backtest (one-off SIP 1-minute simulator, pcdip.py)"
pc = pd.read_csv(R / "bdi/bdi1015/pcdip_trades_dev.csv")
pcr = pd.read_csv(R / "bdi/bdi1015/pcdip_results.csv")
pkey = ["fam", "signal", "thr", "dip_by", "exit", "instr"]
PCS = [("gl", "QQQ", 0.5, "09:55", "TRAIL", "3x", "the 1 weak comparison pass (headline)"),
       ("pc", "SPY", 0.5, "09:45", "TRAIL", "3x", "owner's SPY version"), ("pc", "SPY", 0.5, "09:55", "TRAIL", "3x", "owner's SPY version"),
       ("pc", "SPY", 0.75, "09:45", "TRAIL", "3x", "owner's SPY version (same 34 trades as 09:55)"),
       ("pc", "SPY", 1.0, "09:45", "TRAIL", "3x", "queued for forward sessions"), ("pc", "SPY", 1.0, "09:45", "HOLD", "3x", "queued (HOLD)")]
for f, s, th, by, ex, ins, why in PCS:
    m = (pc.fam == f) & (pc.signal == s) & (pc.thr == th) & (pc.dip_by == by) & (pc.exit == ex) & (pc.instr == ins)
    t = pc[m]
    p = pcr[(pcr.fam == f) & (pcr.signal == s) & (pcr.thr == th) & (pcr.dip_by == by) & (pcr.exit == ex) & (pcr.instr == ins)].iloc[0]
    dtb = day_table(t, val="R")
    rep = [("n", p.n, len(t), 0), ("mean R", p.mean_R, t.R.mean(), 6e-5), ("ex-best", p.ex_best, stats(dtb)["wo_best"], 6e-5)]
    score("BDI-1015-PCDIP", f"{f.upper()} {s} {th}% by {by} {ex} {ins} [{why}]", E_PC, "R per trade", "costs in (study's own)",
          "DEV (359 sessions)", dtb, "b", 1, rep)
describe("BDI-1015-PCDIP", "bdi/bdi1015/pcdip_trades_dev.csv", "DEV", {c: day_table(t, val="R") for c, t in pc.groupby(pkey)}, E_PC)

# ------------------------------------------------------------------ MOVEHUNT1209-LEADS (2-year screen, harness cost = LR8 label with flat 2c stop extra)
E_MH = "2-year screen (E2 lab frames, 5-minute bars, lab brackets)"
C_MH = "harness cost (labelled LR8, flat 2c stop extra; the report's skeptic numbers are 0.002-0.017R lower)"
M = R / "movehunt_1209"


def mh_split(d):
    return np.where((d < "2024-11-01") | ((d >= "2025-03-01") & (d < "2025-09-01")), "FIT",
                    np.where(d <= "2026-10-31", "VALIDATE", "LIVE_OOS"))


def mh(rule, t, pubF, pubV, lead, note=""):
    t = t.assign(split=mh_split(guard(t.date)))
    f, v = t[t.split == "FIT"], t[t.split == "VALIDATE"]
    rep = [("FIT n", pubF[0], len(f), 0), ("FIT avg", pubF[1], f.r.mean(), 6e-4), ("VALIDATE n", pubV[0], len(v), 0),
           ("VALIDATE avg", pubV[1], v.r.mean(), 6e-4)]
    score("MOVEHUNT1209-LEADS", rule, E_MH, "R per trade", C_MH, "FIT (2024-10 + 2025-03..08)", day_table(f), "b", 1, rep,
          ("LEAD. " if lead else "finalist (REFUTED by the skeptic). ") + note)
    score("MOVEHUNT1209-LEADS", rule, E_MH, "R per trade", C_MH, "FIT+VALIDATE", day_table(pd.concat([f, v])), "b", 0, rep,
          "LEAD" if lead else "finalist")


not_checked("MOVEHUNT1209-LEADS", "LEAD 1: OD-D earnings gap-down opening-range-break short (t1s05): FIT 0.000, VALIDATE +0.092", E_MH,
            "open-drive has no per-trade file (configs.csv / summary.json / d2_*.txt are aggregates; the pack's precursors file is not "
            "committed). Published FIT average is 0.000 (not positive with the window in); the positive number is VALIDATE "
            "(2025-09..2026-10), which does not hold the window", "b")
sx = pd.read_csv(M / "sector-index/trades.csv.gz")
sxr = {r_["id"]: r_ for r_ in json.load(gzip.open(M / "sector-index/results.json.gz"))["rows"]}
for cid, lead in [("SX4-K1.0-V2.5-t1s1-short", True), ("SX1-E0.5-L0.5-t1s1-short", False), ("SX2-E0.5-G0.75-t1s1-short", False),
                  ("SX3-M0.5-B-t1s1-long", False), ("SX3-M0.5-A-t1s1-long", False), ("SX4-K1.0-V1.5-t1s1-short", False)]:
    if cid not in sxr:
        not_checked("MOVEHUNT1209-LEADS", cid, E_MH, "config id not in results.json.gz", "b")
        continue
    p = sxr[cid]
    mh(("LEAD 2: " if lead else "") + cid, sx[sx.cfg == cid], (p["FIT"]["n"], p["FIT"]["avg"]), (p["VALIDATE"]["n"], p["VALIDATE"]["avg"]), lead,
       "non-finalist small-n variant (FIT n 66), track forward only" if lead else "")
sx = sx.assign(split=mh_split(sx.date))
describe("MOVEHUNT1209-LEADS", "movehunt_1209/sector-index/trades.csv.gz", "FIT", {c: day_table(t) for c, t in sx[sx.split == "FIT"].groupby("cfg")}, E_MH)
eg = pd.read_csv(M / "earn-catalyst/grid1_trades.csv.gz")
egr = {r_["id"]: r_ for r_ in json.load(open(M / "earn-catalyst/grid1_res.json"))}
for k, cid in json.load(open(M / "earn-catalyst/picks.json")).items():
    p = egr[cid]
    mh(f"EARN {k} {cid}", eg[eg.cfg == cid], (p["FIT"]["n"], p["FIT"]["avg_r"]), (p["VALIDATE"]["n"], p["VALIDATE"]["avg_r"]), False)
describe("MOVEHUNT1209-LEADS", "movehunt_1209/earn-catalyst/grid1_trades.csv.gz", "FIT", {c: day_table(t) for c, t in eg[eg.split == "FIT"].groupby("cfg")}, E_MH)
se = pd.read_csv(M / "short-etb/trades.csv.gz")
seg = pd.read_csv(M / "short-etb/grid.csv").set_index("key")
for k, v in json.load(open(M / "short-etb/finalists.json")).items():
    if "key" not in v:
        continue
    cid = v["key"]
    p = seg.loc[cid]
    mh(f"{k} {cid}", se[se.key == cid], (p.FIT_n, p.FIT_avg), (p.VALIDATE_n, p.VALIDATE_avg), False)
describe("MOVEHUNT1209-LEADS", "movehunt_1209/short-etb/trades.csv.gz", "FIT", {c: day_table(t) for c, t in se[se.split == "FIT"].groupby("key")}, E_MH)
ldg = pd.read_csv(M / "late-day/grid.csv").set_index("cfg")
for fpath in sorted((M / "late-day").glob("trades_LD*.csv.gz")):
    cid = fpath.name[len("trades_"):-len(".csv.gz")]
    t = pd.read_csv(fpath)
    if cid in ldg.index:
        p = ldg.loc[cid]
        mh(f"LATE-DAY {cid}", t, (p.FIT_n, p.FIT_avg_r), (p.VALIDATE_n, p.VALIDATE_avg_r), False)
    else:
        not_checked("MOVEHUNT1209-LEADS", f"LATE-DAY {cid}", E_MH, "config id not in late-day/grid.csv", "b")

# ------------------------------------------------------------------ write
out = pd.DataFrame(rows)
num = out.select_dtypes("float").columns
out[num] = out[num].round(4)
out.to_csv(OUT / "studies_a4.csv", index=False)
pd.DataFrame(desc).to_csv(OUT / "studies_a4_desc.csv", index=False)
pd.set_option("display.width", 320, "display.max_columns", 40, "display.max_rows", 300, "display.max_colwidth", 46)
show = ["id", "rule", "sample", "primary", "n_trades", "n_days", "avg_with", "avg_wo_window", "avg_wo_S1", "avg_wo_S2", "wo_best_day",
        "wo_top2", "best_day_share", "best_day", "day_t_with", "day_t_wo_window", "trades_in_window", "total_in_window", "label", "reproduced"]
print(out[show].to_string())
print(pd.DataFrame(desc).to_string())
bad = out[out.reproduced == "no"]
print("\nNOT REPRODUCED:", len(bad))
for _, r_ in bad.iterrows():
    print(" ", r_.id, "|", r_.rule, "|", r_["sample"], "|", r_.repro_detail)
print("Educational only - not financial advice")
