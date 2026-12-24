"""SCOUT-1223: two LONG ideas from tonight's scout, one pre-registered grid (backlog scout-1223-qhour1-*, scout-1223-letfdip1-*).

PRE-REGISTERED 2026-12-23 (evening, market closed), before any trade below was built or scored.
Educational only - not financial advice.

QHOUR1 - quarter-hour boundary effect (source: arXiv 2607.09426 "The Quarter-Hour Effect: Periodic Algorithmic Trading and
Return Predictability", crypto futures: bursts of algorithmic volume at quarter-hour openings; opening returns predictable,
opening order imbalance predicts 4-12 h returns; US-equity analogue: Broussard & Nikiforov 2014 round-time clustering,
Haendler-Heston-Korajczyk-Sadka 2025 VWAP-driven periodicity). MCF translation (intraday, long): universe LIQ300 (prior-day
adv20 rank <= 300, prior close >= $5). A "quarter-hour opening bar" = the 5-min bar that STARTS at :00/:15/:30/:45
(lab tod = bar close, so tod minutes in {05, 20, 35, 50}), tod 10:05..14:50 (the 09:50 bar has no previous bar in the frame).
Bar move b = (close - previous 5-min close) / daily ATR. Enter long at that bar's close, first per symbol-day.
  Grid: k {0.15, 0.30} x mode {CONT = b >= +k (follow the algo burst), REV = b <= -k (buy the burst's down-spike)} = 4.
  Mechanism control (reported, gate): the SAME rule on NON-boundary bars (tod minutes not in {05,20,35,50}), same window.
LETFDIP1 - leveraged single-stock fund dip-buying flow (source: Alpha Architect 2026-12-21 "Dip Buying Persists in Leveraged
Single-Stock Funds", Luo-Han-Zhang 2026: long-fund creations jump after the underlying falls; ~1 pp per -5% day, losses
keep pulling flow for days; retail-linked). MCF translation (intraday, long the UNDERLYING): on the session after the
underlying's close-to-close return <= -J, long it at E0 (09:50 bar close) or E1 (first 09:50-11:00 bar close above VWAP).
Underlyings = stocks named as the target of a LONG leveraged single-stock ETF in data/universe.csv (built 2026-10-05;
membership is as of that date - look-ahead on fund existence, flagged). Prior close >= $5, adv20 rank <= 1000.
  Grid: J {4%, 7%} x entry {E0, E1} = 4.
  Mechanism control (gate): the SAME rule on stocks WITHOUT a long leveraged single-stock fund, adv20 rank <= 1000.
Both: lab geometry t1s1 long, one trade per symbol-day, entries <= 15:00 (lab frames end there), flat 15:55, production +
time-of-day costs (G.lab_trades). Configs counted: 8. Bar day-t >= round(max(1.35, 0.9 x t_req(8)), 3).
Data: E2 2-year screen = lab frames + daily bars (research/history2y/lib.py, read-only); locked block 2024-11-01..2025-02-28
never read (lib.months() / lib.daily() exclude it; asserted).
Pass (all): day-t >= bar; TRAIN (<= 2025-12-31) and VALID (2026-01..10-05) avg > 0; avg w/o best day > 0 and w/o top 2 > 0;
best-day share < 50%; random-entry pct >= 90% (200 draws, 09:50..15:00, same symbol-days); avg > the mechanism control;
n >= 60. Reported also: up / flat / down day split (lib.regimes; descriptive only).
Usage: python scout_bt.py -> scout_bt_out.txt
"""
import re, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; WT = HERE.parents[2]
sys.path.insert(0, str(WT)); sys.path.insert(0, str(WT / "research/history2y"))
import lib  # noqa: E402
from mcf.research import gates as G  # noqa: E402
from mcf.analytics.robust import day_t  # noqa: E402
lib.DATA = Path("/home/user/MCF/research/history2y/data")  # read-only
NDRAW = 200; rng = np.random.default_rng(20261223)
TB = round(max(1.35, 0.9 * G.t_required(8)), 3)
GEO = "t1s1"; RC, WC = f"r_long_{GEO}", f"win_long_{GEO}"
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(out[-1], flush=True)

