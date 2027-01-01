# Educational only - not financial advice
"""B25 skeptic (studies side): independent rebuild of the study items from the committed files.
Own code; does not import or read a3_studies.py / a4_studies.py. Reads results/studies_a3.csv and
results/studies_a4.csv only at the end, to compare. Skeptic numbers are description; they change no label
unless a bug is found. Each row keeps its own engine and cost basis; nothing is added across engines.
Locked block 2024-11-01..2025-02-28: every loaded frame is asserted to hold no row in it.
Run: python research/explorer/2027-01-01-B-april-audit/code/sk_studies.py
"""
import os, json, math
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "results")
R = os.path.abspath(os.path.join(HERE, "..", "..", ".."))  # research/
WIN = ["2025-04-03", "2025-04-04", "2025-04-07", "2025-04-08", "2025-04-09", "2025-04-10", "2025-04-11"]
S1 = WIN[2:]
LOADED = {}


def ds(s):
    """date column -> 'YYYY-MM-DD' strings; asserts the format (string vs date / timezone check)."""
    s = s.astype(str).str.slice(0, 10)
    assert s.str.match(r"^\d{4}-\d{2}-\d{2}$").all(), "bad date format"
    assert not ((s >= "2024-11-01") & (s <= "2025-02-28")).any(), "locked block row"
    return s


def load(path, datecol="date", **kw):
    p = os.path.join(R, path)
    assert "locked" not in os.path.basename(p)
    d = pd.read_csv(p, **kw)
    d["date"] = ds(d[datecol])
    LOADED[path] = len(d)
    return d


def inS2(d):
    return d.str.startswith("2025-04")


def tstat(x):
    x = np.asarray(x, float)
    if len(x) < 3 or x.std(ddof=1) == 0:
        return float("nan")
    return x.mean() / x.std(ddof=1) * math.sqrt(len(x))


def core(g):
    """g: per-day frame with columns n (trades), s (sum of measure). Returns the fixed measure set."""
    if len(g) == 0:
        return dict(n=0, days=0, avg=float("nan"), eq=float("nan"), tot=0.0, wo1=float("nan"), wo2=float("nan"),
                    share=float("nan"), best="", t=float("nan"))
    g = g.sort_values("s", ascending=False)
    n, tot = g.n.sum(), g.s.sum()
    wo1 = (tot - g.s.iloc[0]) / (n - g.n.iloc[0]) if len(g) > 1 else float("nan")
    wo2 = (tot - g.s.iloc[:2].sum()) / (n - g.n.iloc[:2].sum()) if len(g) > 2 else float("nan")
    return dict(n=int(n), days=len(g), avg=tot / n, eq=(g.s / g.n).mean(), tot=tot, wo1=wo1, wo2=wo2,
                share=g.s.iloc[0] / tot if tot > 0 else float("nan"), best=g.index[0], t=tstat(g.s / g.n))


def label(w, wo, nwin):
    if nwin == 0:
        return "NOT AFFECTED"
    if not w > 0:
        return "NEVER POSITIVE"
    if not wo > 0:          # also covers no trades left
        return "FLIPS"
    return "KEEPS" if wo >= 0.5 * w else "SHRINKS"


ROWS = []


