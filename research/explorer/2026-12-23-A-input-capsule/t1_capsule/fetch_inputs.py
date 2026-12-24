"""Fetch (REST GET) each session's as-traded universe.csv per account and the config at the code commit live ran.
Universe of D: the version whose built_at date = D (live commits it when the first job of D ends, ~14:20 ET), else the last
version committed before D's open, flagged. Code commit: tip of the default branch (first-parent) at the first job's start.
usage: fetch_inputs.py <scratch> DAY...   Educational only - not financial advice."""
import hashlib, io, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
W = Path(sys.argv[1]); DAYS = sys.argv[2:]; REPO = "misiti15/MCF"
I = json.loads((W / "git_index.json").read_text())
U = W / "universe"; C = W / "config"; U.mkdir(exist_ok=True); C.mkdir(exist_ok=True)
def raw(path, ref, out):
    if not out.exists():
        r = subprocess.run(["gh", "api", f"repos/{REPO}/contents/{path}?ref={ref}", "-H", "Accept: application/vnd.github.raw"], capture_output=True)
        if r.returncode:
            if b"404" in r.stderr or b"Not Found" in r.stderr: return None
            raise RuntimeError(f"{path}@{ref}: {r.stderr[:200]}")
        out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(r.stdout)
    return out
def et(d, hm): return pd.Timestamp(f"{d} {hm}", tz="America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
code = {c[1]: c for c in I["code"]}
chain = []; s = I["code"][0][1]
while s in code: chain.append(code[s]); s = (code[s][3] or [None])[0]
def tip(when): return next((c for c in chain if c[0] <= when), None)
def uni(d, a):
    cs = I["universe"][a]; op = et(d, "09:30")
    same = [c for c in cs if et(d, "00:00") <= c[0] <= et(d, "23:59")]
    before = [c for c in cs if c[0] <= op]
    for c, why in ([(same[0], "built on the morning of D")] if same else []) + ([(before[-1], "last committed before D's open")] if before else []):
        f = raw("universe.csv", c[1], U / f"{c[1][:12]}.csv")
        b = f.read_bytes(); u = pd.read_csv(io.BytesIO(b)); built = str(u.built_at.iloc[0])
        bt = pd.Timestamp(built).tz_convert("America/New_York")
        if why.startswith("built") and str(bt.date()) != d: continue
        m = re.match(r"job (\d\d:\d\d) done", c[2])
        return {"commit": c[1], "committed_utc": c[0], "commit_msg": c[2], "file": f.name, "rule": why, "built_at_et": str(bt), "built_before_0930": bool(bt.strftime("%Y-%m-%d %H:%M") < f"{d} 09:30"),
                "first_job_start_et": m[1] if m and why.startswith("built") else None, "n": len(u), "sha256": hashlib.sha256(b).hexdigest(),
                "shortable_false": int((~u.shortable.astype(bool)).sum()), "etb_false": int((~u.easy_to_borrow.astype(bool)).sum())}
R = json.loads((W / "inputs.json").read_text()) if (W / "inputs.json").exists() else {}
for d in DAYS:
    with ThreadPoolExecutor(5) as ex: us = dict(zip(I["universe"], ex.map(lambda a: uni(d, a), I["universe"])))
    starts = sorted(u["first_job_start_et"] for u in us.values() if u and u["first_job_start_et"]) or ["09:30"]
    c = tip(et(d, starts[0])); c0 = tip(et(d, "08:30"))
    def cfg(x):
        o = {}
        for f in ["default"] + [f"account_{a}" for a in I["universe"]]:
            p = raw(f"config/{f}.yaml", x[1], C / x[1][:12] / f"{f}.yaml"); o[f] = hashlib.sha256(p.read_bytes()).hexdigest() if p else None
        return o
    h = cfg(c); h0 = cfg(c0) if c0[1] != c[1] else h
    lates = [x for x in chain if et(d, starts[0]) < x[0] < et(d, "16:00")]
    R[d] = {"universe": us, "code_commit": c[1], "code_commit_utc": c[0], "code_rule": f"default-branch tip at the first job start {starts[0]} ET (inferred; Actions metadata not readable here)",
            "job_starts_et": starts, "config_sha256": h, "config_same_as_0830_tip": h == h0, "code_commit_0830": c0[1],
            "default_branch_commits_during_session": [[x[0], x[1][:12], x[2]] for x in lates][::-1]}
    print(d, c[1][:10], starts[0], starts[-1], "cfg same as 08:30 tip:", h == h0, "n:", sorted({u["n"] if u else None for u in us.values()}, key=str), "rules:", {u["rule"] if u else None for u in us.values()}, "pre-09:30:", all(u and u["built_before_0930"] for u in us.values()), "distinct:", len({u["sha256"] for u in us.values() if u}), "later code commits", len(lates), flush=True)
    (W / "inputs.json").write_text(json.dumps(R, indent=0))
