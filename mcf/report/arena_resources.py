"""Arena resource skips per account, with the "held by itself / held by another setup" split (WK-08, 2027-01-02).

Report only. Refreshes docs/live/arena_resources.json, the file the ROT2 gate reads (mcf/rotation.py family_caps: a
family cap applies only in an account whose resource_skip_frac is above arena_rotation.min_resource_skip_frac, 0.05).
No rule, line or threshold is changed here: the 1% seat-audit line and the 5% ROT2 line stay as they are.

Source: Live (journal run 1 on the state branches), signals of the last N sessions (default 5, the seat audit's window).
A resource skip is a signal skipped for room, not for quality or an automatic loss rule: symbol crowding (lot cap,
opposite side held, twin held, already in symbol), a per-setup cap, slots full, buying power, or an account halt
(daily loss limit / halted / scaled loss limit / shock-v failsafe). The per-setup -2R latch, cost / spread / borrow
filters and the burst brake are NOT resource skips (same definition as the 11-18 file and the 12-24 seat-use audit).

For the crowding skips the runner journals who held the symbol (signals.info `held_by`): "own" = only the skipped
setup's own lots were in the way (it blocked its own refire), "other" = at least one other setup held a lot.

    python -m mcf.report.arena_resources [--remote origin] [--until YYYY-MM-DD] [--sessions 5]

Educational only - not financial advice.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import subprocess
import tempfile
from pathlib import Path

from .arena_reps import BRANCHES

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "live" / "arena_resources.json"
LABELS = {"primary": "Testing H", "testing": "Testing G", "testing2": "Testing A", "explore1": "Testing B",
          "livelab": "Testing C", "testingd": "Testing D", "testinge": "Testing E", "testingf": "Testing F",
          "gen": "Setup Generator"}
CROWDING = ("lot cap", "opposite side held", "twin held", "already in symbol")
HALT = ("daily loss limit", "halted", "scaled loss limit", "shock-v failsafe")
DISCLAIMER = "Educational only - not financial advice."


def bucket(status: str | None, reason: str | None) -> str | None:
    """The resource bucket of a journaled signal, or None when it is not a resource skip."""
    s, r = str(status or ""), str(reason or "").lower()
    if s == "rejected":
        return "buying power" if "buying_power" in r or "buying power" in r else None
    if s != "skipped":
        return None
    if r.startswith(CROWDING):
        return "symbol crowding"
    if r.startswith(("max positions for this setup", "max lots per symbol for this setup")):
        return "per-setup cap"
    if r.startswith("max concurrent positions"):
        return "slots full"
    if r.startswith(HALT):                      # "setup daily loss limit" (the per-setup latch) does not start with these
        return "account halt"
    return None


def holder(setup: str, info: str | None) -> str:
    """own / other / unknown for a crowding skip, from the journaled `held_by` list."""
    try:
        held = [str(x) for x in (json.loads(info or "{}").get("held_by") or [])]
    except (ValueError, AttributeError):
        held = []
    if not held:
        return "unknown"
    return "own" if all(h == setup for h in held) else "other"


def build(journals: dict, until: str | None = None, sessions: int = 5) -> dict:
    """journals: account -> sqlite path. Pure (testable). Window = each account's last `sessions` days with signals."""
    out = {}
    for acct, path in journals.items():
        c = sqlite3.connect(path)
        try:
            q = "SELECT substr(day,1,10), strategy, status, reason, info FROM signals WHERE run_id=1"
            rows = [r for r in c.execute(q) if r[0] and (not until or r[0] <= until)]
        finally:
            c.close()
        days = sorted({r[0] for r in rows})[-sessions:]
        rows = [r for r in rows if r[0] in days]
        by, split, lot, top = {}, {"own": 0, "other": 0, "unknown": 0}, {"own": 0, "other": 0, "unknown": 0}, {}
        for _, setup, status, reason, info in rows:
            b = bucket(status, reason)
            if b is None:
                continue
            by[b] = by.get(b, 0) + 1
            top[setup] = top.get(setup, 0) + 1
            if b == "symbol crowding":
                h = holder(str(setup), info)
                split[h] += 1
                if str(reason or "").lower().startswith("lot cap"):
                    lot[h] += 1
        res = sum(by.values())
        out[acct] = {"signals": len(rows), "resource_skips": res,
                     "resource_skip_frac": round(res / len(rows), 4) if rows else None,
                     "window": f"{days[0]}..{days[-1]}" if days else None, "sessions": len(days), "by_reason": by,
                     "crowding_held_by": split, "lot_cap_held_by": lot,
                     "top_setups": dict(sorted(top.items(), key=lambda kv: (-kv[1], kv[0]))[:3])}
    return out


def seat_audit_lines(accounts: dict) -> list[str]:
    """Plain lines for the seat-fill note: the account share and, for crowding skips, who was in the way."""
    lines = []
    for acct, v in accounts.items():
        if not v.get("signals"):
            continue
        s, lc = v["crowding_held_by"], v["lot_cap_held_by"]
        line = (f"{LABELS.get(acct, acct)}: {v['resource_skips']} resource skips / {v['signals']} signals "
                f"({100 * v['resource_skip_frac']:.2f}%, {v['window']})")
        if sum(s.values()):
            line += (f"; symbol crowding {sum(s.values())}: {s['own']} held by itself, {s['other']} held by another setup"
                     + (f", {s['unknown']} holder not journaled" if s["unknown"] else ""))
        if sum(lc.values()):
            line += f" (lot cap {sum(lc.values())}: {lc['own']} itself / {lc['other']} another)"
        lines.append(line)
    return lines


def from_branches(remote: str = "origin", until: str | None = None, sessions: int = 5) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        jpaths = {}
        for acct, b in BRANCHES.items():
            if acct == "graveyard":             # the Graveyard is not an arena account (no seat audit, no ROT2 gate)
                continue
            raw = subprocess.run(["git", "-C", str(ROOT), "show", f"{remote}/{b}:journal.db"], capture_output=True).stdout
            if raw:
                p = Path(tmp) / f"{acct}.db"
                p.write_bytes(raw)
                jpaths[acct] = p
        return build(jpaths, until, sessions)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--until")
    ap.add_argument("--sessions", type=int, default=5)
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)
    accts = from_branches(a.remote, a.until, a.sessions)
    wins = sorted({v["window"] for v in accts.values() if v.get("window")})
    doc = {"note": "ROT2 (owner yes 2026-11-18): per-account resource-skip share of Live signals (symbol crowding, "
                   "per-setup cap, slots, buying power, account halt; NOT the per-setup -2R latch or the cost / spread / "
                   "borrow filters), last sessions of journal run 1. C3-ROT family caps apply only where "
                   "resource_skip_frac > arena_rotation.min_resource_skip_frac (0.05). crowding_held_by / "
                   "lot_cap_held_by: own = only the skipped setup's own lots were in the way, other = another setup "
                   "held a lot (display only; no rule change). python -m mcf.report.arena_resources. " + DISCLAIMER,
           "asof": max((v["window"][-10:] for v in accts.values() if v.get("window")), default=a.until),
           "window": wins[0] if len(wins) == 1 else "; ".join(wins),
           "source": "Live: journal run 1 signals on the state branches (mcf/report/arena_resources.py)",
           "accounts": accts}
    Path(a.out).write_text(json.dumps(doc, indent=1) + "\n")
    for line in seat_audit_lines(accts):
        print(line)
    print(f"-> {a.out}. {DISCLAIMER}")
    return doc


if __name__ == "__main__":
    main()