def score(item, rule, src, unit, grp, df, val="r", ncol=None, sample="", role="headline", pub=None, cost=0.0, note=""):
    """df: rows with date + value. ncol=None -> one row = one trade (or one day-value)."""
    d = df[["date"]].copy(); d["s"] = df[val].astype(float).values
    d["n"] = 1 if ncol is None else df[ncol].astype(float).values
    rows_in = int((d.date.isin(WIN)).sum())
    g = d.groupby("date")[["n", "s"]].sum()
    gw = g[~g.index.isin(WIN)]
    assert len(gw) + g.index.isin(WIN).sum() == len(g) and not set(gw.index) & set(WIN)   # rows really removed
    a, b = core(g), core(gw)
    b1, b2 = core(g[~g.index.isin(S1)]), core(g[~inS2(pd.Series(g.index, index=g.index))])
    nwin = int(g.n[g.index.isin(WIN)].sum())
    lab = label(a["avg"], b["avg"], nwin)
    r = dict(item=item, rule=rule, source=src, unit=unit, group=grp, sample=sample, role=role,
             trades=a["n"], days=a["days"], avg_with=a["avg"], avg_wo=b["avg"], avg_wo_S1=b1["avg"], avg_wo_S2=b2["avg"],
             kept_pct=100 * b["avg"] / a["avg"] if a["avg"] > 0 else float("nan"),
             eq_with=a["eq"], eq_wo=b["eq"], tot_with=a["tot"], tot_wo=b["tot"],
             wo_best=a["wo1"], wo_top2=a["wo2"], best_share=a["share"], best_day=a["best"],
             wo_win_wo_best=b["wo1"], wo_win_wo_top2=b["wo2"], wo_win_best_share=b["share"],
             day_t_with=a["t"], day_t_wo=b["t"], trades_wo=b["n"], days_wo=b["days"],
             trades_in_win=nwin, days_in_win=int(g.index.isin(WIN).sum()), rows_in_win=rows_in,
             tot_in_win=a["tot"] - b["tot"], label=lab, label_S1=label(a["avg"], b1["avg"], int(g.n[g.index.isin(S1)].sum())),
             label_S2=label(a["avg"], b2["avg"], int(g.n[g.index.str.startswith("2025-04")].sum())),
             label_eqday=label(a["eq"], b["eq"], nwin), published=pub if pub is not None else "", note=note)
    if cost:   # description: same label after a flat cost per unit (for items published before costs)
        r["net_with"], r["net_wo"] = a["avg"] - cost, b["avg"] - cost
        r["label_net"] = label(a["avg"] - cost, b["avg"] - cost, nwin)
    ROWS.append(r)
    return g


# ---------------------------------------------------------------- A3 batch
E = "explorer/"
# EB1: per-day sums file
d = load(E + "2026-12-23-B-upday-short-edge/results/p3_s1_by_day.csv")
for ex, nm, pub in (("t05s1", "0.5R target", "+0.289 n152/32d"), ("holdtr", "trailing", "+0.818"), ("t1s1", "1R target", "")):
    score("EB1-S1-CLIMAX", nm, "2-year screen", "R/trade LR8", "b", d, ex, "n", "ALL", "headline", pub)
    score("EB1-S1-CLIMAX", nm, "2-year screen", "R/trade LR8", "b", d[d.date <= "2025-12-31"], ex, "n", "FIT", "window split", "FIT +0.302" if ex == "t05s1" else "")
# EB5: one value per event day
d = load(E + "2026-12-24-B-failed-morning/results/t5_oos_days.csv", "d")
ev = load(E + "2026-12-24-B-failed-morning/results/events.csv", "day")
d = d.merge(ev[["date", "period"]], on="date", how="left"); assert d.period.notna().all()
for c, nm, pub in (("F1|1|out|c|with", "F1", "+21.2bp 48d"), ("F2|5|out|c|with", "F2", "+20.9bp 48d")):
    score("EB5-FINALISTS", nm, "event study", "bp/event day, study costs", "b", d[d.period == "FIT"], c, None, "FIT", "headline", pub)
    score("EB5-FINALISTS", nm, "event study", "bp/event day, study costs", "b", d, c, None, "FIT+TEST", "whole record")
# EB6: day-vote mean of per-day mean R
d = load(E + "2026-12-24-B-earnings-gap/results/sk3_s51_rebuild.csv", "day")
def dayvote(x, c):
    m = x.groupby("date")[c].mean().reset_index(); return m
