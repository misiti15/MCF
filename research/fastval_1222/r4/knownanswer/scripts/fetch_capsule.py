"""Fetch the capsule's git-history inputs (read-only GitHub REST GET): universe.csv as committed before each session's
open per account, and config/*.yaml at the code commit before the open (for sessions the local shallow clone lacks).
Educational only - not financial advice."""
import gzip, hashlib, json, subprocess, sys
from pathlib import Path
import pandas as pd
HERE = Path(__file__).resolve().parents[1]
REPO = "misiti15/MCF"
C = pd.read_csv(HERE / "out/census_raw.csv")
want = set()
for f in sys.argv[1:]:
    for s, a, d in json.load(open(HERE / f)):
        want.add((a, d))
idx = json.loads((HERE / "capsule/universe_index.json").read_text())
for (a, d) in sorted(want):
    row = C[(C.account == a) & (C.date == d)].iloc[0]
    sha = row.universe_commit
    if not isinstance(sha, str):
        idx[f"{a}|{d}"] = None; continue
    out = HERE / "capsule/universe" / f"{sha[:12]}.csv.gz"
    if not out.exists():
        r = subprocess.run(["gh", "api", f"repos/{REPO}/contents/universe.csv?ref={sha}", "-H", "Accept: application/vnd.github.raw"],
                           capture_output=True)
        if r.returncode or not r.stdout:
            print("ERR", a, d, r.stderr[:200]); idx[f"{a}|{d}"] = None; continue
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(gzip.compress(r.stdout, 6))
    raw = gzip.decompress(out.read_bytes())
    u = pd.read_csv(out)
    idx[f"{a}|{d}"] = {"commit": sha, "file": out.name, "md5": hashlib.md5(raw).hexdigest(), "n": len(u),
                       "built_at": str(u.built_at.iloc[0]), "shortable_false": int((~u.shortable.astype(bool)).sum()),
                       "etb_false": int((~u.easy_to_borrow.astype(bool)).sum())}
json.dump(idx, open(HERE / "capsule/universe_index.json", "w"), indent=0)
v = [x for x in idx.values() if x]
print(len(idx), "account-sessions;", len(v), "with universe;", len({x["md5"] for x in v}), "distinct files")
