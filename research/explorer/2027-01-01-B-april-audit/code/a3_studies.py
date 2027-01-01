# Educational only - not financial advice
"""B25 task A3 (studies, batch 1): re-score 11 INVENTORY.csv items with and without the April 2025 window.

Reads only committed per-day / per-trade files of each study (no market data, no locked block, no network).
Each item keeps its own engine label, unit, measure and cost basis; nothing is added across engines.
For every item / rule / sample: reproduce the published headline first, then the same measure without the
primary window (7 sessions 2025-04-03..04-11), without S1 (04-07..04-11) and without S2 (all April 2025).
Labels (PREREG, fixed): KEEPS / SHRINKS / FLIPS / NEVER POSITIVE / NOT AFFECTED / NOT REPRODUCED / NOT CHECKED.

Usage: python research/explorer/2027-01-01-B-april-audit/code/a3_studies.py
Writes results/studies_a3.csv
"""
import json
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parents[1]; R = HERE.parents[1]          # R = research/
PRIMARY = ["2025-04-03", "2025-04-04", "2025-04-07", "2025-04-08", "2025-04-09", "2025-04-10", "2025-04-11"]
S1 = PRIMARY[2:]
in_s2 = lambda d: d.str.startswith("2025-04")
ROWS = []


def stats(D, unit):
    """D: per-day frame (date, n, s). unit 'trade': avg = sum(s)/sum(n) (per trade). unit 'day': one value a day, avg = mean(s)."""
    if len(D) == 0: return dict(n=0, days=0, avg=np.nan, eqday=np.nan, total=0.0, wo1=np.nan, wo2=np.nan, share=np.nan, best="", t=np.nan, tc=np.nan)
    D = D.sort_values("s", ascending=False); tot = D.s.sum(); m = D.s / D.n
    a = (lambda x: x.s.sum() / x.n.sum() if len(x) else np.nan) if unit == "trade" else (lambda x: x.s.mean() if len(x) else np.nan)
    t = m.mean() / m.std(ddof=1) * len(m) ** .5 if len(m) > 1 and m.std(ddof=1) > 0 else np.nan
    mu = tot / D.n.sum(); se = np.sqrt(((D.s - D.n * mu) ** 2).sum()) / D.n.sum()          # the studies' own t (mcf.research.gates.summary form): per-trade mean over its day-clustered SE
    return dict(n=int(D.n.sum()), days=len(D), avg=a(D), eqday=m.mean(), total=tot, wo1=a(D.iloc[1:]), wo2=a(D.iloc[2:]),
                share=D.s.iloc[0] / tot if tot > 0 else np.nan, best=D.date.iloc[0], t=t, tc=mu / se if se > 0 and len(D) > 1 else np.nan)


def label(w, wo, n_in):
    if not w > 0: return "NEVER POSITIVE"
    if n_in == 0: return "NOT AFFECTED"
    if not wo > 0: return "FLIPS"
    return "KEEPS" if wo >= .5 * w else "SHRINKS"