for nm, x, pub in (("all 145 rows, day-vote R", d, "pub 134 trades/122 days +0.103R"),
                   ("stocks only, day-vote R", d[~d.etf], "pub 134/122 +0.103R"),
                   ("check 2025+ all rows, pooled bp", d[d.date > "2025"], "pub 39 trades +154bp"),
                   ("check 2025+ stocks, pooled bp", d[(d.date > "2025") & ~d.etf], "pub 39 trades +154bp"),
                   ("check from 2025-04, pooled bp", d[d.date >= "2025-04-01"], "pub 39 trades +154bp")):
    if "day-vote" in nm:
        score("EB6-S51-REBUILD", nm, "1-minute event backtest", "R, each day one vote", "b", dayvote(x, "R"), "R", None, "2021+", "repro attempt", pub + f" | file rows {len(x)}")
    else:
        score("EB6-S51-REBUILD", nm, "1-minute event backtest", "bp/trade after costs", "b", x, "net", None, "check", "repro attempt", pub + f" | file rows {len(x)}")
        score("EB6-S51-REBUILD", nm.replace("bp", "R"), "1-minute event backtest", "R/trade after costs", "b", x, "R", None, "check", "repro attempt", "pub +0.20R" + f" | file rows {len(x)}")
# EB12
d = load(E + "2026-12-25-B-signal-pileups/results/sk1_events.csv"); p1 = d[d.per == "RECENT"]
score("EB12-PILEUP-SPY-RECENT", "P1 SPY 60min signed", "2-year screen", "bp/pile day BEFORE costs", "b", p1, "r60", None, "RECENT", "headline", "+7.29bp 194d t2.47", cost=2.2,
      note="label_net = after the study's own 2.2bp round trip (description)")
d = load(E + "2026-12-25-B-signal-pileups/results/t1_events_recent.csv")
score("EB12-PILEUP-SPY-RECENT", "P2 minus controls", "2-year screen", "bp/pile day BEFORE costs (excess)", "b", d, "excess", None, "RECENT matched", "headline", "+5.93bp 160", note="second test of the same pile days as P1")
EB12_P2_DATES = set(d.date); EB12_P1_DATES = set(p1.date)
# KH04
d = load("kestrel/runs/2026-12-30-KH-repeat-movers/analyst_a/rate_by_session.csv", "session", comment="#")
for c, nm in (("a5_diff", "A5 repeat rate minus base"), ("a6_diff", "A6 matched")):
    score("KH04-REPEAT-MOVERS-WHO", nm, "bar study", "rate points/session, NOT a trade result, no costs", "b", d, c, None, "DEV", "headline", "6.50 vs 4.34 (280)")
# ULT round 6
u = load("ultimate_1119/round6/trades_features.csv.gz")
for bk, it in (("BOOK-EM", "ULT-R6-BOOK-EM"), ("ST7-FD", "ULT-R6-ST7")):
    x = u[u.book == bk]
    score(it, bk, "2-year backtest", "R/trade LR8", "b", x, "r", None, "pooled W1-W3", "headline", "+0.090 881" if bk == "BOOK-EM" else "+0.018 1591")
    score(it, bk, "2-year backtest", "R/trade LR8", "b", x[x.win == "W2"], "r", None, "W2 fit", "window split", "+0.188 270" if bk == "BOOK-EM" else "-0.132 250")
BOOKEM = u[u.book == "BOOK-EM"]; ST7R6 = u[u.book == "ST7-FD"]
# ULT-23
d = load("ultimate_1119/round3/ULT-23/fit_trades.csv.gz")
score("ULT-23", "23e", "2-year backtest", "R/trade LR8", "a", d, "r", None, "FIT", "headline", "+0.326 (15)")
# SW17
sw_di = load("swarm1017/arena-index-etf/trades_pass.csv"); sw_adx = load("swarm1017/arena-index-etf/trades_nm.csv")
score("SW17-ETF-LATE-DIP-DI", "DI", "2-year backtest", "R/trade prod cost", "a", sw_di[sw_di.split == "train"], "r", None, "TRAIN", "headline", "+0.250 n281 69 sess")
score("SW17-ETF-LATE-DIP-ADX", "ADX", "2-year backtest", "R/trade prod cost", "b", sw_adx[sw_adx.split == "train"], "r", None, "TRAIN", "headline", "+0.139 n362")
PM = {}
for i in (1, 2, 3):
    d = load(f"swarm1017/arena-pm-both/trades_{i}.csv"); PM[i] = d
    score("SW17-PM-NEARMISS", f"pass {i}", "2-year backtest", "R/trade x3 ext costs", "b", d[d.split == "train"], "r", None, "TRAIN", "headline (not the named modules)")

