"""SCOUT-1201 RANGEX1: in-play-by-range new-high continuation, long (backlog scout-1201-rangex1-*).

PRE-REGISTERED 2026-12-01 (evening, market closed), before any trade below was built or scored.
Educational only - not financial advice.
Source: WebSearch 2026-12-01 -> third-party write-up of a trader podcast interview (forex.in.rs "lance-breitstein-insights",
secondary summary, not a transcript): the daily universe is names whose intraday range is already > 2x its 20-day median
range (or pre-market gap > 2%); first trim at +1R. MCF translation, not the interview's exact spec: a stock whose session
range so far is already a large multiple of its daily ATR is "in play" (incomplete price discovery, large gross moves per
trade - the cost wall is ~0.10-0.13R per lot); buy it when it prints a new session high. Long only.
Rule: range so far RNG = dist_hod_atr + dist_lod_atr (09:30 -> bar close, in daily ATR). First 5-min bar 10:00-13:00 with
RNG >= k, dist_hod_atr <= 0.05 (at / within 0.05 ATR of the session high) and fromOpen > 0 -> LONG at that bar's close.
One trade per symbol-day. Exits from the lab geometry: t1s1 (stop 0.25 x ATR, 1R target) or t1s05 (1R target, half stop),
flat 15:55; production + time-of-day costs (gates.lab_trades).
Grid (4 configs): k {1.25, 1.75} x exit {t1s1, t1s05}. Configs this script: 4 -> Testing bar t >= 0.9 x max(1.5, t_req(4)).
Data: lab frames (2-year, 22 months, research/history2y/lib.py, read-only from the main checkout's data folder); locked
block 2024-11-01..2025-02-28 never read (lib.months() excludes it; asserted). Random-entry control: same symbol-days, long,
random entry bar 10:00-15:00 (200 draws) - the config must sit at or above the 90th pct.
Pass: t >= bar; TRAIN (<= 2025-12-31) and VALID (2026-01..10-05) avg R > 0; avg R w/o best day > 0, best-day share < 50%;
WF positive months >= 54%; random pct >= 90%; n >= 60.
Usage: PYTHONPATH=<worktree> python rangex_bt.py -> rangex_bt_out.txt
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; WT = HERE.parents[2]
sys.path.insert(0, str(WT)); sys.path.insert(0, str(WT / "research/history2y"))
import lib  # noqa: E402
from mcf.research import gates as G  # noqa: E402
lib.DATA = Path("/home/user/MCF/research/history2y/data")  # read-only
NDRAW = 200; rng = np.random.default_rng(20261201)
TB = round(max(1.35, 0.9 * G.t_required(4)), 3)
CFG = [(1.25, "t1s1"), (1.75, "t1s1"), (1.25, "t1s05"), (1.75, "t1s05")]
cols = ["symbol", "date", "tod", "close", "atr_d", "fromOpen", "dist_hod_atr", "dist_lod_atr"] + [f"{a}_long_{g}" for g in ("t1s1", "t1s05") for a in ("r", "win")]
TR, POOL, NSESS = [], [], 0
for mth in lib.months():
    assert mth not in lib.LOCKED_MONTHS
    f = lib.load_month(mth, columns=cols); f["date"] = f.date.astype(str); f["symbol"] = f.symbol.astype(str)
    NSESS += f[f.symbol == "SPY"].date.nunique()
    tod = f.tod.to_numpy(); RNG = (f.dist_hod_atr + f.dist_lod_atr).to_numpy()
    base = (tod >= 1000) & (tod <= 1300) & (f.dist_hod_atr.to_numpy() <= 0.05) & (f.fromOpen.to_numpy() > 0)
    for k, geo in CFG:
        name = f"RANGEX1|k{k}|{geo}"
        msk = base & (RNG >= k)
        t = G.lab_trades(f, msk, "long", geo); t["date"] = t.date.astype(str); t["cfg"] = name; TR.append(t)
        sd = pd.MultiIndex.from_arrays([t.symbol, t.date])
        pm = pd.MultiIndex.from_arrays([f.symbol, f.date]).isin(sd) & (tod >= 1000) & (tod <= 1500) & np.isfinite(f[f"r_long_{geo}"].to_numpy(float))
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
p(f"SCOUT-1201 RANGEX1 | E2 2-year screen (lab frames + gates), production + TOD costs | configs 4 (bar {TB}) | sessions {NSESS} | locked block not read")
for cfg, X in TR.groupby("cfg", sort=False):
    s = G.summary(X)
    gd = X.groupby("date").r.sum(); share = gd.max() / gd.sum() if gd.sum() > 0 else float("nan")
    X = X.assign(split=SPLIT(X.date))
    sp_ = {k: G.summary(X[X.split == k]) for k in ("TRAIN", "VALID", "LATE")}
    mo = X.groupby(X.date.str[:7]).r.mean(); wf = float((mo > 0).mean())
    grpd = {k: v.pr.to_numpy() for k, v in P[P.cfg == cfg].groupby(["symbol", "date"])}
    keys = [k for k in zip(X.symbol, X.date) if k in grpd]
    draws = np.array([np.mean([rng.choice(grpd[k]) for k in keys]) for _ in range(NDRAW)]); pct = float((draws < X.r.mean()).mean())
    tq = X.tod.quantile([.25, .5, .75]).tolist()
    p(f"== {cfg}: n {s['n']} sessions {s['days']} ({s['n'] / NSESS:.2f}/session) avg {s['exp_r']:+.3f} t {s['t']} win {s['win_rate']} w/o best {s['ex_best_day']:+.3f} best-day share {share:.0%} | entry tod q25/50/75 {tq}")
    for k, v in sp_.items(): p(f"   {k}: n {v.get('n')} avg {v.get('exp_r')} t {v.get('t')} w/o best {v.get('ex_best_day')}")
    p(f"   WF positive months {wf:.0%} ({len(mo)}) | random entry bar 10:00-15:00 same symbol-days ({NDRAW}): mean {draws.mean():+.3f} p90 {np.quantile(draws, .9):+.3f} -> pct {pct:.0%}")
    okk = ((s["t"] or 0) >= TB and (sp_["TRAIN"].get("exp_r") or -1) > 0 and (sp_["VALID"].get("exp_r") or -1) > 0 and s["ex_best_day"] > 0
           and share < .5 and wf >= .54 and pct >= .9 and s["n"] >= 60)
    p(f"   PASS (Testing bar t {TB}) {okk}")
p("Educational only - not financial advice.")
(HERE / "rangex_bt_out.txt").write_text("\n".join(out) + "\n")
