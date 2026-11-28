"""BD&I Saturday 1128: backlog edits (idempotent). New ideas from backlog_new.json; result notes appended to the
entries tested tonight; housekeeping: mh-1029-earnings-sympathy no longer errors the weekly re-test (its module is a
hold-geometry lab file whose sympathy.parquet is not in git, so it cannot be scored there). Re-renders BACKLOG.md.
Usage: python research/bdi/1128/backlog_updates.py     Educational only - not financial advice."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT))
from mcf.research import backlog as BL  # noqa: E402
SRC = "BD&I Saturday 2026-11-28 (research/bdi/1128/REPORT.md)"; EDU = " Educational only - not financial advice."
TAG = "[bdi1128]"
NEW = json.loads((HERE / "backlog_new.json").read_text())
UPD = json.loads((HERE / "backlog_notes.json").read_text())
es = BL.entries(); by = {e["id"]: e for e in es}; n_new = n_upd = 0
for e in NEW:
    if e["id"] in by:
        continue
    e.setdefault("added", "2026-11-28"); e.setdefault("source", SRC); e.setdefault("variant", None)
    e.setdefault("parent", None); e.setdefault("module", None)
    e["notes"] = e.get("notes", "").rstrip() + EDU
    es.append(e); n_new += 1
for eid, u in UPD.items():
    e = by[eid]
    if TAG in (e.get("notes") or ""):
        continue
    e["notes"] = (e.get("notes") or "").rstrip() + f" | {TAG} " + u["note"] + EDU
    for k, v in u.get("set", {}).items():
        e[k] = v
    n_upd += 1
BL.save(es); BL.report()
print(n_new, "added;", n_upd, "updated;", len(es), "entries")