# ---------------------------------------------------------------- A4 batch
ld = load("bdi/longs1020/trades_A.csv.gz")
LDC = {"LD2": "A-QQQ-abs015-brd-t05s1", "LD6": "A-SPY-rel020-brd-holdtr", "LD8": "A-SPY-abs030-brd-holdtr"}
for k, c in LDC.items():
    x = ld[ld.cfg == c]
    score("SEAT-LD", f"{k} {c}", "2-year backtest", "R/trade prod cost", "b", x[x.split == "train"], "r", None, "TRAIN", "headline", "LD2 train +0.030 n92" if k == "LD2" else "")
l3 = load("bdi/l3_1022/variants_days.csv")
for v in ("P0", "X1", "X2"):
    score("SEAT-L3-FROMOPEN", v, "2-year backtest", "R/trade prod cost", "neg", l3[l3.id == v], "sum", "size", "ALL", "headline", "P0 -0.031" if v == "P0" else "")
gl = load("guild/1114/latedip/latedip_trades.csv")
score("GUILD-LATEDIP", "NM-ETF-late-dip net R", "2-year backtest", "R/trade prod cost", "a", gl[gl.per == "TRAIN"], "r", None, "TRAIN", "headline", "+0.257 n282 57d")
for L in ("L20", "L40"):
    d = load(f"guild/1117/hks950/hks950_{L}_days.csv", "day")
    score("GUILD-HKS950-1530", f"{L} ls gross, all days", "event study", "GROSS bp/day", "b", d, "ls", None, "ALL", "description")
lc = load("bdi/1111/latch_close_lots.csv.gz")
score("BDI-LATCH-CLOSE", "d per affected lot", "2-year backtest", "R delta/lot", "a", lc[lc.split == "TRAIN"], "d", None, "TRAIN", "window split", "TRAIN delta > 0")
st = load("bdi/st7_1022/days.csv")
score("BDI-ST7-DAYS", "P0 parent (not the S1 'meets' claim)", "2-year backtest", "R/trade prod cost", "a", st, "r", "n", "ALL", "headline")
score("BDI-ST7-DAYS", "P0 parent", "2-year backtest", "R/trade prod cost", "a", st[st.split == "train"], "r", "n", "TRAIN", "window split")
ix = load("bdi/idxdip1015/pick3x_trades.csv"); ix = ix[ix["sample"] == "DEV"]
IDX = {"IDX1 trail": ("V1", "TRAIL", "tqqq"), "IDX1 hold": ("V1", "HOLD", "tqqq"), "IDX2": ("V2", "TRAIL", "today"),
       "IDX3": ("V3", "TRAIL", "today"), "IDX5": ("V5", "TRAIL", "today")}
IDXF = {}
for k, (v, e, rl) in IDX.items():
    x = ix[(ix.variant == v) & (ix.trigger == "rec20") & (ix.exit == e) & (ix.rule == rl)]; IDXF[k] = x
    score("BDI-IDXDIP1015", k, "2-year backtest (one-off sim)", "R/trade costs in", "b", x, "R", None, "DEV", "headline")
