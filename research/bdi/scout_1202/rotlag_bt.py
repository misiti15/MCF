"""SCOUT-1202 ROTLAG1: rotation-day laggard catch-up long (backlog scout-1202-rotlag1-*).

PRE-REGISTERED 2026-12-02 (evening, market closed), before any trade below was built or scored.
Educational only - not financial advice.
Source: WebSearch 2026-12-02 -> Investing.com analysis "Why leaders lost and laggards won yesterday" (practitioner
anecdote: on rotation days the 6-month leader group is the day's loser and laggards win). Matches the BDI 12-02 Move Hunt
(non-tech long rotation decided as QQQ fell and the rest of the tape rose). MCF translation, not the article's spec.
Rule: rotation day at bar t = QQQ fromOpen <= -0.20% AND breadth_open >= 0.50 (share of the universe above its open) -
the tape is up ex-tech while QQQ is down (both point-in-time lab context columns). Laggard = 126-session close-to-close
return to the prior close (daily bars, known pre-open) in the bottom q of that day's eligible non-ETP stocks.
First 5-min bar 10:30-12:30 with the rotation gate true, stock fromOpen > 0 and vwapDistPct > 0 -> LONG at bar close.
One trade per symbol-day. Exits from the lab geometry: t1s1 or t1s05, flat 15:55; production + time-of-day costs.
Universe: non-ETP (universe.csv name regex), adv20 >= $20M, price >= $5.
Grid (4 configs): laggard q {bottom tercile 0.333, bottom decile 0.10} x exit {t1s1, t1s05}.
Testing bar t >= 0.9 x max(1.5, t_req(4)) as earlier scout runs (1.499).
Controls (reported, not counted): (a) random entry: same symbol-days, random bar from the trigger bar to 15:00 (post-trigger
only, no look-ahead; 200 draws) - pass needs >= 90th pct; (b) non-rotation twin: same laggard trigger on bars where the
gate is false (QQQ fromOpen > -0.20% or breadth_open < 0.50) - shows whether the rotation gate adds anything;
(c) non-laggard twin: top-tercile 126-day names under the same gate.
Data: lab frames (2-year, research/history2y/lib.py, read-only); locked block 2024-11-01..2025-02-28 never read
(lib.months() and lib.daily() exclude it; asserted).
Pass: t >= bar; TRAIN (<= 2025-12-31) and VALID (2026-01..10-05) avg R > 0; avg R w/o best day > 0, best-day share < 50%;
WF positive months >= 54%; random pct >= 90%; n >= 60.
Usage: PYTHONPATH=<worktree> python rotlag_bt.py -> rotlag_bt_out.txt
"""
import re
import sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; WT = HERE.parents[2]
sys.path.insert(0, str(WT)); sys.path.insert(0, str(WT / "research/history2y"))
import lib  # noqa: E402
from mcf.research import gates as G  # noqa: E402
lib.DATA = Path("/home/user/MCF/research/history2y/data")  # read-only
NDRAW = 200; rng = np.random.default_rng(20261202)
TB = round(max(1.35, 0.9 * G.t_required(4)), 3)
U = pd.read_csv("/home/user/MCF/data/universe.csv")
ETP = re.compile(r"ETF|ETN|Fund|Trust|ProShares|Direxion|GraniteShares|Tradr|Defiance|T-Rex|Leverage|2X|3X|Bull|Bear|iShares|SPDR|Invesco|Vanguard|Daily|Index", re.I)
STOCKS = set(U[~U.name.fillna("").str.contains(ETP)].symbol.astype(str))
# 126-session return to the PRIOR close, per symbol-date (point-in-time pre-open)
D = lib.daily(); D["date"] = D.date.astype(str); D = D.sort_values(["symbol", "date"])
assert not D.date.between(*lib.LOCKED).any()
D["ret126"] = D.groupby("symbol").close.transform(lambda s: s.shift(1) / s.shift(127) - 1)
D = D[D.symbol.isin(STOCKS) & D.ret126.notna()]
D["pct"] = D.groupby("date").ret126.rank(pct=True)
PCT = D.set_index(["symbol", "date"]).pct
CFG = [(0.333, "t1s1"), (0.10, "t1s1"), (0.333, "t1s05"), (0.10, "t1s05")]
cols = ["symbol", "date", "tod", "close", "atr_d", "fromOpen", "vwapDistPct", "adv20"] + [f"{a}_long_{g}" for g in ("t1s1", "t1s05") for a in ("r", "win")]
TR, POOL, NSESS, GDAYS = [], [], 0, set()
for mth in lib.months():
    assert mth not in lib.LOCKED_MONTHS
    f = lib.load_month(mth, columns=cols, context=True); f["date"] = f.date.astype(str); f["symbol"] = f.symbol.astype(str)
    NSESS += f[f.symbol == "SPY"].date.nunique()
    f = f[f.symbol.isin(STOCKS)].reset_index(drop=True)
    f["pct"] = PCT.reindex(pd.MultiIndex.from_arrays([f.symbol, f.date])).to_numpy()
    tod = f.tod.to_numpy()
    gate = (f.qqq_fo.to_numpy() <= -0.20) & (f.breadth_open.to_numpy() >= 0.50)
    GDAYS |= set(f.date[gate & (tod >= 1030) & (tod <= 1230)])
    base = ((tod >= 1030) & (tod <= 1230) & (f.fromOpen.to_numpy() > 0) & (f.vwapDistPct.to_numpy() > 0)
            & (f.adv20.to_numpy() >= 20e6) & (f.close.to_numpy() >= 5))
    pc = f.pct.to_numpy()
    for q, geo in CFG:
        sets = {f"ROTLAG1|q{q}|{geo}": base & gate & (pc <= q),
                f"CTRL-nonrot|q{q}|{geo}": base & ~gate & (pc <= q)}
        if q == 0.333:
            sets[f"CTRL-leaders|q{q}|{geo}"] = base & gate & (pc >= 1 - q)
        for name, msk in sets.items():
            t = G.lab_trades(f, msk, "long", geo); t["date"] = t.date.astype(str); t["cfg"] = name; TR.append(t)
            if not name.startswith("ROTLAG1"):
                continue
            first = t.set_index(["symbol", "date"]).tod
            ft = first.reindex(pd.MultiIndex.from_arrays([f.symbol, f.date])).to_numpy(float)
            pm = np.isfinite(ft) & (tod >= ft) & (tod <= 1500) & np.isfinite(f[f"r_long_{geo}"].to_numpy(float))
            s = f[pm]
            pr = G.prod_r(s[f"r_long_{geo}"], s[f"win_long_{geo}"], s.close, s.atr_d, geo, tod=s.tod.to_numpy(float))
            POOL.append(pd.DataFrame({"cfg": name, "symbol": s.symbol.to_numpy(), "date": s.date.to_numpy(), "pr": pr}))
    del f
    print(mth, flush=True)