def score(id_, rule, engine, unit_txt, cost, sample, D, unit, group, headline, pub=None, tol=None, counts=True, note="", src=""):
    """pub = dict of published numbers to reproduce {key in stats: value}; tol = dict of tolerances."""
    D = D.copy(); D["date"] = D.date.astype(str)
    a = stats(D, unit); inw = D[D.date.isin(PRIMARY)]
    b = stats(D[~D.date.isin(PRIMARY)], unit); c = stats(D[~D.date.isin(S1)], unit); d = stats(D[~in_s2(D.date)], unit)
    rep, miss = "n/a (no published figure for this cut)", []
    if pub:
        for k, v in pub.items():
            k = "tc" if (k == "t" and unit == "trade") else k
            if abs(a[k] - v) > (tol or {}).get(k, 0.00051): miss.append(f"{k}: published {v} vs file {a[k]:.4f}")
        rep = "no" if miss else "yes"
    lab = label(a["avg"], b["avg"], int(inw.n.sum())) if rep != "no" else "NOT REPRODUCED"
    ROWS.append(dict(id=id_, rule=rule, engine=engine, unit=unit_txt, cost_basis=cost, sample=sample, headline_sample=headline, counts_as_item=bool(counts and headline == "yes" and a["avg"] > 0 and rep != "no"),
                     n_trades=a["n"], n_days=a["days"], avg_with=a["avg"], avg_wo_window=b["avg"], avg_wo_S1=c["avg"], avg_wo_S2=d["avg"],
                     eqday_with=a["eqday"], eqday_wo_window=b["eqday"], total_with=a["total"], total_wo_window=b["total"],
                     wo_best_day=a["wo1"], wo_top2=a["wo2"], best_day_share=a["share"], best_day=a["best"],
                     wo_window_wo_best_day=b["wo1"], wo_window_wo_top2=b["wo2"], wo_window_best_share=b["share"], wo_window_best_day=b["best"],
                     day_t_with=a["t"], day_t_wo_window=b["t"], day_t_wo_S1=c["t"], day_t_wo_S2=d["t"],
                     pubform_t_with=a["tc"] if unit == "trade" else a["t"], pubform_t_wo_window=b["tc"] if unit == "trade" else b["t"],
                     n_in_window=int(inw.n.sum()), days_in_window=len(inw), sum_in_window=inw.s.sum(), share_of_total_in_window=inw.s.sum() / a["total"] if a["total"] > 0 else np.nan,
                     n_in_S1=int(D[D.date.isin(S1)].n.sum()), n_in_S2=int(D[in_s2(D.date)].n.sum()),
                     label=lab, label_S1=label(a["avg"], c["avg"], int(D[D.date.isin(S1)].n.sum())) if rep != "no" else "NOT REPRODUCED",
                     label_S2=label(a["avg"], d["avg"], int(D[in_s2(D.date)].n.sum())) if rep != "no" else "NOT REPRODUCED",
                     reproduced=rep, repro_detail="; ".join(miss) if miss else (", ".join(f"{k} {v}" for k, v in pub.items()) if pub else ""), verdict_group=group, note=note, source_file=src))


def stub(id_, rule, engine, unit_txt, cost, sample, lab, group, note, src=""):
    ROWS.append(dict(id=id_, rule=rule, engine=engine, unit=unit_txt, cost_basis=cost, sample=sample, headline_sample="yes", counts_as_item=False, label=lab, reproduced="no" if lab == "NOT REPRODUCED" else "n/a", verdict_group=group, note=note, source_file=src))


def by_day(T, date="date", r="r"):
    g = T.groupby(date)[r].agg(["size", "sum"]).reset_index(); g.columns = ["date", "n", "s"]; return g


def day_val(T, date, v):
    return pd.DataFrame(dict(date=T[date].astype(str).to_numpy(), n=1, s=T[v].to_numpy()))


# ---------------------------------------------------------------- EB1-S1-CLIMAX (2-year screen, LR8)
f = "explorer/2026-12-23-B-upday-short-edge/results/p3_s1_by_day.csv"; d = pd.read_csv(R / f); C = pd.read_csv(R / "explorer/2026-12-23-B-upday-short-edge/results/p3_configs.csv"); C = C[C.setup == "S1_CLIMAX"].set_index("exit")
for ex, nm, inv in (("t05s1", "0.5R target", True), ("holdtr", "trailing exit", True), ("t1s1", "1R target (study verdict FAIL; not in the inventory headline)", False)):
    D = d[["date", "n"]].assign(s=d[ex]); c = C.loc[ex]
    for smp, m, p in (("ALL 2024-10..2026-12 (headline)", D.date > "", "all"), ("FIT to 2025-12-31", D.date < "2026", "fit"), ("VALID 2026", D.date >= "2026", "valid")):
        score("EB1-S1-CLIMAX", f"S1 CLIMAX short, {nm}", "2-year screen", "R per trade", "LR8", smp, D[m], "trade", "b", "yes" if p == "all" else "no",
              pub=dict(n=c[p + "_n"], days=c[p + "_days"], avg=c[p + "_avg"], t=c[p + "_t"], wo1=c[p + "_wo_best"], wo2=c[p + "_wo_top2"], share=c[p + "_best_share"]), tol=dict(avg=.0006, tc=.02, wo1=.002, wo2=.002, share=.011),
              src=f + " vs p3_configs.csv", note="per-day sums rounded to 0.01R in the file" + ("" if inv else "; extra exit, positive with the window"))

