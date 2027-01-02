"""WK-03b: run the real report readers (c20, footrace, leaderboard, arena_reps, shadow_calib) with the Graveyard journal
served from a local file instead of the state branch, in three scenarios, and dump every total for comparison:

    A  original journal.db (as on origin/mcf-data-graveyard)
    B  archived main journal.db only - readers unchanged (what happens if nothing else is done)
    C  archived main + archives, opened through an archive-aware connect (the reader change the archive would need)

    python compare_readers.py <code worktree> <scenario A|B|C> <graveyard journal.db> <archive dir or ''> <out.json>

The reader code itself is untouched: only `git show <remote>/mcf-data-graveyard:journal.db` is answered from the local
file, and in scenario C sqlite3.connect is wrapped by `connect_full` (the proposed helper). Other accounts are read
from their state branches as usual (read-only). No simulator, no orders. Educational only - not financial advice.
"""
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile

CODE, SCEN, GYDB, ARCDIR, OUT = sys.argv[1:6]
sys.path.insert(0, CODE)
GY_BRANCH = "mcf-data-graveyard"
_connect, _run = sqlite3.connect, subprocess.run
GY_BYTES = open(GYDB, "rb").read()
TABLES = ("trades", "signals", "orders")


def connect_full(path, *a, **k):
    """The proposed reader helper: open journal.db; when it carries an `archive_manifest`, ATTACH every listed archive
    (same folder / same branch) and put TEMP views named trades / signals / orders in front of the tables, so every
    existing unqualified SELECT sees archive + main rows in id order. Read-only use."""
    return attach_archives(_connect(path, *a, **k))


def attach_archives(con):
    try:
        files = [f for (f,) in con.execute("SELECT file FROM archive_manifest ORDER BY month")]
    except sqlite3.Error:
        return con
    for i, f in enumerate(files):
        con.execute(f"ATTACH DATABASE ? AS arc{i}", (os.path.join(ARCDIR, f),))
    for t in TABLES:
        parts = " UNION ALL ".join([f"SELECT * FROM arc{i}.{t}" for i in range(len(files))] + [f"SELECT * FROM main.{t}"])
        con.execute(f"CREATE TEMP VIEW {t} AS SELECT * FROM ({parts}) ORDER BY id")
    return con


def run(cmd, *a, **k):
    if isinstance(cmd, (list, tuple)) and cmd and str(cmd[-1]).endswith(f"/{GY_BRANCH}:journal.db") and "show" in cmd:
        out = GY_BYTES.decode("latin-1") if k.get("text") else GY_BYTES
        if k.get("stdout") not in (None, subprocess.PIPE):
            k["stdout"].write(GY_BYTES)
            out = None
        return subprocess.CompletedProcess(cmd, 0, out, b"")
    return _run(cmd, *a, **k)


subprocess.run = run
if SCEN == "C":
    sqlite3.connect = connect_full

import pandas as pd  # noqa: E402


def fh(df):
    if df is None or not len(df):
        return {"rows": 0}
    d = df.copy()
    d = d.sort_values(list(d.columns)).reset_index(drop=True) if False else d.reset_index(drop=True)
    return {"rows": int(len(d)), "sha256": hashlib.sha256(d.to_csv(index=False).encode()).hexdigest()}


def strip(doc):
    return {k: v for k, v in doc.items() if k != "generated"}


res = {"scenario": SCEN}

# ---- c20 (read_journals + build) -------------------------------------------------------------------------------------
from mcf.report import c20, footrace, missed_whatif as MW, scorecard, arena_reps  # noqa: E402

J = c20.read_journals("origin", since=MW.START)
t = J["trades"]
day = "2026-12-31"
t = t[t["date"] <= day]
doc = c20.build(t, c20._load_assign(), day)
gy = t[t["account"] == "graveyard"]
res["c20"] = {"trades_frame": fh(t), "whatif_frame": fh(J["whatif"]), "skipped_frame": fh(J["skipped"]),
              "lots": doc["lots"], "setups": len(doc["setups"]),
              "total_r_all": round(float(t["r"].sum()), 2), "gy_lots": int(len(gy)), "gy_total_r": round(float(gy["r"].sum()), 2),
              "gy_pnl": round(float(gy["pnl"].sum()), 2), "gy_pnl_adj": round(float(gy["pnl_adj"].fillna(gy["pnl"]).sum()), 2),
              "top_c20": doc["top_c20"], "doc_sha256": hashlib.sha256(json.dumps(strip(doc), sort_keys=True).encode()).hexdigest()}
res["c20_doc"] = strip(doc)

# ---- footrace (live_trades + build) ----------------------------------------------------------------------------------
from mcf.rotation import session_date  # noqa: E402

lt = footrace.live_trades("origin")
reps = json.loads((footrace.ROOT / "docs" / "live" / "arena_reps.json").read_text()).get("setups") or {}
try:
    prev = json.loads(footrace.OUT.read_text()).get("gy")
