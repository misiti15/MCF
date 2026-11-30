"""ARENA-1130: extra reps Primary's setups would get under the arena rules (no -2R latch, 300R halt, per-setup cap
100): distinct setup/symbol/day signals Primary skipped for halt / per-setup daily stop / per-setup cap on a
symbol-day it did not trade, 11-17..11-27. An upper bound for new lots (each would still face spread / borrow /
cost-filter checks). Research only. Educational only - not financial advice."""
import json, sqlite3, sys
from pathlib import Path
src = Path(sys.argv[1])
c = sqlite3.connect(src / "primary.db")
q = """select strategy, symbol, day, reason from signals where run_id=1 and status='skipped' and day between ? and ?"""
traded = {(s, y, d) for s, y, d in c.execute("select strategy, symbol, date from trades where run_id=1 and date between ? and ?", ("2026-11-17", "2026-11-27"))}
out = {}
for s, y, d, r in c.execute(q, ("2026-11-17", "2026-11-27")):
    b = "halt" if "halted" in r else "latch" if "setup daily loss" in r else "cap" if "max positions for this setup" in r else None
    if b and (s, y, d) not in traded:
        out.setdefault(s, {}).setdefault(b, set()).add((y, d))
lots = dict(c.execute("select strategy, count(*) from trades where run_id=1 and exit_time is not null and date between '2026-11-17' and '2026-11-27' group by strategy").fetchall())
res = {s: {"lots_taken": lots.get(s, 0), **{k: len(v) for k, v in b.items()},
           "extra_symbol_days": len(set().union(*b.values())), "by_day": {}} for s, b in out.items()}
for s, b in out.items():
    for y, d in set().union(*b.values()):
        res[s]["by_day"][d] = res[s]["by_day"].get(d, 0) + 1
(Path(__file__).resolve().parent / "out" / "primary_extra.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
