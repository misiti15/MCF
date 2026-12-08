"""SCOUT-1208 MAC10: 10:00 macro-release surprise continuation in index / sector ETFs (backlog scout-1208-mac10-*).

PRE-REGISTERED 2026-12-08 (evening, market closed), before any trade below was built or scored.
Educational only - not financial advice.
Source: WebSearch 2026-12-08 -> CXO Advisory "Trade the ten o'clock news" (summary of a study on S&P / Nasdaq / Dow
index futures 2001-2010: 10:00 macro releases explain ~48-56% of 10:00-10:01 jump returns; Consumer Confidence and ISM
the largest; 10:01-10:02 entries in the surprise direction profitable before costs) + Quantocracy 12-08 list (Fx2Owl
"Trading the news: is the move really over in 30 minutes?", FX). MCF translation, not the study's spec (MCF trades
5-minute bars, entries >= 09:50, flat 15:55, so this asks whether the surprise move CONTINUES after 10:05).
Release calendar (rule-based, no external data; approximate by design, stated in the notes):
  ISM manufacturing = 1st trading session of the month; ISM services = 3rd trading session of the month;
  Conference Board consumer confidence = last Tuesday of the month (if a trading session).
Signal: SPY 10:00-10:05 bar return b = close(tod 1005) / close(tod 1000) - 1 on a release session; |b| >= thr.
Trade: at the 1005 bar close, each ETF in the universe whose own 10:00-10:05 bar moved in the same direction as SPY's
is entered in that direction (long if b > 0, short if b < 0). One trade per symbol-day. Lab geometry exits, flat 15:55,
production + time-of-day costs (G.lab_trades). Longs and shorts are also reported separately (MCF prefers longs).
Universe (16 ETFs, no leveraged twins): SPY QQQ IWM DIA MDY XLB XLC XLE XLF XLI XLK XLP XLRE XLU XLV XLY.
Grid (4 configs): thr {0.10%, 0.20%} x exit {t1s05, t1s1}. Testing bar t >= 0.9 x max(1.5, t_req(4)) = 1.499 (as earlier
scout runs). Configs counted: 4.
Controls (reported, not counted): (a) NON-RELEASE twin: the same rule on every other session (does the release matter?);
(b) random entry: same symbol-days and side, random bar from 1005 to 15:00 (200 draws) - pass needs >= 90th pct.
Data: lab frames (2-year, research/history2y/lib.py, read-only); locked block 2024-11-01..2025-02-28 never read
(lib.months() exclude it; asserted).
Pass: day-clustered t >= bar; TRAIN (<= 2025-12-31) and VALID (2026-01..10-05) avg R > 0; avg R w/o best day > 0 and
w/o top 2 days > 0; best-day share < 50%; random pct >= 90%; release-day avg R > non-release twin; n >= 60.
Usage: PYTHONPATH=<worktree> python mac10_bt.py -> mac10_bt_out.txt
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
NDRAW = 200; rng = np.random.default_rng(20261208)
TB = round(max(1.35, 0.9 * G.t_required(4)), 3)
UNI = ["SPY", "QQQ", "IWM", "DIA", "MDY", "XLB", "XLC", "XLE", "XLF", "XLI", "XLK", "XLP", "XLRE", "XLU", "XLV", "XLY"]
CFG = [(0.10, "t1s05"), (0.20, "t1s05"), (0.10, "t1s1"), (0.20, "t1s1")]
cols = ["symbol", "date", "tod", "close", "atr_d"] + [f"{a}_{s}_{g}" for g in ("t1s1", "t1s05") for s in ("long", "short") for a in ("r", "win")]
FR = []
for mth in lib.months():
    assert mth not in lib.LOCKED_MONTHS
    f = lib.load_month(mth, columns=cols); f["date"] = f.date.astype(str); f["symbol"] = f.symbol.astype(str)
    FR.append(f[f.symbol.isin(UNI)].reset_index(drop=True))
F = pd.concat(FR, ignore_index=True); del FR
assert not F.date.between(*lib.LOCKED).any()
# release calendar from the trading sessions present (SPY rows)
sess = sorted(F[F.symbol == "SPY"].date.unique()); S = pd.DataFrame({"date": sess}); S["dt"] = pd.to_datetime(S.date)
S["ym"] = S.date.str[:7]; S["k"] = S.groupby("ym").cumcount() + 1
S["lasttue"] = S.dt.dt.weekday.eq(1) & ((S.dt + pd.Timedelta(days=7)).dt.month != S.dt.dt.month)
# months cut by the locked block / data edges: only months whose 1st session is the first trading day are labelled ISM
first_ok = S.groupby("ym").dt.transform("min").dt.day <= 3
S["rel"] = np.where(first_ok & (S.k == 1), "ISM-M", np.where(first_ok & (S.k == 3), "ISM-S", np.where(S.lasttue, "CB-CONF", "")))
REL = dict(zip(S.date, S.rel))
# 10:00-10:05 bar return per symbol-day
c = F[F.tod.isin([1000, 1005])].pivot_table(index=["symbol", "date"], columns="tod", values="close")
b = (c[1005] / c[1000] - 1).rename("b").reset_index()
spy = b[b.symbol == "SPY"].set_index("date").b
F = F.merge(b, on=["symbol", "date"], how="left"); F["spyb"] = F.date.map(spy); F["rel"] = F.date.map(REL).fillna("")
TR, POOL = [], []
for thr, geo in CFG:
    for kind in ("MAC10", "CTRL-nonrel"):
        relm = (F.rel != "") if kind == "MAC10" else (F.rel == "")
        for side, sg in (("long", 1), ("short", -1)):
            m = ((F.tod == 1005) & relm & (sg * F.spyb >= thr / 100) & (sg * F.b > 0)).to_numpy()
            t = G.lab_trades(F, m, side, geo); t["date"] = t.date.astype(str); t["side"] = side
            t["cfg"] = f"{kind}|thr{thr}|{geo}"; TR.append(t)
            if kind != "MAC10":
                continue
            keys = set(zip(t.symbol, t.date))
            pm = np.array([k in keys for k in zip(F.symbol, F.date)]) & (F.tod >= 1005).to_numpy() & (F.tod <= 1500).to_numpy() \
                & np.isfinite(F[f"r_{side}_{geo}"].to_numpy(float))
            s = F[pm]
            pr = G.prod_r(s[f"r_{side}_{geo}"], s[f"win_{side}_{geo}"], s.close, s.atr_d, geo, tod=s.tod.to_numpy(float))
            POOL.append(pd.DataFrame({"cfg": t.cfg.iloc[0] if len(t) else "", "side": side, "symbol": s.symbol.to_numpy(), "date": s.date.to_numpy(), "pr": pr}))
TR = pd.concat(TR, ignore_index=True); P = pd.concat(POOL, ignore_index=True)
assert not TR.date.between(*lib.LOCKED).any()
SPLIT = lambda d: np.where(d <= "2025-12-31", "TRAIN", np.where(d <= "2026-10-05", "VALID", "LATE"))
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(out[-1], flush=True)
nrel = {k: int((S.rel == k).sum()) for k in ("ISM-M", "ISM-S", "CB-CONF")}
p(f"SCOUT-1208 MAC10 | E2 2-year screen (lab frames + gates), production + TOD costs | configs 4 (bar {TB}) | sessions {len(sess)} | "
  f"release sessions {nrel} | ETFs {len(UNI)} | locked block not read")
def stats(X):
    gd = X.groupby("date").r.agg(["sum", "count", "mean"])
    tot = X.r.sum(); best = gd["sum"].idxmax()
    wob = (tot - gd.loc[best, "sum"]) / max(1, len(X) - gd.loc[best, "count"])
    top2 = gd.sort_values("sum", ascending=False).head(2)
    wot2 = (tot - top2["sum"].sum()) / max(1, len(X) - top2["count"].sum())
    share = gd["sum"].max() / tot if tot > 0 else float("nan")
    return dict(n=len(X), days=len(gd), avg=X.r.mean(), dt=day_t(gd["mean"]), wob=wob, wot2=wot2, share=share, tot=tot)
res = {}
for cfg, X in TR.groupby("cfg", sort=False):
    if X.empty:
        p(f"== {cfg}: no trades"); continue
    s = stats(X); res[cfg] = s
    X = X.assign(split=SPLIT(X.date))
    sp_ = {k: X[X.split == k].r for k in ("TRAIN", "VALID", "LATE")}
    p(f"== {cfg}: n {s['n']} sessions {s['days']} avg {s['avg']:+.3f} day-t {s['dt']:+.2f} w/o best day {s['wob']:+.3f} "
      f"w/o top2 {s['wot2']:+.3f} best-day share {s['share']:.0%} total {s['tot']:+.1f}R")
    p("   " + " | ".join(f"{k} n {len(v)} avg {v.mean():+.3f}" if len(v) else f"{k} n 0" for k, v in sp_.items()))
    p("   " + " | ".join(f"{sd} n {len(g)} avg {g.r.mean():+.3f}" for sd, g in X.groupby("side")))
    if cfg.startswith("MAC10"):
        p("   by release: " + " | ".join(
            f"{k} n {len(g)} avg {g.r.mean():+.3f}" for k, g in X.groupby(X.date.map(REL))))
        grp = {k: v.pr.to_numpy() for k, v in P[P.cfg == cfg].groupby(["symbol", "date", "side"])}
        keys = [k for k in zip(X.symbol, X.date, X.side) if k in grp]
        draws = np.array([np.mean([rng.choice(grp[k]) for k in keys]) for _ in range(NDRAW)]); pct = float((draws < X.r.mean()).mean())
        twin = res.get(cfg.replace("MAC10", "CTRL-nonrel"))
        p(f"   random entry 10:05..15:00 same symbol-days/side ({NDRAW}): mean {draws.mean():+.3f} p90 {np.quantile(draws, .9):+.3f} -> pct {pct:.0%}")
        res[cfg]["pct"] = pct; res[cfg]["sp"] = {k: (v.mean() if len(v) else -1) for k, v in sp_.items()}
for cfg, s in res.items():
    if not cfg.startswith("MAC10"):
        continue
    tw = res.get(cfg.replace("MAC10", "CTRL-nonrel"), {"avg": -9})
    ok = (s["dt"] >= TB and s["sp"]["TRAIN"] > 0 and s["sp"]["VALID"] > 0 and s["wob"] > 0 and s["wot2"] > 0
          and s["share"] < .5 and s["pct"] >= .9 and s["avg"] > tw["avg"] and s["n"] >= 60)
    p(f"PASS {cfg} (bar day-t {TB}; non-release twin avg {tw['avg']:+.3f}): {ok}")
p("Educational only - not financial advice.")
(HERE / "mac10_bt_out.txt").write_text("\n".join(out) + "\n")