except Exception:
    prev = None
fdoc = footrace.build(lt, reps, session_date(day), prev)
g2 = lt[lt["account"] == "graveyard"]
res["footrace"] = {"trades_frame": fh(lt), "rows": int(len(lt)), "total_r_all": round(float(lt["r"].sum()), 2),
                   "gy_rows": int(len(g2)), "gy_total_r": round(float(g2["r"].sum()), 2),
                   "leaders": fdoc["gy"].get("leaders"), "exit_review": len(fdoc["exit_review"]),
                   "archive_review": len(fdoc["archive_review"]), "retire_review": len(fdoc["retire_review"]),
                   "doc_sha256": hashlib.sha256(json.dumps(strip(fdoc), sort_keys=True, default=str).encode()).hexdigest()}
res["footrace_doc"] = json.loads(json.dumps(strip(fdoc), default=str))

# ---- leaderboard (Graveyard account, through mcf.journal.Journal as the nightly scorecard does) ----------------------
from mcf.config import load_config  # noqa: E402
from mcf.journal import Journal  # noqa: E402

tmp = tempfile.mkdtemp(prefix="wk03b_lb_", dir=os.path.dirname(OUT))
try:
    p = os.path.join(tmp, "journal.db")
    shutil.copyfile(GYDB, p)
    os.environ["MCF_ACCOUNT"] = "graveyard"
    cfg = load_config()
    if SCEN == "C":     # Journal runs its schema script (CREATE INDEX ... ON trades) at open: a view in front of the
        sqlite3.connect = _connect          # table breaks that ("views may not be indexed"), so the Journal class needs
        j = Journal(p)                      # its own read-only step AFTER the schema script: attach, then the views
        attach_archives(j.db)
        sqlite3.connect = connect_full
    else:
        j = Journal(p)
    rid = j.get_or_create_run("paper", "MCF Update (live paper)")
    tr = j.trades(run_id=rid)
    wi = j.trades(kind="whatif")
    lb = scorecard.leaderboard(tr, cfg, "graveyard", whatif=wi)
    j.db.close()
    res["leaderboard"] = {"setups": len(lb), "trades": int(sum(r["trades"] for r in lb)),
                          "total_r": round(sum(r["total_r"] for r in lb), 2), "pnl": round(sum(r["pnl"] for r in lb), 2),
                          "journal_trades_frame": fh(tr), "whatif_frame": fh(wi),
                          "doc_sha256": hashlib.sha256(json.dumps(lb, sort_keys=True, default=str).encode()).hexdigest()}
    res["leaderboard_doc"] = json.loads(json.dumps(lb, default=str))
    os.environ.pop("MCF_ACCOUNT", None)
    # restart reads (runner.restore): today's signals, today's closed trades, open orders - last session in the journal
    sqlite3.connect = _connect           # the live runner opens journal.db alone (no archives) in every scenario
    j = Journal(p)
    last = j.db.execute("SELECT max(day) FROM signals WHERE run_id=?", (rid,)).fetchone()[0]
    sg, td, oo = j.signals(rid, str(last)), j.trades(run_id=rid), j.open_orders(rid)
    td = td[td["date"].astype(str) == str(last)]
    res["restart_reads"] = {"session": last, "signals": fh(sg), "trades_today": fh(td), "open_orders": fh(oo),
                            "realized_r_raw": round(float(td["r_multiple"].sum()), 4), "pnl_today": round(float(td["pnl"].sum()), 2)}
    j.db.close()
    if SCEN == "C":
        sqlite3.connect = connect_full
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# ---- arena_reps ------------------------------------------------------------------------------------------------------
ar = arena_reps.from_branches("origin", until=day)
res["arena_reps"] = {"setups": len(ar), "trades": int(sum(v["trades"] for v in ar.values())),
                     "signals": int(sum(v["signals"] for v in ar.values())),
                     "shadow_days": int(sum(v["shadow_days"] for v in ar.values())),
                     "doc_sha256": hashlib.sha256(json.dumps(ar, sort_keys=True).encode()).hexdigest()}
res["arena_reps_doc"] = ar

# ---- shadow_calib journal rows (Graveyard) ---------------------------------------------------------------------------
try:
    from mcf.research import shadow_calib as SC

    con = sqlite3.connect(GYDB)
    rows = SC.journal_rows(con, "graveyard")
    con.close()
    res["shadow_calib"] = {"rows": len(rows), "doc_sha256": hashlib.sha256(json.dumps(rows, sort_keys=True, default=str).encode()).hexdigest()}
except Exception as e:  # report, never hide
    res["shadow_calib"] = {"error": f"{type(e).__name__}: {e}"}

json.dump(res, open(OUT, "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in res.items() if not k.endswith("_doc")}, indent=1, default=str))
