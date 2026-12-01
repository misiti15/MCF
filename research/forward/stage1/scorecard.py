"""Stage-1 scorecard (owner MCF Board 2026-12-01 "REPORTS = go", item 5c; GOAL-STAGES = yes). Report only.

    python research/forward/stage1/scorecard.py --date YYYY-MM-DD    # nightly: one measured verdict line per day
    python research/forward/stage1/scorecard.py --week YYYY-MM-DD    # weekly card (Fridays; first read Fri 12-04)

Stage 1 (docs/RESEARCH_RULES.md, GOAL-STAGES): no day worse than about -20R; a 20-session floor (sum of the last 20
sessions) >= -40R; median day > -2R; R per lot trending up (with day t). Red days and green weeks are shown but NOT
judged while the 20-session R per lot is <= 0. Per account (Testing H / G / A-F; Gen and the Graveyard are left out of
owner text). R = journal pnl_adj / $ risk (live fills + LR8 fees), closed lots of run kind paper/live, from the
journals via git show (read-only). Educational only - not financial advice.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[2]))
import fwdlib as F  # noqa: E402

DAILY, WEEKLY = HERE / "daily.csv", HERE / "weekly"
HIST_FROM = "2026-10-23"
DAY_BAR, FLOOR_BAR, MEDIAN_BAR = -20.0, -40.0, -2.0
DCOLS = ["date", "acct", "lots", "day_R", "day_ok", "floor20", "floor_ok", "median20", "median_ok", "r_per_lot20",
         "t_day20", "verdict", "rule_changes"]


def history(end: str) -> pd.DataFrame:
    t = F.live_lots(None, F.ARENA8, since=HIST_FROM)
    return t[(t.date <= end) & t.R.notna()]


def rho(day_lots: pd.DataFrame) -> float:
    """in-day lot correlation: rho = (Var(day sum)/n - var(lot)) / ((n - 1) var(lot)), n = mean lots per day."""
    s = day_lots.groupby("date").R.agg(["sum", "size"])
    v = float(day_lots.R.var(ddof=1))
    n = float(s["size"].mean())
    if len(s) < 3 or not v > 0 or n <= 1:
        return float("nan")
    return float(np.clip((s["sum"].var(ddof=1) / n - v) / ((n - 1) * v), -1.0, 1.0))   # approximation; clipped


def card(t: pd.DataFrame, day: str) -> list[dict]:
    rows = []
    for a in F.ARENA8:
        g = t[t.acct == a]
        per = g.groupby("date").R.sum()
        if day not in per.index:
            continue
        last20 = per[per.index <= day].tail(20)
        lots20 = g[g.date.isin(last20.index)]
        rpl = float(lots20.R.mean())
        tday = F.tstat(lots20.groupby("date").R.mean())
        dR = float(per[day])
        ok_d, ok_f, ok_m = dR >= DAY_BAR, float(last20.sum()) >= FLOOR_BAR, float(last20.median()) > MEDIAN_BAR
        v = "Stage-1 OK" if ok_d and ok_f and ok_m else "Stage-1 MISS: " + ", ".join(
            x for x, ok in (("day < -20R", ok_d), ("20-session floor < -40R", ok_f), ("median day <= -2R", ok_m)) if not ok)
        rows.append(dict(date=day, acct=a, lots=int((g.date == day).sum()), day_R=round(dR, 2), day_ok=int(ok_d),
                         floor20=round(float(last20.sum()), 2), floor_ok=int(ok_f), median20=round(float(last20.median()), 2),
                         median_ok=int(ok_m), r_per_lot20=round(rpl, 3), t_day20=round(tday, 2) if tday == tday else "",
                         verdict=v))
    return rows


def run_day(day: str) -> list[dict]:
    F.assert_open(day)
    F.fetch_branches([F.BRANCHES[a] for a in F.ARENA8])
    t = history(day)
    rows = card(t, day)
    rc = "; ".join(F.rule_changes(day, day))
    for r in rows:
        r["rule_changes"] = rc
    F.upsert(DAILY, DCOLS, rows, day)
    return rows


def week(day: str) -> Path:
    F.fetch_branches([F.BRANCHES[a] for a in F.ARENA8])
    t = history(day)
    ses = sorted(t.date.unique())
    wk = [d for d in ses if pd.Timestamp(d).isocalendar()[:2] == pd.Timestamp(day).isocalendar()[:2]]
    lines = ["Educational only — not financial advice.", "", f"# Stage-1 scorecard, week of {wk[0] if wk else day}",
             "", f"Sessions this week: {', '.join(d[5:] for d in wk)}. Bars (GOAL-STAGES): no day < −20R; 20-session floor "
             "≥ −40R; median day > −2R; R per lot trending up. Red days and green weeks are shown, not judged, while the "
             "20-session R per lot ≤ 0.", "",
             "| Account | Week R | Worst day | Days < −20R | 20-session floor | Median day (20) | R/lot (20) | day t | "
             "R/lot trend (prev 20) | Lots/day | ρ in-day | Red days (wk) | Green weeks (last 5) | Stage 1 |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for a in F.ARENA8:
        g = t[t.acct == a]
        per = g.groupby("date").R.sum()
        if per.empty:
            continue
        w = per[per.index.isin(wk)]
        last20 = per.tail(20)
        prev20 = per.iloc[-40:-20] if len(per) > 20 else per.iloc[:0]
        l20 = g[g.date.isin(last20.index)]
        lp = g[g.date.isin(prev20.index)]
        rpl, rpp = float(l20.R.mean()), float(lp.R.mean()) if len(lp) else float("nan")
        weeks = per.groupby(pd.to_datetime(per.index).to_period("W")).sum().tail(5)
        ok = (w.min() >= DAY_BAR if len(w) else True) and last20.sum() >= FLOOR_BAR and last20.median() > MEDIAN_BAR
        judged = rpl > 0
        lines.append(f"| {F.NAMES[a]} | {w.sum():+.1f} | {w.min():+.1f} | {int((w < DAY_BAR).sum())} | {last20.sum():+.1f} | "
                     f"{last20.median():+.1f} | {rpl:+.3f} | {F.tstat(l20.groupby('date').R.mean()):+.2f} | "
                     f"{'up' if rpl > rpp else 'down' if rpl < rpp else 'n/a'} ({rpp:+.3f}) | "
                     f"{l20.groupby('date').size().mean():.0f} | {rho(l20):+.2f} | "
                     f"{int((w < 0).sum())}{'' if judged else ' (not judged)'} | {int((weeks > 0).sum())}/{len(weeks)}"
                     f"{'' if judged else ' (not judged)'} | {'OK' if ok else 'MISS'} |")
    rc = F.rule_changes((pd.Timestamp(day) - pd.Timedelta(days=42)).strftime("%Y-%m-%d"), day)
    lines += ["", "**Rule / config changes inside the 20-session window** (research/ledger.jsonl effective dates; results "
              "before and after them are different regimes):", ""] + [f"- {x}" for x in rc[-25:]]
    lines += ["", "Daily verdict lines: research/forward/stage1/daily.csv. Gen and the Graveyard are not shown.", "",
              "Educational only — not financial advice."]
    WEEKLY.mkdir(exist_ok=True)
    p = WEEKLY / f"{day}.md"
    p.write_text("\n".join(lines) + "\n")
    return p


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", action="append", default=[])
    ap.add_argument("--week")
    a = ap.parse_args()
    for d in a.date:
        for r in run_day(d):
            print(json.dumps({k: r[k] for k in ("date", "acct", "day_R", "floor20", "median20", "verdict")}))
    if a.week:
        print(week(a.week))
    print("Educational only - not financial advice.")