pc = load("bdi/bdi1015/pcdip_trades_dev.csv")
PCR = {"GL QQQ 0.5 09:55 TRAIL": ("gl", "QQQ", 0.5, "09:55", "TRAIL"), "PC SPY 0.5 09:45 TRAIL": ("pc", "SPY", 0.5, "09:45", "TRAIL"),
       "PC SPY 0.5 09:55 TRAIL": ("pc", "SPY", 0.5, "09:55", "TRAIL"), "PC SPY 0.75 09:45 TRAIL": ("pc", "SPY", 0.75, "09:45", "TRAIL"),
       "PC SPY 1.0 09:45 TRAIL": ("pc", "SPY", 1.0, "09:45", "TRAIL"), "PC SPY 1.0 09:45 HOLD": ("pc", "SPY", 1.0, "09:45", "HOLD")}
PCF = {}
for k, (f, s, t, b, e) in PCR.items():
    x = pc[(pc.fam == f) & (pc.signal == s) & (pc.thr == t) & (pc.dip_by == b) & (pc.exit == e) & (pc.instr == "3x")]; PCF[k] = x
    score("BDI-1015-PCDIP", k, "2-year backtest (one-off sim)", "R/trade costs in", "b", x, "R", None, "DEV", "headline", "+0.160 n43" if k.startswith("GL") else "")
def fit(x):   # movehunt FIT = 2024-10 + 2025-03..08
    return x[(x.date <= "2024-10-31") | ((x.date >= "2025-03-01") & (x.date <= "2025-08-31"))]
def fv(x):
    return x[x.date <= "2026-10-31"]
sx = load("movehunt_1209/sector-index/trades.csv.gz")
for c in ("SX4-K1.0-V2.5-t1s1-short", "SX1-E0.5-L0.5-t1s1-short", "SX4-K1.0-V1.5-t1s1-short"):
    x = sx[sx.cfg == c]
    score("MOVEHUNT1209-LEADS", c, "2-year screen", "R/trade harness cost", "b", fit(x), "r", None, "FIT", "window split")
    score("MOVEHUNT1209-LEADS", c, "2-year screen", "R/trade harness cost", "b", fv(x), "r", None, "FIT+VALIDATE", "whole record")
ec = load("movehunt_1209/earn-catalyst/grid1_trades.csv.gz")
for c in ("S1-G3-D0.5-S", "S3-T1130-with-L", "S4-X8-early-S"):
    x = ec[ec.cfg == c]
    score("MOVEHUNT1209-LEADS", "EARN " + c, "2-year screen", "R/trade harness cost", "b", x[x.split == "FIT"], "r", None, "FIT", "window split")
    score("MOVEHUNT1209-LEADS", "EARN " + c, "2-year screen", "R/trade harness cost", "b", x[x.split.isin(["FIT", "VALIDATE"])], "r", None, "FIT+VALIDATE", "whole record")
se = load("movehunt_1209/short-etb/trades.csv.gz"); x = se[se.key == "SE-4|V2.0|E1300|t05s1"]
score("MOVEHUNT1209-LEADS", "SE-4", "2-year screen", "R/trade harness cost", "b", x[x.split == "FIT"], "r", None, "FIT", "window split")
score("MOVEHUNT1209-LEADS", "SE-4", "2-year screen", "R/trade harness cost", "b", x[x.split.isin(["FIT", "VALIDATE"])], "r", None, "FIT+VALIDATE", "whole record")
MLD = {}
for c in ("LD2-short-A1.5-V0.5-w1400-eods2", "LD3-r5d8-V0.0-M0.5-eods2", "LD4-short-A1.5-w1500-eods2"):
    x = load(f"movehunt_1209/late-day/trades_{c}.csv.gz"); MLD[c[:3]] = x
    score("MOVEHUNT1209-LEADS", "LATE-DAY " + c, "2-year screen", "R/trade harness cost", "b", x[x.split == "FIT"], "r", None, "FIT", "window split", "LD3 FIT 0.9579 n537" if "LD3" in c else "")
    score("MOVEHUNT1209-LEADS", "LATE-DAY " + c, "2-year screen", "R/trade harness cost", "b", x[x.split.isin(["FIT", "VALIDATE"])], "r", None, "FIT+VALIDATE", "whole record")

