"""WK-03b DRY RUN (scratch copies only): move journal rows dated before a cutoff month into per-month
journal_archive_<YYYY-MM>.db files, VACUUM the main copy, and prove nothing was lost or changed.

    python archive_dryrun.py <orig journal.db (read-only)> <out dir> [--cutoff 2026-12-01]

Never touches a state branch. Rows are copied byte-for-byte (same ids, same columns); sqlite_sequence is kept so
new ids continue where they were. Educational only - not financial advice.
"""
import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import time

TABLES = {"trades": "date", "signals": "day", "orders": "created_at"}   # table -> the column holding its session date


KEEP = {}


def table_hash(con, schema, table, where="1=1"):
    h, n = hashlib.sha256(), 0
    for row in con.execute(f"SELECT * FROM {schema}.{table} WHERE {where} ORDER BY id"):
        h.update(repr(row).encode())
        n += 1
    return n, h.hexdigest()


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("orig")
    ap.add_argument("out")
    ap.add_argument("--cutoff", default="2026-12-01")
    ap.add_argument("--tables", default="trades,signals,orders", help="tables whose old rows move (variant V2: signals,orders)")
    a = ap.parse_args()
    for t in [t for t in TABLES if t not in a.tables.split(",")]:
        KEEP[t] = TABLES.pop(t)
    os.makedirs(a.out, exist_ok=True)
    main_db = os.path.join(a.out, "journal.db")
    shutil.copyfile(a.orig, main_db)
    rep = {"cutoff": a.cutoff, "orig_bytes": os.path.getsize(a.orig), "orig_sha256": sha_file(a.orig), "archives": {}}
    o = sqlite3.connect(f"file:{a.orig}?mode=ro", uri=True)
    rep["tables_moved"] = list(TABLES)
    rep["orig"] = {t: dict(zip(("rows", "sha256"), table_hash(o, "main", t))) for t in TABLES}
    rep["orig"]["runs"] = dict(zip(("rows", "sha256"), table_hash(o, "main", "runs")))
    rep["orig_sequence"] = dict(o.execute("SELECT name, seq FROM sqlite_sequence").fetchall())
    months = sorted({m for t, c in TABLES.items()
                     for (m,) in o.execute(f"SELECT DISTINCT substr({c},1,7) FROM {t} WHERE substr({c},1,10) < ?", (a.cutoff,))})
    schema = [s for (s,) in o.execute("SELECT sql FROM sqlite_master WHERE sql IS NOT NULL AND name NOT LIKE 'sqlite_%' "
                                      "ORDER BY type DESC, name")]
    # open orders among the rows to be moved (a restart reads open_orders): must be zero
    rep["open_orders_moved"] = o.execute("SELECT count(*) FROM orders WHERE substr(created_at,1,10) < ? AND status NOT IN "
                                         "('closed','rejected','expired')", (a.cutoff,)).fetchone()[0]
    rep["open_trades_moved"] = o.execute("SELECT count(*) FROM trades WHERE substr(date,1,10) < ? AND exit_time IS NULL",
                                         (a.cutoff,)).fetchone()[0]
    o.close()

    t0 = time.time()
    m = sqlite3.connect(main_db)
    for mon in months:
        p = os.path.join(a.out, f"journal_archive_{mon}.db")
        if os.path.exists(p):
            os.unlink(p)
        c = sqlite3.connect(p)
        for s in schema:
            c.execute(s)
        c.commit()
        c.close()
        m.execute("ATTACH DATABASE ? AS arc", (p,))
        m.execute("INSERT INTO arc.runs SELECT * FROM main.runs")          # small lookup table, copied (not moved)
        rows = {}
        for t, col in TABLES.items():
            cur = m.execute(f"INSERT INTO arc.{t} SELECT * FROM main.{t} WHERE substr({col},1,7) = ?", (mon,))
            rows[t] = cur.rowcount
        m.commit()
        m.execute("DETACH DATABASE arc")
        rep["archives"][mon] = {"rows": rows}
    for t, col in TABLES.items():
        m.execute(f"DELETE FROM {t} WHERE substr({col},1,10) < ?", (a.cutoff,))
    m.execute("CREATE TABLE IF NOT EXISTS archive_manifest (file TEXT PRIMARY KEY, month TEXT, trades INTEGER, "
              "signals INTEGER, orders INTEGER, sha256 TEXT)")
    m.commit()
    m.execute("VACUUM")
    for mon in months:
        p = os.path.join(a.out, f"journal_archive_{mon}.db")
        c = sqlite3.connect(p)
        c.execute("VACUUM")
        c.close()
        r = rep["archives"][mon]
        r["bytes"], r["sha256"] = os.path.getsize(p), sha_file(p)
        m.execute("INSERT OR REPLACE INTO archive_manifest VALUES (?,?,?,?,?,?)",
                  (os.path.basename(p), mon, r["rows"].get("trades", 0), r["rows"].get("signals", 0), r["rows"].get("orders", 0), r["sha256"]))
    m.commit()
    rep["seconds"] = round(time.time() - t0, 1)
    rep["main_sequence"] = dict(m.execute("SELECT name, seq FROM sqlite_sequence").fetchall())
    rep["main_integrity"] = m.execute("PRAGMA integrity_check").fetchone()[0]
    rep["main_rows"] = {t: m.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in TABLES}
    # proof: archives + main, in id order, hash to exactly the original tables
    for i, mon in enumerate(months):
        m.execute(f"ATTACH DATABASE ? AS a{i}", (os.path.join(a.out, f"journal_archive_{mon}.db"),))
    rep["rejoined"] = {}
    for t in TABLES:
        parts = " UNION ALL ".join([f"SELECT * FROM a{i}.{t}" for i in range(len(months))] + [f"SELECT * FROM main.{t}"])
        m.execute(f"CREATE TEMP VIEW j_{t} AS {parts}")
        n, hx = table_hash(m, "temp", f"j_{t}")
        rep["rejoined"][t] = {"rows": n, "sha256": hx, "identical": hx == rep["orig"][t]["sha256"] and n == rep["orig"][t]["rows"]}
    m.close()
    rep["main_bytes"] = os.path.getsize(main_db)
    rep["sequence_kept"] = rep["main_sequence"] == rep["orig_sequence"]
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
