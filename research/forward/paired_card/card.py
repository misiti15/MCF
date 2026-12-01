"""PAIRED-CARD scoreboard (owner MCF Board 2026-12-01 "REPORTS = go", item 5a). Journal-only paired reads of pending
rule cards on the live journals; one report on 2026-12-11. Plan frozen in PLAN.md (from exploration
sandbox/decisions/PAIRED-CARD/PLAN.md, branch explore/2026-11-27).

    python research/forward/paired_card/card.py --date YYYY-MM-DD [--date ...]   # nightly after the close, idempotent
    python research/forward/paired_card/card.py --report                          # ONCE, after the 12-11 close

Cards (each a what-if on the lots actually taken; nothing acts live):
- LATCH-OPEN (NOT chosen by the owner; kept as a what-if comparison): a setup's later lots of the day are skipped once
  its closed + open R (poll marks) reaches -2R. Base = the 12-02 rulebook: lots a -2R CLOSED latch would have skipped
  (accounts without one before 12-02) are left out of every card's base.
- L3-FIRST: L3-gap-slope* lots that LATCH-OPEN keeps; repeat lots of the same setup and symbol in the session skipped.
- SPREADFLOOR F6 / F8: lots whose stop is < 6 / < 8 spreads (the lot's spreadfloor tag) skipped.
- RW 1.25x target: the per-lot Delta R of research/forward/wide_target (WT1), descriptive only (failed its cycle-2
  LIVE-L re-check; not a card).
R = journal pnl_adj / $ risk (live fills + LR8 fees). Educational only - not financial advice.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[2]))
import fwdlib as F  # noqa: E402

LOTS, DAYS = HERE / "lots", HERE / "days.csv"
WINDOW = ("2026-11-30", "2026-12-11")
L3 = re.compile(r"^L3-gap-slope")
LATCH = -2.0
CARDS = ["LATCH_OPEN", "L3_FIRST", "F6", "F8"]
DCOLS = ["date", "lots", "base_lots", "closed_latch_excluded", *[f"{c}_{k}" for c in CARDS for k in ("n", "dR")],
         "no_marks_accts", "half_day", "status"]


def closed_latch_mask(g: pd.DataFrame) -> np.ndarray:
    """lots a -2R closed per-setup latch would have skipped (setup's closed R <= -2 before the entry)."""
    out = np.zeros(len(g), bool)
    for _, s in g.groupby("strategy"):
        em, xm, R = s.em.to_numpy(), s.xm.fillna(1e9).to_numpy(), s.R.fillna(0).to_numpy()
        kept = np.ones(len(s), bool)
        for i in range(len(s)):
            if R[kept & (xm <= em[i])].sum() <= LATCH:
                kept[i] = False
        out[g.index.get_indexer(s.index)] = ~kept
    return out


def latch_open_mask(g: pd.DataFrame, P: pd.DataFrame, L: pd.DataFrame) -> np.ndarray:
    """lots entered after their setup's closed + open R first reached -2R at a poll (open marks: the poll's per-lot
    after-cost marks of that setup)."""
    out = np.zeros(len(g), bool)
    if P.empty:
        return out
    for strat, s in g.groupby("strategy"):
        xm, R = s.xm.fillna(1e9).to_numpy(), s.R.fillna(0).to_numpy()
        ls = L[L.strategy == strat].groupby("tm").ur.sum()
        fire = None
        for tm in P.tm.to_numpy():
            v = float(R[xm <= tm].sum()) + float(ls.get(tm, 0.0))
            if v <= LATCH:
                fire = tm
                break
        if fire is not None:
            out[g.index.get_indexer(s.index)] = s.em.to_numpy() >= fire + 1
    return out


def run(day: str, fetch: bool = True) -> dict:
    F.assert_open(day)
    if fetch:
        F.fetch_branches()
    t = F.live_lots(day)
    if t.empty:
        row = dict(date=day, lots=0, status="no trades")
        F.upsert(DAYS, DCOLS, [row], day)
        return row
    parts, nomarks = [], []
    for acct, g in t.groupby("acct"):
        g = g.sort_values(["em", "id"]).copy()
        g["closed_latch"] = closed_latch_mask(g)
        P, L = F.polls(acct, day)
        if len(P) < 30:
            nomarks.append(acct)
        base = g[~g.closed_latch]
        lo = latch_open_mask(base, P, L)
        g["LATCH_OPEN"] = False
        g.loc[base.index, "LATCH_OPEN"] = lo
        parts.append(g)
    x = pd.concat(parts)
    b = ~x.closed_latch
    rep = x[b & ~x.LATCH_OPEN & x.strategy.astype(str).str.match(L3)].sort_values("em")
    x["L3_FIRST"] = False
    x.loc[rep.index[rep.duplicated(["acct", "strategy", "symbol"])], "L3_FIRST"] = True
    x["F6"] = b & (x.stop_spreads < 6)
    x["F8"] = b & (x.stop_spreads < 8)
    x["LATCH_OPEN"] = b & x.LATCH_OPEN
    LOTS.mkdir(exist_ok=True)
    keep = ["date", "acct", "id", "strategy", "symbol", "side", "em", "xm", "R", "stop_spreads", "closed_latch", *CARDS]
    x[keep].to_csv(LOTS / f"{day}.csv.gz", index=False)
    row = dict(date=day, lots=len(x), base_lots=int(b.sum()), closed_latch_excluded=int((~b).sum()),
               no_marks_accts=" ".join(nomarks), half_day=int(F.is_half_day(day)),
               status="done" if x.R.notna().all() else "partial: open lots")
    for c in CARDS:
        k = x[c].astype(bool)
        row[f"{c}_n"], row[f"{c}_dR"] = int(k.sum()), round(-float(x.R[k].sum()), 3)
    F.upsert(DAYS, DCOLS, [row], day)
    return row


def report(draws: int = 2000) -> dict:
    now = pd.Timestamp.now(tz=F.TZ)
    if (str(now.date()), now.hour) < (WINDOW[1], 17):
        raise SystemExit(f"PAIRED-CARD reports once, after the close on {WINDOW[1]} - no peeking verdicts")
    fs = sorted(LOTS.glob("*.csv.gz"))
    x = pd.concat([pd.read_csv(f, dtype={"date": str}) for f in fs], ignore_index=True)
    x = x[(x.date >= WINDOW[0]) & (x.date <= WINDOW[1]) & x.R.notna() & ~x.closed_latch.astype(bool)].reset_index(drop=True)
    ses = sorted(x.date.unique())
    out = {"window": f"{WINDOW[0]}..{WINDOW[1]}", "sessions": len(ses), "base_lots": int(len(x)),
           "graveyard_note": "Graveyard lots are in the base but never quoted in owner-facing text"}
    for c in CARDS:
        k = x[c].astype(bool).to_numpy()
        dR = pd.Series(np.where(k, -x.R, 0.0), index=x.index)
        per_day = dR.groupby(x.date).sum().reindex(ses, fill_value=0.0)
        sims = F.random_skip(x, k, by=("date", "side"), draws=draws) if k.any() else np.zeros(1)
        ps = dR.groupby(x.strategy).sum()
        aff = ps[ps != 0]
        t = F.tstat(per_day)
        obd = F.one_big_day(per_day)
        out[c] = dict(n=int(k.sum()), dR=round(float(dR.sum()), 2), t_day=round(t, 2) if t == t else None,
                      se_day=round(float(per_day.std(ddof=1) / np.sqrt(len(per_day))), 3) if len(per_day) > 1 else None,
                      same_day_same_side_random_pct=round(float((sims < dR.sum()).mean() * 100), 1), **obd,
                      affected_setups=int(len(aff)), improve_share=round(float((aff > 0).mean()), 2) if len(aff) else None,
                      losers=[f"{s} {v:+.2f}" for s, v in aff[aff < 0].sort_values().items()][:25],
                      primary_dR=round(float(dR[x.acct == "primary"].sum()), 2),
                      pass_t=bool(t == t and t >= 2.0), sign_wo_best=bool(obd["total_wo_best"] > 0),
                      setups_60=bool(len(aff) and (aff > 0).mean() >= 0.6), drop=bool(not (t == t) or t <= 0))
    wt = HERE.parent / "wide_target" / "forward.csv"
    if wt.exists():
        w = pd.read_csv(wt, dtype={"date": str})
        w = w[(w.date >= WINDOW[0]) & (w.date <= WINDOW[1])]
        col = next((c for c in ("dR", "delta_R", "dR_lot") if c in w), None)
        if col is not None:
            w = w[pd.to_numeric(w.get("dup", 0), errors="coerce").fillna(0) == 0]
            pdd = pd.to_numeric(w[col], errors="coerce").groupby(w.date).sum()
            out["RW_1.25x_descriptive"] = dict(lots=int(len(w)), dR=round(float(pdd.sum()), 2),
                                               t_day=round(F.tstat(pdd), 2), note="descriptive only (WT1 has its own frozen pass bar)")
    out["bench_estimates_note"] = ("criterion (d) 'within 2 SE of the bench estimate' is read against the card's own "
                                   "study (LATCH-OPEN: neveragain_1125 / latchopen_monday; SPREADFLOOR: spreadfloor_1127; "
                                   "L3-FIRST: no bench estimate - L3REFIRE salvage, untested), quoted by hand in the report")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", action="append", default=[])
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    for i, d in enumerate(a.date):
        print(json.dumps(run(d, fetch=(i == 0))))
    if a.report:
        print(json.dumps(report(), indent=1, default=str))
    print("Educational only - not financial advice.")
