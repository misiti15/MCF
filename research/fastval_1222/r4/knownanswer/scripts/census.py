"""Step 1 input census: which per-session live inputs are recoverable from git (data branches, full history via the
GitHub REST API, read-only GET) and the bar releases. Educational only - not financial advice. Research only."""
import json, subprocess, collections, sys
from pathlib import Path
import pandas as pd
HERE = Path(__file__).resolve().parents[1]
REPO = "misiti15/MCF"; MCF = "/home/user/MCF"
ACC = {"primary": "mcf-data", "testing": "mcf-data-testing", "testing2": "mcf-data-testing2", "gen": "mcf-data-gen",
       "graveyard": "mcf-data-graveyard", "livelab": "mcf-data-livelab", "explore1": "mcf-data-explore1",
       "testingd": "mcf-data-testingd", "testinge": "mcf-data-testinge", "testingf": "mcf-data-testingf"}
CODE = "claude/intraday-trading-system-witis4"

def gh(path):
    out = []
    page = 1
    while True:
        sep = "&" if "?" in path else "?"
        r = subprocess.run(["gh", "api", f"{path}{sep}per_page=100&page={page}"], capture_output=True, text=True)
        if r.returncode:
            print("ERR", path, r.stderr[:200], file=sys.stderr); break
        x = json.loads(r.stdout)
        if isinstance(x, dict):
            return x
        out += x
        if len(x) < 100:
            break
        page += 1
    return out

# sessions: release 1min assets
rel = {}
for t in ("bars-2026-10", "bars-2026-11", "bars-2026-12"):
    for a in gh(f"repos/{REPO}/releases/tags/{t}")["assets"]:
        k, d = a["name"][:4], a["name"][5:15]
        rel[(k, d)] = a["size"]
sessions = sorted({d for (k, d) in rel if k == "1min"})
sessions += [d for d in ("2026-12-21", "2026-12-22") if d not in sessions]
print(len(sessions), sessions[0], sessions[-1])

def open_utc(d):
    return pd.Timestamp(f"{d} 09:30", tz="America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")

rows = []
uni_commits = {}
for acc, br in ACC.items():
    # HEAD tree per-date folders (local, read-only)
    ls = subprocess.run(["git", "-C", MCF, "ls-tree", "-r", "-l", f"origin/{br}"], capture_output=True, text=True).stdout
    size = collections.Counter(); cnt = collections.Counter()
    for line in ls.splitlines():
        meta, path = line.split("\t")
        sz = meta.split()[3]
        parts = path.split("/")
        if parts[0] in ("polls", "quotes") and len(parts) > 2:
            k = (parts[0], parts[1])
        elif parts[0] in ("setups", "earnings", "intraday"):
            k = (parts[0], parts[1][:10])
        else:
            continue
        size[k] += int(sz) if sz.isdigit() else 0; cnt[k] += 1
    cm = gh(f"repos/{REPO}/commits?sha={br}&path=universe.csv&since=2026-09-20T00:00:00Z")
    uc = sorted((c["commit"]["committer"]["date"], c["sha"]) for c in cm)
    uni_commits[acc] = uc
    for d in sessions:
        ou = open_utc(d)
        before = [c for c in uc if c[0] <= ou]
        u = before[-1] if before else None
        rows.append({"account": acc, "date": d,
                     "polls_files": cnt[("polls", d)], "polls_kb": size[("polls", d)] // 1024,
                     "quotes_files": cnt[("quotes", d)], "quotes_kb": size[("quotes", d)] // 1024,
                     "setups_json": cnt[("setups", d)] > 0, "setups_kb": size[("setups", d)] // 1024,
                     "earnings_json": cnt[("earnings", d)] > 0, "intraday_jsonl": cnt[("intraday", d)] > 0,
                     "universe_commit": u[1] if u else None, "universe_commit_utc": u[0] if u else None,
                     "universe_same_day": bool(u and u[0][:10] == d)})
    print(acc, len(uc), "universe commits", flush=True)
C = pd.DataFrame(rows)
# borrow
bl = subprocess.run(["git", "-C", MCF, "ls-tree", "-r", "-l", "origin/mcf-data-borrow", "borrow/"], capture_output=True, text=True).stdout
bor = {l.split("\t")[1][7:17]: int(l.split()[3]) for l in bl.splitlines()}
C["borrow_snapshot"] = C.date.map(lambda d: d in bor)
C["borrow_latest_le"] = C.date.map(lambda d: max([b for b in bor if b <= d], default=None))
C["pack_1min_mb"] = C.date.map(lambda d: round(rel.get(("1min", d), 0) / 1e6, 1))
C["pack_1day_mb"] = C.date.map(lambda d: round(rel.get(("1day", d), 0) / 1e6, 1))
# code config commit before open (rule era)
cc = gh(f"repos/{REPO}/commits?sha={CODE}&path=config&since=2026-09-20T00:00:00Z")
cfgc = sorted((c["commit"]["committer"]["date"], c["sha"]) for c in cc)
C["config_commit"] = C.date.map(lambda d: ([c[1][:10] for c in cfgc if c[0] <= open_utc(d)] or [None])[-1])
# live journal activity (run 1)
A = pd.read_parquet(HERE.parents[1] / "baseline/_all_live.parquet", columns=["account", "date"])
n = A.groupby(["account", "date"]).size()
C["live_lots"] = [int(n.get((a, d), 0)) for a, d in zip(C.account, C.date)]
C.to_csv(HERE / "out/census_raw.csv", index=False)
json.dump({"uni_commits": uni_commits, "config_commits": cfgc, "borrow": bor, "releases": {f"{k}|{d}": v for (k, d), v in rel.items()}},
          open(HERE / "capsule/census_index.json", "w"))
print(C.groupby("account").agg(live=("live_lots", lambda x: (x > 0).sum()), polls=("polls_files", lambda x: (x > 0).sum()),
      setups=("setups_json", "sum"), uni=("universe_commit", lambda x: x.notna().sum())).to_string())
