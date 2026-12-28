"""A18 scout: slim per-poll table from the live poll logs (Live, read-only). Educational only - not financial advice.
usage: python build_polls.py <bare-repo.git> <tree_sizes.tsv> <out.csv.gz | out.parquet>
Reads polls/<day>/*.jsonl.gz blobs of the ten data branches (2026-12-02..12-24) with `git cat-file --batch`."""
import gzip, json, re, subprocess, sys
import pandas as pd
REPO, TREE, OUT = sys.argv[1:4]
ACC = {"mcf-data": "primary", "mcf-data-testing": "testing", "mcf-data-testing2": "testing2", "mcf-data-explore1": "explore1",
       "mcf-data-livelab": "livelab", "mcf-data-testingd": "testingd", "mcf-data-testinge": "testinge",
       "mcf-data-testingf": "testingf", "mcf-data-gen": "gen", "mcf-data-graveyard": "graveyard"}
pat = re.compile(r"^polls/(2026-12-(?:0[2-9]|1\d|2[0-4]))/(.+)\.jsonl\.gz$")
items = []
for line in open(TREE):
    b, size, path, sha = line.rstrip("\n").split("\t")
    m = pat.match(path)
    if m and b in ACC:
        items.append((ACC[b], m.group(1), m.group(2), sha))
p = subprocess.Popen(["git", "-C", REPO, "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
rows = []
for acc, day, chunk, sha in items:
    p.stdin.write((sha + "\n").encode()); p.stdin.flush()
    head = p.stdout.readline().split()
    if head[1] != b"blob":
        raise SystemExit(f"missing {sha} {acc} {day} {chunk}")
    raw = p.stdout.read(int(head[2])); p.stdout.read(1)
    for i, l in enumerate(gzip.decompress(raw).decode().splitlines()):
        if not l.strip():
            continue
        x = json.loads(l); m = x.get("mtm") or {}
        rows.append(dict(account=acc, day=day, t=x["t"], chunk=chunk, k=i, ms=x.get("ms"), lms=x.get("lms"), n=x.get("n"),
                         got=x.get("got"), fresh=x.get("fresh"), lm=x.get("lm"), exp=x.get("exp"),
                         n_late=sum(len(v) for v in (x.get("late") or {}).values()),
                         n_short=sum(len(v) for k, v in (x.get("miss") or {}).items() if int(k) > 0),
                         none_n=x.get("none_n"), stale=bool(x.get("stale")), rr=m.get("rr"), ur=m.get("ur"),
                         npos=len(m.get("pos") or [])))
p.stdin.close()
P = pd.DataFrame(rows).sort_values(["account", "day", "t", "k"]).reset_index(drop=True)
P["s"] = pd.to_timedelta(P.t).dt.total_seconds().astype(int)          # seconds after midnight ET
P["gap_s"] = P.groupby(["account", "day"]).s.diff()                    # seconds since the previous poll record
P["first_in_chunk"] = P.k == 0
P.to_csv(OUT, index=False) if OUT.endswith((".csv", ".csv.gz")) else P.to_parquet(OUT, index=False)
print(len(P), "polls;", P.groupby(["account", "day"]).ngroups, "account-sessions")
