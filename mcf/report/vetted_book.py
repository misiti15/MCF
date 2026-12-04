"""Vetted book weekly forward scorecard (owner 2026-12-04: "I want to know that very highly vetted and tested setups are
still proving good results, and that an accumulation of those setups in an account can otherwise succeed ... I don't
want to create a new primary account"). A REPORT, not an account: it never trades and changes no setup, exit, risk or
account.

Each Monday the list of setups passing the vetted bar on their Live record up to the prior Friday is frozen (only lots
dated BEFORE that Monday are read: no hindsight), then that frozen group's Live lots in the week that follows are scored
as ONE book:
  - bar "30/15" (default, the C3-ROT / FOOTRACE reps standard): >= 30 trades AND >= 15 traded sessions
  - bar "20/8"  (looser, W1-BAR reps):                            >= 20 trades AND >= 8 traded sessions
  both with total R > 0 AND avg R without the best day > 0.
Basis: closed Live lots (journal run 1) of every account except the Graveyard, LR8 R after costs
(mcf.costs.cost_r_lr8, the DQ-P3 reporting basis), identical signals (setup|symbol|date|entry minute) counted once.
Per week: daily R (every session the arena traded; a session where the book traded nothing counts as 0R), week R, week R
without its best day, green days, worst day, day-clustered t (t of the daily book R), trades and avg R per trade.
Rule / config changes effective inside each week come from research/ledger.jsonl (rule-change context, owner 2026-11-02).

    python -m mcf.report.vetted_book [--day YYYY-MM-DD] [--remote origin]   -> docs/live/vetted_book.json
Run after the close with the mcf-data* branches fetched (.github/workflows/primary-candidates.yml, via
mcf.report.dash_refresh). Educational only - not financial advice."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "live" / "vetted_book.json"
DISCLAIMER = "Educational only — not financial advice."
GRAVEYARD = "graveyard"
BARS = {"30/15": {"trades": 30, "sessions": 15}, "20/8": {"trades": 20, "sessions": 8}}
DEFAULT_BAR = "30/15"


def _r(v, nd=2):
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return round(f, nd) if np.isfinite(f) else None


# ------------------------------------------------------------------------------------------------------ lots
def prepare(trades: pd.DataFrame | None, cfg: dict | None = None) -> pd.DataFrame:
    """Live lots: setup, symbol, date, entry_time, account, r (LR8 R after costs), non-Graveyard, identical signals once.
    `trades` is a journal frame (strategy, symbol, date, entry_time, account, ...); an `r` column already after costs
    (mcf.report.c20.read_journals) is used as is, otherwise R is costed here with mcf.costs.cost_r_lr8."""
    cols = ["setup", "symbol", "date", "entry_time", "account", "r"]
    if trades is None or not len(trades):
        return pd.DataFrame(columns=cols)
    t = trades.copy()
    if "r" not in t:
        from ..costs import cost_r_lr8
        if cfg is None:
            from ..config import load_config
            cfg = load_config()
        t["r"] = cost_r_lr8(t, cfg)
    x = pd.DataFrame({"setup": t["strategy"].astype(str), "symbol": t["symbol"].astype(str),
                      "date": t["date"].astype(str).str[:10], "entry_time": t["entry_time"].astype(str).str[:16],
                      "account": t["account"].astype(str) if "account" in t else "", "r": pd.to_numeric(t["r"], errors="coerce")})
    x = x[x["r"].notna() & (x["account"] != GRAVEYARD)]
    x = x.drop_duplicates(["setup", "symbol", "date", "entry_time"]).sort_values(["date", "entry_time"], kind="mergesort")
    return x.reset_index(drop=True)[cols]


def record(lots: pd.DataFrame) -> pd.DataFrame:
    """Per setup: n, sessions, total_r, avg_r, exbest_avg_r (avg R without its best session)."""
    cols = ["n", "sessions", "total_r", "avg_r", "exbest_avg_r"]
    if lots is None or not len(lots):
        return pd.DataFrame(columns=cols)
    d = lots.groupby(["setup", "date"])["r"].agg(["size", "sum"]).reset_index()
    g = d.groupby("setup")
    n, tot = g["size"].sum(), g["sum"].sum()
    best = d.loc[d.groupby("setup")["sum"].idxmax()].set_index("setup")
    rest_n = n - best["size"].reindex(n.index)
    rest_r = tot - best["sum"].reindex(n.index)
    out = pd.DataFrame({"n": n, "sessions": g.size(), "total_r": tot, "avg_r": tot / n,
                        "exbest_avg_r": (rest_r / rest_n).where(rest_n > 0)})
    return out[cols]


def picks(lots: pd.DataFrame, monday: str, min_trades: int, min_sessions: int) -> list[str]:
    """Setups passing the bar on their Live lots dated strictly before `monday` (no hindsight), best avg R first."""
    prior = lots[lots["date"] < monday]
    b = record(prior)
    if not len(b):
        return []
    ok = b[(b["n"] >= min_trades) & (b["sessions"] >= min_sessions) & (b["total_r"] > 0) & (b["exbest_avg_r"] > 0)]
    return list(ok.sort_values(["avg_r", "n"], ascending=[False, False], kind="mergesort").index)


def score_week(lots: pd.DataFrame, members: list[str], monday: str, asof: str | None = None) -> dict:
    """The frozen group's Live lots in the week starting `monday` (through Sunday, capped at `asof`) as one book."""
    end = (pd.Timestamp(monday) + pd.Timedelta(days=6)).strftime("%Y-%m-%d")
    if asof:
        end = min(end, asof)
    wk = lots[(lots["date"] >= monday) & (lots["date"] <= end)]
    sessions = sorted(wk["date"].unique())                     # every session the arena traded this week
    bk = wk[wk["setup"].isin(set(members))]
    by = bk.groupby("date")["r"].agg(["size", "sum"]).reindex(sessions).fillna(0.0)
    # context: the same book counting only each setup's first 20 lots per session (the C20 cap; pile-up days)
    cap = bk[bk.groupby(["setup", "date"]).cumcount() < 20]["r"].sum() if len(bk) else 0.0
    days = [{"date": d, "trades": int(by.at[d, "size"]), "r": _r(by.at[d, "sum"])} for d in sessions]
    dr = by["sum"].to_numpy(dtype=float)
    n_tr = int(by["size"].sum())
    out = {"sessions": len(sessions), "trades": n_tr, "days": days, "week_r": _r(dr.sum()) if len(dr) else None,
           "avg_r": _r(dr.sum() / n_tr, 3) if n_tr else None, "week_r_exbest": None, "best_day": None,
           "green_days": int((dr > 0).sum()), "red_days": int((dr < 0).sum()), "worst_day": _r(dr.min()) if len(dr) else None,
           "t_day": None, "setups_traded": int(bk["setup"].nunique()), "week_r_first20": _r(cap) if len(dr) else None}
    if len(dr):
        i = int(np.argmax(dr))
        out["best_day"] = sessions[i]
        out["week_r_exbest"] = _r(dr.sum() - dr[i])
    if len(dr) >= 3:
        sd = float(np.std(dr, ddof=1))
        out["t_day"] = _r(dr.mean() / (sd / np.sqrt(len(dr))), 2) if sd > 0 else None
    return out


