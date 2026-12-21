"""SCOUT-1221 IBS1: prior-day Internal Bar Strength "buy the panic" long, intraday only (backlog scout-1221-ibs1-*).

PRE-REGISTERED 2026-12-21 (evening, market closed), before any trade below was built or scored.
Educational only - not financial advice.
Source: Quantpedia 2026-12-21 "Buy the Panic, Skip the Euphoria: The Internal Bar Strength Effect Thirteen Years Later
(2013-2026)" (via the Quantocracy list): IBS = (close - low) / (high - low) of the daily bar; buying bottom-decile IBS
closes in 15 equity ETFs and exiting at the next close kept working out of sample on the long side; the short side failed.
MCF translation, not the study's spec (the study holds close -> next close, mostly overnight; MCF enters >= 09:50 and is
flat by 15:55, so this asks whether the low-IBS rebound is still there INSIDE the next session after the 09:50 anchor).
Signal: prior session's IBS (daily bars, immediately preceding trading session; if that session is missing - e.g. the
locked block before 2025-03 - no signal) <= thr.
Entry (long only):  E0 = the 09:50 bar close;  E1 = first 5-min bar close 09:50-11:00 with close above VWAP (vwapDistPct > 0).
Exit: lab geometry t1s1, flat 15:55; production + time-of-day costs (G.lab_trades). One trade per symbol-day.
Universe (16 ETFs, no leveraged twins; as MAC10): SPY QQQ IWM DIA MDY XLB XLC XLE XLF XLI XLK XLP XLRE XLU XLV XLY.
Grid (4 configs): thr {0.10, 0.20} x entry {E0, E1}. Bar t >= round(max(1.35, 0.9 x t_req(4)), 3). Configs counted: 4.
Controls (reported, not counted): (a) HIGH-IBS twin: the same entry on days whose prior IBS >= 0.5 (does IBS matter?);
(b) random entry: same symbol-days, random bar 09:50..15:00 (200 draws) - pass needs >= 90th pct.
Data: lab frames + daily bars (2-year, research/history2y/lib.py, read-only); locked block 2024-11-01..2025-02-28 never
read (lib.months() / lib.daily() exclude it; asserted).
Pass: day-clustered t >= bar; TRAIN (<= 2025-12-31) and VALID (2026-01..10-05) avg R > 0; avg R w/o best day > 0 and
w/o top 2 days > 0; best-day share < 50%; random pct >= 90%; avg R > high-IBS twin; n >= 60.
Usage: python ibs1_bt.py -> ibs1_bt_out.txt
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
NDRAW = 200; rng = np.random.default_rng(20261221)
TB = round(max(1.35, 0.9 * G.t_required(4)), 3)
UNI = ["SPY", "QQQ", "IWM", "DIA", "MDY", "XLB", "XLC", "XLE", "XLF", "XLI", "XLK", "XLP", "XLRE", "XLU", "XLV", "XLY"]
GEO = "t1s1"
CFG = [(0.10, "E0"), (0.20, "E0"), (0.10, "E1"), (0.20, "E1")]
# prior-session IBS
D = lib.daily(); D = D[D.symbol.isin(UNI)].copy()
assert not D.date.astype(str).between(*lib.LOCKED).any()
D["date"] = pd.to_datetime(D.date); D = D.sort_values(["symbol", "date"])
D["ibs"] = (D.close - D.low) / (D.high - D.low).replace(0, np.nan)
D["pibs"] = D.groupby("symbol").ibs.shift(1); D["pdate"] = D.groupby("symbol").date.shift(1)
spy_sess = pd.Series(sorted(D[D.symbol == "SPY"].date.unique()))
D.loc[(D.date - D.pdate).dt.days > 5, "pibs"] = np.nan  # gap = missing (locked block) session -> no signal
D["date"] = D.date.dt.strftime("%Y-%m-%d")
PIBS = dict(zip(zip(D.symbol, D.date), D.pibs))
cols = ["symbol", "date", "tod", "close", "atr_d", "vwapDistPct", f"r_long_{GEO}", f"win_long_{GEO}"]
FR = []
for mth in lib.months():
    assert mth not in lib.LOCKED_MONTHS
    f = lib.load_month(mth, columns=cols); f["date"] = f.date.astype(str); f["symbol"] = f.symbol.astype(str)
    FR.append(f[f.symbol.isin(UNI)].reset_index(drop=True))
F = pd.concat(FR, ignore_index=True); del FR
assert not F.date.between(*lib.LOCKED).any()
F["pibs"] = [PIBS.get(k, np.nan) for k in zip(F.symbol, F.date)]
TR, POOL = [], []
for thr, ent in CFG:
    for kind in ("IBS1", "CTRL-highIBS"):
        sig = (F.pibs <= thr) if kind == "IBS1" else (F.pibs >= 0.5)
        em = (F.tod == 950) if ent == "E0" else ((F.tod >= 950) & (F.tod <= 1100) & (F.vwapDistPct > 0))
        m = (sig & em).to_numpy()
        t = G.lab_trades(F, m, "long", GEO); t["date"] = t.date.astype(str); t["cfg"] = f"{kind}|thr{thr}|{ent}"; TR.append(t)
        if kind != "IBS1":
            continue
        keys = set(zip(t.symbol, t.date))
        pm = np.array([k in keys for k in zip(F.symbol, F.date)]) & (F.tod <= 1500).to_numpy() \
            & np.isfinite(F[f"r_long_{GEO}"].to_numpy(float))
        s = F[pm]
        pr = G.prod_r(s[f"r_long_{GEO}"], s[f"win_long_{GEO}"], s.close, s.atr_d, GEO, tod=s.tod.to_numpy(float))
        POOL.append(pd.DataFrame({"cfg": t.cfg.iloc[0] if len(t) else "", "symbol": s.symbol.to_numpy(), "date": s.date.to_numpy(), "pr": pr}))
TR = pd.concat(TR, ignore_index=True); P = pd.concat(POOL, ignore_index=True)
assert not TR.date.between(*lib.LOCKED).any()
SPLIT = lambda d: np.where(d <= "2025-12-31", "TRAIN", np.where(d <= "2026-10-05", "VALID", "LATE"))
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(out[-1], flush=True)
p(f"SCOUT-1221 IBS1 | E2 2-year screen (lab frames + daily bars + gates), production + TOD costs | configs 4 (bar {TB}) | "
  f"sessions {F.date.nunique()} | ETFs {len(UNI)} | geometry {GEO} long only | locked block not read")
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
    if cfg.startswith("IBS1"):
        p("   by ETF (top/bottom 3 avg): " + ", ".join(f"{k} {v:+.3f}" for k, v in X.groupby("symbol").r.mean().sort_values().iloc[[0, 1, 2, -3, -2, -1]].items()))
        grp = {k: v.pr.to_numpy() for k, v in P[P.cfg == cfg].groupby(["symbol", "date"])}
        keys = [k for k in zip(X.symbol, X.date) if k in grp]
        draws = np.array([np.mean([rng.choice(grp[k]) for k in keys]) for _ in range(NDRAW)]); pct = float((draws < X.r.mean()).mean())
        p(f"   random entry 09:50..15:00 same symbol-days ({NDRAW}): mean {draws.mean():+.3f} p90 {np.quantile(draws, .9):+.3f} -> pct {pct:.0%}")
        res[cfg]["pct"] = pct; res[cfg]["sp"] = {k: (v.mean() if len(v) else -1) for k, v in sp_.items()}
for cfg, s in res.items():
    if not cfg.startswith("IBS1"):
        continue
    tw = res.get(cfg.replace("IBS1", "CTRL-highIBS"), {"avg": -9})
    ok = (s["dt"] >= TB and s["sp"]["TRAIN"] > 0 and s["sp"]["VALID"] > 0 and s["wob"] > 0 and s["wot2"] > 0
          and s["share"] < .5 and s["pct"] >= .9 and s["avg"] > tw["avg"] and s["n"] >= 60)
    p(f"PASS {cfg} (bar day-t {TB}; high-IBS twin avg {tw['avg']:+.3f}): {ok}")
p("Educational only - not financial advice.")
(HERE / "ibs1_bt_out.txt").write_text("\n".join(out) + "\n")