# leveraged single-stock long-fund underlyings from universe.csv names
U = pd.read_csv(WT / "data/universe.csv"); SY = set(U.symbol)
isfund = U.name.str.contains(r"ETF|ETN|Trust|Fund", regex=True)
STOCKS = set(U.symbol[~isfund])
ALIAS = {"NVIDIA": "NVDA", "Tesla": "TSLA", "Alphabet": "GOOGL", "Apple": "AAPL", "Microsoft": "MSFT", "Amazon": "AMZN"}
LETF_U = set()
for n in U.name[U.name.str.contains(r"\b(?:2X|2x|1\.5X|1\.75X|3X)\b", regex=True) & ~U.name.str.contains("Bear|Inverse|Short", case=False)]:
    for pat in (r"Long ([A-Za-z]+)", r"Daily ([A-Z]{1,5}) Bull", r"Corgi ([A-Z]{1,5}) 2x"):
        m = re.search(pat, n)
        if m:
            t = ALIAS.get(m.group(1), m.group(1))
            if t in STOCKS: LETF_U.add(t)
            break
p(f"LETF underlyings found: {len(LETF_U)}: {' '.join(sorted(LETF_U))}")

D = lib.daily(); assert not D.date.astype(str).between(*lib.LOCKED).any()
D["date"] = pd.to_datetime(D.date); D = D.sort_values(["symbol", "date"]).reset_index(drop=True)
g = D.groupby("symbol")
D["padv"] = g.adv20.shift(1); D["pclose"] = g.close.shift(1); D["ppclose"] = g.close.shift(2)
D["pdate"] = g.date.shift(1); D["ppdate"] = g.date.shift(2)
D.loc[(D.date - D.pdate).dt.days > 5, ["padv", "pclose"]] = np.nan
D.loc[(D.date - D.ppdate).dt.days > 9, "ppclose"] = np.nan
D["arank"] = D.groupby("date").padv.rank(ascending=False)
D["pret"] = D.pclose / D.ppclose - 1
liq = D.pclose >= 5
D["liq300"] = liq & (D.arank <= 300)
D["letf"] = D.symbol.isin(LETF_U); r1000 = liq & (D.arank <= 1000)
for J in (4, 7):
    D[f"drop{J}"] = r1000 & (D.pret <= -J / 100)
D["date"] = D.date.dt.strftime("%Y-%m-%d")
keep = D[D.liq300 | D.drop4]
FLAG = keep.set_index(["symbol", "date"])[["liq300", "drop4", "drop7", "letf"]]
SYMS = set(keep.symbol)
p(f"SCOUT-1223 | E2 2-year screen (lab frames + daily bars + gates), production + TOD costs | configs 8 (bar {TB}) | geometry {GEO} long only | locked block not read")
p(f"   drop-day symbol-days: drop4 LETF {int((keep.drop4 & keep.letf).sum())} / non-LETF {int((keep.drop4 & ~keep.letf).sum())}; drop7 LETF {int((keep.drop7 & keep.letf).sum())} / non-LETF {int((keep.drop7 & ~keep.letf).sum())}")
cols = ["symbol", "date", "tod", "close", "atr_d", "vwapDistPct", RC, WC]
FR = []
for mth in lib.months():
    assert mth not in lib.LOCKED_MONTHS
    f = lib.load_month(mth, columns=cols); f["date"] = f.date.astype(str); f["symbol"] = f.symbol.astype(str)
    f = f[f.symbol.isin(SYMS)]
    f["b"] = (f.close - f.groupby(["symbol", "date"]).close.shift(1)) / f.atr_d
    k = pd.MultiIndex.from_arrays([f.symbol, f.date]); fl = FLAG.reindex(k)
    f = f.assign(**{c: fl[c].astype("boolean").fillna(False).to_numpy(bool) for c in FLAG.columns})
    f = f[f.liq300 | f.drop4]
    for c in ("close", "atr_d", "vwapDistPct", RC, WC, "b"): f[c] = f[c].astype("float32")
    FR.append(f.reset_index(drop=True))
F = pd.concat(FR, ignore_index=True); del FR
assert not F.date.between(*lib.LOCKED).any()
p(f"   frame rows {len(F)}, sessions {F.date.nunique()} ({F.date.min()} .. {F.date.max()})")
REG = lib.regimes(); REG.index = pd.to_datetime(REG.index).strftime("%Y-%m-%d"); REGD = REG.regime.to_dict()
mm = F.tod % 100
BOUND = mm.isin([5, 20, 35, 50]).to_numpy() & (F.tod >= 1005).to_numpy() & (F.tod <= 1450).to_numpy()
NONB = (~mm.isin([5, 20, 35, 50])).to_numpy() & (F.tod >= 1005).to_numpy() & (F.tod <= 1450).to_numpy()
L3 = F.liq300.to_numpy(); B = F.b.to_numpy()
E0 = (F.tod == 950).to_numpy(); E1 = ((F.tod <= 1100) & (F.vwapDistPct > 0)).to_numpy()
CFG = []
for kk in (0.15, 0.30):
    up, dn = (B >= kk), (B <= -kk)
    CFG.append((f"QHOUR1|CONT|k{kk}", L3 & BOUND & up, L3 & NONB & up))
    CFG.append((f"QHOUR1|REV|k{kk}", L3 & BOUND & dn, L3 & NONB & dn))
