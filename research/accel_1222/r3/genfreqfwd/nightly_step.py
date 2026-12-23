"""genfreqfwd nightly step (PROPOSAL for the owner, not applied). Educational only - not financial advice.

Designed to run as an isolated extra step of research/reps2/nightly.py (or its own workflow) after the data branches
are fetched. It never touches orders, config, setups, rotation or the footrace plan; every failure is caught and
reported as one line.

    python nightly_step.py --day YYYY-MM-DD [--runs-glob 'research/generator/**/*.json'] [--ledger-dir DIR]
    python nightly_step.py --verify-only --ledger-dir DIR

1. WRITE  new frozen rows (genfreq/v1) for generator picks that have no row yet, using the FROZEN offset / B_fs
          (FROZEN.json) and the run file's exact screen day-rate (all.days / sessions). One new file per day,
          ledger/genfreq-<day>.jsonl; never rewrites an existing file.
2. GUARD  append-only: every file listed in ledger/SHA256SUMS must still hash to its recorded value, every row hash
          must verify, and SHA256SUMS lines are only ever appended. Any mismatch -> the step stops and reports.
3. SCORE  on scoring-calendar dates only: adapter.py (journals read-only) + score.py -> scores/score-<day>.json.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import math
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA = "genfreq/v1"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(d):
    return json.dumps(d, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def guard(ledger_dir: str) -> list[str]:
    errs = []
    sums = os.path.join(ledger_dir, "SHA256SUMS")
    listed = {}
    if os.path.exists(sums):
        for line in open(sums):
            h, name = line.split()
            listed[name] = h
            p = os.path.join(ledger_dir, name)
            if not os.path.exists(p):
                errs.append(f"missing {name}")
            elif sha(open(p, "rb").read()) != h:
                errs.append(f"changed {name}")
    for p in sorted(glob.glob(os.path.join(ledger_dir, "genfreq-*.jsonl"))):
        n = os.path.basename(p)
        if n not in listed:
            errs.append(f"unlisted {n}")
        for i, line in enumerate(open(p)):
            r = json.loads(line)
            h = r.pop("h")
            if sha(canon(r)) != h:
                errs.append(f"row hash {n}:{i}")
    return errs


def picks_from_runs(paths):
    for p in paths:
        try:
            d = json.load(open(p))
        except (ValueError, OSError):
            continue
        for k in d.get("picks", []):
            yield p, d.get("date"), k


def write_new(day: str, ledger_dir: str, run_paths, frozen: dict) -> int:
    sys.path.insert(0, HERE)
    from score import name_sig
    have = set()
    for p in glob.glob(os.path.join(ledger_dir, "genfreq-*.jsonl")):
        have |= {json.loads(x)["name_sig"] for x in open(p)}
    out = os.path.join(ledger_dir, f"genfreq-{day}.jsonl")
    if os.path.exists(out):
        return 0                                   # append-only: a day's file is written once
    rows = []
    for path, rdate, k in picks_from_runs(run_paths):
        name, spc, sc = k.get("name", ""), k.get("spec", {}), k.get("screen", {})
        a = sc.get("all", {})
        if not name.startswith("GEN-") or name_sig(name) in have or not (a.get("n") and a.get("days") and sc.get("per_day")):
            continue
        sessions = a["n"] / sc["per_day"]
        dr = a["days"] / sessions
        w, s = spc.get("window"), spc.get("side")
        row = {"schema": SCHEMA, "asof": day, "cohort": "NIGHTLY", "candidate": name, "name": name,
               "name_sig": name_sig(name), "spec": spc, "side": s, "window": w, "geom": spc.get("geom"),
               "family": f"GEN:{w}:{s}", "parent": name, "dr": round(dr, 6), "dr_src": "run_file_days",
               "offset": round(frozen["OFFSET"], 6), "P_rate": round(min(max(dr + frozen["OFFSET"], 0.01), 0.99), 6),
               "P_tpad": round(a["n"] / a["days"], 6),
               "B_fs": round(frozen["B_fs_table"].get(f"{w}|{s}", frozen["B_fs_all_gen_arena"]), 6),
               "run_file": os.path.relpath(path), "run_date": rdate,
               "source": "2-year screen frequency (no screen R) + frozen level offset (FROZEN.json)"}
        row["h"] = sha(canon(row))
        rows.append(row)
        have.add(row["name_sig"])
    if not rows:
        return 0
    with open(out, "w") as f:
        for r in rows:
            f.write(canon(r).decode() + "\n")
    with open(os.path.join(ledger_dir, "SHA256SUMS"), "a") as f:
        f.write(f"{sha(open(out, 'rb').read())}  {os.path.basename(out)}\n")
    return len(rows)


def main(argv=None) -> str:
    ap = argparse.ArgumentParser()
    ap.add_argument("--day")
    ap.add_argument("--ledger-dir", default=os.path.join(HERE, "ledger"))
    ap.add_argument("--runs-glob", default="research/generator/**/*.json")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--verify-only", action="store_true")
    a = ap.parse_args(argv)
    try:
        errs = guard(a.ledger_dir)
        if errs:
            return "GENFREQ ledger guard FAILED (nothing written or scored): " + "; ".join(errs[:5])
        if a.verify_only:
            n = sum(1 for p in glob.glob(os.path.join(a.ledger_dir, "genfreq-*.jsonl")) for _ in open(p))
            return f"GENFREQ ledger guard ok: {n} frozen rows verify."
        frozen = json.load(open(os.path.join(HERE, "FROZEN.json")))
        n_new = write_new(a.day, a.ledger_dir, glob.glob(a.runs_glob, recursive=True), frozen)
        msg = f"GENFREQ: {n_new} new frozen rows."
        from score import CAL
        if a.day in CAL:
            import subprocess
            tmp = os.path.join(HERE, "_tmp_adapter")
            subprocess.run([sys.executable, os.path.join(HERE, "adapter.py"), "--repo", a.repo, "--branches",
                            "--lo", "2026-12-22", "--hi", a.day, "--out", tmp], check=True)
            subprocess.run([sys.executable, os.path.join(HERE, "score.py"), "--ledger",
                            *sorted(glob.glob(os.path.join(a.ledger_dir, "genfreq-*.jsonl"))),
                            "--pub", os.path.join(a.ledger_dir, "publications.json"),
                            "--seats", os.path.join(tmp, "seat_sessions.csv"), "--trades", os.path.join(tmp, "trades.csv"),
                            "--prior-seated", os.path.join(HERE, "inputs", "seated_by_1221.txt"), "--eval", a.day,
                            "--out", os.path.join(HERE, "scores"), "--history", os.path.join(HERE, "scores", "history.jsonl")],
                           check=True)
            msg += f" Scored {a.day} (scores/score-{a.day}.json)."
        return msg
    except Exception as e:                      # isolation: never break the nightly / footrace steps
        return f"GENFREQ step error (isolated, nothing else affected): {type(e).__name__}: {e} | {traceback.format_exc(limit=1)!r}"


if __name__ == "__main__":
    print(main())
