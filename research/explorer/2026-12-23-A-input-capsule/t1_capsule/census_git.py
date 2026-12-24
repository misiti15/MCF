"""Git-side census (GitHub REST GET only): universe.csv / borrow / config commit history. -> <scratch>/git_index.json
Educational only - not financial advice."""
import json, subprocess, sys
from pathlib import Path
OUT = Path(sys.argv[1]); REPO = "misiti15/MCF"
ACC = {"primary": "mcf-data", **{a: f"mcf-data-{a}" for a in ("testing", "testing2", "gen", "graveyard", "livelab", "explore1", "testingd", "testinge", "testingf")}}
def gh(path):
    out, page = [], 1
    while True:
        r = subprocess.run(["gh", "api", f"repos/{REPO}/{path}{'&' if '?' in path else '?'}per_page=100&page={page}"], capture_output=True, text=True)
        if r.returncode: raise SystemExit(f"{path}: {r.stderr[:200]}")
        x = json.loads(r.stdout)
        if isinstance(x, dict): return x
        out += x
        if len(x) < 100: return out
        page += 1
def commits(ref, path, since="2026-11-10T00:00:00Z"):
    return sorted([c["commit"]["committer"]["date"], c["sha"], c["commit"]["message"].split("\n")[0][:80]] for c in gh(f"commits?sha={ref}&path={path}&since={since}"))
I = {"default_branch": gh("")["default_branch"] if False else json.loads(subprocess.run(["gh", "api", f"repos/{REPO}"], capture_output=True, text=True).stdout)["default_branch"]}
I["universe"] = {a: commits(b, "universe.csv") for a, b in ACC.items()}
I["borrow"] = commits("mcf-data-borrow", "borrow")
I["code"] = [[c["commit"]["committer"]["date"], c["sha"], c["commit"]["message"].split("\n")[0][:100], [p["sha"] for p in c["parents"]]] for c in gh(f"commits?sha={I['default_branch']}&since=2026-11-14T00:00:00Z")]
OUT.write_text(json.dumps(I))
print(I["default_branch"], {a: len(v) for a, v in I["universe"].items()}, len(I["borrow"]), len(I["code"]))
