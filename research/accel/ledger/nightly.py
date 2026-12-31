"""ACCEL-LEDGER nightly step (owner 2026-12-24: "yes, record only"). Educational only - not financial advice.

After the foot race, once the data branches hold the session: write ONE dated, append-only, hash-locked file of early
signs per seated setup (research/accel/ledger/rows/<day>.jsonl + <day>.manifest.json, schema predledger/v1, the exact
writer of research/accel_1222/r2/predledger/writer.py, code sha256 848c9aca...). It is evidence for a fair later test
of early-warning ideas ONLY: it never benches, kills, ranks or gates a setup (rule 26) and feeds nothing in trading.

    python research/accel/ledger/nightly.py --day 2026-12-23            # write the rows for one session
    python research/accel/ledger/nightly.py --day 2026-12-21 --check    # rebuild a date to a temp dir, compare hashes

Inputs (read-only, `git show` of the fetched origin/mcf-data* branches): every account's journal.db (live run 1, closed
trades, LR8 R after costs via mcf.costs.cost_r_lr8, cross-account dedupe strategy|symbol|date|entry_time[:16] in
the account order below) and setups/<date>.json (enabled and not benched = seated). Window 2026-10-06 .. <day>; only
rows dated <= <day> are used (no look-ahead). Same definitions as research/accel_1222/truth/build.py + build_seats.py.

Append-only: an existing rows/<day>.jsonl is never rewritten; if a rebuild would differ, the step reports it and keeps
the old file. Block anchors (every 7th session from 2026-12-01: 12-01, 12-10, 12-21, 12-31, ...): on an anchor day the
step says which block matured; scoring is `research/accel/ledger/score.py` (see NIGHTLY.md) and is reported to the owner
then (owner condition: "update the owner as soon as there is anything substantial")."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
import writer  # noqa: E402  (byte-identical copy of the predledger writer)
from mcf.execution.market_calendar import is_trading_day  # noqa: E402  (NYSE weekdays minus full-day closures)

ROWS = HERE / "rows"
START = "2026-10-06"
ANCHOR0 = "2026-12-01"
ACCTS = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]
BR = {a: ("mcf-data" if a == "primary" else f"mcf-data-{a}") for a in ACCTS}


def git(*a, ok=False) -> bytes | None:
    r = subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True)
    if r.returncode:
        if ok:
            return None
        raise RuntimeError(r.stderr[:300].decode(errors="replace"))
    return r.stdout


def side_of(name, side=None):
    n = str(name).lower()
    if re.search(r"(^|-)short($|-)", n) or "_short" in n:
        return "short"
    if re.search(r"(^|-)long($|-)", n) or "_long" in n:
        return "long"
    if side is not None and not pd.isna(side):
        return "long" if int(side) > 0 else "short"
    return "both"


def seats(last: str) -> pd.DataFrame:
    rows = []
    for acct, br in BR.items():
        names = (git("ls-tree", "--name-only", f"origin/{br}", "setups/", ok=True) or b"").decode().split()
        for n in names:
            d = n.split("/")[-1][:10]
            if not (START <= d <= last) or not is_trading_day(d):   # a roster file on a market holiday (12-25) is not a session
                continue
            try:
                j = json.loads(git("show", f"origin/{br}:{n}"))
            except (ValueError, RuntimeError):
                continue
            rot = j.get("rotation") or {}
            bench = set(rot.get("benched") or []) | set(((rot.get("footrace") or {}).get("benched")) or [])
            fb = set()
            for v in (rot.get("family_benched") or {}).values():
                fb |= set(v if isinstance(v, list) else [])
            for s, v in (j.get("strategies") or {}).items():
                if not (v or {}).get("enabled"):
                    continue
                rows.append((d, acct, s, int(not (s in bench or s in fb))))
    return pd.DataFrame(rows, columns=["date", "account", "setup", "seated"])


def truth(last: str):
    """(setup_sessions, trades) as research/accel_1222/truth/build.py builds them, window START..last."""
    from mcf.config import load_config
    from mcf.costs import cost_r_lr8
    from mcf.research.shadow_calib import family_of

    cfg = load_config()
    q = ("SELECT run_id, strategy, symbol, side, date, signal_time, entry_time, exit_time, entry, stop, target, exit, "
         "exit_reason, meta, shares, pnl, pnl_adj, mae_r, mfe_r, "
         "r_multiple FROM trades WHERE run_id = 1 AND exit_time IS NOT NULL")
    parts, src = [], {}
    for a in ACCTS:
        raw = git("show", f"origin/{BR[a]}:journal.db", ok=True)
        if raw is None:
            continue
        src[a] = hashlib.sha256(raw).hexdigest()[:16]
        with tempfile.NamedTemporaryFile(suffix=".db") as f:
            f.write(raw)
            f.flush()
            con = sqlite3.connect(f"file:{f.name}?mode=ro", uri=True)
            x = pd.read_sql(q, con)
            con.close()
        x["account"] = a
        parts.append(x)
    t = pd.concat(parts, ignore_index=True)
    t["date"] = t["date"].astype(str).str[:10]
    t = t[(t.date >= START) & (t.date <= last)].reset_index(drop=True)
    t["r"] = cost_r_lr8(t, cfg).astype(float)
    t = t[t["r"].notna()]
    t["k"] = t["strategy"] + "|" + t["symbol"] + "|" + t["date"] + "|" + t["entry_time"].astype(str).str[:16]
    t["acct_order"] = t["account"].map({a: i for i, a in enumerate(ACCTS)})
    t = t.sort_values(["acct_order", "date", "entry_time"], kind="mergesort").drop_duplicates("k").reset_index(drop=True)
    t["setup"] = t["strategy"]
    t["family"] = t["setup"].map(family_of)
    t["side"] = [side_of(s, v) for s, v in zip(t.setup, t.side)]
    tr = t[["account", "setup", "family", "side", "date", "r"]].copy()
    tr["r"] = tr["r"].round(4)
    se = seats(last)
    se = se[se.seated == 1][["date", "account", "setup"]]
    g = tr.groupby(["setup", "date", "account"]).agg(trades=("r", "size")).reset_index()
    base = se.assign(seated=1).merge(g, on=["setup", "date", "account"], how="outer")
    base["seated"] = base["seated"].fillna(0).astype(int)
    base["trades"] = base["trades"].fillna(0).astype(int)
    base.loc[(base.seated == 0) & (base.trades > 0), "seated"] = 1          # seat_inferred (traded, no roster row)
    base["family"] = base["setup"].map(family_of)
    side_map = tr.groupby("setup")["side"].agg(lambda v: v.mode().iat[0] if len(set(v)) == 1 else "both")
    base["side"] = base["setup"].map(side_map)
    base.loc[base.side.isna(), "side"] = base.loc[base.side.isna(), "setup"].map(side_of)
    return base, tr, src


def sessions(se: pd.DataFrame) -> list[str]:
    return sorted(se.date.unique())


def anchors(days: list[str]) -> list[str]:
    a = [d for d in days if d >= ANCHOR0]
    return a[::7]


def run(day: str, out: Path, check: bool = False) -> dict:
    ss, tr, src = truth(day)
    if day not in set(ss.date):
        return {"day": day, "status": "no seats recorded for this session yet (data branches not complete)"}
    rows = writer.build(day, ss, tr)
    tmp = Path(tempfile.mkdtemp())
    man = writer.write(day, rows, str(tmp), src)
    res = {"day": day, "rows": man["n"], "rows_sha256": man["rows_sha256"], "file_sha256": man["file_sha256"],
           "code_sha256": man["code_sha256"]}
    dst = out / f"{day}.jsonl"
    if check:
        res["status"] = "check only (nothing written)"
    elif dst.exists():
        old = hashlib.sha256(dst.read_bytes()).hexdigest()
        res["status"] = "already written; kept (append-only)" + ("" if old == man["file_sha256"] else
                                                                  f" - a rebuild now differs (old {old[:16]})")
    else:
        out.mkdir(parents=True, exist_ok=True)
        for n in (f"{day}.jsonl", f"{day}.manifest.json"):
            (out / n).write_bytes((tmp / n).read_bytes())
        sums = out / "SHA256SUMS"
        lines = [x for x in (sums.read_text().splitlines() if sums.exists() else []) if x.strip()]
        lines.append(f"{man['file_sha256']}  rows/{day}.jsonl")
        sums.write_text("\n".join(lines) + "\n")
        res["status"] = "written"
    for n in (f"{day}.jsonl", f"{day}.manifest.json"):
        (tmp / n).unlink()
    tmp.rmdir()
    days = sessions(ss)
    an = anchors(days)
    if day in an and an.index(day) > 0:
        res["matured_block"] = {"anchor": an[an.index(day) - 1], "sessions": days[days.index(an[an.index(day) - 1]) + 1:
                                                                                 days.index(day) + 1]}
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--day", required=True)
    ap.add_argument("--out", default=str(ROWS))
    ap.add_argument("--check", action="store_true", help="rebuild only and print the hashes; write nothing")
    a = ap.parse_args(argv)
    res = run(a.day, Path(a.out), a.check)
    print(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    main()