# ---------------------------------------------------------------- EB5-FINALISTS (event study, bp per event day after costs)
f = "explorer/2026-12-24-B-failed-morning/results/t5_oos_days.csv"; d = pd.read_csv(R / f); ev = pd.read_csv(R / "explorer/2026-12-24-B-failed-morning/results/events.csv").set_index("day").period
d["period"] = d.d.map(ev); P = pd.read_csv(R / "explorer/2026-12-24-B-failed-morning/results/t5_oos.csv"); P = P[P.what == "net"].set_index(["series", "cut"])
for col, nm in (("F1|1|out|c|with", "F1"), ("F2|5|out|c|with", "F2")):
    for smp, m, cut in (("FIT 2024-25 (headline)", d.period == "FIT", "FIT"), ("POOLED FIT+TEST", d.period.notna(), "POOLED"), ("TEST 2026", d.period == "TEST", "TEST")):
        p = P.loc[(col, cut)]
        score("EB5-FINALISTS", f"{nm} ({col})", "event study (2-year history bars)", "bp per event day", "study's own costs (net bp)", smp, day_val(d[m], "d", col), "day", "b", "yes" if cut == "FIT" else "no",
              pub=dict(days=p.n, avg=p["mean"], t=p.t, wo1=p.wo1, wo2=p.wo2) | (dict(share=p.best_share) if cut == "FIT" else {}), tol=dict(avg=.006, t=.006, wo1=.006, wo2=.006, share=.0006), src=f + " vs t5_oos.csv")
stub("EB5-FINALISTS", "F1 in the mcf Backtester (+0.044R, 2,880 trades / 48 days FIT, best day 2025-04-09)", "2-year backtest (mcf Backtester, 5-minute bars)", "R per trade", "Backtester costs", "FIT", "NOT CHECKED", "b",
     "bt_engine.csv is a summary only (no per-day file); its own column says net w/o best day -0.034R, i.e. <= 0 with one day out. Not rebuilt here.", "explorer/2026-12-24-B-failed-morning/results/bt_engine.csv")

# ---------------------------------------------------------------- EB6-S51-REBUILD (1-minute event backtest; each day one vote)
f = "explorer/2026-12-24-B-earnings-gap/results/sk3_s51_rebuild.csv"; d = pd.read_csv(R / f); g = pd.read_csv(R / "explorer/2026-12-24-B-earnings-gap/results/sk3_groups.csv").set_index("name").loc["OLD 2021+"]
dm = lambda x, v="R": x.groupby("day")[v].mean().reset_index().rename(columns={"day": "date", v: "s"}).assign(n=x.groupby("day").size().to_numpy())
def eb6(rule, smp, x, v, unit_txt, headline, pub, tol, note, unit="day", counts=True):
    D = dm(x, v) if unit == "day" else by_day(x, "day", v)
    if unit == "day": D["s"] = D.s; D = D.assign(n=1)                       # one vote a day
    score("EB6-S51-REBUILD", rule, "1-minute event backtest (recorded bid-ask spreads)", unit_txt, "Outsider's own cost formula (rebuild file)", smp, D, unit, "b", headline, pub=pub, tol=tol, note=note, src=f, counts=counts); ROWS[-1]["n_trades"] = len(x)
