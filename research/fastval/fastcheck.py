"""FASTVAL-1222 nightly fast check, stage L (live signals): dead / duplicate flags for Setup Generator setups.

Educational only - not financial advice. Research only, weight 0: it never benches, kills, retires, gates or promotes a
setup (rule 26; owner FASTVAL-1222 "archive + score", 2026-12-24). Flags are FYI rows for the Friday review.

Engine label: "Live signals" (journal run 1 signal rows read from the nightly capsules). This is NOT FASTSIG-KA: no
replay, no simulator (ENG1-A). The FASTSIG-KA engine stage is documented in research/fastval/NIGHTLY.md.

Population: every GEN-* setup enabled and not benched in a non-Graveyard account on a capsule session.
  signals      live signal rows with a symbol (submitted + skipped), any status
  keys         distinct (symbol, side, HH:MM of the signal) - the comparison unit
  quiet        seated sessions with 0 signals
  dead?        flag when quiet on >= DEAD_MIN seated sessions in a row and no signal in the archive window
  dup?         flag when >= DUP_SHARE of the setup's keys are also keys of ONE other enabled setup (any family, any
               non-Graveyard account) over the window, with >= DUP_MIN shared keys; the twin is named. Copies of the
               same parent (-FD / -WB<n> / -RQ..) are known twins and are left out of the comparison
usage: fastcheck.py --archive DIR [--out research/fastval/fastcheck] [--day D]   (reads capsule-*.tar.xz in DIR)
"""
from __future__ import annotations

import argparse
import io
import json
import re
import sqlite3
import tarfile
import tempfile
from collections import defaultdict
from pathlib import Path

DEAD_MIN = 5
DUP_SHARE = 0.80
DUP_MIN = 10
SKIP_ACC = {"graveyard"}


def root(name: str) -> str:
    """Strip -FD / -WB<n> / -RQ.. suffixes (fastval ka_root): copies of one parent are known twins, not duplicates."""
    s = str(name)
    while True:
        t = re.sub(r"-(FD|WB\d+|RQ[A-Za-z0-9]*(-\d+)?)$", "", s)
        if t == s:
            return s
        s = t


def _gen(name: str) -> bool:
    return name.startswith("GEN-")


def session_rows(capsule: Path) -> tuple[str, dict, dict]:
    """-> day, seated {setup: [accounts]}, keys {setup: set((sym, side, hhmm))} (non-Graveyard accounts)."""
    seated: dict[str, list[str]] = defaultdict(list)
    keys: dict[str, set] = defaultdict(set)
    nsig: dict[str, int] = defaultdict(int)
    with tarfile.open(capsule, "r:xz") as t:
        man = json.load(t.extractfile("manifest.json"))
        day = man["session"]
        names = t.getnames()
        for m in names:
            mm = re.fullmatch(r"setups/(\w+)\.json", m)
            if not mm or mm.group(1) in SKIP_ACC:
                continue
            s = json.load(t.extractfile(m))
            bench = set(((s.get("rotation") or {}).get("benched")) or [])
            for n, v in (s.get("strategies") or {}).items():
                if (v or {}).get("enabled") and n not in bench:
                    seated[n].append(mm.group(1))
        for m in names:
            mm = re.fullmatch(r"journal/(\w+)\.db", m)
            if not mm or mm.group(1) in SKIP_ACC:
                continue
            with tempfile.NamedTemporaryFile(suffix=".db") as f:
                f.write(t.extractfile(m).read()); f.flush()
                c = sqlite3.connect(f.name)
                for ts, sym, st, side in c.execute(
                        "select ts, symbol, strategy, side from signals where run_id = 1 and day = ? and symbol != ''", (day,)):
                    keys[st].add((sym, int(side or 0), str(ts)[11:16]))
                    nsig[st] += 1
                c.close()
    return day, dict(seated), {k: (v, nsig[k]) for k, v in keys.items()}


def run(archive: Path, out: Path, day: str | None = None) -> dict:
    caps = sorted(archive.glob("capsule-*.tar.xz"))
    if day:
        caps = [c for c in caps if c.name <= f"capsule-{day}.tar.xz"]
    sess = [session_rows(c) for c in caps]
    days = [d for d, _, _ in sess]
    allkeys: dict[str, set] = defaultdict(set)
    for d, _, k in sess:
        for st, (ks, _) in k.items():
            allkeys[st] |= {(d, *x) for x in ks}
    gens = sorted({n for _, seat, _ in sess for n in seat if _gen(n)})
    rows = []
    for n in gens:
        seat_days = [d for d, seat, _ in sess if n in seat]
        sig = {d: (k.get(n, (set(), 0))) for d, _, k in sess}
        quiet_run = 0
        for d in reversed(seat_days):
            if len(sig[d][0]) == 0:
                quiet_run += 1
            else:
                break
        mine = allkeys.get(n, set())
        twin, share, shared = None, 0.0, 0
        if mine:
            for o, ok in allkeys.items():
                if o == n or not ok or root(o) == root(n):
                    continue
                inter = len(mine & ok)
                if inter and inter / len(mine) > share:
                    twin, share, shared = o, inter / len(mine), inter
        dead = quiet_run >= DEAD_MIN and not mine
        dup = share >= DUP_SHARE and shared >= DUP_MIN
        rows.append({"setup": n, "accounts": sorted({a for d, seat, _ in sess for a in seat.get(n, [])}),
                     "seated_sessions": len(seat_days), "signals": sum(sig[d][1] for d in seat_days),
                     "keys": len(mine), "quiet_sessions": sum(1 for d in seat_days if not sig[d][0]),
                     "quiet_in_a_row": quiet_run, "top_overlap_setup": twin, "top_overlap_share": round(share, 3),
                     "shared_keys": shared, "flag": ("dead?" if dead else "") + (" dup?" if dup else "")})
    res = {"engine": "Live signals (journal run 1, nightly capsules); not FASTSIG-KA",
           "weight": 0, "use": "FYI flags only; never benches / kills / gates (rule 26)",
           "window": [days[0], days[-1]] if days else None, "sessions": len(days),
           "thresholds": {"dead_min_quiet_sessions": DEAD_MIN, "dup_share": DUP_SHARE, "dup_min_shared_keys": DUP_MIN},
           "gen_setups": len(rows), "flags": {"dead?": sum("dead?" in r["flag"] for r in rows),
                                              "dup?": sum("dup?" in r["flag"] for r in rows)},
           "rows": rows, "note": "Educational only - not financial advice."}
    out.mkdir(parents=True, exist_ok=True)
    if days:
        (out / f"{days[-1]}.json").write_text(json.dumps(res, indent=1) + "\n")
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", required=True)
    ap.add_argument("--out", default="research/fastval/fastcheck")
    ap.add_argument("--day")
    a = ap.parse_args(argv)
    r = run(Path(a.archive), Path(a.out), a.day)
    print(json.dumps({k: v for k, v in r.items() if k != "rows"}, indent=1))
    for x in r["rows"]:
        if x["flag"] or x["quiet_sessions"] == x["seated_sessions"]:
            print(f"{x['flag'] or 'quiet':8s} {x['setup'][:70]:70s} seated {x['seated_sessions']} signals {x['signals']} "
                  f"top overlap {x['top_overlap_share']:.2f} ({x['shared_keys']}) {str(x['top_overlap_setup'])[:40]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