TR = pd.concat(TR, ignore_index=True); P = pd.concat(POOL, ignore_index=True)
assert not TR.date.between(*lib.LOCKED).any()
SPLIT = lambda d: np.where(d <= "2025-12-31", "TRAIN", np.where(d <= "2026-10-05", "VALID", "LATE"))
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(out[-1], flush=True)
p(f"SCOUT-1202 ROTLAG1 | E2 2-year screen (lab frames + gates), production + TOD costs | configs 4 (bar {TB}) | sessions {NSESS} | "
  f"rotation-gate sessions (10:30-12:30) {len(GDAYS)} | non-ETP stocks {len(STOCKS)} | locked block not read")
for cfg, X in TR.groupby("cfg", sort=False):
    s = G.summary(X)
    if not s.get("n"):
        p(f"== {cfg}: no trades"); continue
    gd = X.groupby("date").r.sum(); share = gd.max() / gd.sum() if gd.sum() > 0 else float("nan")
    X = X.assign(split=SPLIT(X.date))
    sp_ = {k: G.summary(X[X.split == k]) for k in ("TRAIN", "VALID", "LATE")}
    mo = X.groupby(X.date.str[:7]).r.mean(); wf = float((mo > 0).mean())
    p(f"== {cfg}: n {s['n']} sessions {s['days']} ({s['n'] / NSESS:.2f}/session) avg {s['exp_r']:+.3f} t {s['t']} win {s['win_rate']} "
      f"w/o best {s['ex_best_day']:+.3f} best-day share {share:.0%} total {X.r.sum():+.1f}R")
    for k, v in sp_.items(): p(f"   {k}: n {v.get('n')} avg {v.get('exp_r')} t {v.get('t')} w/o best {v.get('ex_best_day')}")
    if not cfg.startswith("ROTLAG1"):
        p(f"   WF positive months {wf:.0%} ({len(mo)}) | control, not counted"); continue
    grpd = {k: v.pr.to_numpy() for k, v in P[P.cfg == cfg].groupby(["symbol", "date"])}
    keys = [k for k in zip(X.symbol, X.date) if k in grpd]
    draws = np.array([np.mean([rng.choice(grpd[k]) for k in keys]) for _ in range(NDRAW)]); pct = float((draws < X.r.mean()).mean())
    p(f"   WF positive months {wf:.0%} ({len(mo)}) | random entry bar trigger..15:00 same symbol-days ({NDRAW}): mean {draws.mean():+.3f} "
      f"p90 {np.quantile(draws, .9):+.3f} -> pct {pct:.0%}")
    okk = ((s["t"] or 0) >= TB and (sp_["TRAIN"].get("exp_r") or -1) > 0 and (sp_["VALID"].get("exp_r") or -1) > 0 and s["ex_best_day"] > 0
           and share < .5 and wf >= .54 and pct >= .9 and s["n"] >= 60)
    p(f"   PASS (Testing bar t {TB}) {okk}")
p("Educational only - not financial advice.")
(HERE / "rotlag_bt_out.txt").write_text("\n".join(out) + "\n")
