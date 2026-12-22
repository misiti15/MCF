"""SCOUT-1222: two LONG ideas from tonight's scout, one pre-registered grid (backlog scout-1222-momcyc1-*, scout-1222-prehol1-*).

PRE-REGISTERED 2026-12-22 (evening, market closed), before any trade below was built or scored.
Educational only - not financial advice.

MOMCYC1 - intramonth momentum cycle (source: Nathan, Suominen & Tasa 2026 working paper "Intramonth Momentum Cycle",
via Alpha Architect / WebSearch summary: most cross-sectional momentum profit is earned in the ~6 trading days before
month-end). MCF translation (intraday only, long): on the LAST 6 SESSIONS of a calendar month (from the SPY session
calendar; months whose end is not in the data are dropped), long the top decile of liquid stocks (prior-day adv20 rank
<= 1000, prior close >= $5) ranked by formation return close(<= d-30 cal) / close(<= d-L cal) - 1, both anchor closes
within 5 calendar days of their target and outside the locked block (else no rank).
  Grid: L {182 (6-1), 365 (12-1)} x entry {E0 = 09:50 bar close; E1 = first 5-min close 09:50-11:00 above VWAP} = 4.
  Controls (reported, not counted): (a) SAME rule on the other (non-window) sessions; (b) bottom-decile twin in the
  window; (c) random entry 09:50..15:00 on the same symbol-days (200 draws).
PREHOL1 - pre-holiday long (source: StockCharts ChartSchool "The pre-holiday effect", Ariel 1990 / Lakonishok-Smidt;
via WebSearch). Signal: the session is the last full session before a weekday market holiday (next session > 1
weekday later; gaps > 5 calendar days = locked block / data edge, dropped; half-day sessions (no 15:55 bar) dropped).
  Grid: universe {ETF16 = SPY QQQ IWM DIA MDY XLB XLC XLE XLF XLI XLK XLP XLRE XLU XLV XLY; LIQ300 = prior-day adv20
  rank <= 300, prior close >= $5} x entry {E0, E1} = 4.  Controls: same universe+entry on all other sessions; random entry.
Both: lab geometry t1s1 long, one trade per symbol-day, flat 15:55, production + time-of-day costs (G.lab_trades).
Configs counted: 8. Bar day-t >= round(max(1.35, 0.9 x t_req(8)), 3).
Data: E2 2-year screen = lab frames + daily bars (research/history2y/lib.py, read-only); locked block 2024-11-01..2025-02-28
never read (lib.months() / lib.daily() exclude it; asserted).
Pass: day-t >= bar; TRAIN (<= 2025-12-31) and VALID (2026-01..10-05) avg > 0 (where n > 0); avg w/o best day > 0 and
w/o top 2 > 0; best-day share < 50%; random pct >= 90%; avg > the other-sessions control; n >= 60.
Reported also: up / flat / down day split (lib.regimes, session median open->close; descriptive only).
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
NDRAW = 200; rng = np.random.default_rng(20261222)
TB = round(max(1.35, 0.9 * G.t_required(8)), 3)
ETF = ["SPY", "QQQ", "IWM", "DIA", "MDY", "XLB", "XLC", "XLE", "XLF", "XLI", "XLK", "XLP", "XLRE", "XLU", "XLV", "XLY"]
GEO = "t1s1"
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(out[-1], flush=True)

D = lib.daily(); assert not D.date.astype(str).between(*lib.LOCKED).any()
D["date"] = pd.to_datetime(D.date); D = D.sort_values(["symbol", "date"]).reset_index(drop=True)
D["padv"] = D.groupby("symbol").adv20.shift(1); D["pclose"] = D.groupby("symbol").close.shift(1)
D["pdate"] = D.groupby("symbol").date.shift(1)
D.loc[(D.date - D.pdate).dt.days > 5, ["padv", "pclose"]] = np.nan
D["arank"] = D.groupby("date").padv.rank(ascending=False)
liq = (D.pclose >= 5)
# formation return anchors via merge_asof
def anchor(days):
    q = D[["symbol", "date"]].copy(); q["tgt"] = q.date - pd.Timedelta(days=days)
    q = q.sort_values("tgt")
    ref = D[["symbol", "date", "close"]].rename(columns={"date": "adate", "close": "aclose"}).sort_values("adate")
    m = pd.merge_asof(q, ref, left_on="tgt", right_on="adate", by="symbol", direction="backward")
    m.loc[(m.tgt - m.adate).dt.days > 5, "aclose"] = np.nan
    return m.set_index(["symbol", "date"]).aclose
a30 = anchor(30)
idx = pd.MultiIndex.from_frame(D[["symbol", "date"]])
for L in (182, 365):
    aL = anchor(L)
    D[f"mom{L}"] = (a30.reindex(idx).to_numpy() / aL.reindex(idx).to_numpy()) - 1
    elig = liq & (D.arank <= 1000) & D[f"mom{L}"].notna()
    pr = D[f"mom{L}"].where(elig).groupby(D.date).rank(pct=True)
    D[f"top{L}"] = elig & (pr > 0.9); D[f"bot{L}"] = elig & (pr <= 0.1)
D["liq300"] = liq & (D.arank <= 300)
# session calendar
S = pd.Series(sorted(D[D.symbol == "SPY"].date.unique()))
nxt = S.shift(-1)
bd_between = [np.busday_count((a + pd.Timedelta(days=1)).date(), b.date()) if pd.notna(b) else -1 for a, b in zip(S, nxt)]
gapc = (nxt - S).dt.days
PREHOL = set(S[(np.array(bd_between) >= 1) & (gapc <= 5)].dt.strftime("%Y-%m-%d"))
ym = S.dt.strftime("%Y-%m"); WIN = set()
last_full = ym.iloc[-1]  # data's last month may be incomplete -> drop it
for m, g in S.groupby(ym):
    if m == last_full or m == "2024-10":
        continue  # 2024-10 end abuts the locked block (its last sessions are fine but kept out for symmetry? no: keep)
    WIN |= set(g.sort_values().iloc[-6:].dt.strftime("%Y-%m-%d"))
# 2024-10: its month-end is in the data (10-31 is the last open session before the block) -> include
g = S[ym == "2024-10"]; WIN |= set(g.sort_values().iloc[-6:].dt.strftime("%Y-%m-%d"))
D["date"] = D.date.dt.strftime("%Y-%m-%d")
p(f"SCOUT-1222 | E2 2-year screen (lab frames + daily bars + gates), production + TOD costs | configs 8 (bar {TB}) | "
  f"geometry {GEO} long only | locked block not read | pre-holiday sessions {len(PREHOL)} | month-end window sessions {len(WIN)}")
p("   pre-holiday sessions (before half-day drop): " + ", ".join(sorted(PREHOL)))
keep = D[(D.top182 | D.top365 | D.bot182 | D.bot365 | D.liq300 | D.symbol.isin(ETF))]
FLAG = keep.set_index(["symbol", "date"])[["top182", "top365", "bot182", "bot365", "liq300"]]
SYMS = set(keep.symbol)
cols = ["symbol", "date", "tod", "close", "atr_d", "vwapDistPct", f"r_long_{GEO}", f"win_long_{GEO}"]
FR = []
for mth in lib.months():
    assert mth not in lib.LOCKED_MONTHS
    f = lib.load_month(mth, columns=cols); f["date"] = f.date.astype(str); f["symbol"] = f.symbol.astype(str)
    f = f[f.symbol.isin(SYMS) & (f.tod >= 950)]
    k = pd.MultiIndex.from_arrays([f.symbol, f.date])
    fl = FLAG.reindex(k)
    f = f.assign(**{c: fl[c].astype("boolean").fillna(False).to_numpy(bool) for c in FLAG.columns})
    f["etf"] = f.symbol.isin(ETF)
    f = f[f[["top182", "top365", "bot182", "bot365", "liq300", "etf"]].any(axis=1)]
    FR.append(f.reset_index(drop=True))
F = pd.concat(FR, ignore_index=True); del FR
assert not F.date.between(*lib.LOCKED).any()
# FIX (after the first run, before any PREHOL1 trade was scored: it scored 0 sessions): lab frames end at tod 1500 on
# every session, so "no 15:55 bar" cannot detect a half day; use the NYSE early-close list for the open window instead.
half = {"2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}
PREHOL_F = PREHOL - half
p(f"   half-day pre-holiday sessions dropped: {sorted(PREHOL & half)} -> scored pre-holiday sessions {len(PREHOL_F & set(F.date))}")
F["win"] = F.date.isin(WIN); F["preh"] = F.date.isin(PREHOL_F)
REG = lib.regimes(); REG.index = pd.to_datetime(REG.index).strftime("%Y-%m-%d"); REGD = REG.regime.to_dict()
EM = {"E0": (F.tod == 950), "E1": (F.tod <= 1100) & (F.vwapDistPct > 0)}
CFG = []
for L in (182, 365):
    for e in ("E0", "E1"):
        CFG.append((f"MOMCYC1|L{L}|{e}", F[f"top{L}"] & F.win, e, [(f"ctrl-other-sessions", F[f"top{L}"] & ~F.win),
                                                                   ("ctrl-bottom-decile", F[f"bot{L}"] & F.win)]))
for u in ("ETF16", "LIQ300"):
    um = F.etf if u == "ETF16" else F.liq300
    for e in ("E0", "E1"):
        CFG.append((f"PREHOL1|{u}|{e}", um & F.preh, e, [("ctrl-other-sessions", um & ~F.preh)]))
SPLIT = lambda d: np.where(d <= "2025-12-31", "TRAIN", np.where(d <= "2026-10-05", "VALID", "LATE"))
def stats(X):
    gd = X.groupby("date").r.agg(["sum", "count", "mean"])
    tot = X.r.sum(); best = gd["sum"].idxmax()
    wob = (tot - gd.loc[best, "sum"]) / max(1, len(X) - gd.loc[best, "count"])
    top2 = gd.sort_values("sum", ascending=False).head(2)
    wot2 = (tot - top2["sum"].sum()) / max(1, len(X) - top2["count"].sum())
    share = gd["sum"].max() / tot if tot > 0 else float("nan")
    return dict(n=len(X), days=len(gd), avg=X.r.mean(), dt=day_t(gd["mean"]), wob=wob, wot2=wot2, share=share, tot=tot)
def line(name, X):
    s = stats(X)
    p(f"== {name}: n {s['n']} sessions {s['days']} avg {s['avg']:+.3f} day-t {s['dt']:+.2f} w/o best day {s['wob']:+.3f} "
      f"w/o top2 {s['wot2']:+.3f} best-day share {s['share']:.0%} total {s['tot']:+.1f}R")
    return s
for name, sig, e, ctrls in CFG:
    m = (sig & EM[e]).to_numpy()
    X = G.lab_trades(F, m, "long", GEO); X["date"] = X.date.astype(str)
    if X.empty:
        p(f"== {name}: no trades"); continue
    s = line(name, X)
    X = X.assign(split=SPLIT(X.date), reg=X.date.map(REGD).fillna("?"))
    sp_ = {k: X[X.split == k].r for k in ("TRAIN", "VALID", "LATE")}
    p("   " + " | ".join(f"{k} n {len(v)} avg {v.mean():+.3f}" if len(v) else f"{k} n 0" for k, v in sp_.items()))
    p("   day type: " + " | ".join(f"{k} n {len(v)} ({v.date.nunique()} d) avg {v.r.mean():+.3f}" for k, v in X.groupby("reg")))
    cav = {}
    for cn, cm in ctrls:
        C = G.lab_trades(F, (cm & EM[e]).to_numpy(), "long", GEO); C["date"] = C.date.astype(str)
        cav[cn] = C.r.mean() if len(C) else float("nan")
        p(f"   {cn}: n {len(C)} sessions {C.date.nunique()} avg {cav[cn]:+.3f}")
    keys = set(zip(X.symbol, X.date))
    pm = np.array([k in keys for k in zip(F.symbol, F.date)]) & (F.tod <= 1500).to_numpy() & np.isfinite(F[f"r_long_{GEO}"].to_numpy(float)) & (F.atr_d.to_numpy(float) > 0)
    sub = F[pm]
    pr = G.prod_r(sub[f"r_long_{GEO}"], sub[f"win_long_{GEO}"], sub.close, sub.atr_d, GEO, tod=sub.tod.to_numpy(float))
    grp = pd.Series(pr).groupby([sub.symbol.to_numpy(), sub.date.to_numpy()]).apply(np.asarray).to_dict()
    kk = [k for k in zip(X.symbol, X.date) if k in grp]
    draws = np.array([np.mean([rng.choice(grp[k]) for k in kk]) for _ in range(NDRAW)]); pct = float((draws < X.r.mean()).mean())
    p(f"   random entry 09:50..15:00 same symbol-days ({NDRAW}): mean {draws.mean():+.3f} p90 {np.quantile(draws, .9):+.3f} -> pct {pct:.0%}")
    spm = {k: (v.mean() if len(v) else 1.0) for k, v in sp_.items()}
    ok = (s["dt"] >= TB and spm["TRAIN"] > 0 and spm["VALID"] > 0 and s["wob"] > 0 and s["wot2"] > 0 and s["share"] < .5
          and pct >= .9 and s["avg"] > cav["ctrl-other-sessions"] and s["n"] >= 60)
    p(f"   PASS {name}: {ok}")
p("Educational only - not financial advice.")
(HERE / "scout_bt_out.txt").write_text("\n".join(out) + "\n")
