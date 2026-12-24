"""Independent GitHub check (GET only): universe blob, config blobs, run head_sha, repo size, pushes. usage: check_github.py <scratch> <out>
Educational only - not financial advice."""
import hashlib, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
S = Path(sys.argv[1]); X = S / "verify_t12/x"; NY = "America/New_York"; RP = "repos/misiti15/MCF"
BR = {a: "mcf-data" + ("" if a == "primary" else "-" + a) for a in "primary testing testing2 gen graveyard livelab explore1 testingd testinge testingf".split()}
def gh(p, page=False):
    r = subprocess.run(["gh", "api", *(["--paginate", "--slurp"] if page else []), p], capture_output=True, text=True)
    if r.returncode: return {"error": r.stderr[:200]}
    return json.loads(r.stdout)
def blob(b): return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
def et(z): return pd.Timestamp(z).tz_convert(NY)
def uni(a):
    D, acc = a; lo = pd.Timestamp(D, tz=NY).tz_convert("UTC"); c = gh(f"{RP}/commits?sha={BR[acc]}&path=universe.csv&per_page=30&since={lo:%Y-%m-%dT%H:%M:%SZ}&until={lo + pd.Timedelta(days=1):%Y-%m-%dT%H:%M:%SZ}")
    if isinstance(c, dict): return D, acc, c
    want = blob((X / D / f"universe/{acc}.csv").read_bytes()); o = []
    for k in c:
        t = gh(f"{RP}/git/trees/{k['sha']}"); s = next(x["sha"] for x in t["tree"] if x["path"] == "universe.csv"); o.append([str(et(k["commit"]["committer"]["date"]))[11:16], s == want])
    return D, acc, o
R = {"repo_gb": round(gh(RP)["size"] / 1e6, 2)}
days = sorted(p.name for p in X.iterdir())
with ThreadPoolExecutor(6) as ex: R["universe"] = {}; [R["universe"].setdefault(d, {}).__setitem__(a, o) for d, a, o in ex.map(uni, [(d, a) for d in days for a in BR])]
R["config"] = {}; R["runs"] = {}
for D in days:
    code = json.loads((X / D / "code.json").read_text())["code_commit"]; t = gh(f"{RP}/git/trees/{code}?recursive=1"); T = {x["path"]: x["sha"] for x in t["tree"]}; raw = {p.name: blob(p.read_bytes()) for p in (X / D / "config/raw").iterdir()}
    exp = {k[7:]: v for k, v in T.items() if k.startswith("config/") and k.count("/") == 1 and (k == "config/default.yaml" or k.startswith("config/account_"))}
    R["config"][D] = {"commit": code[:10], "date_et": str(et(gh(f"{RP}/git/commits/{code}")["committer"]["date"]))[:19], "blobs_equal": raw == exp, "n": len(raw)}
    lo = pd.Timestamp(D, tz=NY).tz_convert("UTC"); runs = gh(f"{RP}/actions/workflows/trade.yml/runs?per_page=100&created={lo:%Y-%m-%dT%H:%M:%SZ}..{lo + pd.Timedelta(days=1):%Y-%m-%dT%H:%M:%SZ}"); o = []
    for w in runs.get("workflow_runs", []):
        J = gh(f"{RP}/actions/runs/{w['id']}/jobs?per_page=100").get("jobs", [])
        tr = [(s["started_at"], s["completed_at"]) for j in J if j["name"].startswith("session") for s in j.get("steps", []) if s["name"] == "Trade" and s["conclusion"] not in ("skipped", None)]
        if tr:
            T2 = {x["path"]: x["sha"] for x in gh(f"{RP}/git/trees/{w['head_sha']}")["tree"]}; T1 = {x["path"]: x["sha"] for x in gh(f"{RP}/git/trees/{code}")["tree"]}
            o.append(dict(start=str(et(min(tr)[0]))[11:16], jobs=len(tr), sha=w["head_sha"][:10], same_as_capsule=w["head_sha"] == code, mcf_tree_same=T1["mcf"] == T2["mcf"], config_tree_same=T1["config"] == T2["config"], event=w["event"]))
    R["runs"][D] = sorted(o, key=lambda z: z["start"]); print(D, R["config"][D], R["runs"][D], R["universe"][D], flush=True)
R["journal_pushes"] = {}
for b in ("mcf-data", "mcf-data-graveyard"):
    for D in ("2026-12-21", "2026-12-22"):
        lo = pd.Timestamp(D, tz=NY).tz_convert("UTC"); R["journal_pushes"][f"{b} {D}"] = sum(map(len, gh(f"{RP}/commits?sha={b}&path=journal.db&per_page=100&since={lo:%Y-%m-%dT%H:%M:%SZ}&until={lo + pd.Timedelta(days=1):%Y-%m-%dT%H:%M:%SZ}", True)))
print(R["repo_gb"], R["journal_pushes"]); json.dump(R, open(sys.argv[2], "w"), indent=1)
