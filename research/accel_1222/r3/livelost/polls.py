# Extract (account, day, t, lm, stale, ms) from every poll-log chunk on the data branches (git objects, read-only).
# Educational only - not financial advice.
import subprocess, gzip, json, re, sys, pandas as pd
OUT = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r3/livelost/polls.csv.gz"
G = ["git", "-C", "/home/user/MCF"]
ACC = {"primary": "mcf-data", **{k: f"mcf-data-{k}" for k in ["testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]}}
rt = re.compile(rb'"t":"([0-9:]+)"'); rlm = re.compile(rb'"lm":"([0-9:]+)"'); rst = re.compile(rb'"stale":(true|false)'); rms = re.compile(rb'"ms":([0-9.]+)')
rows = []
for a, br in ACC.items():
    ls = subprocess.run(G + ["ls-tree", "-r", f"origin/{br}", "polls/"], capture_output=True, text=True).stdout.splitlines()
    objs = [(l.split()[2], l.split("\t")[1]) for l in ls]
    objs = [(o, p) for o, p in objs if "2026-10-06" <= p.split("/")[1] <= "2026-12-21"]
    p = subprocess.Popen(G + ["cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    p.stdin.write(("\n".join(o for o, _ in objs) + "\n").encode()); p.stdin.close()
    for o, path in objs:
        hdr = p.stdout.readline().split(); n = int(hdr[2]); raw = p.stdout.read(n); p.stdout.read(1)
        day = path.split("/")[1]
        try:
            txt = gzip.decompress(raw)
        except Exception:
            continue
        for line in txt.split(b"\n"):
            m = rt.search(line[:200]); l = rlm.search(line)
            if not m: continue
            s = rst.search(line); ms = rms.search(line[:200])
            rows.append((a, day, m.group(1).decode(), l.group(1).decode() if l else "", s.group(1) == b"true" if s else None,
                         float(ms.group(1)) if ms else None))
    p.wait(); print(a, len(objs), len(rows), flush=True)
df = pd.DataFrame(rows, columns=["account", "day", "t", "lm", "stale", "ms"]).drop_duplicates(["account", "day", "t"])
df.to_csv(OUT, index=False); print(len(df))