def mondays(first: str, last: str) -> list[str]:
    a = pd.Timestamp(first) - pd.Timedelta(days=pd.Timestamp(first).weekday())
    b = pd.Timestamp(last) - pd.Timedelta(days=pd.Timestamp(last).weekday())
    return [d.strftime("%Y-%m-%d") for d in pd.date_range(a, b, freq="7D")]


def build(lots: pd.DataFrame, asof: str, ledger: list[dict] | None = None, now: str | None = None,
          bars: dict | None = None) -> dict:
    """docs/live/vetted_book.json from prepared lots (prepare()); weeks from the first Live week to `asof`'s week."""
    bars = bars or BARS
    lots = lots[lots["date"] <= asof] if len(lots) else lots
    weeks = mondays(str(lots["date"].min()), asof) if len(lots) else []
    try:
        from .primary_candidates import rule_notes
    except Exception:                                          # pragma: no cover - notes are context only
        rule_notes = None
    out_bars = {}
    for key, b in bars.items():
        rows = []
        for m in weeks:
            mem = picks(lots, m, b["trades"], b["sessions"])
            if not mem:
                continue                                       # nothing vetted yet at that Monday
            prior = record(lots[lots["date"] < m]).reindex(mem)
            sc = score_week(lots, mem, m, asof)
            end = min((pd.Timestamp(m) + pd.Timedelta(days=6)).strftime("%Y-%m-%d"), asof)
            wk = lots[(lots["date"] >= m) & (lots["date"] <= end) & lots["setup"].isin(mem)]
            per = wk.groupby("setup")["r"].agg(["size", "sum"]) if len(wk) else None
            fri = (pd.Timestamp(m) + pd.Timedelta(days=4)).strftime("%Y-%m-%d")
            row = {"week": m, "frozen_with_lots_before": m, "complete": asof >= fri, "n_setups": len(mem), **sc,
                   "members": [{"setup": s, "prior_trades": int(prior.at[s, "n"]), "prior_sessions": int(prior.at[s, "sessions"]),
                                "prior_avg_r": _r(prior.at[s, "avg_r"], 3), "prior_exbest_avg_r": _r(prior.at[s, "exbest_avg_r"], 3),
                                "week_trades": int(per.at[s, "size"]) if per is not None and s in per.index else 0,
                                "week_r": _r(per.at[s, "sum"]) if per is not None and s in per.index else 0.0}
                               for s in mem]}
            if rule_notes and ledger is not None:
                row["rule_changes"] = rule_notes(ledger, m, fri, max_dates=3)["text"]
            rows.append(row)
        done = [r for r in rows if r["complete"] and r["week_r"] is not None]
        wr = np.array([r["week_r"] for r in done], dtype=float)
        all_days = np.array([d["r"] for r in rows for d in r["days"]], dtype=float)
        cum = {"weeks": len(done), "total_r": _r(wr.sum()) if len(wr) else None,
               "green_weeks": int((wr > 0).sum()), "avg_week_r": _r(wr.mean()) if len(wr) else None,
               "sessions": int(len(all_days)), "green_days": int((all_days > 0).sum()),
               "total_r_incl_current": _r(all_days.sum()) if len(all_days) else None,
               "t_day": (_r(all_days.mean() / (all_days.std(ddof=1) / np.sqrt(len(all_days))), 2)
                         if len(all_days) >= 3 and all_days.std(ddof=1) > 0 else None)}
        if len(all_days):
            bi = int(np.argmax(all_days))
            cum["total_r_exbest_day"] = _r(all_days.sum() - all_days[bi])
        out_bars[key] = {"min_trades": b["trades"], "min_sessions": b["sessions"], "weeks": rows, "summary": cum}
    now = now or pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d %H:%M ET")
    return {"title": "Vetted book",
            "source": "Live",
            "definition": ("Each Monday the setups passing the vetted bar on their Live record before that Monday are "
                           "frozen (bar 30/15: >= 30 trades and >= 15 traded sessions; bar 20/8: >= 20 trades and >= 8 "
                           "sessions; both with total R > 0 and avg R without the best day > 0), then their Live trades "
                           "that week are scored as one book. Every account except the Graveyard, LR8 R after costs, "
                           "identical signals once. A report, not an account: no orders, nothing changes."),
            "default_bar": DEFAULT_BAR, "asof": asof, "generated": now, "lots": int(len(lots)),
            "first_session": str(lots["date"].min()) if len(lots) else None,
            "bars": out_bars, "disclaimer": DISCLAIMER}


def main_from(trades: pd.DataFrame, day: str) -> str:
    from .primary_candidates import read_ledger
    doc = build(prepare(trades), day, ledger=read_ledger())
    OUT.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    b = doc["bars"].get(DEFAULT_BAR) or {}
    last = (b.get("weeks") or [{}])[-1]
    return (f"Vetted book {day}: {len(b.get('weeks') or [])} weeks at {DEFAULT_BAR}; this week {last.get('week')} "
            f"{last.get('n_setups')} setups, {last.get('week_r')}R -> {OUT.relative_to(ROOT)}")


def main(argv=None) -> dict:
    ap = argparse.ArgumentParser(description="Vetted book weekly forward scorecard (docs/live/vetted_book.json)")
    ap.add_argument("--day", help="last completed session (default: latest lot date in the journals)")
    ap.add_argument("--remote", default="origin")
    a = ap.parse_args(argv)
    from .c20 import read_journals
    t = read_journals(a.remote)["trades"]
    day = a.day or (str(t["date"].max()) if len(t) else pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d"))
    print(main_from(t, day))
    print(DISCLAIMER)
    return json.loads(OUT.read_text())


if __name__ == "__main__":
    main()
