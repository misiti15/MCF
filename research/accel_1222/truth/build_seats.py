"""Seat roster per account per session from the mcf-data* branches' setups/<date>.json (read-only git show)."""
import json, subprocess, csv, sys
REPO = "/home/user/MCF"
BR = {"primary": "mcf-data", "testing": "mcf-data-testing", "testing2": "mcf-data-testing2", "gen": "mcf-data-gen",
      "graveyard": "mcf-data-graveyard", "livelab": "mcf-data-livelab", "explore1": "mcf-data-explore1",
      "testingd": "mcf-data-testingd", "testinge": "mcf-data-testinge", "testingf": "mcf-data-testingf"}
out = csv.writer(open(sys.argv[1], "w", newline=""))
out.writerow(["date", "account", "setup", "seated", "benched", "family_benched"])
for acct, br in BR.items():
    names = subprocess.run(["git", "-C", REPO, "ls-tree", "--name-only", f"origin/{br}", "setups/"], capture_output=True, text=True).stdout.split()
    for n in names:
        d = n.split("/")[-1][:10]
        if not (d >= "2026-10-06" and d <= "2026-12-21"):
            continue
        raw = subprocess.run(["git", "-C", REPO, "show", f"origin/{br}:{n}"], capture_output=True, text=True).stdout
        try:
            j = json.loads(raw)
        except ValueError:
            continue
        rot = j.get("rotation") or {}
        bench = set(rot.get("benched") or []) | set(((rot.get("footrace") or {}).get("benched")) or [])
        fb = set()
        for v in (rot.get("family_benched") or {}).values():
            fb |= set(v if isinstance(v, list) else [])
        for s, v in (j.get("strategies") or {}).items():
            if not v.get("enabled"):
                continue
            b, f = s in bench, s in fb
            out.writerow([d, acct, s, int(not (b or f)), int(b), int(f)])
