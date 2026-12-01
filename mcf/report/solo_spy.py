"""Solo vs SPY card (owner decision 2026-12-01, MCF Board SOLO-SHADOW = yes). Report only: computed nightly from the live
journals; it never trades and changes no setup, exit or account.

Each candidate setup is treated as its own account (a "solo book"):
  - daily R = the setup's closed live lots that session (non-Graveyard accounts, LR8 R after costs, identical signals once)
  - risk per trade (% of the book per 1R) is set before each session so the book's daily volatility matches SPY's over
    the trailing 20 sessions: risk = stdev(SPY daily % return) / stdev(setup daily R), both over the same 20 sessions
    (sessions without a lot count 0R); fewer than 3 traded sessions there -> all earlier sessions; capped at 2% per R
  - book % per session = risk x daily R, compounded; since start = from START (2026-12-02); week to date = this ISO
    week's sessions; worst week = the lowest compounded weekly return; drawdown = the deepest fall from a peak
SPY: daily closes (read-only market-data GET), close-to-close % return.
Candidates: the top 10 by C20 (research rule, docs/live/c20.json top_c20) plus the 17 leaders that enter the top 25 once
pile-up days are excluded (research/solo_1130/out/posthoc_new_ex_pileup_top25.csv); the card shows the 10 best by C20 rank
first and the rest on demand. Output: docs/live/solo_spy.json. Educational only - not financial advice."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "live" / "solo_spy.json"
EXPILE = ROOT / "research" / "solo_1130" / "out" / "posthoc_new_ex_pileup_top25.csv"
START = "2026-12-02"
WINDOW, MIN_TRADED, MAX_RISK_PCT = 20, 3, 2.0
TOP_N, SHOW_N = 10, 10
DISCLAIMER = "Educational only — not financial advice."


def expile_leaders(path: Path = EXPILE) -> list[str]:
    """The 17 setups that enter the top 25 once pile-up days are excluded (SOLO-1130 post-hoc)."""
    try:
        return list(pd.read_csv(path, comment="#")["setup"].astype(str))
    except (OSError, KeyError, ValueError):
        return []


def candidates(top_c20: list[str], expile: list[str]) -> list[dict]:
    out, seen = [], set()
    for s in top_c20[:TOP_N]:
        out.append({"setup": s, "group": "C20 top 10"})
        seen.add(s)
    for s in expile:
        if s not in seen:
            out.append({"setup": s, "group": "ex-pile-up leader"})
            seen.add(s)
    return out


def risk_pct(day_r: pd.Series, spy_ret: pd.Series, sessions: list[str], day: str) -> float | None:
    """% of the book per 1R for `day`, from the WINDOW sessions before it (no look-ahead). None = cannot size yet."""
    prior = [d for d in sessions if d < day]
    if len(prior) < 2:
        return None
    win = prior[-WINDOW:]
    s_spy = spy_ret.reindex(win).dropna()
    if len(s_spy) < 2:
        return None
    r = day_r.reindex(win, fill_value=0.0)
    if int((day_r.reindex(win).fillna(0.0) != 0).sum()) < MIN_TRADED:
        first = day_r.index.min() if len(day_r) else None
        r = day_r.reindex([d for d in prior if first is not None and d >= first], fill_value=0.0)
    sd = float(r.std(ddof=1)) if len(r) >= 2 else 0.0
    if not sd > 0:
        return None
    return float(min(MAX_RISK_PCT, float(s_spy.std(ddof=1)) * 100.0 / sd))


def _stats(ret_pct: pd.Series, last: str) -> dict:
    """ret_pct: % per session indexed by date (str). Compounded since start, week to date, worst week, max drawdown."""
    if not len(ret_pct):
        return {"since_pct": None, "wtd_pct": None, "worst_week_pct": None, "max_dd_pct": None, "sessions": 0}
    g = 1.0 + ret_pct.astype(float) / 100.0
    eq = g.cumprod()
    dd = float((eq / eq.cummax() - 1.0).min() * 100.0)
    wk = pd.Series(pd.to_datetime(ret_pct.index).to_period("W-FRI").astype(str), index=ret_pct.index)
    weekly = g.groupby(wk.values).prod() - 1.0
    this = wk.get(last)
    wtd = float(weekly.get(this, 0.0) * 100.0) if this is not None else None
    return {"since_pct": round(float(eq.iloc[-1] - 1.0) * 100.0, 2), "wtd_pct": None if wtd is None else round(wtd, 2),
            "worst_week_pct": round(float(weekly.min()) * 100.0, 2), "max_dd_pct": round(min(0.0, dd), 2),
            "sessions": int(len(ret_pct))}


def build(trades: pd.DataFrame, c20: dict, spy_close: pd.Series, day: str, expile: list[str] | None = None,
          start: str = START) -> dict:
    """trades: live lots (account, strategy, date, r); c20: docs/live/c20.json; spy_close: daily closes by date str."""
    expile = expile_leaders() if expile is None else expile
    cands = candidates(c20.get("top_c20") or [], expile)
    rank = {s: i + 1 for i, s in enumerate(c20.get("top_c20") or [])}
    spy_close = spy_close.sort_index()
    spy_close.index = [str(d)[:10] for d in spy_close.index]
    spy_ret = spy_close.pct_change().dropna()
    sessions = [d for d in spy_close.index if d <= day]
    run = [d for d in sessions if d >= start]
    t = trades[trades["account"] != "graveyard"] if len(trades) else trades
    rows = []
    for c in cands:
        s = c["setup"]
        g = t[t["strategy"] == s] if len(t) else t
        day_r = g.groupby("date")["r"].sum() if len(g) else pd.Series(dtype=float)
        day_n = g.groupby("date").size() if len(g) else pd.Series(dtype=int)
        rets, risks = {}, {}
        for d in run:
            k = risk_pct(day_r, spy_ret, sessions, d)
            risks[d] = k
            rets[d] = (k or 0.0) * float(day_r.get(d, 0.0))
        nxt = risk_pct(day_r, spy_ret, sessions + ["9999-12-31"], "9999-12-31")
        st = _stats(pd.Series(rets, dtype=float), run[-1] if run else day)
        board = (c20.get("setups") or {}).get(s) or {}
        rows.append({**c, "c20_rank": rank.get(s), "c20": board.get("c20"), "piles_up": board.get("piles_up"),
                     "trades": int(day_n.reindex(run).fillna(0).sum()) if run else 0,
                     "r": round(float(day_r.reindex(run).fillna(0.0).sum()), 2) if run else 0.0,
                     "risk_pct_last": None if not run else (None if risks[run[-1]] is None else round(risks[run[-1]], 3)),
                     "risk_pct_next": None if nxt is None else round(nxt, 3), **st})
    rows.sort(key=lambda r: (r["c20_rank"] is None, r["c20_rank"] or 0))
    spy = _stats((spy_ret.reindex(run) * 100.0).dropna(), run[-1] if run else day)
    return {"note": "Solo vs SPY (owner SOLO-SHADOW 2026-12-01): each candidate as its own account, risk per trade set "
                    "before each session so the book's daily volatility matches SPY's over the trailing 20 sessions "
                    f"(capped at {MAX_RISK_PCT}% per R). Live journals, LR8 R after costs, non-Graveyard; computed nightly, "
                    "never traded. " + DISCLAIMER,
            "start": start, "asof": day, "sessions": len(run), "show_n": SHOW_N, "window": WINDOW,
            "max_risk_pct": MAX_RISK_PCT, "generated": pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d %H:%M ET"),
            "spy": spy, "books": rows}


def spy_closes(day: str, lookback_days: int = 90) -> pd.Series:
    """SPY daily closes up to and including `day` (read-only market-data GET via mcf.report.engine.fetch_daily)."""
    from .engine import fetch_daily

    nxt = (pd.Timestamp(day) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    d = fetch_daily("SPY", nxt, lookback_days)
    return pd.Series(d["close"].values, index=[str(x) for x in d.index], dtype=float) if len(d) else pd.Series(dtype=float)


def main_from(trades: pd.DataFrame, c20: dict, day: str) -> str:
    try:
        spy = spy_closes(day)
    except Exception as e:      # no market data: keep the last card
        return f"Solo vs SPY: not refreshed (SPY daily bars: {type(e).__name__})."
    if len(spy) < WINDOW // 2:
        return "Solo vs SPY: not refreshed (too few SPY daily bars)."
    doc = build(trades, c20, spy, day)
    OUT.write_text(json.dumps(doc, indent=1) + "\n")
    top = doc["books"][:3]
    return (f"Solo vs SPY {day}: {len(doc['books'])} books, {doc['sessions']} sessions since {doc['start']}; SPY "
            f"{doc['spy']['since_pct']}%; " + ", ".join(f"{b['setup'][:24]} {b['since_pct']}%" for b in top)
            + f" -> {OUT.relative_to(ROOT)}")
