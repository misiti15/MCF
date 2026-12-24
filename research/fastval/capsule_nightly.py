"""FASTVAL-1222 nightly session-input capsule (owner 2026-12-24: "archive + score"). Educational only - not financial advice.

One compact, checksummed file per session with the live inputs a replay of that session needs, built from what the
live jobs already committed (read-only `git show` of the fetched origin/mcf-data* branches and the code branch). Design =
Explorer-A A2 "small version" (research/explorer/2026-12-23-A-input-capsule/PROPOSALS.md P3, option B: no priors):

  stored   universe/<acct>.csv (the as-traded universe live committed on the morning of D, with borrow flags),
           setups/<acct>.json, earnings/<acct>.json, polls/<acct>.jsonl + quotes/<acct>.jsonl (all of D's chunks,
           byte-exact, decompressed so one xz stream removes the repeats), journal/<acct>.db (D's slice: runs, trades
           dated D, signals of D, orders created on D), config/raw/*.yaml at the code commit live ran, code.json
  by ref   bars (1-minute + daily packs on the GitHub Release bars-<YYYY-MM>: name, size from docs/live/storage.json),
           the borrow snapshot (name + sha256 only; Explorer-A: stale on every session, do not use for replays)
  not in   the priors object live built that morning (lives only in the Actions cache; a rebuilt one is NOT a record),
           SIP quotes at arbitrary seconds, broker account state

    python research/fastval/capsule_nightly.py build --day 2026-12-23 --out <dir>   # -> <dir>/capsule-<day>.tar.xz
    python research/fastval/capsule_nightly.py verify <dir>/capsule-<day>.tar.xz   # sha256 of every member
    python research/fastval/capsule_nightly.py unpack <file> <dest>

Writes research/fastval/archive/<day>.json (manifest + facts + size; small, committed). The capsule file itself goes
where research/fastval/NIGHTLY.md says (size). No network except git; no orders; never touches a data branch."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import lzma
import os
import sqlite3
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ACC = {"primary": "mcf-data", **{a: f"mcf-data-{a}" for a in ("testing", "testing2", "gen", "graveyard", "livelab",
                                                              "explore1", "testingd", "testinge", "testingf")}}
CODE = "claude/intraday-trading-system-witis4"
HALF = {"2026-11-27", "2026-12-24"}
SCHEMA = "fastval-capsule/v1"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def git(*a, ok=False) -> bytes | None:
    r = subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True)
    if r.returncode:
        if ok:
            return None
        raise RuntimeError(r.stderr[:300].decode(errors="replace"))
    return r.stdout


def _ls(ref: str, path: str) -> list[str]:
    return (git("ls-tree", "-r", "--name-only", ref, path, ok=True) or b"").decode().split()


def _built_at(b: bytes) -> str | None:
    lines = b.split(b"\n", 2)
    if len(lines) < 2:
        return None
    head, first = lines[0].decode().split(","), lines[1].decode().split(",")
    return first[-1] if head and head[-1] == "built_at" and first else None


def universe_of(br: str, d: str) -> tuple[bytes | None, dict]:
    """universe.csv as live committed it for D (built_at on D, the first such version); else the last version committed
    before D's open (flagged)."""
    log = (git("log", "--format=%H %cI", f"origin/{br}", "--since", f"{d}T00:00:00-05:00", "--until",
               f"{d}T23:59:59-05:00", "--", "universe.csv", ok=True) or b"").decode().splitlines()
    for c in sorted((x.split() for x in log if x.strip()), key=lambda c: c[1]):
        b = git("show", f"{c[0]}:universe.csv", ok=True)
        ba = _built_at(b or b"")
        if ba and ba[:10] == d:
            return b, {"commit": c[0], "committed": c[1], "rule": "built on the morning of D", "built_at_utc": ba,
                       "rows": b.count(b"\n") - 1, "sha256": sha(b)}
    log = (git("log", "-1", "--format=%H %cI", f"origin/{br}", "--until", f"{d}T09:30:00-05:00", "--", "universe.csv",
               ok=True) or b"").decode().split()
    if not log:
        return None, {"rule": "missing"}
    b = git("show", f"{log[0]}:universe.csv")
    return b, {"commit": log[0], "committed": log[1], "rule": "last committed before D's open",
               "built_at_utc": _built_at(b), "rows": b.count(b"\n") - 1, "sha256": sha(b)}


