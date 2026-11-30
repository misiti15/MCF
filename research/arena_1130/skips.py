"""ARENA-1130: skipped-signal reasons per account (journal signals table, run_id=1, 11-17..11-27), grouped into the
governing-rule buckets that differ between accounts. Research only. Educational only - not financial advice."""
import json, sqlite3, sys
from pathlib import Path
src = Path(sys.argv[1])
OUT = Path(__file__).resolve().parent / "out"
B = [("halt", ("halted",)), ("per-setup daily stop", ("setup daily loss",)), ("burst brake", ("burst brake",)),
     ("cost filter", ("cost filter",)), ("per-setup open-lot cap", ("max positions for this setup",)),
     ("slots/BP", ("max concurrent", "buying power", "slots")), ("twin / opposite side", ("twin", "opposite side")),
     ("borrow (ETB)", ("not shortable",)), ("spread/quote", ("spread", "quote", "u9")), ("lot/symbol cap", ("lot cap",))]
res = {}
for a in ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]:
    c = sqlite3.connect(src / f"{a}.db")
    rows = c.execute("select day, reason, strategy from signals where run_id=1 and status='skipped' and day between '2026-11-17' and '2026-11-27'").fetchall()
    sub = c.execute("select count(*) from signals where run_id=1 and status='submitted' and day between '2026-11-17' and '2026-11-27'").fetchone()[0]
    days = c.execute("select count(distinct day) from signals where run_id=1 and day between '2026-11-17' and '2026-11-27'").fetchone()[0]
    out = {"sessions": days, "submitted": sub, "skipped": len(rows)}
    for name, keys in B:
        hit = [r for r in rows if any(k in (r[1] or "") for k in keys)]
        out[name] = len(hit)
        if name == "halt":
            out["halt_days"] = len({r[0] for r in hit})
        if name == "per-setup daily stop":
            out["stop_setup_days"] = len({(r[0], r[2]) for r in hit})
    res[a] = out
(OUT / "skips_tsz.json").write_text(json.dumps(res, indent=1))
for a, v in res.items():
    print(a, v)
