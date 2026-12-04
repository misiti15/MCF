""""New this week" on the leaderboard (owner 2026-12-04: "It seems like I'm having to hunt and dig for the new setups").
Report only: no setup, exit or account change.

A setup is NEW when it is live now outside the Graveyard (docs/live/assignments.json; Setup Generator-only setups have
their own card and stay off, as on the leaderboard) and either
  - its first Live lot (any account) is within the last 7 calendar days, or
  - it has no Live lot yet and was added (assignment `since`, `from` empty) within the last 7 calendar days.
`moved` lists setups that changed account in the window (not new setups; shown as one line).
Live record so far = its closed Live lots in every account, LR8 R after costs, identical signals once.

    python -m mcf.report.new_setups [--day YYYY-MM-DD]   -> docs/live/new_setups.json
Educational only - not financial advice."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "live" / "new_setups.json"
NAMES = ROOT / "docs" / "live" / "setup_names.json"
DISCLAIMER = "Educational only — not financial advice."
WINDOW_DAYS = 7
OFF = {"graveyard", "gen"}


def build(trades: pd.DataFrame, assign: dict | None, names: dict | None, day: str, window: int = WINDOW_DAYS,
          now: str | None = None) -> dict:
    cutoff = (pd.Timestamp(day) - pd.Timedelta(days=window)).strftime("%Y-%m-%d")
    t = trades if trades is not None and len(trades) else pd.DataFrame(columns=["strategy", "date", "r"])
    t = t[t["date"].astype(str).str[:10] <= day]
    g = t.groupby("strategy")
    first = g["date"].min().astype(str).str[:10]
    labels = (assign or {}).get("labels") or {}
    rows, moved = [], []
    for s, a in ((assign or {}).get("setups") or {}).items():
        accts = [k for k in (a.get("accounts") or []) if k not in OFF]
        if not accts or a.get("no_leaderboard") or a.get("archived"):
            continue
        since = str(a.get("since") or "")[:10]
        f = first.get(s)
        if a.get("from") and since >= cutoff:              # moved between accounts this week (not a new setup)
            moved.append({"setup": s, "name": ((names or {}).get(s) or {}).get("name") or s, "since": since,
                          "from": [labels.get(k, k) for k in a["from"]], "to": [labels.get(k, k) for k in accts]})
        if f is not None:
            if f < cutoff:
                continue
            why = "first Live trade"
        elif a.get("from") is None and since and since >= cutoff:
            why = "added, no Live trade yet"
        else:
            continue
        x = t[t["strategy"] == s]
        rows.append({"setup": s, "name": ((names or {}).get(s) or {}).get("name") or s,
                     "side": ((names or {}).get(s) or {}).get("side"),
                     "accounts": [{"key": k, "label": labels.get(k, k)} for k in accts],
                     "added": since or None, "first_live": f, "why": why, "trades": int(len(x)),
                     "sessions": int(x["date"].nunique()), "total_r": round(float(x["r"].sum()), 2) if len(x) else 0.0,
                     "avg_r": round(float(x["r"].mean()), 3) if len(x) else None})
    rows.sort(key=lambda r: (r["first_live"] or r["added"] or "", r["setup"]), reverse=True)
    return {"title": "New this week", "source": "Live", "asof": day, "since": cutoff, "window_days": window,
            "generated": now or pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d %H:%M ET"),
            "definition": (f"Live now outside the Graveyard and first Live trade on or after {cutoff}, or added on or "
                           f"after {cutoff} with no Live trade yet. Record = closed Live trades in every account, LR8 R "
                           f"after costs, identical signals once."),
            "setups": rows, "moved": sorted(moved, key=lambda m: (m["since"], m["setup"]), reverse=True),
            "disclaimer": DISCLAIMER}


def _names() -> dict:
    try:
        return json.loads(NAMES.read_text())
    except (OSError, ValueError):
        return {}


def main_from(trades: pd.DataFrame, assign: dict | None, day: str) -> str:
    doc = build(trades, assign, _names(), day)
    OUT.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    return f"New this week {day}: {len(doc['setups'])} setups -> {OUT.relative_to(ROOT)}"


def main(argv=None) -> dict:
    ap = argparse.ArgumentParser(description="New this week (docs/live/new_setups.json)")
    ap.add_argument("--day")
    ap.add_argument("--remote", default="origin")
    a = ap.parse_args(argv)
    from . import c20 as C20
    t = C20.read_journals(a.remote)["trades"]
    day = a.day or (str(t["date"].max()) if len(t) else pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d"))
    print(main_from(t, C20._load_assign(), day))
    print(DISCLAIMER)
    return json.loads(OUT.read_text())


if __name__ == "__main__":
    main()
