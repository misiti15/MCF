# setups/<day>.json per account-day -> (account, day, setup, type, lo, hi, refire). Git objects, read-only.
import subprocess, json, pandas as pd
D = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r3/livelost/"
G = ["git", "-C", "/home/user/MCF"]
ACC = {"primary": "mcf-data", **{k: f"mcf-data-{k}" for k in ["testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]}}
rows = []
for a, br in ACC.items():
    ls = subprocess.run(G + ["ls-tree", f"origin/{br}", "setups/"], capture_output=True, text=True).stdout.splitlines()
    objs = [(l.split()[2], l.split("\t")[1]) for l in ls if l.split("\t")[1].endswith(".json")]
    objs = [(o, p) for o, p in objs if "2026-10-06" <= p[7:17] <= "2026-12-21"]
    p = subprocess.Popen(G + ["cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    p.stdin.write(("\n".join(o for o, _ in objs) + "\n").encode()); p.stdin.close()
    for o, path in objs:
        hdr = p.stdout.readline().split(); n = int(hdr[2]); raw = p.stdout.read(n); p.stdout.read(1)
        try: j = json.loads(raw)
        except Exception: continue
        for s, v in (j.get("strategies") or {}).items():
            if not isinstance(v, dict): continue
            w = v.get("window") or [None, None]
            rows.append((a, path[7:17], s, v.get("type") or "builtin", w[0], w[1], bool(v.get("refire")), bool(v.get("enabled", True))))
    p.wait(); print(a, len(objs), flush=True)
pd.DataFrame(rows, columns=["account", "day", "setup", "type", "lo", "hi", "refire", "enabled"]).to_csv(D + "snaps.csv.gz", index=False)