def journal_slice(raw: bytes, d: str) -> tuple[bytes, dict]:
    with tempfile.TemporaryDirectory() as td:
        src_p, dst_p = Path(td) / "src.db", Path(td) / "dst.db"
        src_p.write_bytes(raw)
        src = sqlite3.connect(f"file:{src_p}?mode=ro", uri=True)
        c = sqlite3.connect(dst_p)
        n = {}
        for t, w in (("runs", "1=1"), ("trades", f"date='{d}'"), ("signals", f"day='{d}'"),
                     ("orders", f"substr(created_at,1,10)='{d}'")):
            row = src.execute("select sql from sqlite_master where type='table' and name=?", (t,)).fetchone()
            if not row:
                continue
            c.execute(row[0])
            rows = src.execute(f"select * from {t} where {w} order by id").fetchall()
            n[t] = len(rows)
            if rows:
                c.executemany(f"insert into {t} values ({','.join('?' * len(rows[0]))})", rows)
        n["run1_lots"], n["run1_open"] = c.execute(
            "select count(*), coalesce(sum(exit_time is null), 0) from trades where run_id=1").fetchone()
        c.commit()
        c.execute("vacuum")
        c.close()
        src.close()
        return dst_p.read_bytes(), n


def code_commit(first_poll_utc: str | None, d: str) -> dict:
    """Code-branch tip (first parent) at the first job's first poll (inferred; Actions metadata is not read here)."""
    when = first_poll_utc or f"{d}T14:30:00Z"
    h = (git("rev-list", "-1", "--first-parent", f"--before={when}", f"origin/{CODE}", ok=True) or b"").decode().strip()
    during = (git("rev-list", "--first-parent", f"--after={when}", f"--before={d}T21:00:00Z", f"origin/{CODE}",
                  ok=True) or b"").decode().split()
    return {"code_commit": h or None, "rule": f"code-branch tip (first parent) at {when} (first poll of the day, inferred)",
            "code_branch_commits_during_session": during}


def bars_ref(d: str) -> dict:
    try:
        st = json.loads(git("show", f"origin/{CODE}:docs/live/storage.json"))
        s = next((x for x in st.get("sessions", []) if x.get("session") == d), None)
    except (RuntimeError, ValueError):
        s = None
    if not s:
        return {"stored": False, "note": "bar pack not on a release yet (store-bars runs ~16:40 ET)"}
    return {"stored": True, "release": s.get("release"), "assets": [f"1min-{d}.parquet", f"1day-{d}.parquet"],
            "mb_1min": s.get("mb_1min"), "mb_1day": s.get("mb_1day"), "symbols": s.get("symbols"),
            "rows_1min": s.get("rows_1min")}


