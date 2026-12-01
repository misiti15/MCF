"""SCOUT-1130 GOLDFIX1: fade the pre-fix move in metals ETFs after the London PM gold fix (backlog scout-1130-goldfix1-*).

PRE-REGISTERED 2026-11-30 (evening, market closed), before any trade below was built or scored.
Educational only - not financial advice.
Source: Quantocracy 2026-11-24 list -> YuRa Trading "Gold PM Fix Reversal: Does It Work? We Measured It" (FX analog: prices
bounce back a little after the 4pm London fix; they tested whether the same fade works around gold's 15:00 London fix on
2019-21 one-minute data). The host is outside the session network (not worked around); the rule below is MCF's own US-ETF
translation, not the post's exact spec. Mechanism: the LBMA PM auction concentrates hedging / fixing-linked flow into the
pre-fix window; once the price is fixed that pressure stops and part of the pre-fix move gives back. New for MCF (no
fix/benchmark-time mechanism in research/backlog.jsonl; guild-1109-sc2 is cross-asset lag, not a fix fade).
Rule: fix time F = 15:00 Europe/London converted to New York time per date (10:00 ET normally, 11:00 ET in the DST-mismatch
weeks). Pre-fix move M = fromOpen (09:30 open -> close of the 5-min bar ending at F), in units of daily ATR%. If
M >= +k -> SHORT, if M <= -k -> LONG, entered at the close of the bar ending F+10 min (after the auction), exit t1s1 (stop
0.25 x daily ATR, 1R target, flat 15:55), production + time-of-day costs (gates.lab_trades). One trade per symbol-day.
Grid (4 configs): {METALS = GLD + SLV pooled, MINERS = GDX} x k {0.25, 0.50}.
Controls (2, counted): NONFIX = the same rule shifted one hour (move to F+60, entry F+70) on METALS at k 0.25 and on
GDX at k 0.25 - if the fix matters, the fix-time fade must beat its own +1h shift.
Configs this script: 6 -> Testing bar t >= 0.9 x max(1.5, t_req(6)).
Data: lab frames (2-year, 22 months, research/history2y/lib.py); locked block 2024-11-01..2025-02-28 never read
(lib.months() excludes it; asserted). Random-entry control: same symbol-days and side, random entry bar 10:10-15:00 (200
draws) - the config must sit at or above the 90th pct.
Pass: t >= bar; TRAIN (<= 2025-12-31) and VALID (2026-01..10-05) avg R > 0; avg R w/o best day > 0, best-day share < 50%;
WF positive months >= 54%; random pct >= 90%; beats its NONFIX control; n >= 60.
Usage: python goldfix_bt.py -> goldfix_bt_out.txt
"""
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
ROOT = Path("/home/user/MCF"); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research/history2y"))
import lib  # noqa: E402
from mcf.research import gates as G  # noqa: E402
HERE = Path(__file__).resolve().parent
NDRAW = 200; rng = np.random.default_rng(20261130)
TB = round(max(1.35, 0.9 * G.t_required(6)), 3)
SYMS = {"METALS": ["GLD", "SLV"], "MINERS": ["GDX"]}
CFG = [("METALS", .25, 0), ("METALS", .50, 0), ("MINERS", .25, 0), ("MINERS", .50, 0), ("METALS", .25, 60), ("MINERS", .25, 60)]
LN, NY = ZoneInfo("Europe/London"), ZoneInfo("America/New_York")


def fix_tod(d: str) -> int:
    t = datetime(*map(int, d.split("-")), 15, 0, tzinfo=LN).astimezone(NY)
    return t.hour * 100 + t.minute


