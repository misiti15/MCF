"""earnings_cal_1222: the validation reference. Union of the live earnings-blackout lists (Nasdaq calendar, mcf.data.earnings)
that the live runs published on the data branches (origin/<branch>:earnings/<day>.json, read with git show; data only).
Each file lists, for that session's symbols, the earnings DATES within +-4 trading days (no before/after-market time).
    python research/earnings_cal_1222/nasdaq_ref.py  -> nasdaq_ref.csv (symbol, date, n_files, branches)
Educational only - not financial advice."""
import json
import subprocess
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BR = ["mcf-data", "mcf-data-explore1", "mcf-data-livelab", "mcf-data-gen", "mcf-data-graveyard"]


def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True).stdout


ref = defaultdict(lambda: [0, set()])
src = defaultdict(int)
for b in BR:
    git("fetch", "-q", "origin", f"{b}:refs/remotes/origin/{b}", "--depth=1")
    for f in git("ls-tree", "--name-only", f"origin/{b}", "earnings/").split():
        d = json.loads(git("show", f"origin/{b}:{f}") or "{}")
        src[(d.get("source"), d.get("complete"))] += 1
        if d.get("source") != "nasdaq":
            continue
        for s, ds in (d.get("symbols") or {}).items():
            for x in ds:
                ref[(s, x)][0] += 1
                ref[(s, x)][1].add(b)
rows = sorted(ref.items())
with (HERE / "nasdaq_ref.csv").open("w") as fh:
    fh.write("symbol,date,n_files,branches\n")
    for (s, x), (n, bs) in rows:
        fh.write(f"{s},{x},{n},{'|'.join(sorted(bs))}\n")
print(dict(src), len(rows), "symbol-dates;", len({s for (s, _), _ in rows}), "symbols;",
      min(x for (_, x), _ in rows), "..", max(x for (_, x), _ in rows))
