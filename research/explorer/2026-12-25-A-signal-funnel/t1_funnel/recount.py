"""Independent recount of the funnel totals straight from the ten journals: plain sqlite and dicts, own reason rules,
no import of build_opps.py or opps.csv.gz. Live (run 1) signals only, no R. Writes recount.json.
Run: python recount.py <state tree root>. Educational only - not financial advice."""
import json
import os
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import datetime

ROOT = sys.argv[1]
RULES = [(r"^missed: triggered", "MISSED"), (r"^position mismatch$", "MISMATCH"), (r"^burst brake$", "BURST"),
         (r"^not shortable/ETB$", "BORROW"), (r"^halted$", "HALTED"), (r"^price below minimum$", "MIN-PRICE"),
         (r"^daily loss limit$", "ACCOUNT-LOSS"), (r"^setup daily loss limit( \(open\))?$", "DAILY-STOP"),
         (r"^(max positions for this setup|opposite side held|lot cap|max lots per symbol.*)$", "HELD"),
         (r"^price already through (stop|target)$", "PASSED-REF"), (r"^crosscheck", "XCHECK"),
         (r"^spread \d+bps > max$", "SPREAD"), (r"^spread is \d+% of stop distance$", "SPREAD-STOP"),
         (r"^cost filter: ", "COST"), (r"^(target|stop) passed at quote", "PASSED-QUOTE"),
         (r"^size < 1 share", "SIZE")]


def step(status, reason):
    if status != "skipped":
        return {"submitted": "FILLED", "rejected": "REJECTED"}[status]
    hits = [g for p, g in RULES if re.search(p, reason)]
    assert len(hits) == 1, (reason, hits)
    return hits[0]


out = {}
for scope in ("testing", "graveyard"):
    ev, trades = defaultdict(list), 0
    for acct in sorted(os.listdir(ROOT)):
        if (acct == "graveyard") != (scope == "graveyard"):
            continue
        db = sqlite3.connect(f"file:{ROOT}/{acct}/journal.db?mode=ro", uri=True)
        for i, day, ts, sym, strat, side, st, why in db.execute(
                "select id, day, ts, symbol, strategy, side, status, reason from signals "
                "where run_id = 1 and day >= '2026-12-02' and day <= '2026-12-24'"):
            ev[(strat, sym, side, day)].append((datetime.fromisoformat(ts).timestamp(), acct, i, step(st, why)))
        trades += db.execute("select count(*) from trades where run_id = 1 and date >= '2026-12-02' and date <= '2026-12-24'").fetchone()[0]
        db.close()
    c, delayed = Counter(), 0
    for v in ev.values():
        s = [x[3] for x in sorted(v)]
        if "FILLED" in s:
            c["FILLED"] += 1
            delayed += s[0] != "FILLED"
        else:
            c[s[0]] += 1
    fills = sum(x[3] == "FILLED" for v in ev.values() for x in v)
    assert fills == trades, (fills, trades)
    out[scope] = {"signals": len(ev), "filled": c.pop("FILLED"), "delayed": delayed, "raw_rows": sum(map(len, ev.values())),
                  "fills": fills, "by_step": dict(sorted(c.items()))}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "recount.json"), "w"), indent=1)
print(json.dumps(out))