stocks = d[~d.etf]; chk = d[d.day > "2025"]
N39 = "published 39 trades, +154.0 bp, +0.20R (Outsider REPORT.md; B6 NOTES 'rebuilt its 39 trades exactly'). The committed file does not mark the 39: its check block has 42 rows (3 ETF rows: UVXY x2, USO); stocks only = 39 rows at +158.5 bp / +0.218R; dropping the 3 March 2025 rows = 39 rows at +148.7 bp / +0.206R. Neither gives +154.0. The only window row is USO short 2025-04-03 (-40 bp, -0.44R), a loser: taking the window out can only leave the figure or raise it."
eb6("s51 original check trades (published 39), bp pooled per trade", "check 2025-03..2026-11, all 42 rows of the file", chk, "net", "bp per trade (pooled)", "yes", dict(n=39, avg=154.0), dict(avg=.051), N39, unit="trade")
eb6("s51 original check trades (published 39), R pooled per trade", "check 2025-03..2026-11, all 42 rows of the file", chk, "R", "R per trade (pooled)", "yes", dict(n=39, avg=0.20), dict(avg=.0051), N39, unit="trade")
eb6("description: check block, stocks only (39 rows)", "check 2025-03..2026-11, stocks only", chk[~chk.etf], "net", "bp per trade (pooled)", "no", None, None, "description only: one candidate for 'the 39' (+158.5 bp); no window trade", unit="trade")
eb6("s51 replication on the 159 names since 2021 (published 134 trades / 122 days, +0.103R day-vote)", "2021+ all rows of the rebuild file (145 trades incl. 7 ETF)", d, "R", "R, each day one vote", "yes",
    dict(days=int(g.days), avg=round(g.R, 3), t=round(g.t, 2)), dict(avg=.0006, t=.006),
    "the published 134 / 122 row comes from B6's own trade table (scratch, not committed: sk3_groups.csv 'OLD 2021+'); the committed rebuild file is the Outsider-terms list (145 trades / 133 days). Not the same sample.")
eb6("description: rebuild file, stocks only (138 trades), each day one vote", "2021+ stocks only", stocks, "R", "R, each day one vote", "no", None, None, "description only; no published figure for this cut", counts=False)
eb6("description: rebuild file, all 145 rows, each day one vote", "2021+ all rows", d, "R", "R, each day one vote", "no", None, None, "description only: the figures behind the NOT REPRODUCED row; the single window trade (USO short 2025-04-03, -0.44R) is a loser, so removing the window raises the average", counts=False)

# ---------------------------------------------------------------- EB12-PILEUP-SPY-RECENT (2-year screen; SPY 60 min, bp BEFORE costs)
f1 = "explorer/2026-12-25-B-signal-pileups/results/sk1_events.csv"; f2 = "explorer/2026-12-25-B-signal-pileups/results/t1_events_recent.csv"
s = pd.read_csv(R / f1); s = s[s.per == "RECENT"]; e = pd.read_csv(R / f2); T1 = pd.read_csv(R / "explorer/2026-12-25-B-signal-pileups/results/t1_recent.csv"); T1 = T1[T1.horizon.astype(str) == "60"].set_index(["test", "cut"])
for nm, m, cut, hd in (("P1 main (signed SPY 60 min)", s.side != 0, "main", "yes"), ("P1 long piles (cut of P1)", s.side == 1, "long piles", "no"), ("P1 short piles (cut of P1)", s.side == -1, "short piles", "no")):
    p = T1.loc[("P1", cut)]
    score("EB12-PILEUP-SPY-RECENT", nm, "2-year screen (RECENT rows)", "bp per pile day, SPY 60 min", "BEFORE costs (round trip about 2.2 bp not taken off, as published)", "RECENT 2025-03-26..2026-12", day_val(s[m], "date", "r60"), "day", "b", hd,
          pub=dict(days=int(p.days), avg=p["mean"], t=p.t, wo1=p.wo_best, share=p.best_share), tol=dict(avg=.0006, t=.0006, wo1=.0006, share=.0006), src=f1 + " (skeptic 1's rebuilt events; t1_events_recent.csv holds only the 160 matched P2 rows) vs t1_recent.csv",
          note="a measure before costs: labels read 'average > 0 before costs'" + ("" if hd == "yes" else "; descriptive cut, not counted as an item"))
