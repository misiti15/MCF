"""Stream the live poll log (polls/<date>/*.jsonl.gz) from each data branch (read-only git cat-file) and keep a compact
table: one row per poll (account, date, t, ms, lm, stale, mtm summary) + one row per (poll, symbol of interest) whose
latest bar is older than lm (late) or that has no bar at all (none). Educational only - not financial advice."""
import subprocess, gzip, json, sys, io
import pandas as pd, numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import *

REPO = "/home/user/MCF"
D0, D1 = "2026-11-17", "2026-12-21"
rep = pd.read_parquet(FV + "/r1/livepath/replay_all_lots.parquet", columns=["symbol", "account", "entry_time"])
rep["date"] = SM._utc(rep.entry_time).dt.tz_convert(NY).dt.strftime("%Y-%m-%d")
lv = pd.read_parquet(BASE + "/_all_live.parquet", columns=["symbol", "account", "date"])
whatif = pd.read_parquet(FV + "/r1/pairlearn/data/replay_whatif_all.parquet", columns=["symbol", "account", "date"])
SOI = {}
for d in (rep, lv, whatif):
    for (a, dt), g in d.groupby(["account", "date"]):
        SOI.setdefault((a, str(dt)[:10]), set()).update(g.symbol)

polls, late, pos = [], [], []
for acct, br in BRANCH.items():
    ls = subprocess.run(["git", "-C", REPO, "ls-tree", "-r", f"origin/{br}", "polls/"], capture_output=True, text=True).stdout
    items = []
    for line in ls.splitlines():
        meta, path = line.split("\t")
        date = path.split("/")[1]
        if D0 <= date <= D1:
            items.append((meta.split()[2], date, path))
    if not items:
        continue
    p = subprocess.Popen(["git", "-C", REPO, "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    for sha, date, path in items:
        p.stdin.write((sha + "\n").encode()); p.stdin.flush()
        hdr = p.stdout.readline().split()
        n = int(hdr[2]); raw = p.stdout.read(n); p.stdout.read(1)
        soi = SOI.get((acct, date), set())
        for l in gzip.decompress(raw).decode().splitlines():
            if not l.strip():
                continue
            r = json.loads(l)
            m = r.get("mtm") or {}
            pid = len(polls)
            polls.append((pid, acct, date, r["t"], r.get("ms"), r.get("lm"), r.get("exp"), bool(r.get("stale")),
                          r.get("got"), r.get("fresh"), m.get("rr"), m.get("ur"), json.dumps(m.get("rs") or {})))
            for mm, syms in (r.get("late") or {}).items():
                for s in syms:
                    if s in soi:
                        late.append((pid, s, mm))
            for s in r.get("none") or []:
                if s in soi:
                    late.append((pid, s, "none"))
            for x in m.get("pos") or []:
                pos.append((pid, *x[:7]))
    p.stdin.close(); p.wait()
    print(acct, len(items), "files", len(polls), "polls so far", flush=True)

P = pd.DataFrame(polls, columns=["pid", "account", "date", "t", "ms", "lm", "exp", "stale", "got", "fresh", "rr", "ur", "rs"])
P.to_parquet(HERE + "/data/polls.parquet")
pd.DataFrame(late, columns=["pid", "symbol", "last"]).to_parquet(HERE + "/data/polls_late.parquet")
pd.DataFrame(pos, columns=["pid", "symbol", "setup", "side", "entry", "mark", "ur_r", "frac"]).to_parquet(HERE + "/data/polls_pos.parquet")
print("polls", len(P), "late rows", len(late), "pos rows", len(pos))