def build(d: str, out: Path) -> dict:
    t0 = time.time()
    items: dict[str, list[tuple[str, bytes]]] = {}
    facts, missing, partial = {}, [], []
    first_polls = []
    heads = {a: (git("rev-parse", f"origin/{b}", ok=True) or b"").decode().strip() for a, b in ACC.items()}
    end, pollend = ("12:59", "12:49") if d in HALF else ("15:59", "15:53")
    for a, br in ACC.items():
        if not heads[a]:
            missing.append(f"branch {br}")
            continue
        u, ui = universe_of(br, d)
        facts.setdefault("universe", {})[a] = ui
        if u is None:
            missing.append(f"universe {a}")
        else:
            items.setdefault("universe", []).append((f"universe/{a}.csv", u))
            if ui["rule"] != "built on the morning of D":
                partial.append(f"universe {a}: {ui['rule']}")
        for name in ("setups", "earnings"):
            b = git("show", f"origin/{br}:{name}/{d}.json", ok=True)
            if b is None:
                missing.append(f"{name} {a}")
            else:
                items.setdefault(name, []).append((f"{name}/{a}.json", b))
        for name in ("polls", "quotes"):
            fs = _ls(f"origin/{br}", f"{name}/{d}")
            tx = []
            for f in fs:
                z = gzip.decompress(git("show", f"origin/{br}:{f}"))
                tx.append(z if not z or z.endswith(b"\n") else z + b"\n")
            tx = b"".join(tx)
            if not tx:
                (missing if name == "polls" else partial).append(f"{name} {a}: none")
                continue
            items.setdefault(name, []).append((f"{name}/{a}.jsonl", tx))
            rows = [json.loads(x) for x in tx.splitlines() if x.strip()]
            f = {"chunks": len(fs), "rows": len(rows)}
            if name == "polls":
                ts = sorted(r["t"] for r in rows if r.get("t"))
                s = [int(x[:2]) * 3600 + int(x[3:5]) * 60 + int(x[6:8]) for x in ts]
                gap = max(((s[i + 1] - s[i], ts[i]) for i in range(len(s) - 1)), default=(0, None))
                f |= {"first": ts[0], "last": ts[-1], "max_gap_s": gap[0], "max_gap_from": gap[1]}
                first_polls.append(ts[0])
                if ts[0] >= "09:50:00":
                    partial.append(f"polls {a}: first poll {ts[0]} ET (after the 09:50 decision bar)")
                elif ts[0] > "09:31:30":
                    partial.append(f"polls {a}: first poll {ts[0]} ET")
                if ts[-1] < pollend:
                    partial.append(f"polls {a}: last poll {ts[-1]} ET")
                if gap[0] > 300:
                    partial.append(f"polls {a}: {gap[0]} s without a poll from {gap[1]}")
            facts.setdefault(name, {})[a] = f
        raw = git("show", f"origin/{br}:journal.db", ok=True)
        if raw is None:
            missing.append(f"journal {a}")
        else:
            b, n = journal_slice(raw, d)
            items.setdefault("journal", []).append((f"journal/{a}.db", b))
            facts.setdefault("journal", {})[a] = n
            if n.get("run1_open"):
                partial.append(f"journal {a}: {n['run1_open']} live lots still open")
    fp_utc = None
    if first_polls:
        import pandas as pd
        fp_utc = pd.Timestamp(f"{d} {min(first_polls)}", tz="America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    cc = code_commit(fp_utc, d)
    if cc["code_commit"]:
        for p in sorted(_ls(cc["code_commit"], "config")):
            if p.endswith(".yaml") and p.count("/") == 1:
                items.setdefault("config", []).append((f"config/raw/{p.split('/')[-1]}", git("show", f"{cc['code_commit']}:{p}")))
        if cc["code_branch_commits_during_session"]:
            partial.append(f"code: {len(cc['code_branch_commits_during_session'])} code-branch commits during the session")
    else:
        missing.append("code commit")
    items.setdefault("config", []).append(("code.json", json.dumps(cc, indent=1).encode()))
    facts["bars"] = bars_ref(d)
    if not facts["bars"]["stored"]:
        partial.append("bars: not on a release yet")
    bl = [x for x in _ls("origin/mcf-data-borrow", "borrow") if x.endswith(".csv.gz") and x.split("/")[-1][:10] <= d]
    if bl:
        b = git("show", f"origin/mcf-data-borrow:{bl[-1]}")
        facts["borrow"] = {"snapshot": bl[-1], "sha256": sha(b), "stale": not bl[-1].split("/")[-1].startswith(d),
                           "note": "by reference only (Explorer-A: stale / late on every session; replays use universe.csv flags)"}
    M = {"schema": SCHEMA, "session": d, "built_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
         "built_from": {"data_branch_heads": heads, "code_branch": CODE}, "replay_ready_without_priors": not missing,
         "missing": missing, "partial": partial,
         "not_in_capsule": ["priors object live used (Actions cache only)", "SIP quotes at arbitrary seconds",
                            "broker account state", "bars (by release reference)"], "facts": facts}
    files = [(it, n, b) for it, L in items.items() for n, b in L]
    M["files"] = {n: {"item": it, "bytes": len(b), "sha256": sha(b)} for it, n, b in files}
    out.mkdir(parents=True, exist_ok=True)
    p = out / f"capsule-{d}.tar.xz"
    tmp = out / f".capsule-{d}.tmp"
    with tarfile.open(tmp, "w:xz", format=tarfile.USTAR_FORMAT, preset=9 | lzma.PRESET_EXTREME) as tar:
        def add(n, b):
            i = tarfile.TarInfo(n)
            i.size, i.mode, i.mtime = len(b), 0o644, 0
            tar.addfile(i, io.BytesIO(b))
        add("manifest.json", json.dumps(M, indent=1, sort_keys=True).encode())
        for _, n, b in files:
            add(n, b)
    tmp.replace(p)
    raw_mb = sum(len(b) for *_, b in files) / 1e6
    by_item = {}
    for it, _, b in files:
        by_item[it] = round(by_item.get(it, 0) + len(b) / 1e6, 3)
    S = {"session": d, "capsule": p.name, "capsule_mb": round(p.stat().st_size / 1e6, 2),
         "capsule_sha256": sha(p.read_bytes()), "raw_mb": round(raw_mb, 1), "raw_mb_by_item": by_item,
         "files": len(files), "seconds": round(time.time() - t0, 1), "manifest": M}
    return S


def members(f):
    with tarfile.open(f, "r:xz") as tar:
        for i in tar:
            if i.isfile():
                if i.name.startswith("/") or ".." in i.name.split("/"):
                    raise ValueError(i.name)
                yield i.name, tar.extractfile(i).read()


def verify(f, dest=None):
    M, seen, bad = None, set(), []
    for n, b in members(f):
        if n == "manifest.json":
            M = json.loads(b)
        else:
            seen.add(n)
            if M is None or n not in M["files"] or M["files"][n]["sha256"] != sha(b):
                bad.append(n)
                continue
        if dest:
            q = Path(dest) / n
            q.parent.mkdir(parents=True, exist_ok=True)
            q.write_bytes(b)
    if M is None:
        return None, ["no manifest"]
    return M, bad + [f"absent: {n}" for n in M["files"] if n not in seen]


def main(argv=None):
    A = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sp = A.add_subparsers(dest="c", required=True)
    b = sp.add_parser("build")
    b.add_argument("--day", required=True)
    b.add_argument("--out", type=Path, required=True)
    b.add_argument("--record", type=Path, default=HERE / "archive", help="where the small manifest/size record goes")
    b.add_argument("--force", action="store_true", help="rebuild a session that already has a capsule (default: keep it)")
    v = sp.add_parser("verify")
    v.add_argument("file")
    u = sp.add_parser("unpack")
    u.add_argument("file")
    u.add_argument("dest", type=Path)
    a = A.parse_args(argv)
    if a.c == "build":
        old, rec = a.out / f"capsule-{a.day}.tar.xz", a.record / f"{a.day}.json"
        if old.exists() and rec.exists() and not a.force:     # write-once: a built session is never rebuilt silently
            S = json.loads(rec.read_text())
            M, bad = verify(old)
            m = S["manifest"]
            print(json.dumps({k: S[k] for k in ("session", "capsule_mb", "raw_mb", "files", "seconds")}
                             | {"verify_bad": bad, "missing": m["missing"], "partial": m["partial"], "kept": True}, indent=1))
            return 1 if bad or sha(old.read_bytes()) != S["capsule_sha256"] else 0
        S = build(a.day, a.out)
        M, bad = verify(a.out / S["capsule"])
        S["verify_bad"] = bad
        a.record.mkdir(parents=True, exist_ok=True)
        (a.record / f"{a.day}.json").write_text(json.dumps(S, indent=1, sort_keys=True, default=str) + "\n")
        m = S["manifest"]
        print(json.dumps({k: S[k] for k in ("session", "capsule_mb", "raw_mb", "files", "seconds", "verify_bad")}
                         | {"missing": m["missing"], "partial": m["partial"]}, indent=1))
        return 1 if bad else 0
    M, bad = verify(a.file, a.dest if a.c == "unpack" else None)
    print(json.dumps({"session": M and M["session"], "files": M and len(M["files"]), "bad": bad}))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
