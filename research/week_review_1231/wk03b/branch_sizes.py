"""WK-03b: per state branch, journal.db size, share of bytes by month, growth per session (December and last 10
sessions) and projected dates for 85 / 92 / 100 MB. Read-only `git show`; temp copy deleted. Estimates, not measurements
of future growth. Educational only - not financial advice."""
import json
import os
import sqlite3
import subprocess
import sys
import tempfile

import pandas as pd

ROOT, OUT = sys.argv[1], sys.argv[2]
BR = {"primary": "mcf-data", "testing": "mcf-data-testing", "testing2": "mcf-data-testing2", "gen": "mcf-data-gen",
      "graveyard": "mcf-data-graveyard", "livelab": "mcf-data-livelab", "explore1": "mcf-data-explore1",
      "testingd": "mcf-data-testingd", "testinge": "mcf-data-testinge", "testingf": "mcf-data-testingf"}
COL = {"trades": "date", "signals": "day", "orders": "created_at"}
START = pd.Timestamp("2027-01-04")
HOL = ["2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24"]
BD = pd.bdate_range(START, "2028-12-31", freq="C", holidays=HOL)


def when(n):
    return None if n is None else ("now" if n <= 0 else (str(BD[int(n) - 1].date()) if n <= len(BD) else "after 2028"))


res = {}
for acct, br in BR.items():
    with tempfile.NamedTemporaryFile(suffix=".db", dir=os.path.dirname(OUT)) as f:
        subprocess.run(["git", "-C", ROOT, "show", f"origin/{br}:journal.db"], stdout=f, check=True)
        f.flush()
        size = os.path.getsize(f.name)
        c = sqlite3.connect(f"file:{f.name}?mode=ro", uri=True)
        pay = {}
        for t, col in COL.items():
            cols = [r[1] for r in c.execute(f"PRAGMA table_info({t})")]
            ln = " + ".join(f"coalesce(length(CAST({x} AS BLOB)),0)" for x in cols) + f" + {len(cols) + 6}"
            for d, b in c.execute(f"SELECT substr({col},1,10), sum({ln}) FROM {t} GROUP BY 1"):
                pay[d] = pay.get(d, 0) + (b or 0)
        c.close()
    s = pd.Series(pay).sort_index()
    tot = float(s.sum())
    scale = size / tot                       # file bytes per payload byte (pages, indexes)
    by_m = (s.groupby(s.index.str[:7]).sum() * scale / 1e6).round(1).to_dict()
    dec = s[s.index.str[:7] == "2026-12"]
    dec_rate = float(dec.mean() * scale / 1e6) if len(dec) else 0.0
    l10 = float(s.iloc[-10:].mean() * scale / 1e6)
    rate = max(dec_rate, l10)                # the faster of the two = the earlier (safer) date
    mb = size / 1e6
    left = {k: (None if rate <= 0 else max(0, int(-(-(lim - mb) // rate)))) for k, lim in (("warn85", 85), ("fault92", 92), ("limit100", 100))}
    keep = float(s[s.index >= "2026-12-01"].sum() * scale / 1e6)
    res[acct] = {"branch": br, "mb": round(mb, 1), "sessions": int(len(s)), "first": s.index[0], "last": s.index[-1],
                 "mb_by_month": by_m, "mb_per_session_dec": round(dec_rate, 2), "mb_per_session_last10": round(l10, 2),
                 "rate_used": round(rate, 2), "sessions_to": left, "date": {k: when(v) for k, v in left.items()},
                 "est_main_mb_after_archive_before_2026-12": round(keep, 1)}
json.dump(res, open(OUT, "w"), indent=1)
print(pd.DataFrame(res).T[["mb", "sessions", "mb_per_session_dec", "mb_per_session_last10", "date", "est_main_mb_after_archive_before_2026-12"]].to_string())
print(json.dumps({k: v["mb_by_month"] for k, v in res.items()}))
