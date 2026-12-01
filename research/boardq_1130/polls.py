"""BOARDQ-1130: per-poll marks from the state branches (read-only git show of polls/<day>/*.jsonl.gz), 10-23..11-30.
Writes OUT_accounts.parquet (account, date, t, rr, ur) and OUT_pos.parquet (account, date, t, symbol, setup, side, entry, ur).
Usage: python polls.py REPO ACCOUNT BRANCH OUTPREFIX. Educational only - not financial advice."""
import gzip, json, subprocess, sys
import pandas as pd
repo, acct, br, out = sys.argv[1:5]
git = lambda *a: subprocess.run(["git", "-C", repo, *a], capture_output=True)
days = [d for d in git("ls-tree", "--name-only", f"origin/{br}:polls").stdout.decode().split() if "2026-10-23" <= d <= "2026-11-30"]
A, P = [], []
for d in days:
    for n in sorted(x for x in git("ls-tree", "--name-only", f"origin/{br}:polls/{d}").stdout.decode().split() if x.endswith(".jsonl.gz")):
        try:
            raw = gzip.decompress(git("show", f"origin/{br}:polls/{d}/{n}").stdout).decode()
        except Exception:
            continue
        for line in raw.splitlines():
            if not line.strip():
                continue
            p = json.loads(line); m = p.get("mtm")
            if not isinstance(m, dict) or m.get("rr") is None:
                continue
            t = p.get("t")
            A.append((acct, d, t, float(m["rr"]), float(m.get("ur") or 0.0), len(m.get("pos") or [])))
            for x in m.get("pos") or []:
                P.append((acct, d, t, x[0], x[1], int(x[2]), float(x[3]), None if x[5] is None else float(x[5])))
pd.DataFrame(A, columns=["account", "date", "t", "rr", "ur", "nlots"]).to_parquet(out + "_accounts.parquet")
pd.DataFrame(P, columns=["account", "date", "t", "symbol", "setup", "side", "entry", "ur"]).to_parquet(out + "_pos.parquet")
print(acct, len(days), len(A), len(P))