for nm, m, cut, hd in (("P2 main (signed minus matched controls)", e.side != 0, "main", "yes"), ("P2 long piles (cut of P2)", e.side == 1, "long piles", "no"), ("P2 short piles (cut of P2)", e.side == -1, "short piles", "no")):
    p = T1.loc[("P2", cut)]
    score("EB12-PILEUP-SPY-RECENT", nm, "2-year screen (RECENT rows)", "bp per matched pile day, SPY 60 min minus controls", "BEFORE costs", "RECENT, matched events", day_val(e[m], "date", "excess"), "day", "b", hd,
          pub=dict(days=int(p.n), avg=p["mean"], wo1=p.wo_best, share=p.best_share), tol=dict(avg=.0006, wo1=.0006, share=.0006), src=f2 + " vs t1_recent.csv",
          note=f"published t {p.t:.2f} counts reused control days (needs the control table, not committed); day t here is the simple t of the event-day values. Controls are not re-drawn when the window is removed" + ("" if hd == "yes" else "; descriptive cut, not counted as an item"))

# ---------------------------------------------------------------- KH04-REPEAT-MOVERS-WHO (bar study; rate difference in points, not a trade)
f = "kestrel/runs/2026-12-30-KH-repeat-movers/analyst_a/rate_by_session.csv"; d = pd.read_csv(R / f, comment="#")
for col, nm, pub, hd in (("a5_diff", "A5 raw repeat rate minus base (DEV)", dict(days=280, avg=2.16, t=13.68, wo1=2.13, wo2=2.09, share=.019), "yes"), ("a6_diff", "A6 matched repeat rate (DEV)", dict(days=280, avg=1.36, t=7.24, wo1=1.32, wo2=1.27, share=.035), "yes")):
    score("KH04-REPEAT-MOVERS-WHO", nm, "bar study (2-year history bars + Live session bars)", "points of rate per session (each session one vote)", "no costs (a rate, not a trade)", "DEV 2025-04-07..2026-05-21", day_val(d, "session", col), "day", "b", hd,
          pub=pub, tol=dict(avg=.0051, t=.0051, wo1=.0056, wo2=.0051, share=.00051), src=f + " vs ANALYST_A.md lines 71-72",
          note="only 5 of the 7 window sessions are in the record (04-03 and 04-04 are warm-up), so primary window = S1 here" + ("" if col == "a5_diff" else "; second rule in the same file"))
for col, pubv in (("rate_rep", 6.50), ("base", 4.34)):
    score("KH04-REPEAT-MOVERS-WHO", f"description: {col} level, %", "bar study (2-year history bars + Live session bars)", "% per session (each session one vote)", "no costs", "DEV", day_val(d, "session", col), "day", "b", "no", pub=dict(avg=pubv), tol=dict(avg=.0051), counts=False,
          src=f, note="level shown for the ratio; published as 6.50% vs 4.34%")
stub("KH04-REPEAT-MOVERS-WHO", "holdout headline 6.52% vs 3.98% (141 sessions from 2026-06-01)", "bar study", "% per session", "no costs", "HOLDOUT 2026-06-01..12-23", "NOT AFFECTED", "b", "no window sessions in the holdout record", "kestrel/runs/2026-12-30-KH-repeat-movers/holdout/holdout_per_session.csv")

# ---------------------------------------------------------------- ULT-R6 BOOK-EM / ST7-FD (2-year backtest, LR8)
f = "ultimate_1119/round6/trades_features.csv.gz"; d = pd.read_csv(R / f)
PUB = {("BOOK-EM", "pooled"): (881, .090, 3.02), ("BOOK-EM", "W1"): (270, -.040, None), ("BOOK-EM", "W2"): (270, .188, None), ("BOOK-EM", "W3"): (341, .115, None),
       ("ST7-FD", "pooled"): (1591, .018, .49), ("ST7-FD", "W1"): (477, -.022, None), ("ST7-FD", "W2"): (250, -.132, None), ("ST7-FD", "W3"): (864, .084, None)}