T = pd.DataFrame(ROWS)
T.round(5).to_csv(os.path.join(OUT, "sk_studies.csv"), index=False)

# ---------------------------------------------------------------- overlap / double counting
def key(x, cols=("date", "symbol", "tod")):
    return set(map(tuple, x[list(cols)].astype(str).values))
def ov(a, b, na, nb, lvl):
    i = len(a & b)
    return dict(a=na, b=nb, level=lvl, n_a=len(a), n_b=len(b), shared=i, pct_of_a=round(100 * i / max(len(a), 1), 1), pct_of_b=round(100 * i / max(len(b), 1), 1))
O = []
tr = lambda x, c="split", v="train": x[x[c] == v]
be = BOOKEM[BOOKEM.leg == "E"]
sets = {"SW17-DI train": tr(sw_di), "SW17-ADX train": tr(sw_adx), "GUILD-LATEDIP TRAIN": tr(gl, "per", "TRAIN"),
        "BOOK-EM leg E W2": be[be.win == "W2"], "BOOK-EM all W2": BOOKEM[BOOKEM.win == "W2"]}
ks = list(sets)
for i in range(len(ks)):
    for j in range(i + 1, len(ks)):
        O.append(ov(key(sets[ks[i]]), key(sets[ks[j]]), ks[i], ks[j], "date+symbol+tod"))
        O.append(ov(key(sets[ks[i]], ("date", "symbol")), key(sets[ks[j]], ("date", "symbol")), ks[i], ks[j], "date+symbol"))
W = lambda x: x[x.date.isin(WIN)]
for a, b in (("SW17-DI train", "GUILD-LATEDIP TRAIN"), ("SW17-DI train", "SW17-ADX train"), ("BOOK-EM leg E W2", "GUILD-LATEDIP TRAIN"), ("BOOK-EM leg E W2", "SW17-DI train")):
    O.append(ov(key(W(sets[a]), ("date", "symbol")), key(W(sets[b]), ("date", "symbol")), a + " [window only]", b + " [window only]", "date+symbol"))
for i, j in ((1, 2), (1, 3), (2, 3)):
    O.append(ov(key(tr(PM[i]), ("date", "symbol")), key(tr(PM[j]), ("date", "symbol")), f"SW17-PM pass {i} train", f"SW17-PM pass {j} train", "date+symbol"))
f_ = lambda x: x[x.split == "FIT"]
for a, b in (("LD2", "LD4"), ("LD2", "LD3"), ("LD3", "LD4")):
    O.append(ov(key(f_(MLD[a]), ("date", "symbol")), key(f_(MLD[b]), ("date", "symbol")), f"MOVEHUNT {a} FIT", f"MOVEHUNT {b} FIT", "date+symbol"))
# ST7 under two ids: per-day trade counts
a = ST7R6.groupby("date").size(); b = st.set_index("date").n
c = pd.concat([a.rename("r6"), b.rename("bdi")], axis=1).dropna()
O.append(dict(a="ULT-R6-ST7 (2024-10+)", b="BDI-ST7-DAYS parent", level="days in both / days with equal trade count",
              n_a=int((a.index >= "2024-10-01").sum()), n_b=len(b), shared=len(c), pct_of_a=round(100 * (c.r6 == c.bdi).mean(), 1), pct_of_b=round(100 * len(c) / len(b), 1)))
sumr6 = ST7R6.groupby("date").r.sum(); cc = pd.concat([sumr6.rename("r6"), st.set_index("date").r.rename("bdi")], axis=1).dropna()
ST7CORR = float(cc.corr().iloc[0, 1])
# index dip-buy family: same dates across SEAT-LD (index LDs), IDXDIP and PCDIP
dd = {("LD " + k): set(ld[(ld.cfg == c) & (ld.split == "train")].date) for k, c in LDC.items()}
dd.update({("IDX " + k): set(x.date) for k, x in IDXF.items()}); dd.update({("PCDIP " + k): set(x.date) for k, x in PCF.items()})
kk = list(dd)
for i in range(len(kk)):
    for j in range(i + 1, len(kk)):
        s = len(dd[kk[i]] & dd[kk[j]])
        O.append(dict(a=kk[i], b=kk[j], level="trade dates", n_a=len(dd[kk[i]]), n_b=len(dd[kk[j]]), shared=s,
                      pct_of_a=round(100 * s / max(len(dd[kk[i]]), 1), 1), pct_of_b=round(100 * s / max(len(dd[kk[j]]), 1), 1)))
