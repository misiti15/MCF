"""SCOUT-1230: one idea from tonight's scout, one pre-registered grid (backlog scout-1230-stresscont1-*).

PRE-REGISTERED 2026-12-30 (evening, after the close), before any trade below was built or scored.
Educational only - not financial advice.

STRESSCONT1 - large-cap 15-minute continuation under market stress (source: Baule, Schlie & Zhou, CESA WP 14, "Term
Structure of Intraday Return Autocorrelations", read via a WebSearch summary: US intraday return autocorrelation is
mostly negative and most negative at 15 minutes, BUT turns to continuation in larger stocks during market stress and in
the first half hour). The reversal arm is backlog MIDREV1 (small names, calm tape, untested); this is the opposite arm.
MCF translation (intraday, 10:05-15:00, flat 15:55): universe LARGE = prior close >= $5 and prior-day adv20 rank <= 200.
  e15 = stock 15-minute return (fromOpen now - fromOpen 3 bars ago, %) - SPY 15-minute return (spy_fo difference, %).
  thr = 1.5 x (atr_d / close x 100) / sqrt(26)   (15-minute ATR-equivalent, same scaling as MIDREV1).
  LONG  arm: first bar with e15 >= +thr and price above VWAP.      SHORT arm: first bar with e15 <= -thr and below VWAP.
  Stress S1 (session, known at 09:50 - owner's 09:50 anchor): |spy_fo at the 09:50 bar| >= 0.50%.
  Stress S2 (bar): spy_fo <= -0.75% at the trigger bar (index down hard on the day).
  Grid: stress {S1, S2} x side {long, short} = 4 configs.
  Mechanism controls (both are gates): (A) the SAME rule and universe on NON-stress sessions / bars; (B) the SAME rule
  under the same stress on SMALLER names (prior-day adv20 rank 601..1000) - the paper says continuation is a large-cap,
  stress-only effect, so the config must beat both.
Lab geometry t1s1, one trade per symbol-day, flat 15:55, production + time-of-day costs (G.lab_trades; shorts carry no
extra borrow charge here - large caps, intraday; noted). Configs counted: 4. Bar day-t >= round(max(1.35, 0.9 x t_req(4)), 3).
Data: E2 2-year screen = lab frames + context + daily bars (research/history2y/lib.py, read-only); locked block
2024-11-01..2025-02-28 never read (lib.months() / lib.daily() exclude it; asserted).
Pass (all): day-t >= bar; TRAIN (<= 2025-12-31) and VALID (2026-01..10-05) avg > 0; avg w/o best day > 0 and w/o top 2 > 0;
best-day share < 50%; random-entry pct >= 90% (200 draws, 09:50..15:00, same symbol-days, same side); avg > control A and
> control B; n >= 60. Reported also: up / flat / down day split (lib.regimes; descriptive only).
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
NDRAW = 200; rng = np.random.default_rng(20261230)
TB = round(max(1.35, 0.9 * G.t_required(4)), 3)
GEO = "t1s1"
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(out[-1], flush=True)

D = lib.daily(); assert not D.date.astype(str).between(*lib.LOCKED).any()
D["date"] = pd.to_datetime(D.date); D = D.sort_values(["symbol", "date"]).reset_index(drop=True)
g = D.groupby("symbol")
D["padv"] = g.adv20.shift(1); D["pclose"] = g.close.shift(1); D["pdate"] = g.date.shift(1)
D.loc[(D.date - D.pdate).dt.days > 5, ["padv", "pclose"]] = np.nan
D["arank"] = D.groupby("date").padv.rank(ascending=False)
D["large"] = (D.pclose >= 5) & (D.arank <= 200)
D["small"] = (D.pclose >= 5) & (D.arank >= 601) & (D.arank <= 1000)
D["date"] = D.date.dt.strftime("%Y-%m-%d")
keep = D[D.large | D.small]
FLAG = keep.set_index(["symbol", "date"])[["large", "small"]]
SYMS = set(keep.symbol)
p(f"SCOUT-1230 | E2 2-year screen (lab frames + context + daily bars + gates), production + TOD costs | configs 4 (bar {TB}) | geometry {GEO} | locked block not read")
cols = ["symbol", "date", "tod", "close", "atr_d", "vwapDistPct", "fromOpen"] + [f"{k}_{s}_{GEO}" for k in ("r", "win") for s in ("long", "short")]
FR = []
for mth in lib.months():
    assert mth not in lib.LOCKED_MONTHS
    f = lib.load_month(mth, columns=cols, context=True)[cols + ["spy_fo"]]
    f["date"] = f.date.astype(str); f["symbol"] = f.symbol.astype(str)
    f = f[f.symbol.isin(SYMS)]
    fl = FLAG.reindex(pd.MultiIndex.from_arrays([f.symbol, f.date]))
    f = f.assign(large=fl.large.astype("boolean").fillna(False).to_numpy(bool), small=fl.small.astype("boolean").fillna(False).to_numpy(bool))
    f = f[f.large | f.small].copy()
    mins = (f.tod // 100) * 60 + f.tod % 100
    gk = [f.symbol, f.date]
    ok3 = (mins - mins.groupby(gk).shift(3)) == 15
    f["s15"] = (f.fromOpen - f.fromOpen.groupby(gk).shift(3)).where(ok3)
    f["m15"] = (f.spy_fo - f.spy_fo.groupby(gk).shift(3)).where(ok3)
    s950 = f[f.tod == 950].drop_duplicates("date").set_index("date").spy_fo
    f["spy950"] = f.date.map(s950)
    for c in cols[3:] + ["spy_fo", "s15", "m15", "spy950"]: f[c] = f[c].astype("float32")
    FR.append(f.reset_index(drop=True))
F = pd.concat(FR, ignore_index=True); del FR
assert not F.date.between(*lib.LOCKED).any()
p(f"   frame rows {len(F)}, sessions {F.date.nunique()} ({F.date.min()} .. {F.date.max()}); fromOpen abs median {F.fromOpen.abs().median():.3f} (percent units expected)")
REG = lib.regimes(); REG.index = pd.to_datetime(REG.index).strftime("%Y-%m-%d"); REGD = REG.regime.to_dict()
e15 = (F.s15 - F.m15).to_numpy(float)
thr = 1.5 * (F.atr_d / F.close * 100).to_numpy(float) / np.sqrt(26)
WIN = ((F.tod >= 1005) & (F.tod <= 1500)).to_numpy()
VW = F.vwapDistPct.to_numpy(float)
SIG = {"long": WIN & (e15 >= thr) & (VW > 0), "short": WIN & (e15 <= -thr) & (VW < 0)}
S1 = (F.spy950.abs() >= 0.50).to_numpy(); S1n = (F.spy950.abs() < 0.50).to_numpy()
S2 = (F.spy_fo <= -0.75).to_numpy(); S2n = (F.spy_fo > -0.75).to_numpy()
LG = F.large.to_numpy(); SM = F.small.to_numpy()
p(f"   stress sessions S1 {F.date[S1].nunique()} of {F.date.nunique()}; sessions with any S2 bar {F.date[S2 & WIN].nunique()}")
CFG = [(f"STRESSCONT1|{sn}|{side}", LG & st & SIG[side], LG & nst & SIG[side], SM & st & SIG[side], side)
       for sn, st, nst in (("S1", S1, S1n), ("S2", S2, S2n)) for side in ("long", "short")]
SPLIT = lambda d: np.where(d <= "2025-12-31", "TRAIN", np.where(d <= "2026-10-05", "VALID", "LATE"))
def stats(X):
    gd = X.groupby("date").r.agg(["sum", "count", "mean"])
    tot = X.r.sum(); best = gd["sum"].idxmax()
    wob = (tot - gd.loc[best, "sum"]) / max(1, len(X) - gd.loc[best, "count"])
    top2 = gd.sort_values("sum", ascending=False).head(2)
    wot2 = (tot - top2["sum"].sum()) / max(1, len(X) - top2["count"].sum())
    share = gd["sum"].max() / tot if tot > 0 else float("nan")
    return dict(n=len(X), days=len(gd), avg=X.r.mean(), dt=day_t(gd["mean"]), wob=wob, wot2=wot2, share=share, tot=tot)
PRS = {}
for side in ("long", "short"):
    RC, WC = f"r_{side}_{GEO}", f"win_{side}_{GEO}"
    okb = np.isfinite(F[RC].to_numpy(float)) & (F.atr_d.to_numpy(float) > 0) & (F.tod <= 1500).to_numpy()
    PR = np.full(len(F), np.nan)
    PR[okb] = G.prod_r(F[RC].to_numpy(float)[okb], F[WC].to_numpy(float)[okb], F.close.to_numpy(float)[okb], F.atr_d.to_numpy(float)[okb], GEO, tod=F.tod.to_numpy(float)[okb])
    PRS[side] = PR
KEY = F.symbol + "|" + F.date
for name, sig, ctrlA, ctrlB, side in CFG:
    X = G.lab_trades(F, sig, side, GEO); X["date"] = X.date.astype(str)
    if X.empty:
        p(f"== {name}: no trades"); continue
    s = stats(X)
    p(f"== {name}: n {s['n']} sessions {s['days']} avg {s['avg']:+.3f} day-t {s['dt']:+.2f} w/o best day {s['wob']:+.3f} "
      f"w/o top2 {s['wot2']:+.3f} best-day share {s['share']:.0%} total {s['tot']:+.1f}R")
    X = X.assign(split=SPLIT(X.date), reg=X.date.map(REGD).fillna("?"))
    sp_ = {k: X[X.split == k].r for k in ("TRAIN", "VALID", "LATE")}
    p("   " + " | ".join(f"{k} n {len(v)} avg {v.mean():+.3f}" if len(v) else f"{k} n 0" for k, v in sp_.items()))
    p("   day type: " + " | ".join(f"{k} n {len(v)} ({v.date.nunique()} d) avg {v.r.mean():+.3f}" for k, v in X.groupby("reg")))
    cav = {}
    for cn, cm, lab in (("A", ctrlA, "same rule, large caps, NON-stress"), ("B", ctrlB, "same rule + stress, smaller names (rank 601-1000)")):
        C = G.lab_trades(F, cm, side, GEO); C["date"] = C.date.astype(str); cav[cn] = C.r.mean() if len(C) else float("nan")
        p(f"   control {cn} ({lab}): n {len(C)} sessions {C.date.nunique()} avg {cav[cn]:+.3f}")
    keys = set(X.symbol + "|" + X.date); PR = PRS[side]
    pm = KEY.isin(keys).to_numpy() & np.isfinite(PR)
    kv = KEY[pm].to_numpy(); vv = PR[pm]
    _, start, cnt = np.unique(kv, return_index=True, return_counts=True)
    draws = np.array([vv[start + (rng.random(len(start)) * cnt).astype(int)].mean() for _ in range(NDRAW)]); pct = float((draws < X.r.mean()).mean())
    p(f"   random entry 09:50..15:00 same symbol-days, same side ({NDRAW}): mean {draws.mean():+.3f} p90 {np.quantile(draws, .9):+.3f} -> pct {pct:.0%}")
    spm = {k: (v.mean() if len(v) else 1.0) for k, v in sp_.items()}
    ok = (s["dt"] >= TB and spm["TRAIN"] > 0 and spm["VALID"] > 0 and s["wob"] > 0 and s["wot2"] > 0 and s["share"] < .5
          and pct >= .9 and s["avg"] > cav["A"] and s["avg"] > cav["B"] and s["n"] >= 60)
    p(f"   PASS {name}: {ok}")
p("Educational only - not financial advice.")
(HERE / "scout_bt_out.txt").write_text("\n".join(out) + "\n")