WO = {("BOOK-EM", "W1"): -.067, ("BOOK-EM", "W2"): .148, ("BOOK-EM", "W3"): .099, ("ST7-FD", "W1"): -.046, ("ST7-FD", "W2"): -.180, ("ST7-FD", "W3"): .073}
for bk, id_ in (("BOOK-EM", "ULT-R6-BOOK-EM"), ("ST7-FD", "ULT-R6-ST7")):
    x = d[d.book == bk]
    for smp, m, key in (("pooled W1+W2+W3 (headline)", x.win != "", "pooled"), ("W2 fit 2024-10 + 2025-03..09 (holds the window)", x.win == "W2", "W2"), ("W3 check 2025-10..2026-11", x.win == "W3", "W3"), ("W1 2023-01..2024-09", x.win == "W1", "W1")):
        n, a, t = PUB[(bk, key)]; pub = dict(n=n, avg=a) | (dict(t=t) if t is not None else {}) | (dict(wo1=WO[(bk, key)]) if (bk, key) in WO else {})
        score(id_, bk + " (long, ungated)", "2-year backtest (frozen ULT-32 / round-5 harness)", "R per trade", "LR8", smp, by_day(x[m]), "trade", "b", "yes" if key == "pooled" else "no", pub=pub, tol=dict(avg=.00051, tc=.0051, wo1=.00056), src=f + " vs round6/RESULTS.md lines 44-45")
    score(id_, bk + " (long, ungated)", "2-year backtest (frozen ULT-32 / round-5 harness)", "R per trade", "LR8", "description: W2+W3 (2024-10..2026-11, no 2023-24)", by_day(x[x.win != "W1"]), "trade", "b", "no", counts=False, note="description: not a published cut of round 6", src=f)
x = d[d.book == "BOOK-EM"]
for lg in ("E", "M"):
    score("ULT-R6-BOOK-EM", f"description: leg {lg} alone", "2-year backtest (frozen ULT-32 / round-5 harness)", "R per trade", "LR8", "pooled W1+W2+W3", by_day(x[x.leg == lg]), "trade", "b", "no", counts=False, note="description: leg split, no published pooled figure in round 6", src=f)

# ---------------------------------------------------------------- ULT-23 (2-year backtest, round-3 lab pipeline, LR8)
fa, fb = "ultimate_1119/round3/ULT-23/fit_trades.csv.gz", "ultimate_1119/round3/ULT-23/check_trades.csv.gz"; a, b = pd.read_csv(R / fa), pd.read_csv(R / fb); ck = json.load(open(R / "ultimate_1119/round3/ULT-23/check_once.json"))
E23 = ("ULT-23", "23e M-30-t1s1 mega-cap one-bar RSI collapse long", "2-year backtest (round-3 lab pipeline)", "R per trade", "LR8")
score(*E23, "FIT 2024-10 + 2025-03..09 (headline, holds the window)", by_day(a), "trade", "a", "yes", pub=dict(avg=.326, wo1=.225), tol=dict(avg=.00051, wo1=.00051), src=fa + " vs RESULTS.md line 59", note="15 fit trades: fragile either way")
score(*E23, "CHECK 2025-10..2026-11 (headline 2)", by_day(b), "trade", "a", "no", pub=dict(avg=.139, wo1=.104, t=1.75, share=.28), tol=dict(avg=.00051, wo1=.00051, tc=.0051, share=.0051), src=fb + " vs RESULTS.md line 126")
score(*E23, "description: FIT + CHECK", by_day(pd.concat([a, b])), "trade", "a", "no", counts=False, note="description: the study never pooled fit and check", src=fa + " + " + fb)

# ---------------------------------------------------------------- SW17 index-ETF (2-year backtest, swarm arena engine, production costs)
for id_, f, nm, grp, pub in (("SW17-ETF-LATE-DIP-DI", "swarm1017/arena-index-etf/trades_pass.csv", "AR-ETF-late-dip-di-long", "a", dict(train=(281, 69, .250, 5.10), valid=(190, None, .029, .50))),
                             ("SW17-ETF-LATE-DIP-ADX", "swarm1017/arena-index-etf/trades_nm.csv", "AR-ETF-late-dip-adx-long", "b", dict(train=(362, None, .139, 2.41), valid=(248, None, .126, 2.97)))):
    d = pd.read_csv(R / f)
    for smp, key, hd in (("TRAIN 2024-10 + 2025-03..12 (headline)", "train", "yes"), ("VALID 2026", "valid", "no")):
        n, dy, av, t = pub[key]
        score(id_, nm, "2-year backtest (swarm arena engine on lab frames)", "R per trade", "production costs (gates.prod_r)", smp, by_day(d[d.split == key]), "trade", grp, hd,
              pub=dict(n=n, avg=av, t=t) | (dict(days=dy) if dy else {}), tol=dict(avg=.00051, tc=.0051), src=f + " vs arena-index-etf/NOTES.md")
    score(id_, nm, "2-year backtest (swarm arena engine on lab frames)", "R per trade", "production costs (gates.prod_r)", "TRAIN + VALID (whole record)", by_day(d), "trade", grp, "no", counts=False, src=f,
          note="whole record; the NOTES publish train and valid apart" + ("; NOTES 'best day carries 31% of P/L' is on this sample" if id_.endswith("DI") else ""))