LE = F.letf.to_numpy()
for J in (4, 7):
    dj = F[f"drop{J}"].to_numpy()
    for en, em in (("E0", E0), ("E1", E1)):
        CFG.append((f"LETFDIP1|J{J}|{en}", dj & LE & em, dj & ~LE & em))
SPLIT = lambda d: np.where(d <= "2025-12-31", "TRAIN", np.where(d <= "2026-10-05", "VALID", "LATE"))
def stats(X):
    gd = X.groupby("date").r.agg(["sum", "count", "mean"])
    tot = X.r.sum(); best = gd["sum"].idxmax()
    wob = (tot - gd.loc[best, "sum"]) / max(1, len(X) - gd.loc[best, "count"])
    top2 = gd.sort_values("sum", ascending=False).head(2)
    wot2 = (tot - top2["sum"].sum()) / max(1, len(X) - top2["count"].sum())
    share = gd["sum"].max() / tot if tot > 0 else float("nan")
    return dict(n=len(X), days=len(gd), avg=X.r.mean(), dt=day_t(gd["mean"]), wob=wob, wot2=wot2, share=share, tot=tot)
# random-entry pools: production R of every 09:50..15:00 bar, per symbol-day (computed once)
okb = np.isfinite(F[RC].to_numpy(float)) & (F.atr_d.to_numpy(float) > 0)
PR = np.full(len(F), np.nan)
PR[okb] = G.prod_r(F[RC].to_numpy(float)[okb], F[WC].to_numpy(float)[okb], F.close.to_numpy(float)[okb], F.atr_d.to_numpy(float)[okb], GEO, tod=F.tod.to_numpy(float)[okb])
KEY = F.symbol + "|" + F.date
for name, sig, ctrl in CFG:
    X = G.lab_trades(F, sig, "long", GEO); X["date"] = X.date.astype(str)
    if X.empty:
        p(f"== {name}: no trades"); continue
    s = stats(X)
    p(f"== {name}: n {s['n']} sessions {s['days']} avg {s['avg']:+.3f} day-t {s['dt']:+.2f} w/o best day {s['wob']:+.3f} "
      f"w/o top2 {s['wot2']:+.3f} best-day share {s['share']:.0%} total {s['tot']:+.1f}R")
    X = X.assign(split=SPLIT(X.date), reg=X.date.map(REGD).fillna("?"))
    sp_ = {k: X[X.split == k].r for k in ("TRAIN", "VALID", "LATE")}
    p("   " + " | ".join(f"{k} n {len(v)} avg {v.mean():+.3f}" if len(v) else f"{k} n 0" for k, v in sp_.items()))
    p("   day type: " + " | ".join(f"{k} n {len(v)} ({v.date.nunique()} d) avg {v.r.mean():+.3f}" for k, v in X.groupby("reg")))
    C = G.lab_trades(F, ctrl, "long", GEO); C["date"] = C.date.astype(str); cav = C.r.mean() if len(C) else float("nan")
    p(f"   mechanism control: n {len(C)} sessions {C.date.nunique()} avg {cav:+.3f}")
    keys = set(X.symbol + "|" + X.date)
    pm = KEY.isin(keys).to_numpy() & np.isfinite(PR)
    kv = KEY[pm].to_numpy(); vv = PR[pm]  # frame order: rows of one symbol-day are contiguous
    _, start, cnt = np.unique(kv, return_index=True, return_counts=True)
    draws = np.array([vv[start + (rng.random(len(start)) * cnt).astype(int)].mean() for _ in range(NDRAW)]); pct = float((draws < X.r.mean()).mean())
    p(f"   random entry 09:50..15:00 same symbol-days ({NDRAW}): mean {draws.mean():+.3f} p90 {np.quantile(draws, .9):+.3f} -> pct {pct:.0%}")
    spm = {k: (v.mean() if len(v) else 1.0) for k, v in sp_.items()}
    ok = (s["dt"] >= TB and spm["TRAIN"] > 0 and spm["VALID"] > 0 and s["wob"] > 0 and s["wot2"] > 0 and s["share"] < .5
          and pct >= .9 and s["avg"] > cav and s["n"] >= 60)
    p(f"   PASS {name}: {ok}")
p("Educational only - not financial advice.")
(HERE / "scout_bt_out.txt").write_text("\n".join(out) + "\n")