O.append(dict(a="EB12 P2 days", b="EB12 P1 days", level="dates", n_a=len(EB12_P2_DATES), n_b=len(EB12_P1_DATES), shared=len(EB12_P1_DATES & EB12_P2_DATES),
              pct_of_a=round(100 * len(EB12_P1_DATES & EB12_P2_DATES) / len(EB12_P2_DATES), 1), pct_of_b=0))
OV = pd.DataFrame(O); OV.to_csv(os.path.join(OUT, "sk_studies_overlap.csv"), index=False)

# ---------------------------------------------------------------- compare with the analysts' label rows
def near(x, y, tol):
    return (pd.isna(x) and pd.isna(y)) or abs(float(x) - float(y)) <= tol
cmpn = []
a3 = pd.read_csv(os.path.join(OUT, "studies_a3.csv")); a4 = pd.read_csv(os.path.join(OUT, "studies_a4.csv"))
a3 = a3.rename(columns={"n_in_window": "trades_in_window"})
A = pd.concat([a3.assign(src="A3"), a4.assign(src="A4")], ignore_index=True)
A = A[A.n_days.notna()]
for r in T.itertuples():
    c = A[(A.id == r.item) & (A.n_days == r.days) & ((A.avg_with - r.avg_with).abs() < 6e-4)]
    if len(c) == 0:
        cmpn.append(dict(item=r.item, rule=r.rule, sample=r.sample, match="no analyst row with same days and avg_with", mine_with=r.avg_with, mine_wo=r.avg_wo, mine_label=r.label)); continue
    x = c.iloc[0]
    ok = near(x.avg_wo_window, r.avg_wo, 6e-4) and x.label in (r.label, "NOT REPRODUCED") and near(x.day_t_wo_window, r.day_t_wo, 6e-3) and near(x.wo_best_day, r.wo_best, 6e-4)
    cmpn.append(dict(item=r.item, rule=r.rule, sample=r.sample, match="agree" if ok else "DISAGREE", mine_with=r.avg_with, mine_wo=r.avg_wo, mine_label=r.label,
                     their_rule=x.rule, their_sample=x["sample"], their_with=x.avg_with, their_wo=x.avg_wo_window, their_label=x.label,
                     mine_t_wo=r.day_t_wo, their_t_wo=x.day_t_wo_window, mine_wo_best=r.wo_best, their_wo_best=x.wo_best_day,
                     mine_in_win=r.trades_in_win, their_in_win=x.trades_in_window))
C = pd.DataFrame(cmpn); C.round(5).to_csv(os.path.join(OUT, "sk_studies_compare.csv"), index=False)
json.dump(dict(files_rows=LOADED, st7_daily_R_corr_r6_vs_bdi=ST7CORR, compare=C.match.value_counts().to_dict()),
          open(os.path.join(OUT, "sk_studies.json"), "w"), indent=1)
pd.set_option("display.width", 320); pd.set_option("display.max_rows", 400); pd.set_option("display.max_colwidth", 44)
print(T[["item", "rule", "sample", "trades", "days", "avg_with", "avg_wo", "kept_pct", "wo_best", "wo_top2", "best_share", "day_t_with", "day_t_wo", "trades_in_win", "tot_in_win", "label", "label_S1", "label_S2", "label_eqday"]].round(4).to_string())
print(C.match.value_counts()); print(C[C.match != "agree"].round(4).to_string())
print(OV.to_string()); print("ST7 corr", ST7CORR)