def add(tod: int, mins: int) -> int:
    h, m = divmod(tod, 100); m += mins
    return (h + m // 60) * 100 + m % 60


cols = ["symbol", "date", "tod", "close", "atr_d", "fromOpen", "r_long_t1s1", "win_long_t1s1", "r_short_t1s1", "win_short_t1s1"]
TR, POOL, NSESS = [], [], 0
for mth in lib.months():
    assert mth not in lib.LOCKED_MONTHS
    f = lib.load_month(mth, columns=cols); f["date"] = f.date.astype(str); f["symbol"] = f.symbol.astype(str)
    NSESS += f[f.symbol == "SPY"].date.nunique()
    f = f[f.symbol.isin(["GLD", "SLV", "GDX"])].reset_index(drop=True)
    F = f.date.map({d: fix_tod(d) for d in f.date.unique()})
    for grp, k, sh in CFG:
        name = f"GOLDFIX1|{grp}|k{k}|{'NONFIX+60' if sh else 'FIX'}"
        sub = f[f.symbol.isin(SYMS[grp])]
        Fs = F[sub.index].map(lambda x: add(x, sh))
        mv = sub[sub.tod.to_numpy() == Fs.to_numpy()].copy()
        mv["M"] = mv.fromOpen / (mv.atr_d / mv.close * 100)
        mv = mv.set_index(["symbol", "date"]).M
        Mk = pd.MultiIndex.from_arrays([sub.symbol, sub.date])
        M = mv.reindex(Mk).to_numpy()
        ent = (sub.tod.to_numpy() == Fs.map(lambda x: add(x, 10)).to_numpy())
        for side, sel in (("long", M <= -k), ("short", M >= k)):
            msk = ent & sel
            t = G.lab_trades(sub, msk, side, "t1s1"); t["date"] = t.date.astype(str); t["cfg"] = name; t["side"] = side; TR.append(t)
            sd_pick = set(zip(sub.symbol[msk], sub.date[msk]))
            pm = np.array([(a, b) in sd_pick for a, b in zip(sub.symbol, sub.date)]) & (sub.tod.to_numpy() >= 1010) & (sub.tod.to_numpy() <= 1500)
            pr = G.prod_r(sub[f"r_{side}_t1s1"][pm], sub[f"win_{side}_t1s1"][pm], sub.close[pm], sub.atr_d[pm], "t1s1", tod=sub.tod[pm].to_numpy(float))
            POOL.append(pd.DataFrame({"cfg": name, "side": side, "symbol": sub.symbol[pm].to_numpy(), "date": sub.date[pm].to_numpy(), "pr": pr}))
    print(mth, flush=True)
TR = pd.concat(TR, ignore_index=True); P = pd.concat(POOL, ignore_index=True)
assert not TR.date.between(*lib.LOCKED).any()
SPLIT = lambda d: np.where(d <= "2025-12-31", "TRAIN", np.where(d <= "2026-10-05", "VALID", "LATE"))
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(out[-1], flush=True)
p(f"SCOUT-1130 GOLDFIX1 | E2 2-year screen (lab frames + gates), production + TOD costs | configs 6 (4 + 2 NONFIX controls; bar {TB}) | sessions {NSESS} | locked block not read")
ctrl = {g: TR[TR.cfg == f"GOLDFIX1|{g}|k0.25|NONFIX+60"].r.mean() for g in SYMS}
for cfg, X in TR.groupby("cfg", sort=False):
    s = G.summary(X); grp = cfg.split("|")[1]
    gd = X.groupby("date").r.sum(); share = gd.max() / gd.sum() if gd.sum() > 0 else float("nan")
    X = X.assign(split=SPLIT(X.date))
    sp_ = {k: G.summary(X[X.split == k]) for k in ("TRAIN", "VALID", "LATE")}
    sides = {k: (len(v), round(v.r.mean(), 3)) for k, v in X.groupby("side")}
    mo = X.groupby(X.date.str[:7]).r.mean(); wf = float((mo > 0).mean())
    grpd = {k: v.pr.to_numpy() for k, v in P[P.cfg == cfg].groupby(["symbol", "date", "side"])}
    keys = [k for k in zip(X.symbol, X.date, X.side) if k in grpd]
    draws = np.array([np.mean([rng.choice(grpd[k]) for k in keys]) for _ in range(NDRAW)]); pct = float((draws < X.r.mean()).mean())
    p(f"== {cfg}: n {s['n']} sessions {s['days']} ({s['n'] / NSESS:.2f}/session) avg {s['exp_r']:+.3f} t {s['t']} win {s['win_rate']} w/o best {s['ex_best_day']:+.3f} best-day share {share:.0%}")
    for k, v in sp_.items(): p(f"   {k}: n {v.get('n')} avg {v.get('exp_r')} t {v.get('t')} w/o best {v.get('ex_best_day')}")
    p(f"   sides {sides} | WF positive months {wf:.0%} ({len(mo)}) | random entry bar 10:10-15:00 ({NDRAW}): mean {draws.mean():+.3f} p90 {np.quantile(draws, .9):+.3f} -> pct {pct:.0%} | NONFIX k0.25 {grp}: {ctrl[grp]:+.3f}")
    nonfix = "NONFIX" in cfg
    okk = ((s["t"] or 0) >= TB and (sp_["TRAIN"].get("exp_r") or -1) > 0 and (sp_["VALID"].get("exp_r") or -1) > 0 and s["ex_best_day"] > 0
           and share < .5 and wf >= .54 and pct >= .9 and s["n"] >= 60 and (nonfix or s["exp_r"] > ctrl[grp]))
    p(f"   PASS (Testing bar t {TB}) {okk}{' (control, not a candidate)' if nonfix else ''}")
p("Educational only - not financial advice.")
(HERE / "goldfix_bt_out.txt").write_text("\n".join(out) + "\n")
