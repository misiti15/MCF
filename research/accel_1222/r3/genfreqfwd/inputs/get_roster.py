"""Seat roster for one date from mcf-data* setups/<date>.json (read-only git show). Roster only, no journals/outcomes."""
import json, subprocess, csv, sys
REPO = "/home/user/MCF"
BR = {"primary": "mcf-data", "testing": "mcf-data-testing", "testing2": "mcf-data-testing2", "gen": "mcf-data-gen",
      "graveyard": "mcf-data-graveyard", "livelab": "mcf-data-livelab", "explore1": "mcf-data-explore1",
      "testingd": "mcf-data-testingd", "testinge": "mcf-data-testinge", "testingf": "mcf-data-testingf"}
date, outp = sys.argv[1], sys.argv[2]
w = csv.writer(open(outp, "w", newline="")); w.writerow(["date", "account", "setup", "seated", "params_json"])
for acct, br in BR.items():
    raw = subprocess.run(["git", "-C", REPO, "show", f"origin/{br}:setups/{date}.json"], capture_output=True, text=True).stdout
    try: j = json.loads(raw)
    except ValueError: print("missing", acct); continue
    for s, v in (j.get("strategies") or {}).items():
        if v.get("enabled"):
            w.writerow([date, acct, s, 1, json.dumps(v.get("params", {}), sort_keys=True)])