# ---------------------------------------------------------------- SW17-PM (files = the 3 'artifact' quality passes, not the 3 NM modules)
cp = json.load(open(R / "swarm1017/arena-pm-both/check_passes.json"))
for i, (k, v) in enumerate(cp.items(), 1):
    f = f"swarm1017/arena-pm-both/trades_{i}.csv"; d = pd.read_csv(R / f); assert len(d) == v["n"], (f, len(d), v["n"])
    nm = f"pass {i} ({v['side']} {v['geom']}): {k}"
    for smp, m, hd, pub in (("TRAIN (headline)", d.split == "train", "yes", dict(n=v["n_by_split"]["train"], avg=round(v["exp_by_split"]["train"], 4))), ("VALID 2026", d.split == "valid", "no", dict(n=v["n_by_split"]["valid"], avg=round(v["exp_by_split"]["valid"], 4))),
                              ("TRAIN + VALID (whole record)", d.split != "", "no", dict(n=v["n"], days=v["sessions"], wo1=round(v["exp_wo_best_day"], 4), share=round(v["best_day_share"], 4)))):
        score("SW17-PM-NEARMISS", nm, "2-year backtest (swarm arena engine)", "R per trade", "production costs (gates.prod_r, x3 extended tier)", smp, by_day(d[m]), "trade", "b", hd, pub=pub, tol=dict(avg=.00051, wo1=.00051, share=.00051),
              src=f + " vs check_passes.json", note="the study's own NOTES call all 3 passes artifacts of the April 2025 tariff days" + ("; whole-record row is what check_passes.json's best-day figures use" if hd == "no" and "whole" in smp else ""))
for nm, h in (("NM-PM-S-gapdn-above-pdh-rvol", "train +0.320R (n 274, t 3.46), valid +0.112R (n 173)"), ("NM-PM-S-gapdn-reclaim-pdh-fade", "train +0.419R (n 125, t 4.92), valid +0.186R (n 77)"), ("NM-PM-L-belowvwap-orh-retest", "train +0.213R (n 168, t 4.56), valid +0.046R (n 127)")):
    stub("SW17-PM-NEARMISS", nm + ": " + h, "2-year backtest (swarm arena engine)", "R per trade", "production costs", "TRAIN", "NOT CHECKED", "b",
         "the three near-miss modules named in the inventory have NO committed per-trade file: trades_1..3.csv are the 3 artifact passes (677 / 398 / 766 rows), a different set of rules. Only summaries exist (NOTES, plateau.csv).", "swarm1017/arena-pm-both/NOTES.md")

O = pd.DataFrame(ROWS); num = O.select_dtypes("float").columns; O[num] = O[num].round(4)
O.to_csv(HERE / "results/studies_a3.csv", index=False)
pd.set_option("display.width", 320, "display.max_rows", 300, "display.max_colwidth", 46)
print(O[["id", "rule", "sample", "headline_sample", "n_trades", "n_days", "avg_with", "avg_wo_window", "avg_wo_S1", "avg_wo_S2", "wo_best_day", "wo_top2", "best_day_share", "best_day", "day_t_with", "day_t_wo_window", "pubform_t_with", "pubform_t_wo_window", "n_in_window", "sum_in_window", "label", "reproduced"]].to_string())
print(); print(O[O.reproduced == "no"][["id", "rule", "sample", "repro_detail"]].to_string())
H = O[O.counts_as_item == True]; print("\nitems counted (headline rows, avg > 0, reproduced):", len(H)); print(H.groupby(["verdict_group", "label"]).size())
