"""SCOUT-1224: one LONG idea from tonight's scout, one pre-registered grid (backlog scout-1224-brkgap1-*).

PRE-REGISTERED 2026-12-24 (evening, after the half-day close), before any trade below was built or scored.
Educational only - not financial advice.

BRKGAP1 - breakaway gap long (source: Nasdaq/Zacks "Breakaway Gap: Why it's the Top Setup of 2026" - a gap ABOVE prior
resistance at the start of a move, a.k.a. "buyable gap" / episodic pivot; intraday timing from StockCharts ChartSchool gap
strategies: buy a break of the first-hour high after 10:30 for stocks opening above resistance). MCF translation
(intraday, long, CAPTURE / gap-up days): universe = prior close >= $5, prior-day adv20 rank <= 1000. Breakaway day =
official open >= prior close x (1 + g) AND open > the highest daily HIGH of the prior 20 sessions (range break at the open).
  Entry E0: the 09:50 bar close, if the gap is holding (fromOpen > 0) and price is above VWAP.
  Entry E1: first bar 10:35..11:30 whose close is above the high of day as of the 10:30 bar (first-hour-high break) and
            above VWAP (hod = close + dist_hod_atr x atr_d).
  Grid: g {2%, 4%} x entry {E0, E1} = 4 configs.
  Mechanism control (gate): the SAME rule on gap-ups of >= g whose open stays AT OR BELOW the prior 20-day high
  (ordinary gap-and-go, no range break) - the breakaway claim is that the range break is what matters.
Lab geometry t1s1 long, one trade per symbol-day, flat 15:55, production + time-of-day costs (G.lab_trades). Configs
counted: 4. Bar day-t >= round(max(1.35, 0.9 x t_req(4)), 3).
Data: E2 2-year screen = lab frames + daily bars (research/history2y/lib.py, read-only); locked block 2024-11-01..2025-02-28
never read (lib.months() / lib.daily() exclude it; asserted).
Pass (all): day-t >= bar; TRAIN (<= 2025-12-31) and VALID (2026-01..10-05) avg > 0; avg w/o best day > 0 and w/o top 2 > 0;
best-day share < 50%; random-entry pct >= 90% (200 draws, 09:50..15:00, same symbol-days); avg > the mechanism control;
n >= 60. Reported also: up / flat / down day split (lib.regimes; descriptive only).
Usage: python scout_bt.py -> scout_bt_out.txt
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; WT = HERE.parents[2]
sys.path.insert(0, str(WT)); sys.path.insert(0, str(WT / "research/history2y"))
import lib  # noqa: E402
from mcf.research import gates as G  # noqa: E402
from mcf.analytics.robust import day_t  # noqa: E402
lib.DATA = Path("/home/user/MCF/research/history2y/data")  # read-only
NDRAW = 200; rng = np.random.default_rng(20261224)
TB = round(max(1.35, 0.9 * G.t_required(4)), 3)
GEO = "t1s1"; RC, WC = f"r_long_{GEO}", f"win_long_{GEO}"
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(out[-1], flush=True)

D = lib.daily(); assert not D.date.astype(str).between(*lib.LOCKED).any()
D["date"] = pd.to_datetime(D.date); D = D.sort_values(["symbol", "date"]).reset_index(drop=True)
g = D.groupby("symbol")
D["padv"] = g.adv20.shift(1); D["pclose"] = g.close.shift(1); D["pdate"] = g.date.shift(1)
D["hi20"] = g.high.transform(lambda s: s.shift(1).rolling(20, min_periods=20).max())
D["pdate20"] = g.date.shift(20)
D.loc[(D.date - D.pdate).dt.days > 5, ["padv", "pclose"]] = np.nan
D.loc[(D.date - D.pdate20).dt.days > 40, "hi20"] = np.nan  # a 20-session window must not span the locked gap
D["arank"] = D.groupby("date").padv.rank(ascending=False)
D["gapd"] = D.open / D.pclose - 1
base = (D.pclose >= 5) & (D.arank <= 1000) & D.hi20.notna()
for G_ in (2, 4):
    up = base & (D.gapd >= G_ / 100)
    D[f"brk{G_}"] = up & (D.open > D.hi20); D[f"ctl{G_}"] = up & (D.open <= D.hi20)
D["date"] = D.date.dt.strftime("%Y-%m-%d")
FC = ["brk2", "ctl2", "brk4", "ctl4"]
keep = D[D.brk2 | D.ctl2]
FLAG = keep.set_index(["symbol", "date"])[FC]
SYMS = set(keep.symbol)
p(f"SCOUT-1224 | E2 2-year screen (lab frames + daily bars + gates), production + TOD costs | configs 4 (bar {TB}) | geometry {GEO} long only | locked block not read")
p("   symbol-days: " + " | ".join(f"{c} {int(keep[c].sum())}" for c in FC))
cols = ["symbol", "date", "tod", "close", "atr_d", "vwapDistPct", "fromOpen", "dist_hod_atr", RC, WC]
FR = []
for mth in lib.months():
    assert mth not in lib.LOCKED_MONTHS
    f = lib.load_month(mth, columns=cols); f["date"] = f.date.astype(str); f["symbol"] = f.symbol.astype(str)
    f = f[f.symbol.isin(SYMS)]
    k = pd.MultiIndex.from_arrays([f.symbol, f.date]); fl = FLAG.reindex(k)
    f = f.assign(**{c: fl[c].astype("boolean").fillna(False).to_numpy(bool) for c in FC})
    f = f[f.brk2 | f.ctl2].copy()
    f["hod"] = f.close + f.dist_hod_atr * f.atr_d
    h = f[f.tod == 1030].set_index(["symbol", "date"]).hod
    f["hod1030"] = h.reindex(pd.MultiIndex.from_arrays([f.symbol, f.date])).to_numpy()
    for c in ("close", "atr_d", "vwapDistPct", "fromOpen", RC, WC): f[c] = f[c].astype("float32")
    FR.append(f.reset_index(drop=True))
F = pd.concat(FR, ignore_index=True); del FR
assert not F.date.between(*lib.LOCKED).any()
p(f"   frame rows {len(F)}, sessions {F.date.nunique()} ({F.date.min()} .. {F.date.max()})")
REG = lib.regimes(); REG.index = pd.to_datetime(REG.index).strftime("%Y-%m-%d"); REGD = REG.regime.to_dict()
VW = (F.vwapDistPct > 0).to_numpy()
E0 = (F.tod == 950).to_numpy() & (F.fromOpen > 0).to_numpy() & VW
E1 = ((F.tod >= 1035) & (F.tod <= 1130)).to_numpy() & (F.close > F.hod1030).to_numpy() & VW
CFG = []
for G_ in (2, 4):
    for en, em in (("E0", E0), ("E1", E1)):
        CFG.append((f"BRKGAP1|g{G_}|{en}", F[f"brk{G_}"].to_numpy() & em, F[f"ctl{G_}"].to_numpy() & em))
SPLIT = lambda d: np.where(d <= "2025-12-31", "TRAIN", np.where(d <= "2026-10-05", "VALID", "LATE"))
def stats(X):
    gd = X.groupby("date").r.agg(["sum", "count", "mean"])
    tot = X.r.sum(); best = gd["sum"].idxmax()
    wob = (tot - gd.loc[best, "sum"]) / max(1, len(X) - gd.loc[best, "count"])
    top2 = gd.sort_values("sum", ascending=False).head(2)
    wot2 = (tot - top2["sum"].sum()) / max(1, len(X) - top2["count"].sum())
    share = gd["sum"].max() / tot if tot > 0 else float("nan")
    return dict(n=len(X), days=len(gd), avg=X.r.mean(), dt=day_t(gd["mean"]), wob=wob, wot2=wot2, share=share, tot=tot)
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
    p(f"   mechanism control (gap-up inside the 20-day range): n {len(C)} sessions {C.date.nunique()} avg {cav:+.3f}")
    keys = set(X.symbol + "|" + X.date)
    pm = KEY.isin(keys).to_numpy() & np.isfinite(PR)
    kv = KEY[pm].to_numpy(); vv = PR[pm]
    _, start, cnt = np.unique(kv, return_index=True, return_counts=True)
    draws = np.array([vv[start + (rng.random(len(start)) * cnt).astype(int)].mean() for _ in range(NDRAW)]); pct = float((draws < X.r.mean()).mean())
    p(f"   random entry 09:50..15:00 same symbol-days ({NDRAW}): mean {draws.mean():+.3f} p90 {np.quantile(draws, .9):+.3f} -> pct {pct:.0%}")
    spm = {k: (v.mean() if len(v) else 1.0) for k, v in sp_.items()}
    ok = (s["dt"] >= TB and spm["TRAIN"] > 0 and spm["VALID"] > 0 and s["wob"] > 0 and s["wot2"] > 0 and s["share"] < .5
          and pct >= .9 and s["avg"] > cav and s["n"] >= 60)
    p(f"   PASS {name}: {ok}")
p("Educational only - not financial advice.")
(HERE / "scout_bt_out.txt").write_text("\n".join(out) + "\n")
