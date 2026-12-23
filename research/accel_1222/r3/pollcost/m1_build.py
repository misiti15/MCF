# M1: per-poll busy time from the live poll logs (read-only git objects of the data branches). Educational only.
import subprocess, gzip, json, re, sys
import pandas as pd
O = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r3/pollcost/out/"
B = {"primary": "mcf-data"} | {k: f"mcf-data-{k}" for k in
     ["testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]}
G = ["git", "-C", "/home/user/MCF"]
rx = re.compile(r'"(t|ms|n|got|fresh|lm|stale)":("[^"]*"|[^,}]*)')
rows = []
for a, b in B.items():
    ls = subprocess.run(G + ["ls-tree", "-r", f"origin/{b}", "polls/"], capture_output=True, text=True).stdout.splitlines()
    objs = [(l.split()[2], l.split("\t")[1]) for l in ls if l.endswith(".gz")]
    p = subprocess.Popen(G + ["cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    for sha, path in objs:
        p.stdin.write((sha + "\n").encode()); p.stdin.flush()
        hdr = p.stdout.readline().split()
        size = int(hdr[2]); raw = p.stdout.read(size); p.stdout.read(1)
        day = path.split("/")[1]
        try:
            txt = gzip.decompress(raw).decode()
        except Exception:
            continue
        for line in txt.splitlines():
            head = line[:400]
            d = {k: v.strip('"') for k, v in rx.findall(head)}
            if "t" not in d:
                continue
            rows.append((a, day, d["t"], float(d.get("ms") or 0), int(float(d.get("n") or 0)),
                         int(float(d.get("got") or 0)), d.get("lm"), path))
    p.stdin.close(); p.wait()
    print(a, len(objs), len(rows), flush=True)
df = pd.DataFrame(rows, columns=["account", "day", "t", "ms", "n", "got", "lm", "file"])
df = df.drop_duplicates(["account", "day", "t"]).copy()
df["ts"] = pd.to_datetime(df.day + " " + df.t)
df = df.sort_values(["account", "day", "ts"]).reset_index(drop=True)
df.to_parquet(O + "polls_raw.parquet")
print(df.groupby("account").day.nunique(), len(df))
